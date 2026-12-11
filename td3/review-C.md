# Review C – pair C recomputes cost lines of pair A

| Field | Content |
|---|---|
| Reviewers (pair C) | Baudouin Parent, Vivien Perrault, Antonin Charron |
| Items recomputed | **L9** (recommended configuration) and **L8** (full priced quorum) of `configuration-comparison.csv`; the hand-computed call of `td3/README.md` |
| How | independent script [`review_c_check.py`](review_c_check.py): it does **not** import `config_table.py`; it re-reads `td1/traces-td1.csv`, `td1/reference-td1.csv` and `day-prices.csv`, lists every attempt of the line, costs each answered call, puts refused calls at 0 and replays the decisions. Then three calls recomputed by hand below. The script and the figures were rerun and read by the reviewers. |
| Command | `python td3/review_c_check.py` (from the repository root) → `ALL OK` |

## 1. What we recomputed

**L9, escalation (gpt-oss-120b + gpt-oss-20b, qwen3.8-27b only on disagreement).**

| Column | Review | Table | |
|---|---:|---:|---|
| attempts | 43 | 43 | OK: 20 (120b) + 22 (20b, incl. 2 × HTTP 429 on C19, C20) + 1 (qwen, C02 only) |
| access_failures | 2 | 2 | OK: the two 429 of gpt-oss-20b |
| known_usage_attempts / costed | 41 / 41 | 41 / 41 | OK, coverage 41/41 |
| input / output tokens | 26,243 / 10,419 | 26,243 / 10,419 | OK |
| API equivalent | 0.0128526 USD | 0.0128526 USD | OK |
| per question (/20) | 0.00064263 USD | 0.00064263 USD | OK |
| right / wrong / no answer | 20 / 0 / 0 | 20 / 0 / 0 | OK |

**L8, quorum 2-of-3 (120b, 20b, qwen):** 62 attempts, 2 failures, 60/60 costed, 38,226 / 13,048 tokens,
0.0329550 USD, 0.00164775 USD per question, 20 / 0 / 0. **All identical** to the table.

**Three calls by hand (day prices, Groq Developer, 2026-12-02):**

| Call (`cell_id`) | Tokens in / out | Computation | USD |
|---|---|---|---:|
| `groq:openai/gpt-oss-120b:C11` (README call) | 632 / 340 | (632 × 0.33 + 340 × 0.71) / 10⁶ | 0.00044996 |
| `groq:qwen/qwen3.8-27b:C02` (only qwen call of L9) | 615 / 129 | (615 × 0.80 + 129 × 4.00) / 10⁶ | 0.00100800 |
| `groq:openai/gpt-oss-20b:C19` attempt 2 (after a 429) | 662 / 414 | (662 × 0.17 + 414 × 0.36) / 10⁶ | 0.00026158 |

Checked on the way: reasoning tokens are **not** added (on Groq, `tokens_completion` already contains them:
120b C11 has 221 reasoning tokens inside its 340); the refused attempt 1 of gpt-oss-20b on C19 has no token and
is costed 0; the old kit prices (0.15 / 0.60 for 120b) are not used; total divided by 20 questions, not by answers.

## 2. Findings

| # | Finding | Where | Severity |
|---|---|---|---|
| 1 | For a line where **no** call can be costed (L3, day model alone), `known_subtotal_usd_ex_tax` showed `0.0000000 (known subtotal, 0/20 calls)`. A reader can take it for a cost of 0, which the method forbids (a missing price is N/A, never 0). | `configuration-comparison.csv` L3, same in `modified-case-table.csv`; `modified-case.md` § 1 | medium |
| 2 | On lines that mix priced and unpriced models (L3–L7), `price_date` / `price_source` only cited the Groq prices of 2026-12-02. The N/A of north-mini-code, dots and the day model had no date nor source in the line, although `day-prices.csv` gives one. | `configuration-comparison.csv` L3–L7 | low |
| 3 | The real spend of 0 USD on Groq calls rests on indirect evidence (environment guide: stay on the Free plan; 429 messages of 2026-10-21 with tier `on_demand`, 8,000 TPM). The method asks for proof of the free plan with source and date. | column `actual_spend_evidence`, all lines with Groq calls | medium |

No difference found on attempts, failures, coverage, tokens, costs or outcomes of L8 and L9.

## 3. Fixes

| Finding | Fix | Commit | Author |
|---|---|---|---|
| 1 | `config_table.py`: a line with 0 costed call now writes `N/A (0/20 calls costed)`; `modified-case.md` aligned. Totals and per-question costs unchanged. | `4e8ad7d` | Baudouin Parent |
| 2 | `config_table.py`: `price_date` and `price_source` now also list each unpriced model with the date and source of its N/A (e.g. `cohere/north-mini-code:free N/A as of 2026-10-14 (kit, methode-cout-en.md, step 2)`). | `4e8ad7d` | Baudouin Parent |
| 3 | not fixable in code: needs a dated capture of the Groq billing page (Free plan) in `td3/evidence/` | _pending, Nazim_ | _pair A_ |

After the fixes, `python td3/config_table.py`, `python td3/config_table.py --modified` and
`python td3/review_c_check.py` were rerun: same numbers, `ALL OK`.
