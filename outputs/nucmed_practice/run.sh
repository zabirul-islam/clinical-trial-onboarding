set -e
source ~/miniconda3/etc/profile.d/conda.sh 2>/dev/null || source $(conda info --base)/etc/profile.d/conda.sh
conda activate avatar_trial
cd ~/Desktop/islamm11/avatar_trial_onboarding
python scripts/cache_selector_scores.py --repo-root . --cases data/processed/onboarding_eval_cases_nucmed_practice.json --top-docs 20 --top-passages 8 --out outputs/tables/selector_signals_cache_nmpractice.csv --save-retrieval-dir outputs/eval_runs_final
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache_nmpractice.csv --cases data/processed/onboarding_eval_cases_nucmed_practice.json --n-cases 6 --device cuda --no-gate --out-root outputs/nucmed_practice --backbones Qwen/Qwen2.5-7B-Instruct
cp outputs/nucmed_practice/_bak/* outputs/tables/
echo NMP_DONE
