# TD 3: Step 2: the decision (pair B)

Sub-group DIA2_2, 11 December 2026. Every figure below is read from
[`configuration-comparison.csv`](configuration-comparison.csv) (built by `python td3/config_table.py`)
and recomputed by `python td3/decision_analysis.py`. Frequencies are observations on the
20 questions of the test bench, not general error rates.

## 1. Use case, cost of an error, cost of an abstention

**Use case: figure displayed to the customer.** The assistant answers a revenue question
(e.g. "revenue excl. VAT of products a, b, c for customers aged 25") and the figure is shown in the
customer's portal without a human reading it first.

| Quantity | Value | Origin |
|---|---:|---|
| Cost of an error, E | **200 USD** | Sub-group estimate: a wrong figure seen by a customer triggers a support ticket, a correction and a commercial gesture. Order of magnitude taken from the customer-figure case of Lecture 3 (§ 7); to be replaced by the business owner's figure. |
| Cost of an abstention, A | **2 USD** | Sub-group estimate: about 5 minutes of an analyst who runs the reference query instead of the model. Same order as Lecture 3. |

These two numbers are assumptions of the sub-group, not measurements. The tipping points of
[`analysis.md`](analysis.md) show how far they can move before the decision changes.

## 2. Total cost per question

Total cost per question = call cost per question + (wrong/20) × E + (no answer/20) × A.
Call cost = API equivalent at the day prices (`day-prices.csv`, Groq Developer, 2 December 2026)
divided by the 20 questions asked. When the call cost is N/A, only the error and abstention parts
are written and the total is N/A.

| Line | Configuration | Right / wrong / no answer | Calls, USD/question | Error part | Abstention part | **Total, USD/question** |
|---|---|---|---:|---:|---:|---:|
| L1 | gpt-oss-20b alone | 19 of 20 / 1 of 20 / 0 of 20 | 0.00020500 | 10.0000 | 0.0000 | **10.00020500** |
| L2 | gpt-oss-120b alone | 20 of 20 / 0 of 20 / 0 of 20 | 0.00038723 | 0.0000 | 0.0000 | **0.00038723** |
| L3 | day model alone (ling-3.0-flash-sante) | 18 of 20 / 2 of 20 / 0 of 20 | N/A | 20.0000 | 0.0000 | **N/A** |
| L4 | TD 2 quorum 2-of-3 (120b, north-mini-code, qwen) | 16 of 20 / 1 of 20 / 3 of 20 | N/A | 10.0000 | 0.3000 | **N/A** |
| L5 | day quorum 2-of-3 (120b, 20b, day model) | 20 of 20 / 0 of 20 / 0 of 20 | N/A | 0.0000 | 0.0000 | **N/A** |
| L6 | TD 2 routing rule (dashboard variant) | 20 of 20 / 0 of 20 / 0 of 20 | N/A | 0.0000 | 0.0000 | **N/A** |
| L7 | 3-of-5 quorum (exploratory) | 16 of 20 / 1 of 20 / 3 of 20 | N/A | 10.0000 | 0.3000 | **N/A** |
| L8 | priced quorum 2-of-3 (120b, 20b, qwen) | 20 of 20 / 0 of 20 / 0 of 20 | 0.00164775 | 0.0000 | 0.0000 | **0.00164775** |
| L9 | escalation of L8 (qwen only on disagreement) | 20 of 20 / 0 of 20 / 0 of 20 | 0.00064263 | 0.0000 | 0.0000 | **0.00064263** |

Real spend is 0 USD on every line (free routes, evidence in the table, column `actual_spend_evidence`);
it is never added to these amounts.

## 3. Reading

- **One wrong figure costs about 49,000 times the calls** (10 / 0.000205 = 48,780). For L1, the single wrong answer on C02 (value 0,
  reference 590,320) weighs 10 USD per question; its calls weigh 0.0002 USD. In this use case the
  decision is driven by the error part, not by the token price.
- **L3, L4, L7 are excluded on their error part alone** (10 to 20 USD per question), whatever their N/A call cost.
- **L5 (day quorum) is 20 of 20 on paper but cannot be deployed**: its third member,
  `inclusionai/ling-3.0-flash-sante:free`, is served by no endpoint on 2 December 2026
  (`day-prices.csv`), its lines are a replay of 25 September, and its cost is N/A (coverage 40/60).
- **L6 is the dashboard variant of our rule** (one model, format check only). Our own policy P5 forbids
  it for a customer figure without a quorum or a deterministic check, and 10 of its 20 calls go to
  `north-mini-code:free`, which has no dated paid price (total N/A).
- **L2 is the cheapest complete line, but it is a single model with no check.** The assignment requires
  a quorum or a deterministic check for a customer figure, including on the fallback. Its 0 of 20 is
  compatible with a true error rate up to 16.1 % (Wilson, `analysis.md`); across the 32 repositories of the
  class, the same model alone gave 13 wrong answers out of 640 (Lecture 3, § 2).
- **L8 and L9 give the same 20 decisions**; L9 (escalation) only calls qwen when the two gpt-oss models
  disagree (once, C02), so it needs 43 attempts instead of 62 and costs 61 % less (0.00064263 vs 0.00164775).

## 4. Decision

**Recommended configuration: L9, escalation.** Call `openai/gpt-oss-120b` and `openai/gpt-oss-20b`
(Groq); deliver the value only if both return the same integer; otherwise call `qwen/qwen3.8-27b` and
deliver only a value reached by 2 of the 3 (vote `vote_k_sur_n`, k = 2); otherwise abstain and pass the
question to the analyst.

**Total cost per question on the bench, before the zero-row check: 0.00064263 USD** (calls) + (0/20) × 200 + (0/20) × 2.
With the mandatory zero-row check (point 3 below), the total of the recommended configuration is
**0.20064263 USD per question**.
API-equivalent for 48,000 requests a year: 30.85 USD (calls only, 41/41 calls costed). Adding the analyst part of the
zero-row check gives 48,000 × 0.20 = 9,600 USD a year, **under the assumption** that zero results keep the share
seen on the bench (2 of 20); this is not a measured rate. The calls are about 0.3 % of the total.
Real spend during the TD: 0 USD.

**Checks before delivery (also applied when a member is refused and the fallback is used):**

1. Every query runs in the read-only sandbox (`sandbox_sqlite.py`); the value must be an integer number of cents.
2. Agreement check: 2 of 2 gpt-oss, else 2 of 3 with qwen. A refused member (429, 404) is replaced by the
   escalation call, never by a lower threshold: the fallback is checked the same way.
3. **Zero-row check** (fix of Lecture 3, § 2): if the agreed query keeps zero order lines, the figure is not
   shown; the analyst runs the reference query (cost A). On the bench it fires on C06 and C14, whose true
   value is 0, i.e. +2 of 20 × 2 = **+0.20 USD per question**. It is worth it as long as more than 1 % of
   agreed zeros are wrong (200 × p > 2). In the last attempts of the six models (five TD 1 models and
   the day model), 10 of the 22 zero values are wrong (C02 ×3, C08 ×2, C09, C11, C15, C19 ×2); the
   12 right ones are C06 and C14, whose reference is 0.

With the zero-row check, the total on the bench is **0.20064263 USD per question**.

**Weakness accepted and named:** the two first members are two gpt-oss models served by the same
provider (Groq). An outage of Groq stops the configuration (it then abstains); a shared error of
the two gpt-oss models is not caught by the vote (C02: gpt-oss-20b alone was wrong, so the vote
caught it, but nothing guarantees it next time). This is why the zero-row check stays.

## 5. Other use cases (same table, different E)

| Use case | E (assumed) | Choice |
|---|---:|---|
| Internal dashboard | 2 USD | L9 **without the zero-row check** still wins against L1: 0.00064263 against 0.00020500 + 1/20 × 2 = 0.10020500 USD per question (E\* = 0.0088 USD, `analysis.md`). The zero-row check is dropped for this use: with E = A = 2 USD its threshold A/E is 100 %, so it never pays, and with it L9 would cost 0.20064263, more than L1. L6 (routing rule) is admissible there but its total is N/A because north-mini-code has no paid price. |
| Amount paid to a partner | 50,000 USD | L9 + reference query by an analyst + second-person review before payment (policy P5): a model figure is never paid without it. |
