# Review B

Pair B (decision) recomputes **the tipping point of pair C** (`analysis.md` § 2, T1 or T2) by hand from the two lines of `configuration-comparison.csv`, and checks that the moving number is legitimate (T2: same number of wrong answers, so E cannot be the moving number).

| Field | Content |
|---|---|
| Reviewers | Chandra R S Sukumar, _second member of pair B_ |
| Reviewed commit (before) | `3d5121641a6bd426c8263aa0ca63b50ddf78a2d9` |
| Item recomputed | T1 and T2 of `analysis.md` § 2 (lines 19–30); also T3, the zero-row threshold and the Wilson bounds of § 3 |
| How (command or hand computation) | Hand computation below from lines L1, L2, L9 of `configuration-comparison.csv` (column `api_equivalent_per_question_usd_ex_tax`, with `incorrect` and `abstentions`), then `python td3/decision_analysis.py` to compare |
| Value found by the reviewers | T1: E\* = 0.0087526 USD. T2: p\* = 1.277 × 10⁻⁶, one error every 783,085 questions |
| Value in the deliverable | T1: E\* = 0.0088 USD. T2: p\* = 1.28 × 10⁻⁶, one error every 783,000 questions |

## Hand computation

Inputs read in `configuration-comparison.csv`:

| Line | Calls, USD per question | Wrong | No answer |
|---|---:|---:|---:|
| L1 gpt-oss-20b alone | 0.00020500 | 1 of 20 | 0 of 20 |
| L2 gpt-oss-120b alone | 0.00038723 | 0 of 20 | 0 of 20 |
| L9 escalation | 0.00064263 | 0 of 20 | 0 of 20 |

Total per question = calls + (wrong/20) × E + (no answer/20) × A, with E = 200 USD and A = 2 USD (`decision.md` § 1).

**T1, L1 against L9, moving number E.**
0.00020500 + E/20 = 0.00064263, so E\* = 20 × (0.00064263 − 0.00020500) = 20 × 0.00043763 = **0.0087526 USD**.
200 / 0.0087526 = 22,850: our E is about 22,900 times above E\*. The dashboard value (2 USD) is 228 times above.

**T2, L2 against L9, moving number p (true error rate of L2).**
0.00038723 + p × 200 = 0.00064263, so p\* = 0.00025540 / 200 = **1.277 × 10⁻⁶**, i.e. 1 / p\* = 783,085 questions.
Class figure quoted: 13 / 640 = 2.03 %, which is 15,906 times p\*.

**T3, call cost of L9.** 0.00020500 + 200/20 = 10.000205 USD per question; 10.000205 / 0.00064263 = 15,561.

**Zero-row threshold.** A / E = 2 / 200 = 1 %.

**Wilson 95 %, n = 20, z = 1.96.** 0 of 20: 0.0 % to 16.11 %, upper bound × 200 = 32.23. 1 of 20: 0.89 % to 23.61 %, 47.23. 2 of 20: 2.79 % to 30.10 %, 60.21.

**Legitimacy of the moving numbers.** T1: L1 has 1 wrong answer and L9 has 0, both have 0 abstention, so E is the only term that separates them: legitimate. T2: both lines have 0 wrong and 0 abstention, so E multiplies zero on both sides and cannot move the decision; taking the unobserved error rate of L2 is legitimate, and the assumption "L9 makes no error" is written.

## Findings

| # | Severity | File:line | Finding | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | important | `td3/analysis.md:19-30` | T1 and T2 compare L1 and L2 with the bare L9 (0.00064263), but the recommended configuration is L9 **with the zero-row check**, whose total is 0.20064263 (`decision.md:86`). The tipping points therefore describe a configuration that is not the one recommended. With the check on L9 only: T1 gives E\* = 20 × (0.20064263 − 0.00020500) = **4.0088 USD** (our E is 50 times above, not 22,800 times) and T2 gives p\* = (0.20064263 − 0.00038723) / 200 = **0.1 %**, one error every 999 questions (the class figure is 20 times above, not 15,900 times). The decision does not change, but the margins quoted are overstated by a factor of about 460 and 780. | Hand computation above; `decision.md:65`, `decision.md:81-86` | _to do_ |
| 2 | important | `td3/analysis.md:19-23` | If the zero-row check is applied to both lines, which is the like-for-like comparison, E is no longer a legitimate moving number for T1. The only wrong answer of L1 (C02, value 0) comes from a query that keeps **zero order lines**, so the check catches it: L1 with the check has 0 wrong and 3 questions sent to the analyst (C02, C06, C14), total 0.00020500 + 3/20 × 2 = 0.30020500, against 0.20064263 for L9. Both lines then have 0 wrong; the moving number is A, and A\* = 20 × 0.00043763 = 0.0088 USD. Same remark for T2: with the check on both L2 and L9 its cost cancels and p\* = 1.28 × 10⁻⁶ stands. The document should say which of the two comparisons it makes. | `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-20b:C02`: `WHERE c.birth_date > '2025-09-25' AND c.birth_date <= '2026-09-25'`, 0 order line kept on `td1/data/boutique.sqlite` (read-only); C06 and C14 also keep 0 line | _to do_ |
| 3 | important | `td3/analysis.md:29`, `td3/decision.md:59` | "13 wrong out of 640 (Lecture 3 § 2)" is the argument that closes T2 ("Hence the escalation") and § 3 ("the choice rests on the class data"). It is not found in `lectures/cm3-en.html` of the pack (version 2026-10-18): no occurrence of 640, of the zero-row check or of an error cost of 200. Give the slide or the page of the session document, or mark the figure as given orally on 11 December. | Text search in `lectures/cm3-en.html` (1,765 words): 0 match for `640`, `zero-row`, `Wilson`, `tipping`, `200` | _to do_ |
| 4 | minor | `td3/analysis.md:39-48` | L7 (3-of-5 quorum, 1 wrong of 20) is missing from the Wilson table, although line 53 names it among the excluded configurations and `decision_analysis.py` prints it. | `python td3/decision_analysis.py`: row L7, 1 of 20, 0.9 % to 23.6 %, 47.23 | _to do_ |
| 5 | minor | `td3/analysis.md:23`, `td3/analysis.md:33` | Two ratios are truncated instead of rounded: 200 / 0.0087526 = 22,850 is written "22,800 times" and 10.000205 / 0.00064263 = 15,561 is written "15,500-fold". The third one (15,906 written 15,900) is rounded. Write 22,900 and 15,600, or "about". | Hand computation above | _to do_ |

## What works

- **Every figure of § 2 and § 3 is reproduced by hand**: E\* = 0.0088 USD, p\* = 1.28 × 10⁻⁶, 783,000 questions, 10.0002 USD, 1 %, and the three Wilson intervals with their upper-bound error parts.
- **The script and the document agree**: `python td3/decision_analysis.py` prints the values written in `analysis.md`.
- **The moving number of T2 is the right one** and the reason is stated (same 0 of 20, so E cannot decide).
- **§ 3 does not overclaim**: it says that the 20 questions do not prove that L9 is better than L2, and gives the rule of three.

## Fixes

| Finding | Fix | Commit | Author |
|---|---|---|---|
| 1 | _…_ | _hash_ | _name_ |
| 2 | _…_ | _hash_ | _name_ |
| 3 | _…_ | _hash_ | _name_ |
| 4 | _…_ | _hash_ | _name_ |
| 5 | _…_ | _hash_ | _name_ |

Commit after the review: _hash_
