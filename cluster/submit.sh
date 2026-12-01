#!/usr/bin/env bash
# bash cluster/submit.sh bootstrap | malecns | validate | benchmark | mix <library.json> <out dir>
set -euo pipefail
cd "$(dirname "$0")/.."; source cluster/site.env; mkdir -p logs
opts=(--gres="$GPU_REQUEST" --cpus-per-task="$CPUS" --mem="$MEM" --output=logs/%x-%A_%a.out --export=ALL,VENV="$VENV",DATA="$DATA")
[ -n "$PARTITION" ] && opts+=(--partition="$PARTITION"); [ -n "$ACCOUNT" ] && opts+=(--account="$ACCOUNT")
case "${1:-}" in
  bootstrap) sbatch "${opts[@]}" --job-name=bootstrap --time=01:30:00 --wrap "bash cluster/get_python.sh && bash cluster/bootstrap.sh" ;;
  malecns)   sbatch --nodelist="$CPU_NODE" ${PARTITION:+--partition="$PARTITION"} ${ACCOUNT:+--account="$ACCOUNT"} --cpus-per-task="$CPUS" --mem="$MEM" --output=logs/%x-%A_%a.out --export=ALL,VENV="$VENV",DATA="$DATA" --job-name=malecns --time=00:30:00 cluster/job_malecns.sbatch ;;
  validate)  sbatch "${opts[@]}" --job-name=validate  --time=00:40:00 cluster/job_validate.sbatch ;;
  benchmark) sbatch "${opts[@]}" --job-name=benchmark --time=01:00:00 cluster/job_benchmark.sbatch ;;
  mix)       sbatch "${opts[@]}" --job-name=mix --time=04:00:00 --array=0-3 --export=ALL,VENV="$VENV",DATA="$DATA",LIB="$2",OUT="$3" cluster/job_mix.sbatch ;;
  *) echo "usage: bash cluster/submit.sh bootstrap | malecns | validate | benchmark | mix <library.json> <out dir>"; exit 2 ;;
esac
