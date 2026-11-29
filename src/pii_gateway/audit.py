import json
import os
import time


def log_event(request_id, counts, backend, latency_ms, status):
    """Append one JSON line per request.

    Records counts only. It never stores the original text or the
    placeholder mapping, so the log holds no personal data.
    """
    path = os.environ.get("AUDIT_LOG", "audit.log")
    line = {
        "ts": time.time(),
        "request_id": request_id,
        "masked_counts": counts,
        "backend": backend,
        "latency_ms": round(latency_ms, 1),
        "status": status,
    }
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
