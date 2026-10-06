#!/usr/bin/env bash
# Local half of the registry-fallback re-run (after scripts_phase5/rerun_gpu_evidence_v3.sh on the server).
# 1) pull regenerated answers + B4/B1_oracle  2) merge  3) API generators  4) judges (full trial view).
# B1-B3 full-view semantic re-judging runs separately (started earlier); the taxonomy stream waits for it.
set -euo pipefail
cd /Users/zabir/Desktop/Clinical-Trial
S=islamm11@zabi-nvidia-gpu.bme.rpi.edu:Desktop/islamm11/avatar_trial_onboarding
L=outputs/_rerun_v3_api; mkdir -p "$L"

echo "[sync] $(date)"
for d in fix_v3_g30 fix_v3_g84 fix_v3_nm; do rsync -a "$S/outputs/$d/" "outputs/$d/"; done
rm -rf outputs/phase5/baseline_gens/B4_top1            # old pool-only B4 is kept as B4_top1_pool (+ archive)
rsync -a "$S/outputs/phase5/baseline_gens/B4_top1/" outputs/phase5/baseline_gens/B4_top1/
rsync -a "$S/outputs/phase5/baseline_gens/B1_oracle/" outputs/phase5/baseline_gens/B1_oracle/
python3 scripts_phase5/merge_fix_v3.py
find outputs -name '*.nli_redacted.json' -delete

set -a; source .api_keys; set +a

# stream 1: API generations for affected cases (resume skips existing) -> their rubric judges
(
  python3 scripts_phase4/run_zeroshot_baseline.py --gens-curated outputs/backbone_gens/Qwen__Qwen2.5-3B-Instruct \
    --gens-broad outputs/phase4/n100_expansion/gens/Qwen__Qwen2.5-3B-Instruct --out-dir outputs/phase4/zeroshot_baseline \
    --models openai:gpt-4o anthropic:claude-sonnet-4-5-20250929 --min-interval 3.0
  python3 scripts_phase4/run_zeroshot_baseline.py --gens-curated outputs/nucmed_v2_oracle/gens/Qwen__Qwen2.5-3B-Instruct \
    --gens-broad outputs/nucmed_v2_oracle/gens/Qwen__Qwen2.5-3B-Instruct --out-dir outputs/nucmed_v2_oracle \
    --models openai:gpt-4o anthropic:claude-sonnet-4-5-20250929 --min-interval 3.0
  echo ZS_GEN_DONE
  python3 scripts_phase3/run_llm_judge.py --gens-dir outputs/phase4/zeroshot_baseline/gens \
    --out-dir outputs/phase4/zeroshot_baseline --judges sonnet gpt4o --min-interval 3.0
  echo STREAM1_DONE
) > "$L/stream1.log" 2>&1 &
P1=$!

# stream 2: rubric judges on the regenerated open-weight answers (resume skips unchanged) + new B4
(
  python3 scripts_phase3/run_llm_judge.py --gens-dir outputs/backbone_gens --out-dir outputs/phase3 --judges sonnet gpt4o --min-interval 3.0
  python3 scripts_phase3/run_llm_judge.py --gens-dir outputs/phase4/n100_expansion/gens --out-dir outputs/phase4/n100_expansion --judges sonnet gpt4o --min-interval 3.0
  python3 scripts_phase3/run_llm_judge.py --gens-dir outputs/phase5/baseline_gens/B4_top1 --out-dir outputs/phase5/rubric_judge/B4_top1 --judges sonnet gpt4o --min-interval 3.0
  echo STREAM2_DONE
) > "$L/stream2.log" 2>&1 &
P2=$!

# stream 3: semantic leak judge on ALL 684 V-final answers (full trial view); needs the API answers first
(
  until grep -q ZS_GEN_DONE "$L/stream1.log"; do sleep 20; done
  python3 -u scripts_phase4/semantic_leak_judge.py --judges sonnet --min-interval 2.5 --out-dir outputs/phase4/reviewer_fixes > "$L/sem_sonnet.log" 2>&1 &
  python3 -u scripts_phase4/semantic_leak_judge.py --judges gpt4o --min-interval 2.5 --out-dir outputs/phase4/reviewer_fixes > "$L/sem_gpt4o.log" 2>&1 &
  wait
  python3 scripts_phase4/semantic_leak_judge.py --summary-only --out-dir outputs/phase4/reviewer_fixes
  echo STREAM3_DONE
) > "$L/stream3.log" 2>&1 &
P3=$!

# stream 4: taxonomy judge on B4 (pool competitors, as V-final) and B1_oracle, after the B1-B3 re-judge finishes
(
  while pgrep -f "run_baseline_semantic_taxonomy.py --baselines B1_multi_rag" >/dev/null; do sleep 30; done
  python3 -u scripts_phase5/run_baseline_semantic_taxonomy.py --baselines B4_top1 B1_oracle --pool-candidates B4_top1 \
    --judges sonnet --min-interval 2.5 > "$L/tax_sonnet.log" 2>&1 &
  python3 -u scripts_phase5/run_baseline_semantic_taxonomy.py --baselines B4_top1 B1_oracle --pool-candidates B4_top1 \
    --judges gpt4o --min-interval 2.5 > "$L/tax_gpt4o.log" 2>&1 &
  wait
  echo STREAM4_DONE
) > "$L/stream4.log" 2>&1 &
P4=$!

wait $P1; wait $P2; wait $P3; wait $P4
echo "API_RERUN_V3_DONE $(date)"
