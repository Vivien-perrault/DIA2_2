#!/usr/bin/env python3
"""Review C - independent recomputation of cost lines L9 and L8 of pair A.

Does not import config_table.py: re-reads the raw traces and day-prices.csv,
lists every attempt of the line, costs it by hand-written rules, then compares
with td3/configuration-comparison.csv.

    python td3/review_c_check.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRICES = {}
with open(ROOT / "td3" / "day-prices.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["input_usd_per_million"] not in ("N/A", ""):
            PRICES[r["model_id"]] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]))

with open(ROOT / "td1" / "traces-td1.csv", encoding="utf-8-sig", newline="") as f:
    TRACES = [r for r in csv.DictReader(f) if r["nature"] == "real"]
with open(ROOT / "td1" / "reference-td1.csv", encoding="utf-8-sig", newline="") as f:
    REF = {r["case_id"]: r["revenue_cents"] for r in csv.DictReader(f)}

M120, M20, QWEN = "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"


def attempts(model, case):
    rows = [r for r in TRACES if r["model_requested"] == model and r["case_id"] == case]
    return sorted(rows, key=lambda r: int(r["attempts"]))


def final_value(rows):
    ok = [r for r in rows if r["http_status"] == "200" and r["value"] != ""]
    return ok[-1]["value"] if ok else None


def cost(rows):
    total, tin, tout, answered, refused = 0.0, 0, 0, 0, 0
    for r in rows:
        if r["http_status"] != "200":
            refused += 1                      # refused call: attempt, 0 token, 0 USD
            continue
        answered += 1
        pin, pout = PRICES[r["model_requested"]]
        i, o = int(r["tokens_prompt"]), int(r["tokens_completion"])   # reasoning already in completion (Groq)
        tin, tout = tin + i, tout + o
        total += (i * pin + o * pout) / 1_000_000
    return total, tin, tout, answered, refused


def line(name, panel_rule):
    calls, right, wrong, none = [], 0, 0, 0
    for case in sorted(REF):
        used, value = panel_rule(case)
        calls += used
        if value is None:
            none += 1
        elif value == REF[case]:
            right += 1
        else:
            wrong += 1
    total, tin, tout, answered, refused = cost(calls)
    return {"line": name, "attempts": len(calls), "access_failures": refused, "known_usage_attempts": answered,
            "input_tokens": tin, "output_tokens": tout, "api": round(total, 7), "per_q": round(total / 20, 8),
            "right": right, "wrong": wrong, "none": none}


def l9(case):
    a, b = attempts(M120, case), attempts(M20, case)
    va, vb = final_value(a), final_value(b)
    if va is not None and va == vb:
        return a + b, va
    c = attempts(QWEN, case)
    vals = [v for v in (va, vb, final_value(c)) if v is not None]
    winner = next((v for v in set(vals) if vals.count(v) >= 2), None)
    return a + b + c, winner


def l8(case):
    rows = attempts(M120, case) + attempts(M20, case) + attempts(QWEN, case)
    vals = [v for v in (final_value(attempts(m, case)) for m in (M120, M20, QWEN)) if v is not None]
    winner = next((v for v in set(vals) if vals.count(v) >= 2), None)
    return rows, winner


def main():
    with open(ROOT / "td3" / "configuration-comparison.csv", encoding="utf-8", newline="") as f:
        table = {r["line"]: r for r in csv.DictReader(f)}
    mapping = {"attempts": "attempts", "access_failures": "access_failures",
               "known_usage_attempts": "known_usage_attempts", "input_tokens": "input_tokens",
               "output_tokens": "output_tokens", "api": "api_equivalent_usd_ex_tax",
               "per_q": "api_equivalent_per_question_usd_ex_tax", "right": "correct", "wrong": "incorrect",
               "none": "abstentions"}
    ok_all = True
    for result in (line("L9", l9), line("L8", l8)):
        print(f"\n{result['line']} recomputed: {result}")
        for mine, theirs in mapping.items():
            a, b = result[mine], table[result["line"]][theirs]
            same = abs(float(a) - float(b)) < 1e-9
            ok_all &= same
            print(f"  {theirs:<42} review {a!s:<12} table {b!s:<12} {'OK' if same else 'DIFF'}")
    # hand-computed call of the README
    r = attempts(M120, "C11")[-1]
    pin, pout = PRICES[M120]
    print(f"\nREADME call groq:openai/gpt-oss-120b:C11: ({r['tokens_prompt']} x {pin} + {r['tokens_completion']} x {pout}) / 1e6"
          f" = {(int(r['tokens_prompt']) * pin + int(r['tokens_completion']) * pout) / 1e6:.8f} USD")
    print("\nALL OK" if ok_all else "\nDIFFERENCES FOUND")


if __name__ == "__main__":
    main()
