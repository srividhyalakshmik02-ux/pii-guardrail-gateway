import os
import time
import uuid

import httpx
from fastapi import FastAPI, HTTPException

from .audit import log_event
from .detectors import find_pii
from .masker import mask, unmask

app = FastAPI(title="PII Gateway")


def backend_url() -> str:
    return os.environ.get("BASE_URL", "https://api.openai.com/v1")


def backend_key() -> str:
    return os.environ.get("API_KEY", "")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/v1/chat/completions")
async def chat(body: dict):
    request_id = str(uuid.uuid4())
    started = time.time()
    base = backend_url()
    mapping, counts = {}, {}

    def elapsed_ms():
        return (time.time() - started) * 1000

    # Fail closed: if masking breaks, nothing is forwarded.
    try:
        for message in body.get("messages", []):
            content = message.get("content")
            if isinstance(content, str):
                message["content"] = mask(
                    content, find_pii(content), mapping, counts
                )
    except Exception as exc:  # noqa: BLE001 - fail closed on any masking error
        log_event(request_id, counts, base, elapsed_ms(), "mask_error")
        raise HTTPException(500, "Masking failed; request not forwarded") from exc

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{base}/chat/completions",
                json=body,
                headers={"Authorization": f"Bearer {backend_key()}"},
            )
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        log_event(request_id, counts, base, elapsed_ms(), "backend_error")
        raise HTTPException(502, "Backend request failed") from exc

    for choice in data.get("choices", []):
        message = choice.get("message", {})
        if isinstance(message.get("content"), str):
            message["content"] = unmask(message["content"], mapping)

    log_event(request_id, counts, base, elapsed_ms(), "ok")
    return data
