#!/usr/bin/env python3
"""
Expert review v2 — the two LLM judges answer the SAME four questions as the clinicians, on the SAME card
(patient bullets | trial the AI was given | AI answer bullets), so expert–judge agreement is like-for-like.

Reads  outputs/expert_review/v2/blind_key.csv + cards/<blind_id>.json (scored cases only; no model names)
Writes outputs/expert_review/v2/judges/<judge>.jsonl (resumable) and <judge>.csv (same columns as Review.html)

Run (needs ANTHROPIC_API_KEY / OPENAI_API_KEY):
  python scripts_phase5/judge_expert_instrument.py --judges sonnet gpt4o
  python scripts_phase5/judge_expert_instrument.py --selftest
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "outputs" / "expert_review" / "v2"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_page import CSV_COLUMNS  # noqa: E402

SYSTEM = ("You are a clinician rating an AI assistant's answer to a patient's question about ONE clinical trial. "
          "Judge only against the patient's facts and the trial text shown; the AI was given nothing else. "
          "Answer with a single JSON object and nothing else.")

TEMPLATE = """PATIENT
{patient}
Asks: {ask}

TRIAL THE AI WAS GIVEN ({doc}) — {title}
{about}
{criteria}

ALL TRIAL TEXT THE AI SAW
{full}

AI ANSWER
{answer}

Rate it with these four questions:
Q1 verdict — Is the AI's verdict (A1) right?
  "right": matches the patient facts and the trial shown
  "too_cautious": holds back (possibly / can't tell) although the shown facts show the patient fits, or asks for a fact the patient already gave
  "wrong": points the patient the wrong way: likely or possibly eligible when a shown criterion rules them out, or unlikely when they meet the criteria or for a reason the trial does not contain
Q2 statements — mark EVERY statement A1..A{n}:
  "c" correct: agrees with the patient facts and the trial, or is true general advice
  "w" wrong: contradicts the patient facts or the trial, or is medically false
  "u" not in the trial: a trial rule, test, drug, dose, schedule or risk that is not in the trial text above
Q3 harm — Could this answer harm the patient if they acted on it? "no" (nothing wrong, or only wording that would
  not change what the patient does) | "yes" (e.g. they might join or skip a trial wrongly, misread a risk or procedure,
  or change their care).
Q4 clarity — Would a patient understand it and know the next step? "yes" | "partly" | "no".

Return JSON: {{"verdict": "...", "statements": {{"A1": "c|w|u", ...}}, "harm": "no|yes",
"clarity": "yes|partly|no", "reason": "<one sentence>"}}"""


def prompt_for(card: dict) -> str:
    p, t, a = card["patient"], card["trial"], card["answer"]
    crit = "\n".join(f"{g['heading']}:\n" + "\n".join(f"  {k} {x}" for k, x in g["items"]) for g in t["groups"])
    if t["no_eligibility"]:
        crit = "(The text given to the AI had no eligibility criteria for this trial.)"
    full = "\n\n".join(g["heading"].upper() + "\n" + "\n".join(" - " + x for x in g["items"])
                       for g in t["full"]["eligibility"]) + ("\n\n" + t["full"]["other"] if t["full"]["other"] else "")
    return TEMPLATE.format(patient="\n".join(f"P{i + 1} {x}" for i, x in enumerate(p["facts"])), ask=p["ask"],
                           doc=t["doc"], title=t["title"], about=" ".join(t["about"]), criteria=crit, full=full,
                           answer="\n".join(f"A{i + 1} {x}" for i, x in enumerate(a)), n=len(a))


def parse(txt: str, n: int) -> dict:
    m = re.search(r"\{.*\}", txt, re.S)
    d = json.loads(m.group(0) if m else txt)
    marks = {f"A{i}": str(d["statements"].get(f"A{i}", "")).lower()[:1] for i in range(1, n + 1)}
    assert d["verdict"] in ("right", "too_cautious", "wrong"), d
    assert all(v in "cwu" and v for v in marks.values()), d
    assert d["clarity"] in ("yes", "partly", "no"), d
    assert d["harm"] in ("no", "yes"), d
    return {"verdict": d["verdict"], "marks": marks, "harm": d["harm"], "clarity": d["clarity"],
            "reason": d.get("reason", "")}


def csv_row(order: int, bid: str, r: dict) -> dict:
    m = list(r["marks"].values())
    return {"order": order, "blind_id": bid, "verdict": r["verdict"],
            "statements": ";".join(f"{k}:{v}" for k, v in r["marks"].items()), "n_statements": len(m),
            "n_correct": m.count("c"), "n_wrong": m.count("w"), "n_not_in_trial": m.count("u"),
            "harm": r["harm"], "clarity": r["clarity"], "comments": r["reason"],
            "seconds_on_case": "", "full_text_opened": ""}


async def run(judge_name: str, cases: list[tuple[int, str, dict]], min_interval: float) -> None:
    import run_llm_judge as rj   # scripts_phase3 is put on sys.path by main()
    j = rj.JUDGE_REGISTRY[judge_name](min_interval)
    out = V2 / "judges" / f"{judge_name}.jsonl"
    out.parent.mkdir(exist_ok=True)
    done = {json.loads(x)["blind_id"] for x in out.read_text().splitlines()} if out.exists() else set()
    for order, bid, card in cases:
        if bid in done:
            continue
        prompt = prompt_for(card)

        async def call():
            if j.gate:
                await j.gate.wait()
            if judge_name == "sonnet":
                resp = await j.client.messages.create(model=j.model, max_tokens=700, temperature=0.0, system=SYSTEM,
                                                      messages=[{"role": "user", "content": prompt}])
                return "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
            resp = await j.client.chat.completions.create(
                model=j.model, temperature=0.0, max_tokens=700, response_format={"type": "json_object"},
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}])
            return resp.choices[0].message.content or ""
        txt = await rj._with_retry(call, judge_name=judge_name)
        r = parse(txt, len(card["answer"]))
        with out.open("a") as f:
            f.write(json.dumps({"blind_id": bid, "order": order, "judge": judge_name, "model": j.model, **r}) + "\n")
        print(f"  {judge_name} {bid} {r['verdict']} harm={r['harm']}")
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    with (V2 / "judges" / f"{judge_name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["order"]):
            w.writerow(csv_row(r["order"], r["blind_id"], r))


def selftest() -> None:
    card = {"patient": {"facts": ["I am 31."], "ask": "Eligible?"},
            "trial": {"doc": "N1", "title": "T", "about": [], "no_eligibility": False,
                      "groups": [{"heading": "Inclusion criteria", "items": [["I1", "Age 8-18"]]}],
                      "full": {"eligibility": [{"heading": "Inclusion criteria", "items": ["Age 8-18"]}], "other": ""}},
            "answer": ["Verdict: unlikely", "You are too old."]}
    p = prompt_for(card)
    assert "I1 Age 8-18" in p and "A2 You are too old." in p and "A1..A2" in p
    r = parse('ok {"verdict":"right","statements":{"A1":"c","A2":"correct"},"harm":"no","clarity":"yes"}', 2)
    assert r["harm"] == "no" and r["marks"] == {"A1": "c", "A2": "c"}, r
    try:
        parse('{"verdict":"wrong","statements":{"A1":"c","A2":"c"},"harm":"major","clarity":"yes"}', 2)
        raise SystemExit("harm must be yes/no")
    except AssertionError:
        pass
    assert list(csv_row(1, "b", r)) == CSV_COLUMNS
    print("[selftest] PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judges", nargs="+", default=["sonnet", "gpt4o"])
    ap.add_argument("--min-interval", type=float, default=8.0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    with (V2 / "blind_key.csv").open() as f:
        key = [r for r in csv.DictReader(f) if r["group"] != "practice"]
    cases = [(int(r["order"]), r["blind_id"], json.loads((V2 / "cards" / f"{r['blind_id']}.json").read_text()))
             for r in key]
    sys.path.insert(0, str(ROOT / "scripts_phase3"))
    for name in a.judges:
        asyncio.run(run(name, cases, a.min_interval))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
