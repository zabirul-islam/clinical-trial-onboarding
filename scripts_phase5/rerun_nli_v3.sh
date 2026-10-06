#!/usr/bin/env bash
# NLI redaction re-run after the registry-fallback fix (needs the full-view semantic JSONLs synced first).
#   tmux new -d -s nli3 'bash scripts_phase5/rerun_nli_v3.sh 2>&1 | tee outputs/_nli_v3.log'
set -eo pipefail
source ~/miniconda3/etc/profile.d/conda.sh; conda activate avatar_trial
cd ~/Desktop/islamm11/avatar_trial_onboarding
PIDS="$(pgrep -f lightrag-server || true) $(pgrep -f "ollama serve" || true)"
resume() { for p in $PIDS; do kill -CONT "$p" 2>/dev/null || true; done; echo "[rag] resumed: $PIDS"; }
trap resume EXIT
for p in $PIDS; do kill -STOP "$p"; done; echo "[rag] paused"
find outputs -name "*.nli_redacted.json" -delete
python scripts_phase5/nli_redact.py --apply 684
python scripts_phase5/nli_redact.py --apply 912
echo NLI_V3_DONE
