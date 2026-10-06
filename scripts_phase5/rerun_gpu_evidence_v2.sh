#!/usr/bin/env bash
# Full re-run of the open-weight generations with complete-eligibility evidence (scripts/trial_evidence.py).
# Runs on the GPU server in tmux. Pauses the idle LightRAG + ollama services while it runs and ALWAYS resumes them.
#   tmux new -d -s rerun 'bash scripts_phase5/rerun_gpu_evidence_v2.sh 2>&1 | tee outputs/_rerun_v2.log'
set -euo pipefail
source ~/miniconda3/etc/profile.d/conda.sh 2>/dev/null || source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate avatar_trial
cd ~/Desktop/islamm11/avatar_trial_onboarding

PIDS="$(pgrep -f lightrag-server || true) $(pgrep -f 'ollama serve' || true)"
resume() { for p in $PIDS; do kill -CONT "$p" 2>/dev/null || true; done; echo "[rag] resumed: $PIDS"; }
trap resume EXIT
for p in $PIDS; do kill -STOP "$p"; done
echo "[rag] paused: $PIDS"

A=outputs/_archive_evidence_v1; mkdir -p "$A/outputs/phase4" "$A/outputs/tables"
[ -d "$A/outputs/backbone_gens" ] || cp -a outputs/backbone_gens "$A/outputs/"
[ -d "$A/outputs/phase4/n100_expansion" ] || cp -a outputs/phase4/n100_expansion "$A/outputs/phase4/"
cp -a outputs/tables/backbone_ablation_raw.csv outputs/tables/backbone_ablation_summary.csv "$A/outputs/tables/" 2>/dev/null || true
find outputs -name '*.nli_redacted.json' -delete   # stale redacted copies would be re-read downstream

BB="Qwen/Qwen2.5-3B-Instruct Qwen/Qwen2.5-7B-Instruct meta-llama/Meta-Llama-3.1-8B-Instruct mistralai/Mistral-7B-Instruct-v0.3"
echo "[1/4] 30-case run (gate on, seed 42)"; date
python scripts/run_backbone_ablation.py --repo-root . --n-cases 30 --device cuda --backbones $BB
echo "[2/4] 84-case expansion (no gate)"; date
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache_n100_only.csv \
  --cases data/processed/onboarding_eval_cases_n100_to_run.json --no-gate --n-cases 84 --device cuda \
  --out-root outputs/phase4/n100_expansion --backbones $BB
echo "[3/4] nuclear-medicine v2 (selector + Qwen-7B/3B)"; date
mkdir -p outputs/nucmed_v2/_bak_tables && cp outputs/tables/*.csv outputs/nucmed_v2/_bak_tables/
python scripts/cache_selector_scores.py --repo-root . --cases data/processed/onboarding_eval_cases_nucmed_v2.json \
  --top-docs 20 --top-passages 8 --out outputs/tables/selector_signals_cache_nucmed_v2.csv --save-retrieval-dir outputs/eval_runs_final
cp outputs/tables/selector_signals_cache_nucmed_v2.csv outputs/nucmed_v2/
cp outputs/nucmed_v2/_bak_tables/* outputs/tables/        # cache_selector_scores overwrites shared tables
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/nucmed_v2/selector_signals_cache_nucmed_v2.csv \
  --cases data/processed/onboarding_eval_cases_nucmed_v2.json --n-cases 12 --device cuda --no-gate \
  --out-root outputs/nucmed_v2 --backbones Qwen/Qwen2.5-7B-Instruct Qwen/Qwen2.5-3B-Instruct
echo "[4/4] nuclear-medicine practice re-generation (Qwen-7B)"; date
python scripts_phase4/run_backbone_ablation_n100.py --repo-root . --cache outputs/tables/selector_signals_cache_nmpractice.csv \
  --cases data/processed/onboarding_eval_cases_nucmed_practice.json --n-cases 6 --device cuda --no-gate \
  --out-root outputs/nucmed_practice --backbones Qwen/Qwen2.5-7B-Instruct
echo "[check] evidence coverage"; date
python - <<'EOF'
import glob, json, pandas as pd
p = pd.read_parquet("data/processed/trial_evidence_passages.parquet", columns=["doc_id", "section"])
tot = p[p.section == "eligibility"].groupby("doc_id").size()
bad = n = 0
for f in glob.glob("outputs/backbone_gens/*/*.json") + glob.glob("outputs/phase4/n100_expansion/gens/*/*.json") \
         + glob.glob("outputs/nucmed_v2/gens/*/*.json") + glob.glob("outputs/nucmed_practice/gens/*/*.json"):
    g = json.load(open(f)); s = g["selected_doc"]; n += 1
    got = sum(x["section"] == "eligibility" for x in g["passages"] if x["doc_id"] == s)
    bad += got < tot.get(s, 0)
print(f"[check] {n} generations; incomplete eligibility: {bad}")
EOF
echo RERUN_GPU_DONE; date
