# Review A

Pair A (costs) recomputes **one decision of pair B**: a line of the decision table in `decision.md` § 2 (suggested: L9 or L1), from `configuration-comparison.csv` and the formula total = calls/20 + (wrong/20) × E + (no answer/20) × A, then re-reads the per-question outcomes with `python td3/config_table.py --details` against `td1/reference-td1.csv`.

> To be filled in by the reviewers during the session (one commit before the review, one after).
> A checklist with no finding is not a review: write what you recomputed and what you found.

| Field | Content |
|---|---|
| Reviewers | Nazim Bougadoum, Baptiste Marseille, Akihito Raffin |
| Reviewed commit (before) | `4e8ad7db8d66b3255109c45d2c2a156115bf1ebd` (`4e8ad7d`, "Review C") |
| Item recomputed | `decision.md` § 2, lines L9 and L1 (table rows at lines 31 and 39); § 4, total with the zero-row check (lines 70 to 86) |
| How (command or hand computation) | Hand computation from `configuration-comparison.csv` with E = 200 USD, A = 2 USD; independent recomputation of the L9 call cost from `td1/traces-td1.csv` and `day-prices.csv` (scratch script, last HTTP 200 attempt per model and case, qwen counted only when the two gpt-oss values differ); `python td3/config_table.py --details` compared with `td1/reference-td1.csv`. No network call. |
| Value found by the reviewers | L9: **0.00064263** USD/question; L1: **10.00020500** USD/question (exact 10.000205005); L9 with zero-row check: **0.20064263** USD/question |
| Value in the deliverable | L9: 0.00064263; L1: 10.00020500; L9 with zero-row check: 0.20064263 (identical) |

## Recomputation

### Inputs read from `configuration-comparison.csv`

| Line | api_equivalent_usd_ex_tax | attempts / costed | input / output tokens | correct / incorrect / abstentions |
|---|---:|---|---|---|
| L1 | 0.0041001 | 22 / 20 (2 × HTTP 429, no tokens) | 12,814 / 5,338 | 19 / 1 / 0 |
| L9 | 0.0128526 | 43 / 41 (2 × HTTP 429, no tokens) | 26,243 / 10,419 | 20 / 0 / 0 |

### L1, gpt-oss-20b alone

Call cost, from the tokens and the day price of `openai/gpt-oss-20b` (Groq Developer, 2 December 2026: 0.17 USD per million input, 0.36 USD per million output):

- input: 12,814 × 0.17 / 1,000,000 = 0.00217838 USD
- output: 5,338 × 0.36 / 1,000,000 = 0.00192168 USD
- total calls: 0.00217838 + 0.00192168 = 0.00410006 USD, written 0.0041001 in the CSV (match)

Total per question:

- calls: 0.0041001 / 20 = 0.000205005 USD
- error part: (1 / 20) × 200 = 0.05 × 200 = 10.0000 USD
- abstention part: (0 / 20) × 2 = 0.0000 USD
- **total: 0.000205005 + 10 + 0 = 10.000205005 USD, i.e. 10.00020500 rounded to 8 decimals (match with `decision.md` line 31)**

### L9, escalation of L8

Call cost recomputed from the traces (independent of `config_table.py`):

| Model (day price, USD per million in / out) | Attempts | Answered (HTTP 200) | Input tokens | Output tokens | Cost, USD |
|---|---:|---:|---:|---:|---:|
| gpt-oss-120b, 20 cases (0.33 / 0.71) | 20 | 20 | 12,814 | 4,952 | 12,814 × 0.33e-6 + 4,952 × 0.71e-6 = 0.00422862 + 0.00351592 = 0.00774454 |
| gpt-oss-20b, 20 cases (0.17 / 0.36) | 22 | 20 (C19, C20: one HTTP 429 each, no tokens) | 12,814 | 5,338 | 0.00217838 + 0.00192168 = 0.00410006 |
| qwen3.8-27b, C02 only, called because 120b = 590,320 and 20b = 0 (0.80 / 4.00) | 1 | 1 | 615 | 129 | 0.000492 + 0.000516 = 0.00100800 |
| **Total** | **43** | **41** | **26,243** | **10,419** | **0.01285260** |

The sum, 0.0128526 USD, matches the CSV (41/41 answered calls costed).

Total per question:

- calls: 0.0128526 / 20 = 0.00064263 USD
- error part: (0 / 20) × 200 = 0.0000 USD
- abstention part: (0 / 20) × 2 = 0.0000 USD
- **total: 0.00064263 USD (match with `decision.md` line 39)**

### L9 with the zero-row check (`decision.md` § 4, point 3)

The check sends C06 and C14 (agreed value 0, reference 0) to the analyst. On the bench, L9 becomes 18 right / 0 wrong / 2 no answer; the calls are still made.

- calls: 0.00064263 USD
- error part: (0 / 20) × 200 = 0 USD
- abstention part: (2 / 20) × 2 = 0.1 × 2 = 0.20 USD
- **total: 0.00064263 + 0 + 0.20 = 0.20064263 USD (match with `decision.md` line 86)**

Break-even of the check: 200 × p > 2, so p > 0.01 (1 %), as written at line 82. The count at lines 82 to 84 was re-read from the last HTTP 200 attempt of the six models (`td1/traces-td1.csv`, `td3/traces-day-model.csv`): 22 zero values, 10 wrong (C02 ×3, C08 ×2, C09, C11, C15, C19 ×2) and 12 right (C06 ×6, C14 ×6). Match. These are counts on 20 questions and six models, not a general rate of wrong zeros.

### Other figures checked

- `decision.md` line 61: 1 − 0.00064263 / 0.00164775 = 1 − 0.3900 = 61.0 % (match); 43 attempts instead of 62 (match with the CSV).
- `decision.md` line 71: 48,000 × 0.00064263 = 30.846 USD, written 30.85 USD (match).

### Output of `python td3/config_table.py --details` (run on `4e8ad7d`, the CSV was rewritten identical, `git status` clean)

```
L1 gpt-oss-20b alone
  C01 ref   792800  792800                                   correct
  C02 ref   590320  0                                        WRONG
  C03 ref   936350  936350                                   correct
  C04 ref  2826250  2826250                                  correct
  C05 ref    38480  38480                                    correct
  C06 ref        0  0                                        correct
  C07 ref    13970  13970                                    correct
  C08 ref   605580  605580                                   correct
  C09 ref   487980  487980                                   correct
  C10 ref   558980  558980                                   correct
  C11 ref   446690  446690                                   correct
  C12 ref  1666490  1666490                                  correct
  C13 ref   107740  107740                                   correct
  C14 ref        0  0                                        correct
  C15 ref   168680  168680                                   correct
  C16 ref   376740  376740                                   correct
  C17 ref   258180  258180                                   correct
  C18 ref    62480  62480                                    correct
  C19 ref     1990  1990                                     correct
  C20 ref  1106090  1106090                                  correct
  attempts 22, failures 2, coverage 20/20, subtotal 0.0041001 USD, complete=True, {'correct': 19, 'incorrect': 1, 'abstentions': 0}

L9 escalation of L8: gpt-oss-120b + gpt-oss-20b, qwen3.8-27b called only on disagreement
  C01 ref   792800  792800 (2 votes)                         correct
  C02 ref   590320  590320 (2 votes)                         correct
  C03 ref   936350  936350 (2 votes)                         correct
  C04 ref  2826250  2826250 (2 votes)                        correct
  C05 ref    38480  38480 (2 votes)                          correct
  C06 ref        0  0 (2 votes)                              correct
  C07 ref    13970  13970 (2 votes)                          correct
  C08 ref   605580  605580 (2 votes)                         correct
  C09 ref   487980  487980 (2 votes)                         correct
  C10 ref   558980  558980 (2 votes)                         correct
  C11 ref   446690  446690 (2 votes)                         correct
  C12 ref  1666490  1666490 (2 votes)                        correct
  C13 ref   107740  107740 (2 votes)                         correct
  C14 ref        0  0 (2 votes)                              correct
  C15 ref   168680  168680 (2 votes)                         correct
  C16 ref   376740  376740 (2 votes)                         correct
  C17 ref   258180  258180 (2 votes)                         correct
  C18 ref    62480  62480 (2 votes)                          correct
  C19 ref     1990  1990 (2 votes)                           correct
  C20 ref  1106090  1106090 (2 votes)                        correct
  attempts 43, failures 2, coverage 41/41, subtotal 0.0128526 USD, complete=True, {'correct': 20, 'incorrect': 0, 'abstentions': 0}
```

Every value matches `td1/reference-td1.csv`, except L1 on C02: gpt-oss-20b returned 0, reference 590,320 (the query kept zero order lines for customers aged 25). In L9, the same C02 disagreement (120b = 590,320, 20b = 0) triggered the qwen call, which returned 590,320: 2 of 3, right.

## Findings

1. **Confirmation, L1 and L9 (`decision.md` lines 31 and 39, `configuration-comparison.csv` lines 2 and 10).** Both totals recomputed exactly: L1 = 10.00020500 USD/question (one wrong answer on 20, on C02), L9 = 0.00064263 USD/question. The L9 call cost was also rebuilt from the raw traces: 43 attempts, 41 answered, 26,243 / 10,419 tokens, 0.0128526 USD. The per-question outcomes of `--details` match the reference on all 20 questions. Severity: none (confirmation).
2. **Two totals for the recommended configuration (`decision.md` lines 39, 70 and 86).** § 2 and line 70 give 0.00064263 USD/question for L9, line 86 gives 0.20064263 USD/question once the zero-row check (which § 4 makes mandatory) is applied. The figure that describes what will be deployed is 0.20064263; line 70 reads as the final total and is 312 times lower. The § 2 table does not show the checked variant (18 / 0 / 2). Severity: medium (inconsistency on the headline figure). Suggested fix: state at line 70 that 0.00064263 is before the check and give 0.20064263 as the total of the recommended configuration, or add an "L9 + zero-row check" row in § 2.
3. **Annual projection ignores the analyst part (`decision.md` line 71).** "30.85 USD (calls only)" is arithmetically right (48,000 × 0.00064263) and labelled, but with the zero-row check the expected abstention part on the bench is 0.20 USD/question, i.e. 9,600 USD over 48,000 requests if the share of zero results stayed at the 2 of 20 seen on the bench (an assumption, not a measured rate). The calls are about 0.3 % of the cost of the recommended configuration. Severity: minor (ambiguous for a reader who only takes the annual figure). Suggested fix: add the abstention part with its assumption next to the 30.85 USD.
4. **Rounded ratio (`decision.md` line 46).** "One wrong figure costs 50,000 times the calls": 10 / 0.000205005 = 48,780. Order of magnitude right, figure rounded up without saying so. Severity: minor (wording). Suggested fix: "about 49,000 times".
5. **Notation (`decision.md` line 70).** "0 of 20 × 200 + 0 of 20 × 2" mixes the "x of 20" wording with the formula of line 24 ((wrong/20) × E). Severity: minor (wording). Suggested fix: "(0/20) × 200 + (0/20) × 2".
6. **Display of the escalation in `--details` (`td3/config_table.py`, L9 output).** C02 is shown "590320 (2 votes)" like the 19 other cases; the output does not show that a third call (qwen) was made on C02 nor that the 20b answer was 0. The counts and costs are right (43 attempts, qwen counted once); only the trace of the escalation is not visible to a reader. Severity: minor (readability, not a figure error).

## Fixes

| Finding | Fix | Commit | Author |
|---|---|---|---|
| 1 | none needed (confirmation) | n/a | n/a |
| 2 | line 70 now gives 0.00064263 as the total before the check and 0.20064263 as the total of the recommended configuration | `e0f266a` | Nazim Bougadoum |
| 3 | 9,600 USD analyst part added next to the 30.85 USD, with its assumption (2 of 20 zero results) | `e0f266a` | Nazim Bougadoum |
| 4 | "about 49,000 times" (10 / 0.000205 = 48,780) | `e0f266a` | Nazim Bougadoum |
| 5 | written (0/20) × 200 + (0/20) × 2 | `e0f266a` | Nazim Bougadoum |
| 6 | `--details` now prints the members called and their values for escalation lines (C02: `[3 called: 590320, 0, 590320]`) | `cf8bfba` | Nazim Bougadoum |

Fixes checked by the reviewers on `3ccda95`: `decision.md` lines 46 and 70 to 75 carry fixes 2 to 5 (48,000 × 0.20 = 9,600 USD; 30.85 / (30.85 + 9,600) = 0.32 %, written "about 0.3 %"); `python td3/config_table.py --details` prints `C02 ... [3 called: 590320, 0, 590320]` for L9 (fix 6). After `cf8bfba` the figures are unchanged: L1 0.00020500 per question (19/1/0), L9 0.00064263 per question (20/0/0, 43 attempts, 41/41 costed); only the L9 label in `configuration-comparison.csv` was reworded.

Commit after the review: `dd139d2` ("td3: review A: recomputation of L1, L9 and the zero-row total, findings"); commit before the review: `63147b4` (both hashes after `git pull --rebase`).
