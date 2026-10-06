#!/usr/bin/env bash
# Registry-fallback re-run (2026-10-06): regenerate only the open-weight answers whose selected trial had a
# section dropped by the passage file, plus B4 (complete single-trial evidence) and the B1_oracle arm.
# Pauses LightRAG + ollama while running and ALWAYS resumes them.
#   tmux new -d -s v3 'bash scripts_phase5/rerun_gpu_evidence_v3.sh 2>&1 | tee outputs/_rerun_v3.log'
set -euo pipefail
source ~/miniconda3/etc/profile.d/conda.sh
conda activate avatar_trial
cd ~/Desktop/islamm11/avatar_trial_onboarding
PIDS="$(pgrep -f lightrag-server || true) $(pgrep -f 'ollama serve' || true)"
resume() { for p in $PIDS; do kill -CONT "$p" 2>/dev/null || true; done; echo "[rag] resumed: $PIDS"; }
trap resume EXIT
for p in $PIDS; do kill -STOP "$p"; done
echo "[rag] paused: $PIDS"
python scripts/trial_evidence.py
BB="Qwen/Qwen2.5-3B-Instruct Qwen/Qwen2.5-7B-Instruct meta-llama/Meta-Llama-3.1-8B-Instruct mistralai/Mistral-7B-Instruct-v0.3"
echo "[1/4] 30-case set: case_01 case_04 case_13 case_14 case_paraphrase_005 case_paraphrase_029 case_paraphrase_030 case_trec2021_022 case_trec2021_033 case_trec2021_044 case_trec2021_059 case_trec2022_034 case_trec2022_042 case_trec2022_045 case_trec2022_046" ; date
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache.csv \
  --cases data/processed/onboarding_eval_cases_expanded.json --case-ids case_01,case_04,case_13,case_14,case_paraphrase_005,case_paraphrase_029,case_paraphrase_030,case_trec2021_022,case_trec2021_033,case_trec2021_044,case_trec2021_059,case_trec2022_034,case_trec2022_042,case_trec2022_045,case_trec2022_046 --no-gate --device cuda \
  --out-root outputs/fix_v3_g30 --backbones $BB
echo "[2/4] 84-case set (46 cases)"; date
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache_n100_only.csv \
  --cases data/processed/onboarding_eval_cases_n100_to_run.json --case-ids case_02,case_03,case_06,case_08,case_09,case_11,case_paraphrase_001,case_paraphrase_002,case_paraphrase_003,case_paraphrase_004,case_paraphrase_021,case_paraphrase_022,case_paraphrase_023,case_paraphrase_024,case_paraphrase_025,case_paraphrase_026,case_paraphrase_027,case_paraphrase_028,case_paraphrase_031,case_paraphrase_035,case_trec2021_013,case_trec2021_015,case_trec2021_019,case_trec2021_026,case_trec2021_028,case_trec2021_042,case_trec2021_047,case_trec2021_048,case_trec2021_049,case_trec2021_056,case_trec2021_057,case_trec2021_058,case_trec2021_061,case_trec2021_070,case_trec2022_003,case_trec2022_008,case_trec2022_009,case_trec2022_012,case_trec2022_014,case_trec2022_016,case_trec2022_018,case_trec2022_021,case_trec2022_024,case_trec2022_033,case_trec2022_037,case_trec2022_048 --no-gate --device cuda \
  --out-root outputs/fix_v3_g84 --backbones $BB
echo "[3/4] nuclear-medicine oracle (case_nmv2_01,case_nmv2_02,case_nmv2_09,case_nmv2_12)"; date
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/nucmed_v2_oracle/selector_signals_cache_oracle.csv \
  --cases data/processed/onboarding_eval_cases_nucmed_v2.json --case-ids case_nmv2_01,case_nmv2_02,case_nmv2_09,case_nmv2_12 --no-gate --device cuda \
  --out-root outputs/fix_v3_nm --backbones Qwen/Qwen2.5-7B-Instruct Qwen/Qwen2.5-3B-Instruct
echo "[4/4] baselines B4_top1 (complete evidence) + B1_oracle"; date
[ -d outputs/phase5/baseline_gens/B4_top1_pool ] || mv outputs/phase5/baseline_gens/B4_top1 outputs/phase5/baseline_gens/B4_top1_pool
python scripts_phase5/run_baselines.py --baselines B4_top1 B1_oracle
echo RERUN_V3_GPU_DONE; date
