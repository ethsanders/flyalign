#!/usr/bin/env bash
# bash cluster/submit.sh bootstrap | malecns | validate | benchmark | mix <library.json> <out dir> | official <stage> | modelclass <stage> | baselines <stage> | xstim <stage> | threeanimal <stage> | metrics
set -euo pipefail
cd "$(dirname "$0")/.."; source cluster/site.env; mkdir -p logs
export VENV DATA                                  # passed through the environment: on nvidia-l40s a job submitted with --export=ALL,VAR=... is held ("user env retrieval failed")
common=(--output=logs/%x-%A_%a.out)
[ -n "$PARTITION" ] && common+=(--partition="$PARTITION"); [ -n "$ACCOUNT" ] && common+=(--account="$ACCOUNT")
[ -n "${AFTER:-}" ] && common+=(--dependency=afterok:"$AFTER")     # AFTER=<job id> bash cluster/submit.sh ... : start only when that job has succeeded
opts=(--gres="$GPU_REQUEST" --cpus-per-task="$CPUS" --mem="$MEM" "${common[@]}")          # one GPU
cpu=(--nodelist="$CPU_NODE" --mem="$MEM" "${common[@]}")                                  # no GPU, on the node that holds the data
case "${1:-}" in
  bootstrap) sbatch "${opts[@]}" --job-name=bootstrap --time=01:30:00 --wrap "bash cluster/get_python.sh && bash cluster/bootstrap.sh" ;;
  malecns)   sbatch "${cpu[@]}" --cpus-per-task="$CPUS" --job-name=malecns --time=00:30:00 cluster/job_malecns.sbatch ;;
  validate)  sbatch "${opts[@]}" --job-name=validate  --time=00:40:00 cluster/job_validate.sbatch ;;
  benchmark) sbatch "${opts[@]}" --job-name=benchmark --time=01:00:00 cluster/job_benchmark.sbatch ;;
  mix)       export LIB="$2" OUT="$3"; sbatch "${opts[@]}" --job-name=mix --time=04:00:00 --array=0-3 cluster/job_mix.sbatch ;;
  official)  case "${2:-}" in
               check|sim) sbatch "${opts[@]}" --job-name=official-$2 --time=01:00:00 cluster/job_official_rerun.sbatch "$2" ;;
               analyze)   sbatch "${cpu[@]}" --mem=200G --cpus-per-task=20 --job-name=official-$2 --time=01:30:00 cluster/job_official_rerun.sbatch "$2" ;;
               report)    sbatch "${cpu[@]}" --cpus-per-task=2 --job-name=official-$2 --time=00:15:00 cluster/job_official_rerun.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh official check|sim|analyze|report"; exit 2 ;;
             esac ;;
  modelclass) case "${2:-}" in
               anchor|sim) sbatch "${opts[@]}" --job-name=modelclass-$2 --time=01:30:00 cluster/job_modelclass.sbatch "$2" ;;
               analyze)    sbatch "${cpu[@]}" --mem=200G --cpus-per-task=20 --job-name=modelclass-$2 --time=02:00:00 cluster/job_modelclass.sbatch "$2" ;;
               report)     sbatch "${cpu[@]}" --cpus-per-task=2 --job-name=modelclass-$2 --time=00:15:00 cluster/job_modelclass.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh modelclass anchor|sim|analyze|report"; exit 2 ;;
             esac ;;
  baselines) case "${2:-}" in
               sim)     sbatch "${opts[@]}" --job-name=baselines-$2 --time=01:00:00 cluster/job_baselines.sbatch "$2" ;;
               analyze) sbatch "${opts[@]}" --mem=160G --cpus-per-task=32 --job-name=baselines-$2 --time=06:00:00 cluster/job_baselines.sbatch "$2" ;;
               report)  sbatch "${cpu[@]}" --cpus-per-task=2 --job-name=baselines-$2 --time=00:15:00 cluster/job_baselines.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh baselines sim|analyze|report"; exit 2 ;;
             esac ;;
  xstim)     case "${2:-}" in
               prep)    sbatch "${cpu[@]}" --mem=160G --cpus-per-task=16 --job-name=xstim-$2 --time=02:00:00 cluster/job_xstim.sbatch "$2" ;;
               sim)     sbatch "${opts[@]}" --job-name=xstim-$2 --time=03:00:00 cluster/job_xstim.sbatch "$2" "${3:?pairs, e.g. \"0 1\"}" ;;
               analyze) sbatch "${cpu[@]}" --cpus-per-task=4 --job-name=xstim-$2 --time=00:30:00 cluster/job_xstim.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh xstim prep | sim \"<pairs>\" | analyze"; exit 2 ;;
             esac ;;
  threeanimal) case "${2:-}" in
               sim)     sbatch "${opts[@]}" --job-name=threeanimal-$2 --time=02:00:00 cluster/job_threeanimal.sbatch "$2" ;;
               analyze) sbatch "${cpu[@]}" --mem=200G --cpus-per-task=18 --job-name=threeanimal-$2 --time=03:00:00 cluster/job_threeanimal.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh threeanimal sim|analyze"; exit 2 ;;
             esac ;;
  threeanimal2) case "${2:-}" in                       # second attempt; the simulation stage uses two GPUs
               sim)     sbatch "${opts[@]}" --gres="${GPU_REQUEST%:*}:2" --mem=96G --cpus-per-task=8 --job-name=threeanimal2-$2 --time=03:00:00 cluster/job_threeanimal2.sbatch "$2" ;;
               analyze) sbatch "${cpu[@]}" --mem=200G --cpus-per-task=18 --job-name=threeanimal2-$2 --time=03:00:00 cluster/job_threeanimal2.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh threeanimal2 sim|analyze"; exit 2 ;;
             esac ;;
  syndet)    case "${2:-}" in                          # synapse-detection pair (docs/analysis_plan_syndet.md)
               sim|all) sbatch "${opts[@]}" --mem=160G --cpus-per-task=16 --job-name=syndet-$2 --time=03:00:00 cluster/job_syndet.sbatch "$2" ;;
               analyze) sbatch "${cpu[@]}" --mem=160G --cpus-per-task=16 --job-name=syndet-$2 --time=03:00:00 cluster/job_syndet.sbatch "$2" ;;
               *) echo "usage: bash cluster/submit.sh syndet sim|analyze|all"; exit 2 ;;
             esac ;;
  modalities) : "${MOD_NAME:?set MOD_NAME}" "${MOD_CLASSES:?set MOD_CLASSES}"; export MOD_NAME MOD_CLASSES     # other sensory classes (docs/analysis_plan_modalities.md)
             case "${2:-}" in                         # the GPU is held for the simulations only: submit sim, then AFTER=<its job id> ... analyze
               sim)     sbatch "${opts[@]}" --mem=96G --cpus-per-task=8 --job-name=modalities-$MOD_NAME-sim --time=02:00:00 cluster/job_modalities.sbatch sim ;;
               analyze) sbatch "${cpu[@]}" --mem=200G --cpus-per-task=16 --job-name=modalities-$MOD_NAME-analyze --time=06:00:00 cluster/job_modalities.sbatch analyze ;;
               dose)    sbatch "${opts[@]}" --mem=48G --cpus-per-task=4 --job-name=modalities-$MOD_NAME-dose --time=02:00:00 cluster/job_modalities.sbatch dose ;;   # exploratory
               *) echo "usage: MOD_NAME=<name> MOD_CLASSES=<classes> bash cluster/submit.sh modalities sim|analyze|dose"; exit 2 ;;
             esac ;;
  learners)  case "${2:-}" in                          # learned maps, widened grids and clipping (docs/analysis_plan_learners.md); CPU only
               dry)     LEARNERS_THREADS=8 sbatch --nodelist="$CPU_NODE" --mem=48G --cpus-per-task=8 "${common[@]}" --job-name=learners-dry --time=00:30:00 cluster/job_learners.sbatch dry ;;
               analyze) LEARNERS_THREADS=16 sbatch --nodelist="$CPU_NODE" --mem=128G --cpus-per-task=64 "${common[@]}" --job-name=learners-analyze --time=06:00:00 --wrap "bash cluster/job_learners.sbatch analyze && bash cluster/job_learners.sbatch report" ;;
               *) echo "usage: bash cluster/submit.sh learners dry|analyze"; exit 2 ;;
             esac ;;
  replib)    case "${2:-}" in                         # further stimulus libraries (docs/analysis_plan_replib.md): GPU array, at most ${ARRAY_MAX:-3} tasks at once
               sim)     sbatch --gres="$GPU_REQUEST" --cpus-per-task=4 --mem=24G "${common[@]}" --job-name=replib-sim --time=00:40:00 --array=0-19%"${ARRAY_MAX:-3}" cluster/job_replib.sbatch sim ;;
               analyze) sbatch --nodelist="$CPU_NODE" --mem=96G --cpus-per-task=20 "${common[@]}" --job-name=replib-analyze --time=01:00:00 cluster/job_replib.sbatch analyze ;;
               *) echo "usage: bash cluster/submit.sh replib sim|analyze"; exit 2 ;;
             esac ;;
  calib)     case "${2:-}" in                         # weight-scale sensitivity (docs/analysis_plan_calib.md); GPU for the simulations only
               sim)     sbatch "${opts[@]}" --mem=96G --cpus-per-task=8 --job-name=calib-sim --time=02:00:00 cluster/job_calib.sbatch sim ;;
               analyze) sbatch "${cpu[@]}" --mem=300G --cpus-per-task=24 --job-name=calib-analyze --time=08:00:00 --wrap "bash cluster/job_calib.sbatch analyze && bash cluster/job_calib.sbatch report" ;;
               *) echo "usage: bash cluster/submit.sh calib sim|analyze"; exit 2 ;;
             esac ;;
  metrics)   sbatch "${cpu[@]}" --mem=160G --cpus-per-task=32 --job-name=metrics --time=02:00:00 --wrap 'source "$VENV/bin/activate"; export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model" FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; mkdir -p results/metrics; ok=1; pids=""; for i in 0 1 2 3 4 5 6 7; do ( python scripts/xa_metrics.py --pair $i > results/metrics/pair_$i.log 2>&1 ) & pids="$pids $!"; done; for p in $pids; do wait $p || ok=0; done; [ $ok = 1 ] || { echo METRICS FAILED; tail -n 6 results/metrics/pair_*.log; exit 1; }; python scripts/xa_metrics_report.py' ;;
  *) echo "usage: bash cluster/submit.sh bootstrap | malecns | validate | benchmark | mix <library.json> <out dir> | official check|sim|analyze|report | modelclass anchor|sim|analyze|report | baselines sim|analyze|report"; exit 2 ;;
esac
