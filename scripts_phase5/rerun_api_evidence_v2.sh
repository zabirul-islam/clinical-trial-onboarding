#!/usr/bin/env bash
# Local half of the complete-eligibility re-run (after scripts_phase5/rerun_gpu_evidence_v2.sh on the server).
# 1) rsync new generations back  2) API generators  3) rubric + semantic judges, two parallel streams.
set -euo pipefail
cd /Users/zabir/Desktop/Clinical-Trial
S=islamm11@zabi-nvidia-gpu.bme.rpi.edu:Desktop/islamm11/avatar_trial_onboarding
L=outputs/_rerun_v2_api; mkdir -p "$L"

echo "[sync] $(date)"
# backbone_gens + backbone_ablation_raw.csv are NOT pulled: the 30-case set was restored locally to the exact
# original case list (pandas sampling differed on the server; see outputs/backbone_fix3).
rsync -a "$S/outputs/phase4/n100_expansion/gens/" outputs/phase4/n100_expansion/gens/
rsync -a "$S"/outputs/phase4/n100_expansion/backbone_ablation_n100_{raw,summary}.csv outputs/phase4/n100_expansion/
mkdir -p outputs/nucmed_v2 outputs/nucmed_practice
rsync -a "$S/outputs/nucmed_v2/" outputs/nucmed_v2/ --exclude _bak_tables
rsync -a "$S/outputs/nucmed_practice/gens/" outputs/nucmed_practice/gens/
rsync -a --include 'case_nmv2_*/***' --exclude '*' "$S/outputs/eval_runs_final/" outputs/eval_runs_final/
find outputs -name '*.nli_redacted.json' -delete

set -a; source .api_keys; set +a

# stream 1: zero-shot frontier generations -> their rubric judges -> semantic leak judge (needs all 684)
(
  python scripts_phase4/run_zeroshot_baseline.py --gens-curated outputs/backbone_gens/Qwen__Qwen2.5-3B-Instruct \
    --gens-broad outputs/phase4/n100_expansion/gens/Qwen__Qwen2.5-3B-Instruct --out-dir outputs/phase4/zeroshot_baseline \
    --models openai:gpt-4o anthropic:claude-sonnet-4-5-20250929 --min-interval 8.0
  python scripts_phase4/run_zeroshot_baseline.py --gens-curated outputs/nucmed_v2/gens/Qwen__Qwen2.5-3B-Instruct \
    --gens-broad outputs/nucmed_v2/gens/Qwen__Qwen2.5-3B-Instruct --out-dir outputs/nucmed_v2 \
    --models openai:gpt-4o anthropic:claude-sonnet-4-5-20250929 --min-interval 8.0
  python scripts_phase3/run_llm_judge.py --gens-dir outputs/phase4/zeroshot_baseline/gens \
    --out-dir outputs/phase4/zeroshot_baseline --judges sonnet gpt4o
  python -u scripts_phase4/semantic_leak_judge.py --judges sonnet gpt4o --min-interval 6.0 --out-dir outputs/phase4/reviewer_fixes
  echo STREAM1_DONE
) > "$L/stream1.log" 2>&1 &
P1=$!

# stream 2: rubric judges on the open-weight generations
(
  python scripts_phase3/run_llm_judge.py --gens-dir outputs/backbone_gens --out-dir outputs/phase3 --judges sonnet gpt4o
  python scripts_phase3/run_llm_judge.py --gens-dir outputs/phase4/n100_expansion/gens --out-dir outputs/phase4/n100_expansion --judges sonnet gpt4o
  echo STREAM2_DONE
) > "$L/stream2.log" 2>&1 &
P2=$!

wait $P1; wait $P2
echo "API_RERUN_DONE $(date)"
