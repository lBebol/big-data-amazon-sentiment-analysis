#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  smoke|full) mode=$1 ;;
  *) echo 'Usage: bash scripts/run.sh smoke|full' >&2; exit 2 ;;
esac
docker compose up -d --scale reviews-worker=2
python3 src/download_data.py
python3 src/ingest_data.py "$mode"
docker compose exec -T reviews-driver python src/train.py "$mode"
if [[ "$mode" == full ]]; then
  docker compose exec -T reviews-driver python src/figures.py
fi
