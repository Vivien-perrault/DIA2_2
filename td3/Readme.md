# TD 3 – Quantifying and deciding

Sub-group **DIA2_2** (Majeure DIA, ESILV). Session 3, 11 December 2026.
Assignment: [enonce-td3-en.md](enonce-td3-en.md) · cost method: [methode-cout-en.md](methode-cout-en.md) ·
report: [reports/td3.md](reports/td3.md).

TD 3 makes **no new network call**: it reuses the real TD 1 traces, the TD 2 vote and rule, the
replayed lines of the day model and the prices of the day.

## Files

| Deliverable | File |
|---|---|
| Prices of the day (Groq Developer, 2 December 2026; N/A routes) | [day-prices.csv](day-prices.csv) |
| Day model traces (replay of 25 September 2026, `inclusionai/ling-3.0-flash-sante:free`) | [traces-day-model.csv](traces-day-model.csv) if present, else [traces-day-model-extract.csv](traces-day-model-extract.csv) (see note) |
| Configuration table (step 1) and its script | [configuration-comparison.csv](configuration-comparison.csv), [config_table.py](config_table.py) |
| Decision (step 2) | [decision.md](decision.md) |
| Tipping point, interval, limits (step 3) and their script | [analysis.md](analysis.md), [decision_analysis.py](decision_analysis.py) |
| Three slides | [slides-td3.pptx](slides-td3.pptx) (source [build_slides.py](build_slides.py)) |
| Cross-reviews | [review-A.md](review-A.md), [review-B.md](review-B.md), [review-C.md](review-C.md) |
| Modified case (step 5) | [modified-case.md](modified-case.md), [modified-case-table.csv](modified-case-table.csv) |
| Evidence of the slide 3 figures (step 6) | [slide3-sources.md](slide3-sources.md) |
| Prompts | unchanged since TD 1: [../td1/prompts-en.md](../td1/prompts-en.md) |


## Rebuild everything (from the repository root)

```powershell
python td3/config_table.py --details           # -> td3/configuration-comparison.csv (+ per-question outcomes)
python td3/decision_analysis.py                # totals, tipping points, Wilson intervals, annual projection
python td3/config_table.py --modified          # -> td3/modified-case-table.csv (gpt-oss-120b withdrawn)
python td3/decision_analysis.py --modified
python td3/build_slides.py                     # -> td3/slides-td3.pptx (needs python-pptx)
```

## Configurations (step 1)

Six required lines plus three of ours. Outcomes on the 20 questions (right / wrong / no answer),
API equivalent at the day prices, real spend in a separate column.

| Line | Configuration | Attempts | Coverage | API equivalent, USD | Per question, USD | Real spend | Right / wrong / no answer |
|---|---|---:|---|---:|---:|---:|---|
| L1 | gpt-oss-20b alone | 22 | 20/20 | 0.0041001 | 0.00020500 | 0 | 19 / 1 / 0 |
| L2 | gpt-oss-120b alone | 20 | 20/20 | 0.0077445 | 0.00038723 | 0 | 20 / 0 / 0 |
| L3 | day model alone | 20 | 0/20 | N/A | N/A | 0 (replay) | 18 / 2 / 0 |
| L4 | TD 2 quorum 2-of-3 (120b, north-mini-code, qwen) | 60 | 40/60 | N/A (known subtotal 0.0288549) | N/A | 0 | 16 / 1 / 3 |
| L5 | day quorum 2-of-3 (120b, 20b, day model) | 62 | 40/60 | N/A (known subtotal 0.0118446) | N/A | 0 | 20 / 0 / 0 |
| L6 | TD 2 routing rule (dashboard variant) | 20 | 10/20 | N/A (known subtotal 0.0069541) | N/A | 0 | 20 / 0 / 0 |
| L7 | 3-of-5 quorum (exploratory) | 102 | 60/100 | N/A (known subtotal 0.0329550) | N/A | 0 | 16 / 1 / 3 |
| L8 | priced quorum 2-of-3 (120b, 20b, qwen) | 62 | 60/60 | 0.0329550 | 0.00164775 | 0 | 20 / 0 / 0 |
| L9 | escalation of L8 (qwen only on disagreement) | 43 | 41/41 | 0.0128526 | 0.00064263 | 0 | 20 / 0 / 0 |

Known subtotals are labelled as such and never projected. Decision: **L9 + zero-row check** for a
figure shown to the customer ([decision.md](decision.md)).

## One call computed by hand

Trace line `groq:openai/gpt-oss-120b:C11` of [../td1/traces-td1.csv](../td1/traces-td1.csv)
(2026-10-21, HTTP 200, attempt 1). Question C11: revenue excl. VAT of customers exactly 25 years old on
2026-12-01.

- Input tokens (`tokens_prompt`): **632**; output tokens (`tokens_completion`): **340**
  (the 221 `tokens_reasoning` are already inside the 340 on Groq: not added).
- Price of the day, Groq Developer, 2 December 2026 (`day-prices.csv`, source console.groq.com/docs/models):
  **0.33 USD/M input, 0.71 USD/M output**.
- (632 × 0.33 + 340 × 0.71) / 1,000,000 = (208.56 + 241.40) / 1,000,000 = **0.00044996 USD excl. tax**.
- Real spend of this call: **0 USD** (Groq Free plan, `cost_native` empty in the raw trace; evidence in the table).
- At the kit price of 5 October 2026 (0.15 / 0.60) the same call would give 0.00029880 USD: the old price is not used.

## Price check (11 December 2026)

- The `kit_*` columns of `day-prices.csv` match `methode-cout-en.md` step 2 (Groq Developer, 5 October 2026):
  120b 0.15 / 0.60, 20b 0.075 / 0.30, qwen 0.80 / 4.00. North-mini-code and Dots stay N/A (14 October 2026).
- The day prices (2 December 2026) cite `console.groq.com/docs/models`, but no dated copy of that page is in the
  repository and it was not read again online (no network call in TD 3). **Open point**: add a dated capture to
  `td3/evidence/` so the 0.33 / 0.71 and 0.17 / 0.36 prices can be checked.

## Independent recomputation (11 December 2026)

L1, L2 and L8 were recomputed from `td1/traces-td1.csv` with a throwaway script that does not import
`config_table.py` (own 2-of-3 majority for L8). Attempts, access failures, input/output tokens, API equivalent,
cost per question and right/wrong/no answer all match the table:

| Line | Attempts | Failures | Input / output tokens | API equivalent, USD | Per question, USD | R / W / N |
|---|---:|---:|---|---:|---:|---|
| L1 | 22 | 2 | 12,814 / 5,338 | 0.0041001 | 0.00020500 | 19 / 1 / 0 |
| L2 | 20 | 0 | 12,814 / 4,952 | 0.0077445 | 0.00038723 | 20 / 0 / 0 |
| L8 | 62 | 2 | 38,226 / 13,048 | 0.0329550 | 0.00164775 | 20 / 0 / 0 |

Reasoning tokens (3,255, 2,859 and 6,114) are never above `tokens_completion` on any Groq row: they are already
inside the output and are not added.

## Counting rules used

- `attempts`: every call, retries and every quorum member included; refused calls (429, 404) are attempts and
  `access_failures`, with 0 token and 0 cost.
- `known_usage_attempts`: answered calls with token counters; `costed_attempts`: those with a dated paid price of
  the exact same model; coverage = costed / known usage.
- Total N/A as soon as one answered call has no price; the known subtotal is then labelled.
- Per question = total / 20 questions asked. Real spend never added to the API equivalent.
- For single models and the rule, the last attempt gives the answer; for quorums, `vote_k_sur_n` of the TD 2
  skeleton decides, then the reference is read.
