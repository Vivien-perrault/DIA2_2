# TD 3 – Step 6: evidence of every figure on slide 3

Commands are run from the repository root. Traces: `td1/traces-td1.csv` (real, 2026-10-21) and
`td3/traces-day-model*.csv` (replay, 2026-09-25). Prices: `td3/day-prices.csv` (Groq Developer, 2026-12-02).

| Figure (slide 3) | Value | Unit | Evidence | Inputs |
|---|---:|---|---|---|
| Use case | figure displayed to the customer | – | `td3/decision.md` § 1 | sub-group assumption |
| Cost of an error E | 200 | USD | `td3/decision.md` § 1 | sub-group estimate (order of magnitude of Lecture 3 § 7) |
| Cost of an abstention A | 2 | USD | `td3/decision.md` § 1 | sub-group estimate (5 min of analyst time) |
| Recommended configuration | L9, escalation 120b + 20b, qwen on disagreement | – | `td3/decision.md` § 4 | `td3/configuration-comparison.csv` line L9 |
| L9 outcomes | 20 / 0 / 0 of 20 | right / wrong / no answer | `python td3/config_table.py --details` (block L9) | last attempts of gpt-oss-120b, gpt-oss-20b (C01–C20) and qwen3.8-27b (C02 only) in `td1/traces-td1.csv`; references `td1/reference-td1.csv` |
| L9 attempts | 43 | calls | `configuration-comparison.csv` L9 `attempts` | 20 (120b) + 22 (20b, incl. 429 retries on C19, C20) + 1 (qwen, C02) |
| L9 API equivalent | 0.0128526 | USD excl. tax | `configuration-comparison.csv` L9 | 26,243 input and 10,419 output tokens over 41 answered calls × day prices 0.33/0.71 (120b), 0.17/0.36 (20b), 0.80/4.00 (qwen), 2026-12-02 |
| L9 per question | 0.00064263 | USD excl. tax | same line, `api_equivalent_per_question_usd_ex_tax` | 0.0128526 / 20 |
| L9 real spend | 0 | USD | same line, `actual_spend_evidence` | Groq Free plan: `td1/guide-environnement-etudiant-en.md` § 2 + 429 messages of 2026-10-21 (tier on_demand, TPM 8000) |
| Total per question, L9 | 0.00064263 | USD | `python td3/decision_analysis.py` (decision table) | 0.00064263 + 0/20 × 200 + 0/20 × 2 |
| Total with zero-row check | 0.20064263 | USD | `td3/decision.md` § 4 | + 2/20 × 2 (C06, C14 sent to the analyst) |
| L2 total (120b alone) | 0.00038723 | USD | `decision_analysis.py` | L2: 12,814 in / 4,952 out tokens, 0.33/0.71 |
| L1 total (20b alone) | 10.000205 | USD | `decision_analysis.py` | 1/20 wrong (C02: value 0, reference 590,320, cell `groq:openai/gpt-oss-20b:C02`) |
| L8 per question (full quorum) | 0.00164775 | USD | `configuration-comparison.csv` L8 | 62 attempts, 38,226 in / 13,048 out tokens |
| Saving of escalation vs full quorum | 61 | % | 1 − 0.00064263 / 0.00164775 | lines L8, L9 |
| Tipping point T1 (L1 vs L9) | 0.0088 | USD per error | `decision_analysis.py`, T1 | (0.00064263 − 0.00020500) / (1/20) |
| Tipping point T2 (L2 vs L9) | 1.28 × 10⁻⁶ | error rate of 120b alone | `decision_analysis.py`, T2 | (0.00064263 − 0.00038723) / 200 |
| Class error count of 120b alone | 13 of 640 | wrong answers | Lecture 3 § 2 (32 repositories) | external, not our traces |
| Wilson 95 % interval, L9 | 0 % to 16.1 % | error rate | `decision_analysis.py`, Wilson table | 0 wrong of 20, z = 1.96 |
| Annual API equivalent, L9 | 30.85 | USD per year | `decision_analysis.py`, annual block | 0.00064263 × 48,000 requests (methode-cout-en.md step 5) |
| Modified case: total of L9 | 0.50126052 | USD per question | `python td3/decision_analysis.py --modified` | `td3/modified-case-table.csv` L9: 15/0/5 of 20, 0.0252105 USD |
| Cost of the withdrawal | 0.50061789 | USD per question | `td3/modified-case.md` § 3 | 0.50126052 − 0.00064263 |
