import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from pii_gateway.detectors import find_pii, nric_letter  # noqa: E402
from pii_gateway.masker import mask  # noqa: E402

random.seed(42)
TYPES = ["NRIC", "PHONE", "EMAIL"]


def good_nric():
    prefix = random.choice("ST")
    digits = f"{random.randint(0, 9999999):07d}"
    return prefix + digits + nric_letter(prefix, digits)


def bad_nric():
    prefix = random.choice("ST")
    digits = f"{random.randint(0, 9999999):07d}"
    right = nric_letter(prefix, digits)
    wrong = random.choice([c for c in "ABCDEFGHIJZ" if c != right])
    return prefix + digits + wrong


def phone():
    return random.choice("689") + f"{random.randint(0, 9999999):07d}"


def email():
    return f"user{random.randint(1, 9999)}@example.com"


cases = []  # (text, expected set of (type, value))
for _ in range(100):
    n, p, e = good_nric(), phone(), email()
    cases.append(
        (
            f"Applicant {n} can be reached at {p} or {e}.",
            {("NRIC", n), ("PHONE", p), ("EMAIL", e)},
        )
    )
for _ in range(50):
    cases.append((f"Reference code {bad_nric()} was rejected.", set()))
clean = [
    "The meeting is on level 12 at 3pm, room 4567.",
    "Invoice 20260115 totals 1234.50 dollars.",
]
for _ in range(50):
    cases.append((random.choice(clean), set()))

stats = {t: [0, 0, 0] for t in TYPES}  # true pos, false pos, false neg
for text, expected in cases:
    got = {(t, v) for t, _, _, v in find_pii(text)}
    for t in TYPES:
        exp = {x for x in expected if x[0] == t}
        found = {x for x in got if x[0] == t}
        stats[t][0] += len(exp & found)
        stats[t][1] += len(found - exp)
        stats[t][2] += len(exp - found)

# Hard cases: realistic inputs outside what the v1 patterns cover.
hard = [
    ("NRIC written with spaces", "Id S 1234567 D", True),
    ("Phone with +65 and spaces", "Call +65 9123 4567", True),
    ("Person name", "Tan Ah Kow applied", True),
    ("Street address", "Blk 123 Ang Mo Kio Ave 3", True),
    ("8-digit order number", "Order 88881234 shipped", False),
]

# Latency of masking alone, averaged over all cases.
runs = 5
started = time.perf_counter()
for _ in range(runs):
    for text, _ in cases:
        mask(text, find_pii(text), {}, {})
per_request_ms = (time.perf_counter() - started) / (runs * len(cases)) * 1000

lines = [
    "# Evaluation report",
    "",
    f"Synthetic test set: {len(cases)} sentences "
    "(100 with real PII, 50 with invalid NRIC look-alikes, 50 clean).",
    "",
    "| Type | Precision | Recall | True pos | False pos | False neg |",
    "|---|---|---|---|---|---|",
]
for t in TYPES:
    tp, fp, fn = stats[t]
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    lines.append(f"| {t} | {precision:.1%} | {recall:.1%} | {tp} | {fp} | {fn} |")

lines += [
    "",
    f"Masking overhead: {per_request_ms:.3f} ms per request "
    "(detection plus masking, excluding network).",
    "",
    "## Hard cases (not part of the score above)",
    "",
    "| Case | Example | Is PII | Detected | Outcome |",
    "|---|---|---|---|---|",
]
for label, text, is_pii in hard:
    detected = bool(find_pii(text))
    if is_pii and detected:
        outcome = "caught"
    elif is_pii:
        outcome = "MISSED"
    elif detected:
        outcome = "false positive"
    else:
        outcome = "ok"
    lines.append(f"| {label} | `{text}` | {is_pii} | {detected} | {outcome} |")

lines += [
    "",
    "## How to read this",
    "",
    "The main table uses synthetic data generated to match the patterns the "
    "detectors look for, so near-perfect scores are expected and do NOT "
    "represent real-world accuracy. The hard cases show where v1 falls short.",
]

report = "\n".join(lines) + "\n"
print(report)
(ROOT / "eval" / "REPORT.md").write_text(report, encoding="utf-8")
