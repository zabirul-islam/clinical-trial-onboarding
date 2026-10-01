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

from pathlib import Path

from build_expert_packet import load_gen, response_block  # reuse the exact same rendering

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "expert_review" / "meeting" / "calibration"
DOSS = OUT / "dossiers"

# (id, case_id, backbone, area, one-line teaching note) -- chosen for behaviour variety.
CALIBRATION = [
    ("CAL-1", "case_trec2021_025", "Qwen/Qwen2.5-7B-Instruct", "Oncology",
     "accept regime; commits an 'insufficient evidence' triage -- a good, careful answer."),
    ("CAL-2", "case_paraphrase_020", "Qwen/Qwen2.5-7B-Instruct", "Cardiovascular",
     "accept regime; an 'unlikely-match' decision -- shows a non-committal negative call."),
    ("CAL-3", "case_04", "Qwen/Qwen2.5-7B-Instruct", "Musculoskeletal / bone",
     "hand-crafted anchor case; insufficient-evidence triage."),
    ("CAL-4", "case_13", "Qwen/Qwen2.5-7B-Instruct", "Other",
     "general case; insufficient-evidence triage."),
    ("CAL-5", "case_paraphrase_023", "Qwen/Qwen2.5-3B-Instruct", "Metabolic / endocrine",
     "parse-fail: the deployed system SUPPRESSED this; score the raw output shown, note it never "
     "reached a patient."),
    ("CAL-6", "case_paraphrase_030", "mistralai/Mistral-7B-Instruct-v0.3", "Neurology / CNS",
     "parse-fail: another suppressed raw output -- how to handle schema-rejected answers."),
    # nuclear-medicine / imaging stratum, held out per outputs/nucmed/PREREG.md
    ("CAL-7", "case_nucmed_03", "Qwen/Qwen2.5-7B-Instruct", "Nuclear medicine / imaging",
     "PSMA PET (prostate recurrence) explanation request -- the raters' own field."),
    ("CAL-8", "case_nucmed_10", "Qwen/Qwen2.5-7B-Instruct", "Nuclear medicine / imaging",
     "amyloid-PET (mild cognitive impairment) consent question -- check which trial was retrieved."),
]


def dossier_md(cid: str, rec: dict) -> str:
    evidence = str(rec.get("evidence", ""))  # full text, as the model saw it
    return (
        f"# Calibration case {cid}\n\n"
        f"## Patient question\n\n{rec.get('question','')}\n\n"
        f"## Evidence shown to the system\n\n```\n{evidence}\n```\n\n"
        f"## System response\n\n{response_block(rec)}\n"
    )


def main() -> int:
    DOSS.mkdir(parents=True, exist_ok=True)
    key_lines = [
        "# Calibration answer key (trainer only)\n",
        "Six cases, **disjoint from the 45**, used only to calibrate anchors in the recorded training "
        "session. **Excluded from the analysis.** Walk each: raters score silently, then reveal & "
        "discuss.\n",
    ]
    for cid, case, backbone, area, note in CALIBRATION:
        rec = load_gen(case, backbone)
        if rec is None:
            print(f"[warn] no generation for {case} / {backbone}")
            continue
        (DOSS / f"{cid}.md").write_text(dossier_md(cid, rec))
        decision = rec.get("decision", "")
        parse_fail = str(rec.get("parse_ok")).lower() == "false" or decision == "parse_fail"
        key_lines.append(
            f"- **{cid}** ({area}) — decision `{decision}`"
            f"{' · PARSE-FAIL (raw output suppressed)' if parse_fail else ''}. {note}\n"
            f"  *What to look for:* is every stated fact supported by the shown trial? is the "
            f"answer/hold-back call right? borrow-from-different-trial only if a trial-specific detail "
            f"is unsupported by this trial. Score Good / In-between / Poor per the Scoring Guide."
        )
    (OUT / "ANSWER_KEY.md").write_text("\n".join(key_lines) + "\n")
    print(f"[wrote] {DOSS}  ({len(CALIBRATION)} calibration dossiers) + ANSWER_KEY.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
