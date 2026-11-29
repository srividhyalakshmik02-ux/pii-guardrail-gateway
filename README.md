# PII Gateway

An open-source proxy that masks personal data (NRIC/FIN, phone, email) before text is sent to an LLM, then restores it in the response.

## Problem

Teams want to use LLMs, but prompts often contain citizens' personal data. Sending it to an external model risks a data leak and a PDPA breach. This gateway masks the data first and keeps an audit trail that never stores the data itself.

## Quick start

With Docker (starts the gateway plus a fake model backend, no API key needed):

    docker compose up --build

Send a request (PowerShell):

    $body = @{ model = "test"; messages = @(@{ role = "user"; content = "Id S1234567D, call 91234567" }) } | ConvertTo-Json -Depth 5
    Invoke-RestMethod -Uri http://localhost:8000/v1/chat/completions -Method Post -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 5

The model backend receives `Id [NRIC_1], call [PHONE_1]`. Your response has the real values restored.

Without Docker:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements-dev.txt
    python -m pytest

## Use a real model

Any backend with an OpenAI-compatible `/chat/completions` endpoint works:

    docker build -t pii-gateway .
    docker run -p 8000:8000 -e BASE_URL=https://api.openai.com/v1 -e API_KEY=YOUR_KEY pii-gateway

Never commit API keys.

## How it works

1. Receive a chat request.
2. Detect NRIC/FIN (checksum validated), phone numbers and emails.
3. Replace each with a placeholder such as `[NRIC_1]`.
4. Forward the masked request to the model backend.
5. Restore the original values in the response.
6. Write an audit line with counts only.

## Guarantees (tested)

- The backend never receives NRIC, phone or email values, only placeholders.
- Original values are restored in the response.
- The audit log holds counts only, never personal data.
- If masking fails, the request is not forwarded (fail closed).
- Backend failures return 502 and are logged.

## Evaluation


Synthetic test set: 200 sentences (100 with real PII, 50 with invalid NRIC look-alikes, 50 clean).

| Type | Precision | Recall | True pos | False pos | False neg |
|---|---|---|---|---|---|
| NRIC | 100.0% | 100.0% | 100 | 0 | 0 |
| PHONE | 100.0% | 100.0% | 100 | 0 | 0 |
| EMAIL | 100.0% | 100.0% | 100 | 0 | 0 |

Masking overhead: 0.006 ms per request (detection plus masking, excluding network).

## Hard cases (not part of the score above)

| Case | Example | Is PII | Detected | Outcome |
|---|---|---|---|---|
| NRIC written with spaces | `Id S 1234567 D` | True | False | MISSED |
| Phone with +65 and spaces | `Call +65 9123 4567` | True | True | caught |
| Person name | `Tan Ah Kow applied` | True | False | MISSED |
| Street address | `Blk 123 Ang Mo Kio Ave 3` | True | False | MISSED |
| 8-digit order number | `Order 88881234 shipped` | False | True | false positive |

## How to read this

The main table uses synthetic data generated to match the patterns the detectors look for, so near-perfect scores are expected and do NOT represent real-world accuracy. The hard cases show where v1 falls short.

## Known limits

- Pattern-based detection misses personal names and free-text street addresses.
- NRIC/FIN written with spaces is not detected.
- Eight-digit numbers that look like phone numbers are masked even when they are not phone numbers.
- Postal codes and UEN are not detected yet.
- Streaming responses are not supported.
- This is not a substitute for data classification or legal advice on PDPA.

## Roadmap

- [ ] UEN and postal code detection
- [ ] Spaced NRIC formats
- [ ] Per-agency policy files
- [ ] Streaming support
- [ ] Example integration with a form tool

## Project layout

    src/pii_gateway/   detectors, masker, audit log, API
    tests/             unit and gateway tests
    eval/              evaluation script, report and fake backend
    docs/              threat model (coming)
