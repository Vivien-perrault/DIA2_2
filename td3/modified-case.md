# TD 3 - Step 5: modified case of the day

The [day's specification](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/modified-case-en.md) withdraws operator A's `openai/gpt-oss-120b`. No other route serves this exact model. The other models and the day's prices are held fixed.

| Requirement | Application in this replay |
|---|---|
| Refused call | Replace each scheduled 120b call with one constructed HTTP 404 before any answer. Count it in `attempts` and `access_failures`. It has no value or token counter, contributes zero tokens and zero USD, and is excluded from `known_usage_attempts`. The 404 is the failure code assigned by the scenario. |
| Model alone | L2 issues 20 constructed attempts and abstains on every question. |
| Quorum | L4, L5 and L8 keep n = 3 and k = 2. The withdrawn member remains on the panel without a vote. Both remaining members must return the same value. Exploratory L7 keeps its original 3-of-5 threshold. |
| Routing | L6 keeps the TD 2 order. On C10 and C15 through C19, count the constructed 120b refusal and the calls to the 20b fallback, including the TD 1 retry on C19. A deferral or abstention would produce no answer today. |
| Unaffected configurations | L1 and L3 never call 120b and keep their original rows. |

L6 measures calls and replayed answers for the internal dashboard. The TD 2 rule requires a deterministic age check for dashboard C10, including on fallback. Customer and payout use retain the checks in [the TD 2 routing rule](../td2/atelier-routage-new.py). L6 does not model their execution or cost.

The [baseline table](configuration-comparison.csv) was introduced by `3d51216`. Upstream commit `8ce3c90` changed the L3 subtotal to N/A in both tables because no call has a dated price. Upstream commit `4e8ad7d` added dated sources for unavailable prices and updated price provenance in both tables. Both commits precede 15:30 in the available history. The [modified table](modified-case-table.csv) uses the same columns.

`python td3/config_table.py --modified` reproduces the numeric columns offline. The published CSV also clarifies the evidence, routing checks and escalation labels. `python td3/decision_analysis.py --modified` computes the decision totals.

## 1. The new table

| Line | Configuration | Attempts | Access failures | Known usage | Coverage | API equivalent (USD) | Per question (USD) | Real spend | Right / wrong / no answer |
|---|---|---:|---:|---:|---|---:|---:|---:|---|
| L1 | gpt-oss-20b alone | 22 | 2 | 20 | 20/20 | 0.0041001 | 0.00020500 | 0 | 19 / 1 / 0 |
| L2 | gpt-oss-120b alone | 20 | 20 | 0 | N/A (no answered call) | 0.0000000 | 0.00000000 | 0 | 0 / 0 / 20 |
| L3 | day model alone | 20 | 0 | 20 | 0/20 | N/A (0/20 calls costed) | N/A | 0 (replay) | 18 / 2 / 0 |
| L4 | TD 2 quorum 2-of-3 | 60 | 20 | 40 | 20/40 | N/A (known subtotal 0.0211104, 20/40) | N/A | 0 | 12 / 1 / 7 |
| L5 | day quorum 2-of-3 | 62 | 22 | 40 | 20/40 | N/A (known subtotal 0.0041001, 20/40) | N/A | 0 | 17 / 0 / 3 |
| L6 | TD 2 routing rule (dashboard variant) | 27 | 7 | 20 | 10/20 | N/A (known subtotal 0.0054452, 10/20) | N/A | 0 | 20 / 0 / 0 |
| L7 | 3-of-5 quorum (exploratory) | 102 | 22 | 80 | 40/80 | N/A (known subtotal 0.0252105, 40/80) | N/A | 0 | 13 / 1 / 6 |
| L8 | priced quorum 2-of-3 | 62 | 22 | 40 | 40/40 | 0.0252105 | 0.00126052 | 0 | 15 / 0 / 5 |
| L9 | escalation of L8 | 62 | 22 | 40 | 40/40 | 0.0252105 | 0.00126052 | 0 | 15 / 0 / 5 |

### Trace arithmetic for L2, L6, L8 and L9

Use [TD 1 traces](../td1/traces-td1.csv) grouped by model and case. Count each recorded attempt separately, retaining the final successful answer after a retry. Sum `tokens_prompt` and `tokens_completion` for HTTP 200 rows. Compare accepted values with the trace's `reference` field. Cost each priced model's token sums using [day-prices.csv](day-prices.csv): (input tokens ? input rate + output tokens ? output rate) / 1,000,000.

- **L2.** Replace the 20 scheduled 120b calls (C01 through C20) with 20 constructed refusals. Each contributes zero tokens and zero USD, and each question abstains.
- **L6.** North-mini-code answers C01, C03 through C07, C12 through C14 and C20 (5,574 input / 764 output tokens, unpriced). Qwen answers C02, C08, C09 and C11 (2,460 / 516, USD 0.00403200). The six constructed 120b refusals lead to six successful 20b answers on C10 and C15 through C19 (3,902 / 2,083, USD 0.00141322), plus the recorded 20b 429 before success on C19. All 20 returned values match the reference. The priced subtotal is USD 0.00544522 across 10 of 20 usage rows.
- **L8 and L9.** Each has 20 constructed 404s, 22 attempts from 20b (including the C19 and C20 429s) and 20 Qwen attempts. The 20b successful calls contribute 12,814 / 5,338 tokens and USD 0.00410006. Qwen contributes 12,598 / 2,758 and USD 0.02111040. Their values disagree on C02, C10, C15, C17 and C19. The other 15 pairs agree with the reference. The total is USD 0.02521046, or USD 0.001260523 per question before rounding.

| Line | Attempts / failures, recalculated / CSV | Input / output tokens, recalculated / CSV | USD, recalculated / CSV | Right / wrong / no answer, recalculated / CSV |
|---|---|---|---|---|
| L2 | 20 / 20 = 20 / 20 | 0 / 0 = 0 / 0 | 0 = 0.0000000 | 0 / 0 / 20 = 0 / 0 / 20 |
| L6 | 27 / 7 = 27 / 7 | 11,936 / 3,363 = 11,936 / 3,363 | 0.00544522 rounds to 0.0054452 (known subtotal), total N/A in both | 20 / 0 / 0 = 20 / 0 / 0 |
| L8 | 62 / 22 = 62 / 22 | 25,412 / 8,096 = 25,412 / 8,096 | 0.02521046 rounds to 0.0252105 | 15 / 0 / 5 = 15 / 0 / 5 |
| L9 | 62 / 22 = 62 / 22 | 25,412 / 8,096 = 25,412 / 8,096 | 0.02521046 rounds to 0.0252105 | 15 / 0 / 5 = 15 / 0 / 5 |

## 2. The new decision

Same use case (figure displayed to the customer), same E = 200 USD and A = 2 USD.

| Line | Calls, USD/question | Error part | Abstention part | **Total, USD/question** |
|---|---:|---:|---:|---:|
| L1 gpt-oss-20b alone | 0.00020500 | 1 of 20 × 200 = 10.0000 | 0 | **10.00020500** |
| L2 gpt-oss-120b alone | 0.00000000 | 0 | 20 of 20 × 2 = 2.0000 | **2.00000000** |
| L3 day model alone | N/A | 2 of 20 ? 200 = 20.0000 | 0 | **N/A** |
| L4 TD 2 quorum | N/A | 1 of 20 × 200 = 10.0000 | 7 of 20 × 2 = 0.7000 | **N/A** |
| L5 day quorum | N/A | 0 | 3 of 20 × 2 = 0.3000 | **N/A** (and not deployable) |
| L6 TD 2 routing (dashboard) | N/A | 0 | 0 | **N/A** |
| L7 exploratory quorum | N/A | 1 of 20 ? 200 = 10.0000 | 6 of 20 ? 2 = 0.6000 | **N/A** |
| L8 priced quorum | 0.00126052 | 0 | 5 of 20 × 2 = 0.5000 | **0.50126052** |
| L9 escalation | 0.00126052 | 0 | 5 of 20 × 2 = 0.5000 | **0.50126052** |

**Recommendation: keep L9** for the customer figure. L8 and L9 tie at USD 0.50126052 per question with 15 correct answers and zero wrong answers. The initial L9 pair lacks two matching answers on all 20 questions, so Qwen is always called and the remaining two members must agree. Keep the SQL sandbox and deterministic zero-row check. Disagreement or a flagged zero routes the question to the analyst. The [TD 1 traces](../td1/traces-td1.csv) show accepted zeros on C06 and C14 both before and after the withdrawal, so the check adds two analyst reviews per 20 questions, or USD 0.20 per question. With the check, L9 costs USD 0.70126052 per question. Any replacement must meet the measured eligibility rule P9.

## 3. The difference, line by line

The arrows compare the baseline and modified CSVs. The case IDs refer to [TD 1 traces](../td1/traces-td1.csv), with [the day-model replay](traces-day-model.csv) also used for L3 and L5. Each outcome is right / wrong / no answer. API costs use the [day's prices](day-prices.csv).

| Line | Attempts / access failures | Coverage and API-equivalent USD | Outcomes | Trace explanation |
|---|---|---|---|---|
| L1 | 22 / 2 throughout | 20/20, 0.0041001 throughout | 19 / 1 / 0 throughout | 20b runs alone. Its 429s are C19 and C20, and C02 remains wrong (0 vs 590,320). |
| L2 | 20 / 0 ? 20 / 20 | 20/20 ? N/A (no answered call); 0.0077445 ? 0 | 20 / 0 / 0 ? 0 / 0 / 20 | Replace the historical 120b calls with one constructed 404 per case. |
| L3 | 20 / 0 throughout | 0/20; total and known subtotal N/A throughout | 18 / 2 / 0 throughout | The day model uses its own replay. It is wrong on C18 and C19. |
| L4 | 60 / 0 ? 60 / 20 | 40/60 ? 20/40; total N/A, known subtotal 0.0288549 ? 0.0211104 | 16 / 1 / 3 ? 12 / 1 / 7 | New abstentions on C02, C08, C09 and C11. The remaining members both return 119,410 on C10, against 558,980 in the reference. |
| L5 | 62 / 2 ? 62 / 22 | 40/60 ? 20/40; total N/A, known subtotal 0.0118446 ? 0.0041001 | 20 / 0 / 0 ? 17 / 0 / 3 | The 20b C02 value and the day model's C18 and C19 values cause the three disagreements. |
| L6 | 20 / 0 ? 27 / 7 | 10/20 throughout; total N/A, known subtotal 0.0069541 ? 0.0054452 | 20 / 0 / 0 throughout | Six constructed 404s on C10 and C15 through C19, plus the recorded 20b C19 429. The fallback's six successful values match the reference. |
| L7 | 102 / 2 ? 102 / 22 | 60/100 ? 40/80; total N/A, known subtotal 0.0329550 ? 0.0252105 | 16 / 1 / 3 ? 13 / 1 / 6 | C08, C09 and C19 newly fall below three votes. On C02, 20b, north-mini-code and Dots still agree on the wrong value, 0. |
| L8 | 62 / 2 ? 62 / 22 | 60/60 ? 40/40; 0.0329550 ? 0.0252105 | 20 / 0 / 0 ? 15 / 0 / 5 | 20b and Qwen disagree on C02, C10, C15, C17 and C19. |
| L9 | 43 / 2 ? 62 / 22 | 41/41 ? 40/40; 0.0128526 ? 0.0252105 | 20 / 0 / 0 ? 15 / 0 / 5 | Qwen is called on all 20 questions after the withdrawal, up from just C02. Its answers and 20b's now produce the same outcomes as L8. |

The recommendation stays L9. Five additional questions out of 20 go to the analyst.

**Cost of the withdrawal per question** = 0.50126052 ? 0.00064263 = **0.50061789 USD**. The first term includes 0.50 USD in abstention cost (5 / 20 ? 2 USD). The API-equivalent increase is 0.00061789 USD per question. The zero-row check adds 0.20 USD on each side, so the difference also equals 0.70126052 ? 0.20064263.

**At 48,000 requests per year**, the projected total increase is **24,029.66 USD** using the displayed per-question delta. It comprises 24,000 USD for 12,000 additional analyst reviews and 29.66 USD in API-equivalent cost. These figures are projections under the stated assumptions.
