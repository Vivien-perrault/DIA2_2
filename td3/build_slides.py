#!/usr/bin/env python3
"""Builds the three TD 3 slides (td3/slides-td3.pptx) from the traces and the tables.

    python td3/build_slides.py

Needs python-pptx (pip install python-pptx). Every figure is read from
td1/traces-td1.csv, td3/traces-day-model*.csv, td1/reference-td1.csv,
td3/day-prices.csv and td3/configuration-comparison.csv (see slide3-sources.md).
"""
import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
TD1 = HERE.parent / "td1"

INK = RGBColor(0x1F, 0x2A, 0x37)
MUTED = RGBColor(0x5B, 0x67, 0x75)
OK = RGBColor(0xD7, 0xEF, 0xDD)
BAD = RGBColor(0xF6, 0xD3, 0xD0)
NONE = RGBColor(0xE6, 0xE8, 0xEB)
HEAD = RGBColor(0x16, 0x5C, 0x79)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

MODELS = [("openai/gpt-oss-120b", "gpt-oss-120b"), ("openai/gpt-oss-20b", "gpt-oss-20b"),
          ("qwen/qwen3.8-27b", "qwen3.8-27b"), ("cohere/north-mini-code:free", "north-mini-code"),
          ("dots-studio/dots-3-note-preview:free", "dots-3-note"),
          ("inclusionai/ling-3.0-flash-sante:free", "ling-3.0 (day, replay)")]


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def last_attempts():
    last = {}
    day = HERE / "traces-day-model.csv"
    rows = read(TD1 / "traces-td1.csv") + read(day if day.exists() else HERE / "traces-day-model-extract.csv")
    for r in rows:
        key = (r["model_requested"], r["case_id"])
        if key not in last or int(r["attempts"] or 1) >= int(last[key]["attempts"] or 1):
            last[key] = r
    return last


def textbox(slide, x, y, w, h, lines, size=12, bold_first=False, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.bold = bold_first and i == 0
        p.space_after = Pt(3)
    return tb


def title(slide, text, sub):
    textbox(slide, 0.4, 0.2, 12.5, 0.6, [text], size=26, bold_first=True, color=HEAD)
    textbox(slide, 0.4, 0.8, 12.5, 0.4, [sub], size=12, color=MUTED)


def table(slide, x, y, w, h, data, col_w=None, size=9, fills=None):
    shape = slide.shapes.add_table(len(data), len(data[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    t = shape.table
    if col_w:
        for i, cw in enumerate(col_w):
            t.columns[i].width = Inches(cw)
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.text = str(val)
            cell.margin_left = cell.margin_right = Inches(0.03)
            cell.margin_top = cell.margin_bottom = Inches(0.01)
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(size)
            p.font.color.rgb = WHITE if r == 0 else INK
            p.font.bold = r == 0
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEAD if r == 0 else (fills.get((r, c), WHITE) if fills else WHITE)
    return t


def slide1(prs, last, refs, prices):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "1. The models compared", "Same 20 questions, same database, temperature 0, last attempt per cell. "
          "TD 1 traces (real, 2026-10-21) + day model (replay of 2026-09-25).")
    cases = sorted(refs)
    data = [["model"] + [c[1:] for c in cases] + ["right"]]
    fills = {}
    for i, (mid, name) in enumerate(MODELS, start=1):
        row, right = [name], 0
        for j, c in enumerate(cases, start=1):
            r = last.get((mid, c))
            if r and r["verdict"] == "correct":
                row.append("✓"); fills[(i, j)] = OK; right += 1
            elif r and r["verdict"] == "incorrect":
                row.append("✗"); fills[(i, j)] = BAD
            else:
                row.append("-"); fills[(i, j)] = NONE
        row.append(f"{right}/20")
        data.append(row)
    table(s, 0.4, 1.3, 12.5, 2.4, data, col_w=[1.9] + [0.48] * 20 + [1.0], size=10, fills=fills)
    textbox(s, 0.4, 3.85, 6.3, 3.2, [
        "Cause of the failures (TD 1 verification notes)",
        "• Period (C01, C04-C07, C20) and product lists (C03, C12-C14): 6/6 models right.",
        "• Age filters fail: C10 age at the order (north-mini-code and qwen miss the orders "
        "placed before the 26th birthday in the next calendar year: 119,410 vs 558,980).",
        "• C02: three different wrong WHERE clauses all return 0 (empty filter + COALESCE).",
        "• Day model: wrong on C18 (25,290 vs 62,480) and C19 (0 vs 1,990), both age filters.",
        "• - = invalid SQL (north-mini-code C09, dots C10, C15).",
    ], size=11, bold_first=True)
    pr = [["model", "paid route of the same model", "input $/M", "output $/M", "date"]]
    for p in prices:
        pr.append([p["model_id"].split("/")[-1], {"none documented for the exact same model": "none (exact same model)",
                    "none: no endpoint serves this model": "none: no endpoint"}.get(p["paid_route"], p["paid_route"]), p["input_usd_per_million"],
                   p["output_usd_per_million"], p["price_date"]])
    table(s, 6.9, 3.95, 6.0, 2.4, pr, col_w=[1.75, 2.15, 0.65, 0.7, 0.75], size=9)
    textbox(s, 6.9, 6.45, 6.0, 0.6, ["Day prices: day-prices.csv (console.groq.com/docs/models, 2026-12-02). "
            "Kit prices of 2026-10-05 are out of date (120b: 0.15 → 0.33 $/M input). N/A = no price, never 0."],
            size=9, color=MUTED)


def slide2(prs, last, refs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "2. The quorum and the wrong consensus", "vote_k_sur_n, k = 2 of n = 3: a value is delivered only "
          "if 2 members return it; otherwise the vote abstains.")
    rows = {r["line"]: r for r in read(HERE / "configuration-comparison.csv")}
    data = [["panel (2 of 3)", "right", "wrong", "no answer", "questions"],
            ["TD 2: 120b, north-mini-code, qwen", rows["L4"]["correct"], rows["L4"]["incorrect"],
             rows["L4"]["abstentions"], "wrong C10 · abstains C15, C17, C19"],
            ["Day: 120b, 20b, ling-3.0 (day model)", rows["L5"]["correct"], rows["L5"]["incorrect"],
             rows["L5"]["abstentions"], "all right; day model outvoted on C18, C19"],
            ["Priced: 120b, 20b, qwen", rows["L8"]["correct"], rows["L8"]["incorrect"],
             rows["L8"]["abstentions"], "all right; 20b outvoted on C02, qwen on C10, C15, C17, C19"],
            ["3 of 5, TD 1 models (exploratory)", rows["L7"]["correct"], rows["L7"]["incorrect"],
             rows["L7"]["abstentions"], "wrong C02 (three 0) · abstains C10, C15, C17"]]
    fills = {(1, 2): BAD, (4, 2): BAD, (1, 3): NONE, (4, 3): NONE}
    table(s, 0.4, 1.35, 12.5, 1.9, data, col_w=[3.4, 0.8, 0.8, 1.0, 6.5], size=11, fills=fills)
    textbox(s, 0.4, 3.5, 6.2, 3.6, [
        "Wrong consensus: C10 (real traces)",
        "• north-mini-code and qwen both return 119,410 cents; reference 558,980; gpt-oss-120b (558,980) is outvoted.",
        "• Same mistake in the WHERE clause: age = gap of calendar years and month-day, so the orders placed "
        "in the next calendar year before the 26th birthday are lost (4 customers, 439,570 cents).",
        "• The vote measures agreement, not correctness: two models that share an error beat the right one.",
    ], size=11, bold_first=True)
    textbox(s, 6.8, 3.5, 6.1, 3.6, [
        "What would have detected it",
        "• A third model of another family that is right on age-at-order (gpt-oss-20b: the priced panel is right on C10).",
        "• A deterministic age check: the reference query computes age with date(birth_date, '+25 years').",
        "• The zero-row check (C02 case): a sum over zero rows returns 0, the vote accepted it in 3 of 5 → "
        "never show a 0 that comes from an empty filter.",
        "• An abstention is not a detected error: C15, C17, C19 go to the analyst.",
    ], size=11, bold_first=True)


def slide3(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "3. Recommended configuration: figure shown to the customer",
          "Error = 200 USD, abstention = 2 USD (sub-group assumptions). Total/question = calls/20 + wrong/20 × 200 + no answer/20 × 2")
    rows = {r["line"]: r for r in read(HERE / "configuration-comparison.csv")}

    def calls(k):
        v = rows[k]["api_equivalent_per_question_usd_ex_tax"]
        return v if v == "N/A" else f"{float(v):.6f}"

    def total(k):
        v = rows[k]["api_equivalent_per_question_usd_ex_tax"]
        w, a = int(rows[k]["incorrect"]), int(rows[k]["abstentions"])
        if v == "N/A":
            return f"N/A + {w / 20 * 200 + a / 20 * 2:.2f}"
        return f"{float(v) + w / 20 * 200 + a / 20 * 2:.6f}"

    data = [["configuration", "R/W/NA of 20", "API equiv. $/question", "real spend", "total $/question"]]
    for k, name in [("L1", "gpt-oss-20b alone"), ("L2", "gpt-oss-120b alone (no check)"),
                    ("L4", "TD 2 quorum"), ("L5", "day quorum (no endpoint)"), ("L6", "routing rule (dashboard)"),
                    ("L8", "priced quorum 120b+20b+qwen"), ("L9", "escalation (recommended)")]:
        r = rows[k]
        data.append([f"{k} {name}", f"{r['correct']}/{r['incorrect']}/{r['abstentions']}", calls(k), "0", total(k)])
    fills = {(7, c): OK for c in range(5)}
    table(s, 0.4, 1.35, 7.4, 3.1, data, col_w=[2.9, 1.0, 1.4, 0.8, 1.3], size=10, fills=fills)
    textbox(s, 8.0, 1.3, 4.9, 3.3, [
        "L9: escalation + checks",
        "• gpt-oss-120b and gpt-oss-20b; if they disagree, qwen3.8-27b; deliver only a value reached by 2.",
        "• Checks: read-only sandbox, integer cents, zero-row check → analyst; a refused member is replaced "
        "by the escalation call, never by a lower threshold.",
        "• 0.00064 $/question in calls, 30.85 $/year for 48,000 requests; with the zero-row check 0.20 $/question.",
        "• Real spend 0 (free plans): a separate column.",
    ], size=11, bold_first=True)
    textbox(s, 0.4, 4.6, 6.2, 2.6, [
        "Tipping point and uncertainty",
        "• 20b alone vs L9: E* = 0.0088 $ per error (we assume 200 $).",
        "• 120b alone vs L9 (both 0 of 20 wrong): L9 wins if 120b errs more than once every 783,000 questions; "
        "class result for 120b alone: 13 of 640 wrong.",
        "• 0 of 20 wrong → true rate up to 16.1 % (Wilson 95 %); the bench does not separate L2, L8, L9.",
        "• Modified case (120b withdrawn): L9 stays, 15/0/5, 0.501 $/question (+0.50 $ of analyst time).",
    ], size=11, bold_first=True)
    textbox(s, 6.8, 4.6, 6.1, 2.6, [
        "What our work does not cover",
        "• 20 non-independent questions, no real traffic: no general error rate.",
        "• Reference values only on the bench; in production, agreement + zero-row check replace them.",
        "• Day model lines are a replay; north-mini-code, dots, day model: no paid price (N/A).",
        "• E and A are assumptions; human work only through A; one run per cell.",
        "• Both first members are gpt-oss on Groq: shared errors and a Groq outage are not covered.",
    ], size=11, bold_first=True)


def main():
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in read(TD1 / "reference-td1.csv")}
    prices = read(HERE / "day-prices.csv")
    last = last_attempts()
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    slide1(prs, last, refs, prices)
    slide2(prs, last, refs)
    slide3(prs)
    out = HERE / "slides-td3.pptx"
    prs.save(out)
    print(f"written {out.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
