#!/usr/bin/env python3
"""
Expert review v2 — where did an unsupported statement come from?

Raters never see other trials. They only mark a statement "?" (not in the trial shown). This step takes every
statement marked "?" by any rater or LLM judge and pairs it with the most similar passage from the OTHER trials
in that case's retrieval pool (B1 baseline: the other trials it was actually given; otherwise the same
top-k non-selected pool the semantic leak judge uses). The adjudicator answers one question per row:

  "Does this passage say what the AI statement says?"  yes -> T1 borrowed from another trial
                                                      no  -> T2 not in any retrieved trial (invented)

Writes outputs/expert_review/v2/adjudication_items.csv and Adjudicate.html (two columns, yes/no, CSV download).

Run (after rater sheets are back in outputs/expert_review/v2/returned/ and judges have run):
  python scripts_phase5/adjudicate_v2.py
  python scripts_phase5/adjudicate_v2.py --selftest
"""
from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "outputs" / "expert_review" / "v2"
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "scripts_phase4"))
from build_review_html import parse_evidence  # noqa: E402
from review_cards import _tokens  # noqa: E402


def flagged(sheets: dict[str, list[dict]]) -> dict[tuple[str, str], list[str]]:
    """(blind_id, 'A3') -> sources (rater / judge names) that marked it '?'."""
    out: dict[tuple[str, str], list[str]] = {}
    for src, rows in sheets.items():
        for r in rows:
            for part in filter(None, (r.get("statements") or "").split(";")):
                a, _, v = part.partition(":")
                if v == "u":
                    out.setdefault((r["blind_id"], a), []).append(src)
    return out


def best_passage(statement: str, cands: list[dict]) -> tuple[str, str, int]:
    """Most similar candidate passage by content-word overlap (the adjudicator, not this score, decides)."""
    st, best = _tokens(statement), ("", "", -1)
    for c in cands:
        for p in c["passages"]:
            s = len(st & _tokens(p))
            if s > best[2]:
                best = (c["doc_id"], p, s)
    return best


def load_rec(row: dict) -> dict:
    from build_expert_packet import BASELINE_ROOT, load_gen
    slug = row["backbone"].replace("/", "__")
    if row["system"] != "V-final":
        return json.loads((BASELINE_ROOT / row["system"] / slug / f"{row['case_id']}.json").read_text())
    nm = ROOT / "outputs" / "nucmed_v2" / "gens" / slug / f"{row['case_id']}.json"
    return json.loads(nm.read_text()) if nm.exists() else load_gen(row["case_id"], row["backbone"])


def candidates(rec: dict) -> list[dict]:
    shown = [t for t in parse_evidence(str(rec.get("evidence", "")))["trials"] if t["doc"] != rec["selected_doc"]]
    if shown:   # the model itself was given other trials (B1): those are the candidates
        return [{"doc_id": t["doc"], "passages": [" ".join(" ".join(g["items"]) for g in t["eligibility"]),
                                                  t["other"]]} for t in shown]
    import semantic_leak_judge as slj
    return slj.candidate_pool_for_case(rec["case_id"], rec["selected_doc"], k_docs=4)


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Adjudication</title><style>
body{{font:15px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif;margin:0;background:#eef1f5;color:#14283c}}
main{{max-width:1300px;margin:0 auto;padding:24px 40px}}.row{{background:#fff;border:1px solid #d5dde7;border-radius:10px;
padding:12px 16px;margin:12px 0;display:grid;grid-template-columns:1fr 1.4fr;gap:16px}}h3{{margin:0 0 4px;font-size:12px;
text-transform:uppercase;color:#0f766e}}.p{{white-space:pre-wrap;font-size:14px;max-height:260px;overflow:auto;background:#f6f8fb;
padding:8px;border-radius:7px}}button{{font:inherit;border:1px solid #cbd5e1;background:#eef2f7;border-radius:7px;padding:6px 12px;
margin:6px 6px 0 0;cursor:pointer}}button.on{{background:#14283c;color:#fff}}</style></head><body><main>
<h2>Adjudication — {n} statements</h2><p>Left: an AI statement that a rater or judge marked as <b>not in the trial shown</b>.
Right: the most similar passage from a <b>different</b> trial the system retrieved. Question: does this passage say what the
statement says? <button onclick="dl()">Download</button></p><div id="rows">{rows}</div></main><script>
const S={{}};function pick(i,v,b){{S[i]=v;b.parentNode.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));}}
function dl(){{const L=["item,answer"];Object.keys(S).forEach(k=>L.push(k+","+S[k]));const a=document.createElement('a');
a.href=URL.createObjectURL(new Blob([L.join("\\n")]));a.download="adjudication.csv";a.click();}}</script></body></html>"""


def main() -> int:
    if "--selftest" in sys.argv:
        f = flagged({"r1": [{"blind_id": "b", "statements": "A1:c;A2:u"}], "j": [{"blind_id": "b", "statements": "A2:u"}]})
        assert f == {("b", "A2"): ["r1", "j"]}, f
        doc, p, s = best_passage("Patients receive 4 cycles of BEACOPP", [
            {"doc_id": "N1", "passages": ["age over 18"]}, {"doc_id": "N2", "passages": ["4 cycles of escalated BEACOPP"]}])
        assert doc == "N2" and s >= 2
        print("[selftest] PASS")
        return 0
    global V2
    if "--v3" in sys.argv:   # v3 packet; only the expert's "?" marks are attributed (judges are not the reference)
        V2 = V2.parent / "v3"
    sheets = {p.stem: list(csv.DictReader(p.open())) for p in sorted((V2 / "returned").glob("*.csv"))}
    if "--v3" in sys.argv:   # released files name raters by role, as in the paper (see expert_results_v3.PUBLIC)
        pub = {"pucar": "physician1", "muso": "physician2"}
        sheets = {pub.get(k, k): v for k, v in sheets.items()}
        if not sheets:
            sheets = {p.stem: list(csv.DictReader(p.open())) for p in sorted((V2 / "ratings_public").glob("*.csv"))}
    if "--v3" not in sys.argv:
        sheets |= {f"judge_{p.stem}": list(csv.DictReader(p.open())) for p in sorted((V2 / "judges").glob("*.csv"))}
    if not sheets:
        print("[wait] no rater sheets in v2/returned/ and no judge sheets yet")
        return 0
    key = {r["blind_id"]: r for r in csv.DictReader((V2 / "blind_key.csv").open())}
    items = []
    for (bid, a), srcs in sorted(flagged(sheets).items()):
        card = json.loads((V2 / "cards" / f"{bid}.json").read_text())
        stmt = card["answer"][int(a[1:]) - 1]
        rec = load_rec(key[bid])
        doc, passage, score = best_passage(stmt, candidates(rec))
        items.append({"item": f"{bid}:{a}", "blind_id": bid, "statement": stmt, "flagged_by": "|".join(srcs),
                      "suspect_doc": doc, "suspect_passage": passage, "overlap": score})
    with (V2 / "adjudication_items.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]) if items else ["item"])
        w.writeheader(); w.writerows(items)
    rows = "".join(
        f'<div class="row"><div><h3>AI statement · {html.escape(i["item"])}</h3>{html.escape(i["statement"])}</div>'
        f'<div><h3>Other retrieved trial {html.escape(i["suspect_doc"] or "— none found")}</h3>'
        f'<div class="p">{html.escape(i["suspect_passage"] or "No other retrieved trial passage matched.")}</div>'
        f'<button onclick="pick(\'{i["item"]}\',\'yes_T1\',this)">Yes — it says the same (borrowed)</button>'
        f'<button onclick="pick(\'{i["item"]}\',\'no_T2\',this)">No — not in this passage (invented)</button></div></div>'
        for i in items)
    (V2 / "Adjudicate.html").write_text(PAGE.format(n=len(items), rows=rows))
    print(f"[wrote] {len(items)} flagged statements -> adjudication_items.csv, Adjudicate.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
