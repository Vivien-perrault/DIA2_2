# TD 3 – Step 5: modified case of the day

**Fact of the day** ([`modified-case-en.md`](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/modified-case-en.md)):
the provider withdrew `openai/gpt-oss-120b`; every call is refused with HTTP 404 before any answer
(no value, no token, cost 0). No other route serves this exact model. Prices of the day unchanged.
Our sub-group used this model in TD 1 (operator A), so it is withdrawn in our tables.

The first table [`configuration-comparison.csv`](configuration-comparison.csv) stays as committed at 15:30.
The new table is a second file with the same columns, rebuilt from the same traces (no network call):

```
python td3/config_table.py --modified          # -> td3/modified-case-table.csv
python td3/decision_analysis.py --modified     # totals of section 2
```

Applied rules: each question sent to gpt-oss-120b is one refused attempt (in `attempts` and
`access_failures`, not in `known_usage_attempts`); quorums keep n = 3 and k = 2, the withdrawn member stays
in n and does not vote; the routing rule keeps its text and uses its fallback (both calls counted).

## 1. The new table

| Line | Configuration | Attempts | Access failures | Known usage | Coverage | API equivalent (USD) | Per question (USD) | Real spend | Right / wrong / no answer |
|---|---|---:|---:|---:|---|---:|---:|---:|---|
| L1 | gpt-oss-20b alone | 22 | 2 | 20 | 20/20 | 0.0041001 | 0.00020500 | 0 | 19 / 1 / 0 |
| L2 | gpt-oss-120b alone | 20 | 20 | 0 | N/A (no answered call) | 0.0000000 | 0.00000000 | 0 | 0 / 0 / 20 |
| L3 | day model alone | 20 | 0 | 20 | 0/20 | N/A (known subtotal 0, 0/20) | N/A | 0 (replay) | 18 / 2 / 0 |
| L4 | TD 2 quorum 2-of-3 | 60 | 20 | 40 | 20/40 | N/A (known subtotal 0.0211104, 20/40) | N/A | 0 | 12 / 1 / 7 |
| L5 | day quorum 2-of-3 | 62 | 22 | 40 | 20/40 | N/A (known subtotal 0.0041001, 20/40) | N/A | 0 | 17 / 0 / 3 |
| L6 | TD 2 routing rule (dashboard variant) | 27 | 7 | 20 | 10/20 | N/A (known subtotal 0.0054452, 10/20) | N/A | 0 | 20 / 0 / 0 |
| L7 | 3-of-5 quorum (exploratory) | 102 | 22 | 80 | 40/80 | N/A (known subtotal 0.0252105, 40/80) | N/A | 0 | 13 / 1 / 6 |
| L8 | priced quorum 2-of-3 | 62 | 22 | 40 | 40/40 | 0.0252105 | 0.00126052 | 0 | 15 / 0 / 5 |
| L9 | escalation of L8 | 62 | 22 | 40 | 40/40 | 0.0252105 | 0.00126052 | 0 | 15 / 0 / 5 |

## 2. The new decision

Same use case (figure displayed to the customer), same E = 200 USD and A = 2 USD.

| Line | Calls, USD/question | Error part | Abstention part | **Total, USD/question** |
|---|---:|---:|---:|---:|
| L1 gpt-oss-20b alone | 0.00020500 | 1 of 20 × 200 = 10.0000 | 0 | **10.00020500** |
| L2 gpt-oss-120b alone | 0.00000000 | 0 | 20 of 20 × 2 = 2.0000 | **2.00000000** |
| L4 TD 2 quorum | N/A | 1 of 20 × 200 = 10.0000 | 7 of 20 × 2 = 0.7000 | **N/A** |
| L5 day quorum | N/A | 0 | 3 of 20 × 2 = 0.3000 | **N/A** (and not deployable) |
| L8 priced quorum | 0.00126052 | 0 | 5 of 20 × 2 = 0.5000 | **0.50126052** |
| L9 escalation | 0.00126052 | 0 | 5 of 20 × 2 = 0.5000 | **0.50126052** |

**Recommendation: keep L9**, which now degenerates into "gpt-oss-20b and qwen3.8-27b must agree"
(the 120b call is refused, so the escalation call to qwen is always made). Checks unchanged: sandbox,
agreement 2 values out of the 2 answering members, zero-row check, abstention → analyst. It is the
only complete line with 0 of 20 wrong. Do **not** replace gpt-oss-120b by an unmeasured model
(policy P9: not measured = not eligible); the day model would be the natural candidate but no endpoint
serves it. With the zero-row check (fires on C06 and C14 here too), the total becomes 0.70126052 USD.

## 3. The difference, line by line

| Line | What changes | Why |
|---|---|---|
| L1 | nothing | never calls gpt-oss-120b |
| L2 | attempts 20 → 20, access failures 0 → 20, known usage 20 → 0, cost 0.0077445 → 0 USD, right 20 → 0, no answer 0 → 20 | every call refused with 404 (cost 0, the 404 is the proof) |
| L3 | nothing | never calls gpt-oss-120b |
| L4 | access failures 0 → 20, known usage 60 → 40, coverage 40/60 → 20/40, known subtotal 0.0288549 → 0.0211104, right 16 → 12, wrong 1 → 1 (C10 still: north-mini-code and qwen agree on 119,410), no answer 3 → 7 (+C02, C08, C09, C11) | the two remaining members must agree; north-mini-code is wrong on every age-at-date question |
| L5 | access failures 2 → 22, known usage 60 → 40, coverage 40/60 → 20/40, known subtotal 0.0118446 → 0.0041001, right 20 → 17, no answer 0 → 3 (C02, C18, C19) | gpt-oss-20b and the day model must agree; each is wrong on a different question |
| L6 | attempts 20 → 27, access failures 0 → 7 (6 × 404 + 1 × 429 of gpt-oss-20b on C19), known subtotal 0.0069541 → 0.0054452; right stays 20 | the rule sends F2b and combinations (C10, C15–C19) to gpt-oss-120b; its fallback gpt-oss-20b is right on all six in TD 1 |
| L7 | access failures 2 → 22, known usage 100 → 80, right 16 → 13, wrong 1 → 1 (C02 at 0, three votes), no answer 3 → 6 (+C08, C09, C19) | k = 3 out of 4 remaining voters is harder to reach |
| L8 | access failures 2 → 22, known usage 60 → 40, cost 0.0329550 → 0.0252105 USD, right 20 → 15, no answer 0 → 5 (C02, C10, C15, C17, C19) | gpt-oss-20b and qwen disagree on these five |
| L9 | attempts 43 → 62, access failures 2 → 22, known usage 41 → 40, cost 0.0128526 → 0.0252105 USD, right 20 → 15, no answer 0 → 5 | qwen is now called on every question; same decisions as L8 |

**Does the recommendation change?** No: L9 stays the cheapest complete configuration with 0 of 20 wrong
(L2 becomes useless, L1 keeps its wrong C02). What changes is the service: 5 of 20 questions now go
to the analyst.

**Cost of the withdrawal per question** = new total − first total = 0.50126052 − 0.00064263 =
**0.50061789 USD per question** (without the zero-row check, which adds 0.20 USD on both sides). Almost all of it
is abstention cost (5 of 20 × 2 USD); the call cost rises by 0.00061789 USD because qwen, the most expensive
member, is now called every time. On 48,000 requests a year this is about 24,000 USD of analyst time
(computed under these assumptions, not measured).
