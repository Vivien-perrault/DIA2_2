#!/usr/bin/env python3
"""TD 3 - decision (step 2) and analysis (step 3), computed from the configuration tables.

    python td3/decision_analysis.py              # first table (configuration-comparison.csv)
    python td3/decision_analysis.py --modified   # modified case (modified-case-table.csv)

Total cost per question = call cost per question + (wrong/20) x E + (no answer/20) x A
Use case: figure displayed to the customer. E and A are the sub-group's assumptions
(decision.md section 1). Wilson 95 % interval with n = 20, z = 1.96.
"""
import argparse
import csv
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 20
E_ERROR = 200.0       # USD per wrong figure shown to a customer (decision.md, section 1)
A_ABST = 2.0          # USD per abstention (analyst runs the reference query)
Z = 1.96
ANNUAL_REQUESTS = 48_000   # 20 people x 10 requests x 20 days x 12 months (methode-cout-en.md step 5)


def wilson(wrong, n=N, z=Z):
    p = wrong / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def load(modified):
    name = "modified-case-table.csv" if modified else "configuration-comparison.csv"
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return {r["line"]: r for r in csv.DictReader(f)}, name


def per_question(row):
    v = row["api_equivalent_per_question_usd_ex_tax"]
    return None if v == "N/A" else float(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modified", action="store_true")
    args = ap.parse_args()
    rows, name = load(args.modified)
    print(f"# Decision table from td3/{name}  (E = {E_ERROR:g} USD, A = {A_ABST:g} USD)\n")
    print("| line | configuration | right/wrong/no answer (of 20) | calls per question USD | error part | abstention part | total per question USD |")
    print("|---|---|---|---:|---:|---:|---:|")
    totals = {}
    for key, r in rows.items():
        c, w, a = int(r["correct"]), int(r["incorrect"]), int(r["abstentions"])
        calls = per_question(r)
        err, abst = w / N * E_ERROR, a / N * A_ABST
        total = None if calls is None else calls + err + abst
        totals[key] = total
        print(f"| {key} | {r['configuration']} | {c} / {w} / {a} | {'N/A' if calls is None else f'{calls:.8f}'} | "
              f"{err:.4f} | {abst:.4f} | {'N/A' if total is None else f'{total:.8f}'} |")

    print("\n# Wilson 95 % interval of the wrong-answer frequency (n = 20, z = 1.96)\n")
    print("| line | wrong of 20 | observed | 95 % interval | error part at the upper bound (USD/question) |")
    print("|---|---:|---:|---|---:|")
    for key, r in rows.items():
        w = int(r["incorrect"])
        lo, hi = wilson(w)
        print(f"| {key} | {w} of 20 | {w / N:.1%} | {lo:.1%} to {hi:.1%} | {hi * E_ERROR:.2f} |")
    print(f"\nrule of three: 0 errors out of n -> rate up to about 3/n; '< 0.1 %' needs about {3 / 0.001:,.0f} error-free questions")

    if not args.modified:
        l1, l2, l9 = rows["L1"], rows["L2"], rows["L9"]
        c1, c2, c9 = per_question(l1), per_question(l2), per_question(l9)
        print("\n# Tipping points (first table)\n")
        e_star = (c9 - c1) / (int(l1["incorrect"]) / N)
        print(f"T1  L1 (gpt-oss-20b alone) vs L9 (escalation), moving number E: "
              f"{int(l1['incorrect'])}/20 x E + {c1:.8f} = {c9:.8f}  ->  E* = {e_star:.6f} USD")
        p_star = (c9 - c2) / E_ERROR
        print(f"T2  L2 (gpt-oss-120b alone) vs L9, same 0 of 20 wrong: E cannot decide. Moving number = true "
              f"error rate p of L2 (L9 assumed error-free): p x {E_ERROR:g} = {c9 - c2:.8f}  ->  p* = {p_star:.3e} "
              f"(1 error every {1 / p_star:,.0f} questions)")
        c_star = c1 + int(l1["incorrect"]) / N * E_ERROR
        print(f"T3  L1 vs L9, moving number = call cost of L9: L9 stays cheaper while its calls cost < {c_star:.6f} USD/question")
        print("\n# Annual API-equivalent of the calls (complete configurations only; known subtotals are not projected)\n")
        for key in ("L1", "L2", "L8", "L9"):
            print(f"{key}: {per_question(rows[key]):.8f} USD x {ANNUAL_REQUESTS:,} = {per_question(rows[key]) * ANNUAL_REQUESTS:.2f} USD/year")
    return totals


if __name__ == "__main__":
    main()
