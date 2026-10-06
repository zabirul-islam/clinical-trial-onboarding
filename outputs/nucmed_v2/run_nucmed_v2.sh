# Nuclear-medicine stratum v2 (outputs/nucmed_v2/PREREG.md).
# Step 1 — on the DGX (same frozen pipeline and flags as outputs/nucmed/run_nucmed.sh):
set -e
source ~/miniconda3/etc/profile.d/conda.sh 2>/dev/null || source $(conda info --base)/etc/profile.d/conda.sh
conda activate avatar_trial
cd ~/Desktop/islamm11/avatar_trial_onboarding
mkdir -p outputs/nucmed_v2/_bak_tables && cp outputs/tables/*.csv outputs/nucmed_v2/_bak_tables/
python scripts/cache_selector_scores.py --repo-root . --cases data/processed/onboarding_eval_cases_nucmed_v2.json --top-docs 20 --top-passages 8 --out outputs/tables/selector_signals_cache_nucmed_v2.csv --save-retrieval-dir outputs/eval_runs_final
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache_nucmed_v2.csv --cases data/processed/onboarding_eval_cases_nucmed_v2.json --n-cases 12 --device cuda --no-gate --out-root outputs/nucmed_v2 --backbones Qwen/Qwen2.5-7B-Instruct Qwen/Qwen2.5-3B-Instruct
cp outputs/nucmed_v2/_bak_tables/* outputs/tables/
echo NUCMED_V2_DGX_DONE
# Step 2 — copy back to the Mac: outputs/nucmed_v2/gens, outputs/tables/selector_signals_cache_nucmed_v2.csv,
#          and outputs/eval_runs_final/case_nmv2_* (retrieved candidates, used by the adjudication step).
# Step 3 — on the Mac, frontier arm on the same evidence (needs OPENAI_API_KEY / ANTHROPIC_API_KEY):
#   python scripts_phase4/run_zeroshot_baseline.py \
#     --gens-curated outputs/nucmed_v2/gens/Qwen__Qwen2.5-3B-Instruct \
#     --gens-broad   outputs/nucmed_v2/gens/Qwen__Qwen2.5-3B-Instruct \
#     --out-dir outputs/nucmed_v2 --models openai:gpt-4o anthropic:claude-sonnet-4-5-20250929
# Step 4 — python scripts_phase5/select_cases_v2.py && python scripts_phase5/build_review_html.py
