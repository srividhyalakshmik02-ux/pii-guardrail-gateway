# Evaluation report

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
