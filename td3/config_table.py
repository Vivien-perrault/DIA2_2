#!/usr/bin/env python3
"""TD 3 - configuration table (step 1) and modified-case table (step 5).

Reads the real TD 1 traces (../td1/traces-td1.csv), the replayed traces of the day
model (traces-day-model.csv, or traces-day-model-extract.csv if the original file
is not in the folder), the references (../td1/reference-td1.csv) and the prices of
the day (day-prices.csv). Runs the TD 2 vote (vote_k_sur_n of the skeleton) for the
quorums, then writes one line per configuration. No network call.

    python td3/config_table.py                 # -> td3/configuration-comparison.csv
    python td3/config_table.py --modified      # -> td3/modified-case-table.csv (gpt-oss-120b withdrawn, HTTP 404)
    python td3/config_table.py --details       # also prints the per-question outcome of every configuration

Rules (methode-cout-en.md, enonce-td3-en.md):
- one call costs (input x input price + output x output price) / 1,000,000, USD excl. tax;
  output tokens counted once (Groq already includes reasoning in tokens_completion);
- a refused call (HTTP 429, 404) is an attempt and an access failure, 0 token, 0 cost;
- costed only with a dated paid price of the exact same model, otherwise N/A (never 0);
- coverage = costed_attempts / known_usage_attempts; the total is N/A if coverage < 100 %,
  the known subtotal is then labelled as such and must not be projected;
- cost per question = total / 20 questions asked;
- real spend is a separate column, never added to the API equivalent.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
TD1 = HERE.parent / "td1"
N_QUESTIONS = 20

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
QWEN = ("groq", "qwen/qwen3.8-27b")
COHERE = ("openrouter", "cohere/north-mini-code:free")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")
WITHDRAWN = M120            # modified case of the day

# Routing rule of TD 2 (td2/reports/td2.md section 3.1, td2/atelier-routage-new.py ORDER),
# internal-dashboard variant: one model per question, format check only.
FAMILY = {**{c: "F1_period" for c in ["C01", "C04", "C05", "C06", "C07", "C20"]},
          **{c: "F2_age_fixed_date" for c in ["C02", "C08", "C09", "C11"]},
          "C10": "F2b_age_at_order",
          **{c: "F3_product_list" for c in ["C03", "C12", "C13", "C14"]},
          **{c: "F4_combined" for c in ["C15", "C16", "C17", "C18", "C19"]}}
ORDER = {"F1_period": [COHERE, DOTS, QWEN, M120, M20],
         "F3_product_list": [COHERE, DOTS, QWEN, M120, M20],
         "F2_age_fixed_date": [QWEN, M120],
         "F2b_age_at_order": [M120, M20],
         "F4_combined": [M120, M20]}

CONFIGS = [
    # key, label, kind, panel, k
    ("L1", "gpt-oss-20b alone", "single", [M20], 1),
    ("L2", "gpt-oss-120b alone", "single", [M120], 1),
    ("L3", "day model alone (ling-3.0-flash-sante)", "single", [DAY], 1),
    ("L4", "TD 2 quorum 2-of-3 (gpt-oss-120b, north-mini-code, qwen3.8-27b)", "quorum", [M120, COHERE, QWEN], 2),
    ("L5", "day quorum 2-of-3 (gpt-oss-120b, gpt-oss-20b, ling-3.0-flash-sante)", "quorum", [M120, M20, DAY], 2),
    ("L6", "TD 2 routing rule (dashboard variant, first eligible model, fallbacks)", "rule", None, None),
    ("L7", "3-of-5 quorum, TD 1 models (exploratory: two gpt-oss)", "quorum", [M120, M20, QWEN, COHERE, DOTS], 3),
    ("L8", "priced quorum 2-of-3 (gpt-oss-120b, gpt-oss-20b, qwen3.8-27b)", "quorum", [M120, M20, QWEN], 2),
    ("L9", "escalation of L8: gpt-oss-120b + gpt-oss-20b, qwen3.8-27b called when the initial pair lacks two matching answers",
     "escalation",
     [M120, M20, QWEN], 2),
]

COLUMNS = ["line", "configuration", "panel", "threshold", "nature", "attempts", "access_failures",
           "known_usage_attempts", "costed_attempts", "coverage", "input_tokens", "output_tokens",
           "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
           "actual_spend_usd_ex_tax", "actual_spend_evidence", "correct", "incorrect", "abstentions",
           "price_date", "price_source", "trace_file", "limitations"]

GROQ_FREE_EVIDENCE = ("Groq Free plan: td1/guide-environnement-etudiant-en.md section 2 (stay on the Free plan, no payment "
                      "method) and the 429 responses of 2026-10-21 in td1/traces-td1.csv (gpt-oss-20b C19/C20, "
                      "service tier on_demand, TPM limit 8000)")
OR_NATIVE_EVIDENCE = "OpenRouter :free route, cost_native = 0 returned by the provider (td1/traces-td1.csv, 2026-10-21)"
REPLAY_EVIDENCE = "replay of the 2026-09-25 pilot run: not consumption of the day (cost_native of the original run = 0)"


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", HERE.parent / "td2" / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


NA_SOURCES = {}      # unpriced models: date and source of the N/A (review C, finding 2)


def load_prices():
    prices = {}
    for r in read_csv(HERE / "day-prices.csv"):
        key = (r["provider"], r["model_id"])
        try:
            prices[key] = (float(r["input_usd_per_million"]), float(r["output_usd_per_million"]),
                           r["price_date"], r["price_source"])
        except ValueError:
            prices[key] = None          # N/A: no paid route of the exact same model
            NA_SOURCES[key] = (r["price_date"], r["price_source"])
    return prices


def day_trace_file():
    original = HERE / "traces-day-model.csv"
    return original if original.exists() else HERE / "traces-day-model-extract.csv"


def load_attempts():
    """All attempts per (provider, model, case), in order. TD 1 real rows + day replay rows."""
    attempts = {}
    for r in read_csv(TD1 / "traces-td1.csv"):
        if r["nature"] == "real":
            attempts.setdefault((r["provider"], r["model_requested"], r["case_id"]), []).append(r)
    for r in read_csv(day_trace_file()):
        attempts.setdefault((r["provider"], r["model_requested"], r["case_id"]), []).append(r)
    for rows in attempts.values():
        rows.sort(key=lambda r: int(r["attempts"] or 1))
    return attempts


def refused_404(model, case):
    return {"provider": model[0], "model_requested": model[1], "case_id": case, "http_status": "404",
            "value": "", "verdict": "not_executed", "tokens_prompt": "", "tokens_completion": "",
            "cost_native": "", "nature": "modified case (withdrawn model)", "attempts": "1"}


def calls_for(model, case, attempts, modified):
    """Attempts consumed when this model is asked this question."""
    if modified and model == WITHDRAWN:
        return [refused_404(model, case)]
    return attempts.get((model[0], model[1], case), [])


def answer_of(calls):
    """Value proposed by the last attempt, or None (no answer)."""
    if not calls:
        return None
    last = calls[-1]
    if last["verdict"] in {"correct", "incorrect"} and last["value"] != "":
        return int(last["value"])
    return None


class Line:
    def __init__(self):
        self.calls = []

    def add(self, calls):
        self.calls.extend(calls)


def cost_line(calls, prices):
    attempts = len(calls)
    failures = sum(1 for c in calls if c["http_status"] != "200")
    answered = [c for c in calls if c["http_status"] == "200"]
    usage = [c for c in answered if c["tokens_prompt"] != "" and c["tokens_completion"] != ""]
    missing_tokens = len(answered) - len(usage)     # answered call without a token measure: total N/A
    unknown_network = [c for c in calls if c["http_status"] in ("", None)]
    costed = [c for c in usage if prices.get((c["provider"], c["model_requested"]))]
    tin = sum(int(c["tokens_prompt"]) for c in usage)
    tout = sum(int(c["tokens_completion"]) for c in usage)
    subtotal = 0.0
    for c in costed:
        pin, pout, _, _ = prices[(c["provider"], c["model_requested"])]
        subtotal += (int(c["tokens_prompt"]) * pin + int(c["tokens_completion"]) * pout) / 1_000_000
    complete = len(costed) == len(usage) and not missing_tokens and not unknown_network
    if complete:
        known = f"{subtotal:.7f}"
    elif costed:
        known = f"{subtotal:.7f} (known subtotal, {len(costed)}/{len(usage)} calls)"
    else:                                           # nothing priced: no subtotal, never a zero (review C, finding 1)
        known = f"N/A (0/{len(usage)} calls costed)"
    if missing_tokens:
        known += f"; {missing_tokens} answered call(s) without token counters"
    # real spend: native cost when given, else 0 only with free-plan evidence, refused calls cost 0
    evidence = set()
    for c in calls:
        if c["http_status"] != "200":
            continue
        if c.get("nature") == "replay":
            evidence.add(REPLAY_EVIDENCE)
        elif c["provider"] == "openrouter":
            evidence.add(OR_NATIVE_EVIDENCE)
        else:
            evidence.add(GROQ_FREE_EVIDENCE)
    if any(c["http_status"] == "404" for c in calls):
        evidence.add("Constructed HTTP 404 refusals under modified-case-en.md: no token, 0 cost")
    if any(c["http_status"] == "429" for c in calls):
        evidence.add("HTTP 429 refused calls: no token, 0 cost")
    return {
        "attempts": attempts, "access_failures": failures, "known_usage_attempts": len(usage),
        "costed_attempts": len(costed),
        "coverage": f"{len(costed)}/{len(usage)}" if usage else "N/A (no answered call)",
        "input_tokens": tin, "output_tokens": tout,
        # 0 only when every attempt was refused (no answered call, no token billed); otherwise N/A if incomplete
        "api_equivalent_usd_ex_tax": (f"{subtotal:.7f}" if complete and usage
                                      else "0.0000000" if complete and not answered else "N/A"),
        "known_subtotal_usd_ex_tax": known,
        "api_equivalent_per_question_usd_ex_tax": (f"{subtotal / N_QUESTIONS:.8f}" if complete
                                                   else "N/A"),
        "actual_spend_usd_ex_tax": "0",
        "actual_spend_evidence": "; ".join(sorted(evidence)),
        "_subtotal": subtotal, "_complete": complete,
    }


def build(modified=False, details=False):
    prices = load_prices()
    attempts = load_attempts()
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(TD1 / "reference-td1.csv")}
    vote = load_vote()
    cases = sorted(refs)
    out = []
    for key, label, kind, panel, k in CONFIGS:
        calls, outcome, per_case = [], {"correct": 0, "incorrect": 0, "abstentions": 0}, {}
        models_used = set()
        for case in cases:
            if kind == "single":
                c = calls_for(panel[0], case, attempts, modified)
                calls += c
                models_used.add(panel[0])
                value = answer_of(c)
                shown = "no answer" if value is None else value
            elif kind in ("quorum", "escalation"):
                props = []
                members = panel
                if kind == "escalation":
                    first = [answer_of(calls_for(m, case, attempts, modified)) for m in panel[:2]]
                    if first[0] is not None and first[0] == first[1]:
                        members = panel[:2]          # the two first members agree: no third call
                for m in members:
                    c = calls_for(m, case, attempts, modified)
                    calls += c
                    models_used.add(m)
                    v = answer_of(c)
                    props.append(SimpleNamespace(provider=m[0], model_requested=m[1], value=v,
                                                 verdict="executed" if v is not None else "error"))
                d = vote(props, k if len(members) == len(panel) else 2)
                value = d["value"] if d["consensus"] else None
                shown = f"{value} ({d['votes']} votes)" if d["consensus"] else f"abstain (max {d['votes']})"
                if kind == "escalation":            # review A, finding 6: show who was called
                    shown += f" [{len(members)} called: " + ", ".join(
                        "none" if p.value is None else str(p.value) for p in props) + "]"
            else:                                   # routing rule, fallbacks in ORDER
                value, shown = None, "no answer"
                for m in ORDER[FAMILY[case]]:
                    c = calls_for(m, case, attempts, modified)
                    calls += c
                    models_used.add(m)
                    if c and c[-1]["http_status"] == "200":
                        value = answer_of(c)
                        shown = f"{value} via {m[1]}" if value is not None else f"no answer via {m[1]}"
                        break                       # the first available model answers; no further fallback
            if value is None:
                outcome["abstentions"] += 1
                verdict = "no answer"
            elif value == refs[case]:
                outcome["correct"] += 1
                verdict = "correct"
            else:
                outcome["incorrect"] += 1
                verdict = "WRONG"
            per_case[case] = (shown, verdict)
        cost = cost_line(calls, prices)
        priced = sorted({prices[m][2] for m in models_used if prices.get(m)})
        sources = sorted({prices[m][3] for m in models_used if prices.get(m)})
        na_notes = sorted(f"{m[1]} N/A as of {NA_SOURCES[m][0]} ({NA_SOURCES[m][1]})"
                          for m in models_used if not prices.get(m) and m in NA_SOURCES)
        unpriced = sorted(m[1] for m in models_used if not prices.get(m))
        natures = {("replay" if c.get("nature") == "replay" else "real") for c in calls
                   if c["http_status"] == "200"}
        nature = " + ".join(sorted(natures, reverse=False)) if natures else "none (no answered call)"
        if modified and WITHDRAWN in models_used:
            nature += " ; modified case (gpt-oss-120b withdrawn, HTTP 404)"
        trace_files = ["td1/traces-td1.csv"] if any(m != DAY for m in models_used) else []
        if DAY in models_used:
            trace_files.append(f"td3/{day_trace_file().name}")
        limits = []
        if unpriced:
            limits.append("no dated paid price of the exact same model for " + ", ".join(unpriced)
                          + ": total N/A, known subtotal only, not projectable")
        if DAY in models_used:
            limits.append("day model = replayed lines of 2026-09-25, no endpoint serves it on 2026-12-02 (not deployable today)")
        if kind in ("quorum", "escalation") and M120 in panel and M20 in panel:
            limits.append("two gpt-oss models (same family, same provider): correlated errors possible")
        if kind == "rule":
            limits.append("dashboard replay of calls and answers only; TD 2 requires a deterministic age check on C10, "
                          "including on fallback; checks for customer and payout use are not costed")
        if outcome["correct"] + outcome["incorrect"] + outcome["abstentions"] != N_QUESTIONS:
            raise SystemExit(f"{key}: outcomes do not sum to 20")
        row = {"line": key, "configuration": label,
               "panel": "; ".join(f"{m[0]}:{m[1]}" for m in panel) if panel else
               "per family: F1/F3 north-mini-code > dots > qwen > 120b > 20b; F2 qwen > 120b; F2b/F4 120b > 20b",
               "threshold": f"{k} of {len(panel)}" if kind == "quorum" else
               "2 of 2, else 2 of 3 after the third call" if kind == "escalation" else ("single" if kind == "single" else "first available"),
               "nature": nature, **{c: cost[c] for c in cost if not c.startswith("_")}, **outcome,
               "price_date": "; ".join(priced + [f"N/A ({n.split(' as of ')[1].split(' ')[0]})" for n in na_notes]) or "N/A",
               "price_source": "day-prices.csv: " + "; ".join((["paid routes " + ", ".join(sources)] if sources else []) + na_notes),
               "trace_file": "; ".join(trace_files), "limitations": " | ".join(limits) or "none beyond the general limits"}
        out.append(row)
        if details:
            print(f"\n{key} {label}")
            for case in cases:
                print(f"  {case} ref {refs[case]:>8}  {per_case[case][0]!s:<40} {per_case[case][1]}")
            print(f"  attempts {cost['attempts']}, failures {cost['access_failures']}, coverage {cost['coverage']}, "
                  f"subtotal {cost['_subtotal']:.7f} USD, complete={cost['_complete']}, {outcome}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modified", action="store_true", help="modified case: gpt-oss-120b withdrawn (HTTP 404)")
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    rows = build(args.modified, args.details)
    target = HERE / ("modified-case-table.csv" if args.modified else "configuration-comparison.csv")
    with open(target, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"\nwritten {target.relative_to(HERE.parent)} ({len(rows)} lines); day traces: {day_trace_file().name}")
    for r in rows:
        print(f"{r['line']}: {r['correct']}/{r['incorrect']}/{r['abstentions']} (right/wrong/no answer), "
              f"attempts {r['attempts']}, coverage {r['coverage']}, total {r['api_equivalent_usd_ex_tax']}, "
              f"per question {r['api_equivalent_per_question_usd_ex_tax']}, subtotal {r['known_subtotal_usd_ex_tax']}")


if __name__ == "__main__":
    main()
