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
    if card.get("layout") == "v3":   # short labels + the exact words a rater sees on click
        crit = "\n".join(f"{g['heading']}:\n" + "\n".join(f"  {x['id']} [{x['topic']}] {x['label']}  (exact: {x['text']})"
                                                          for x in g["items"]) for g in t["groups"])
        p = {**p, "facts": [f"[{x['topic']}] {x['label']}  (exact: {x['src']})" for x in p["facts"]]}
    else:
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


# $ per 1M tokens (input, output), list prices; used for the spend cap only
PRICE = {"sonnet": (3.0, 15.0), "gpt4o": (2.5, 10.0)}
SPENT = {"usd": 0.0, "calls": 0, "cap": 1.0}


VIA = {"sonnet": "anthropic"}   # --sonnet-via openrouter: same model, OpenRouter route pinned to Anthropic
OPENROUTER_SONNET = "anthropic/claude-sonnet-4.5"


def _openrouter_sonnet(min_interval: float, rj):
    import os
    import types
    import openai
    return types.SimpleNamespace(
        client=openai.AsyncOpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"]),
        model=OPENROUTER_SONNET, gate=rj.RateGate(min_interval))


def _cost(judge_name: str, resp) -> float:
    u = resp.usage
    tin, tout = (u.prompt_tokens, u.completion_tokens) if hasattr(u, "prompt_tokens") else (u.input_tokens, u.output_tokens)
    a, b = PRICE[judge_name]
    return (tin * a + tout * b) / 1e6


async def run(judge_name: str, cases: list[tuple[int, str, dict]], min_interval: float) -> None:
    import run_llm_judge as rj   # scripts_phase3 is put on sys.path by main()
    via_or = judge_name == "sonnet" and VIA["sonnet"] == "openrouter"
    j = _openrouter_sonnet(min_interval, rj) if via_or else rj.JUDGE_REGISTRY[judge_name](min_interval)
    out = V2 / "judges" / f"{judge_name}.jsonl"
    out.parent.mkdir(exist_ok=True)
    done = {json.loads(x)["blind_id"] for x in out.read_text().splitlines()} if out.exists() else set()
    for order, bid, card in cases:
        if bid in done:
            continue
        per_call = SPENT["usd"] / SPENT["calls"] if SPENT["calls"] else 0.05   # conservative before the first call
        if SPENT["usd"] + per_call > SPENT["cap"]:
            print(f"  [cap] stopping: spent ${SPENT['usd']:.3f}, next call would pass ${SPENT['cap']:.2f}")
            break
        prompt = prompt_for(card)

        async def call():
            if j.gate:
                await j.gate.wait()
            if via_or:
                resp = await j.client.chat.completions.create(
                    model=j.model, temperature=0.0, max_tokens=700,
                    extra_body={"provider": {"order": ["Anthropic"], "allow_fallbacks": False}},
                    messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}])
                return resp, resp.choices[0].message.content or ""
            if judge_name == "sonnet":
                resp = await j.client.messages.create(model=j.model, max_tokens=700, temperature=0.0, system=SYSTEM,
                                                      messages=[{"role": "user", "content": prompt}])
                return resp, "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
            resp = await j.client.chat.completions.create(
                model=j.model, temperature=0.0, max_tokens=700, response_format={"type": "json_object"},
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}])
            return resp, resp.choices[0].message.content or ""
        resp, txt = await rj._with_retry(call, judge_name=judge_name)
        SPENT["usd"] += _cost(judge_name, resp); SPENT["calls"] += 1
        r = parse(txt, len(card["answer"]))
        with out.open("a") as f:
            model = f"{j.model} (OpenRouter, provider Anthropic; served as {getattr(resp, 'model', '?')})" if via_or else j.model
            f.write(json.dumps({"blind_id": bid, "order": order, "judge": judge_name, "model": model, **r}) + "\n")
        print(f"  {judge_name} {bid} {r['verdict']} harm={r['harm']}  (spent ${SPENT['usd']:.3f})")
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
    ap.add_argument("--v3", action="store_true", help="judge the v3 packet (outputs/expert_review/v3)")
    ap.add_argument("--orders", default="", help="only these orders, e.g. 11-30 (others are never sent)")
    ap.add_argument("--cap", type=float, default=1.0, help="hard stop: total USD across all judges in this run")
    ap.add_argument("--sonnet-via", choices=["anthropic", "openrouter"], default="anthropic",
                    help="openrouter: same Sonnet 4.5 model through OpenRouter, pinned to the Anthropic provider")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    global V2
    if a.v3:
        V2 = V2.parent / "v3"   # same files, v3 folder; v2 judge results stay where they are
    with (V2 / "blind_key.csv").open() as f:
        key = [r for r in csv.DictReader(f) if r["group"] != "practice"]
    cases = [(int(r["order"]), r["blind_id"], json.loads((V2 / "cards" / f"{r['blind_id']}.json").read_text()))
             for r in key]
    if a.v3:
        seed_from_v2(cases, a.judges)
    if a.orders:
        lo, hi = (int(x) for x in a.orders.split("-"))
        cases = [c for c in cases if lo <= c[0] <= hi]
    SPENT["cap"] = a.cap
    VIA["sonnet"] = a.sonnet_via
    print(f"[run] {len(cases)} cases x {len(a.judges)} judges; cap ${a.cap:.2f}")
    sys.path.insert(0, str(ROOT / "scripts_phase3"))
    for name in a.judges:
        asyncio.run(run(name, cases, a.min_interval))
    print(f"[spent] ${SPENT['usd']:.3f} in {SPENT['calls']} calls")
    return 0


def seed_from_v2(cases: list[tuple[int, str, dict]], judges: list[str]) -> None:
    """v3 cases whose statements are unchanged from v2 reuse the v2 judge rows (no API call)."""
    v2 = V2.parent / "v2"
    for name in judges:
        out = V2 / "judges" / f"{name}.jsonl"
        out.parent.mkdir(exist_ok=True)
        have = {json.loads(x)["blind_id"] for x in out.read_text().splitlines()} if out.exists() else set()
        old = {json.loads(x)["blind_id"]: json.loads(x) for x in (v2 / "judges" / f"{name}.jsonl").read_text().splitlines()}
        old_cards = {bid: json.loads((v2 / "cards" / f"{bid}.json").read_text())["answer"] for bid in old}
        n = 0
        with out.open("a") as f:
            for order, bid, card in cases:
                if bid in have or bid not in old or old_cards[bid] != card["answer"]:
                    continue
                assert len(old[bid]["marks"]) == len(card["answer"]), bid
                f.write(json.dumps({**old[bid], "order": order, "reused_from": "v2"}) + "\n"); n += 1
        print(f"[seed] {name}: reused {n} v2 rows (same statements)")


if __name__ == "__main__":
    raise SystemExit(main())
