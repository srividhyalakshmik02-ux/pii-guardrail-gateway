import json

from pii_gateway.audit import log_event
from pii_gateway.detectors import find_pii
from pii_gateway.masker import mask


def test_log_has_counts_and_no_pii(tmp_path, monkeypatch):
    log_file = tmp_path / "audit.log"
    monkeypatch.setenv("AUDIT_LOG", str(log_file))

    text = "Id S1234567D, call 91234567, mail a@b.com"
    mapping, counts = {}, {}
    mask(text, find_pii(text), mapping, counts)
    log_event("req-1", counts, "test-backend", 12.34, "ok")

    content = log_file.read_text(encoding="utf-8")
    for secret in ("S1234567D", "91234567", "a@b.com"):
        assert secret not in content

    entry = json.loads(content.splitlines()[0])
    assert entry["masked_counts"] == {"NRIC": 1, "PHONE": 1, "EMAIL": 1}
    assert entry["request_id"] == "req-1"
    assert entry["status"] == "ok"


def test_one_line_per_request(tmp_path, monkeypatch):
    log_file = tmp_path / "audit.log"
    monkeypatch.setenv("AUDIT_LOG", str(log_file))
    log_event("a", {}, "b", 1.0, "ok")
    log_event("b", {}, "b", 2.0, "ok")
    assert len(log_file.read_text(encoding="utf-8").splitlines()) == 2
