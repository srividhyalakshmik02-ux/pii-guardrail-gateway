import re

NRIC_RE = re.compile(r"\b[STFG]\d{7}[A-Z]\b", re.IGNORECASE)
PHONE_RE = re.compile(r"(?<!\d)(?:\+65[\s-]?)?[3689]\d{3}[\s-]?\d{4}(?!\d)")
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

_W = [2, 7, 6, 5, 4, 3, 2]
_ST = "JZIHGFEDCBA"
_FG = "XWUTRQPNMLK"


def nric_letter(prefix: str, digits: str) -> str:
    total = sum(int(d) * w for d, w in zip(digits, _W))
    if prefix in "TG":
        total += 4
    return (_ST if prefix in "ST" else _FG)[total % 11]


def valid_nric(s: str) -> bool:
    s = s.upper()
    return nric_letter(s[0], s[1:8]) == s[8]


def find_pii(text: str):
    found = []
    for m in NRIC_RE.finditer(text):
        if valid_nric(m.group()):
            found.append(("NRIC", m.start(), m.end(), m.group()))
    for m in PHONE_RE.finditer(text):
        found.append(("PHONE", m.start(), m.end(), m.group()))
    for m in EMAIL_RE.finditer(text):
        found.append(("EMAIL", m.start(), m.end(), m.group()))
    found.sort(key=lambda f: (f[1], -(f[2] - f[1])))
    result, end = [], -1
    for f in found:  # drop overlapping matches
        if f[1] >= end:
            result.append(f)
            end = f[2]
    return result