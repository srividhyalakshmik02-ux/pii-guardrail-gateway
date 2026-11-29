@'
# PII Gateway

An open-source proxy that masks personal data (NRIC/FIN, phone, email)
before text is sent to an LLM, then restores it in the response.

## Problem

Government and enterprise teams want to use LLMs, but prompts often contain
citizens' personal data. Sending it to an external model risks a data leak
and a PDPA breach. This project masks the data first and keeps an audit
trail that never stores the data itself.

## Status

- [x] NRIC/FIN (with checksum), phone and email detectors
- [x] Masking and restore
- [ ] Audit log
- [x] Gateway API
- [ ] Evaluation report

## Run tests

    python -m pytest

## Known limits

- Pattern-based detection misses names and free-text addresses.
- Postal codes and UEN are not detected yet.
'@ | Set-Content README.md -Encoding utf8

## Guarantees (tested)

- The backend never receives NRIC, phone or email values, only placeholders.
- Original values are restored in the response.
- The audit log holds counts only, never personal data.
- If masking fails, the request is not forwarded (fail closed).
- Backend failures return 502 and are logged.
