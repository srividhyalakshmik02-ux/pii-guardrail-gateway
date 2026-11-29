from fastapi import FastAPI

app = FastAPI()


@app.post("/v1/chat/completions")
async def chat(body: dict):
    received = body["messages"][-1]["content"]
    print("BACKEND RECEIVED:", received, flush=True)
    return {
        "choices": [
            {"message": {"role": "assistant", "content": f"Echo: {received}"}}
        ]
    }
