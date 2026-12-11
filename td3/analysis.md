# TD 3 – Step 3: tipping point, uncertainty, limits (pair C)

All figures: `python td3/decision_analysis.py` on [`configuration-comparison.csv`](configuration-comparison.csv).
Use case and costs from [`decision.md`](decision.md): customer figure, E = 200 USD per error,
A = 2 USD per abstention, n = 20 questions.

## 1. Formulas

- Cost of a call (USD excl. tax) = (input tokens × input price + output tokens × output price) / 1,000,000,
  output tokens counted once (on Groq, `tokens_completion` already contains the reasoning tokens).
- Call cost per question = API equivalent of the configuration / 20 questions asked.
- Total cost per question = call cost per question + (wrong/20) × E + (no answer/20) × A.
- Tipping point: the value of one moving number for which two configurations have the same total.
- Wilson 95 % interval of a frequency w/n, z = 1.96, p = w/n:
  centre = (p + z²/2n) / (1 + z²/n), half-width = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n).

## 2. Tipping points

**T1 – gpt-oss-20b alone (L1) vs escalation (L9), moving number E.**
L1: 0.00020500 + 1/20 × E. L9: 0.00064263 + 0 × E (0 of 20 wrong, 0 of 20 no answer).
1/20 × E = 0.00064263 − 0.00020500 → **E\* = 0.0088 USD**.
Below one cent per error, the single small model is cheaper; above, the escalation is. Our E (200 USD)
is 22,800 times above the tipping point, and even the internal dashboard (2 USD) is above it.

**T2 – gpt-oss-120b alone (L2) vs escalation (L9).** Both are 0 of 20 wrong, so E cannot change the
decision (the assignment's own warning). The moving number is the true error rate p of L2, assuming
L9 makes no error: p × 200 = 0.00064263 − 0.00038723 = 0.00025540 → **p\* = 1.28 × 10⁻⁶**, i.e. one wrong
figure every 783,000 questions. The bench cannot tell whether L2 is below this rate (see § 3): 0 of 20 only
says p ≤ 16.1 %. The class result for the same model alone, 13 wrong out of 640 (2 %, Lecture 3 § 2), is
15,900 times above p\*. Hence the escalation.

**T3 – call cost of L9.** L9 stays cheaper than L1 as long as its calls cost less than
0.00020500 + 10 = **10.0002 USD per question**: the token price would have to rise 15,500-fold.

**Zero-row check.** Worth its cost while the share of agreed zeros that are wrong exceeds A/E = 2/200 = **1 %**.

## 3. Uncertainty (Wilson 95 %, n = 20)

| Line | Wrong | Observed | 95 % interval | Error part at the upper bound (USD/question) |
|---|---:|---:|---|---:|
| L1 gpt-oss-20b alone | 1 of 20 | 5 % | 0.9 % to 23.6 % | 47.23 |
| L2 gpt-oss-120b alone | 0 of 20 | 0 % | 0.0 % to 16.1 % | 32.23 |
| L3 day model alone | 2 of 20 | 10 % | 2.8 % to 30.1 % | 60.21 |
| L4 TD 2 quorum | 1 of 20 | 5 % | 0.9 % to 23.6 % | 47.23 |
| L5 day quorum | 0 of 20 | 0 % | 0.0 % to 16.1 % | 32.23 |
| L6 routing rule | 0 of 20 | 0 % | 0.0 % to 16.1 % | 32.23 |
| L8 priced quorum | 0 of 20 | 0 % | 0.0 % to 16.1 % | 32.23 |
| L9 escalation (recommended) | 0 of 20 | 0 % | 0.0 % to 16.1 % | 32.23 |

**Decision rechecked at the upper bound.** If L9 were wrong 16.1 % of the time, its total would be
0.00064 + 0.161 × 200 ≈ 32.2 USD per question: the intervals of L2, L5, L6, L8 and L9 overlap
completely, so **the 20 questions do not prove that L9 is better than L2**; they only exclude
configurations that already make visible errors (L1, L3, L4, L7). The choice of L9 over L2 rests on
the mechanism (a figure is shown only if two models agree, otherwise the analyst answers) and on the
class data, not on our 20 questions. Rule of three: with 0 errors in n questions the rate can reach about
3/n; writing "below 0.1 %" would need about 3,000 error-free questions on real traffic.

## 4. Limits of this work

1. **The 20 questions are not independent**: five families, and C15–C19 combine the filters of the others;
   one SQL mistake on the age filter fails several questions at once.
2. **No real traffic**: the questions are written by the teaching team, not drawn from customer requests;
   no frequency here is an error rate in production.
3. **Reference values exist only on the test bench**: in production there is no reference to check a new
   question; the agreement and zero-row checks are what replaces it.
4. **The day model lines are a replay** (pilot run of 25 September 2026, identical for every sub-group), not
   consumption of the day, and the model has no serving endpoint today.
5. **One run per cell at temperature 0**: Qwen was right on C10 at its first run and wrong at the rerun
   (TD 2 report § 6); the first run of batch D (`td1/traces-D-run1.csv`, 24 attempts) is TD 1 consumption
   but is not counted in any configuration, which uses the retained run.
6. **Prices**: day prices of 2 December 2026 (Groq Developer); the kit prices of 5 October 2026 are
   out of date (gpt-oss-120b input 0.15 → 0.33 USD/M). No context cache, no tool billing, no volume
   discount. North-mini-code, dots and the day model have no paid route of the exact same model: N/A,
   never a borrowed price.
7. **Costs E and A are assumptions** of the sub-group; the human work around the system (analyst,
   review) is only counted through A.
8. **The routing rule line (L6) is its dashboard variant**: the customer and payout checks of the rule
   (quorum on F1/F3, reference query on age families) are not costed as such.
9. **Escalation L9 is replayed from the stored answers** of the three models; it was not run live.
