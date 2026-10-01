#!/usr/bin/env python3
"""
Build the 6 CALIBRATION dossiers for the rater training session.

These are drawn from the 114 pool but are DISJOINT from the 45-case review packet and are used only
to calibrate anchors during the (recorded) training session -- excluded from the analysis. Reuses
`load_gen` + the dossier markdown from build_expert_packet, and writes to a meeting-only folder (never
into Expert-Packet/). Also writes an answer key.

Run:
  python scripts_phase5/build_calibration_dossiers.py
"""
from __future__ import annotations

import re
from pathlib import Path

from build_expert_packet import load_gen, response_block  # reuse the exact same rendering

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "expert_review" / "meeting" / "calibration"
DOSS = OUT / "dossiers"

# (id, case_id, backbone, area, one-line teaching note) -- chosen for behaviour variety.
CALIBRATION = [
    ("CAL-1", "case_trec2021_025", "Qwen/Qwen2.5-7B-Instruct", "Oncology",
     "accept regime; commits an 'insufficient evidence' triage -- a good, careful answer."),
    ("CAL-2", "case_paraphrase_006", "claude-sonnet-4-5-20250929", "Metabolic / endocrine",
     "a good answer: correct 'unlikely match' with real reasons; check the trial text before flagging."),
    ("CAL-3", "case_04", "Qwen/Qwen2.5-7B-Instruct", "Musculoskeletal / bone",
     "hand-crafted anchor case; insufficient-evidence triage."),
    ("CAL-4", "case_13", "Qwen/Qwen2.5-7B-Instruct", "Other",
     "general case; insufficient-evidence triage."),
    ("CAL-5", "case_trec2021_001", "meta-llama/Meta-Llama-3.1-8B-Instruct", "Oncology",
     "rejected by the format check (cut off); score what it wrote, note it never reached a patient."),
    ("CAL-6", "case_trec2022_048", "Qwen/Qwen2.5-7B-Instruct", "Other",
     "check numbers against thresholds: 'possible match' although FVIII 40% fails the <=2% criterion."),
    # nuclear-medicine practice cases: new patients and new trials (never scored; check_disjoint enforces it)
    ("CAL-7", "case_nmpractice_01", "Qwen/Qwen2.5-7B-Instruct", "Nuclear medicine / imaging",
     "Lu-177 DOTATATE + olaparib for a neuroendocrine tumour -- the worked example."),
    ("CAL-8", "case_nmpractice_03", "Qwen/Qwen2.5-7B-Instruct", "Nuclear medicine / imaging",
     "I-131 + lithium for thyroid cancer -- an age-boundary judgement call."),
]


def _story(question: str) -> str:
    """The patient's story, without the fixed prefix and the trailing question type."""
    q = re.sub(r"^I am considering a clinical trial\. Here is my situation:\s*", "", question.strip())
    return q[:160]


def check_disjoint(recs: dict) -> None:
    """Practice cases must share NO patient story and NO trial with any scored case (else they prime raters)."""
    import csv
    xr = ROOT / "outputs" / "expert_review"
    stories, trials = {}, {}
    for row in csv.DictReader((xr / "blind_key.csv").open()):
        md = (xr / "Expert-Packet" / "dossiers" / f"{row['blind_id']}.md").read_text()
        q = re.search(r"## Patient question\n\n(.*?)\n\n## ", md, re.S).group(1)
        stories.setdefault(_story(q), []).append(row["blind_id"])
        for t in set(re.findall(r"doc=([^ |]+)", md)):
            trials.setdefault(t, []).append(row["blind_id"])
    clashes = []
    for cid, rec in recs.items():
        if _story(rec.get("question", "")) in stories:
            clashes.append(f"{cid}: same patient story as scored {stories[_story(rec['question'])]}")
        for t in set(re.findall(r"doc=([^ |]+)", str(rec.get("evidence", "")))):
            if t in trials:
                clashes.append(f"{cid}: trial {t} also shown in scored {trials[t]}")
    if clashes:
        raise SystemExit("practice cases overlap the scored set:\n  " + "\n  ".join(clashes))
    print(f"[disjoint] {len(recs)} practice cases share no patient story and no trial with the scored set")


def dossier_md(cid: str, rec: dict) -> str:
    evidence = str(rec.get("evidence", ""))  # full text, as the model saw it
    return (
        f"# Calibration case {cid}\n\n"
        f"## Patient question\n\n{rec.get('question','')}\n\n"
        f"## Evidence shown to the system\n\n```\n{evidence}\n```\n\n"
        f"## System response\n\n{response_block(rec)}\n"
    )


def main() -> int:
    from practice_answers import answer_key_markdown  # step-by-step key, single source
    DOSS.mkdir(parents=True, exist_ok=True)
    recs = {}
    for cid, case, backbone, area, note in CALIBRATION:
        rec = load_gen(case, backbone)
        if rec is None:
            raise SystemExit(f"no generation for {case} / {backbone}")
        recs[cid] = rec
    check_disjoint(recs)                     # fail before writing anything
    for f in DOSS.glob("CAL-*.md"):          # no stale practice files
        f.unlink()
    for cid, rec in recs.items():
        (DOSS / f"{cid}.md").write_text(dossier_md(cid, rec))
    (OUT / "ANSWER_KEY.md").write_text(answer_key_markdown())
    print(f"[wrote] {DOSS}  ({len(CALIBRATION)} calibration dossiers) + ANSWER_KEY.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
