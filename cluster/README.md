# Running flyalign on a Slurm cluster with GPUs

This describes what was actually done on the university cluster at Georgia Tech (login node
`<cluster-login-host>`, Slurm cluster) on 2026-12-01. The site-specific values are in
`cluster/site.env`; on another cluster, edit that file and read section 6.

The PyTorch backend was validated on this hardware (section 2). On any new machine or GPU type, run the validation
again before trusting anything else.

## 0. How this site is laid out

- The login node has Python 3.9 without pip and no module system. It is used for `git`, `sbatch` and reading logs.
  **Nothing else runs there**, including the setup.
- Home (`/nethome/$USER`, 50 GB quota) is visible on every node. The repository, `logs/` and `results/` live there.
- `/localscratch` exists only on compute nodes. On `nvidia-h200` it is a large disk where a per-user directory
  persists between jobs; on the other nodes that were probed it is a per-job directory. The Python environment
  (about 6 GB) and the data (about 1.7 GB) live in `/localscratch/$USER/flyalign` on `nvidia-h200`, so every job
  runs on that node. Local scratch can be purged by the administrators; section 1 rebuilds it in under two minutes.
- The GPU types in `sinfo` are not all x86 NVIDIA (AMD, ARM and ppc nodes share the partitions), so the GPU request
  names the type: `gpu:h200:1`. A bare `gpu:1` can land on a node the environment cannot run on.

## 1. One-time setup (a job, not the login node)

    cd ~/flyalign
    bash cluster/submit.sh bootstrap        # about 90 s; log in logs/bootstrap-<job>_*.out

The job runs `cluster/get_python.sh` (a standalone CPython 3.13 via uv, because the nodes ship 3.9 and the project
needs 3.10 or newer) and then `cluster/bootstrap.sh` (virtual environment; PyTorch; numpy, scipy, pandas, pyarrow
and pytest held to `requirements-lock.txt`; the two FlyWire repositories; the prebuilt male files; the three official
male CNS tables; `sha256sum -c cluster/checksums.sha256`). The log ends with the installed versions and
`bootstrap finished`.

## 2. Validate (one GPU, under 2 minutes on an H200)

    bash cluster/submit.sh validate

Passes only if (a) the unit tests pass on the GPU, (b) GPU spike counts equal the NumPy reference files shipped in
`results/crossanimal/` for the pilot of all four instances, (c) two GPU runs of the same batch are identical.
The last line of `logs/validate-*.out` is `VALIDATION PASSED` or `VALIDATION FAILED`. Passed on 2026-12-01
(job 19012, `results/validate_gpu/`).

## 3. Benchmark (one GPU, under 2 minutes)

    bash cluster/submit.sh benchmark

Writes `results/benchmark_gpu.json`: instances per second by batch size, for both brains.

## 4. The male brain from the official files

    bash cluster/submit.sh malecns

Rebuilds the male connectome from the official tables and compares it, connection by connection, with the one
recovered from the third-party build (`Brain.malecns_prebuilt`). Result on 2026-12-01: **DIFFERENT** in 763 of
21,884,935 connections (`results/malecns_official/`). Since then `Brain.malecns_official` reads the official files
directly and is the source for everything reported; pass `--male-source official` to the runners, or set
`FLYALIGN_MALE_SOURCE=official` for the analysis scripts.

## 5. Production runs

    bash cluster/submit.sh mix results/crossanimal/library.json results/crossanimal_gpu     # job array, one task per (brain, side)
    bash cluster/submit.sh official check|sim|analyze|report                                # docs/analysis_plan_official_rerun.md

Output files of the GPU runner have the same names and format as the NumPy runner's, so the analysis scripts read
either. The analysis scripts find the data through environment variables read in `scripts/xa_common.py`
(`FLYALIGN_FW_DATA`, `FLYALIGN_FW_ANNOT`, `FLYALIGN_MALE`, `FLYALIGN_MALE_RAW`, `FLYALIGN_MALE_SOURCE`,
`FLYALIGN_XA_RES`); `cluster/job_official_rerun.sbatch` shows how they are set.

## 6. On another cluster

1. `sinfo -o "%P %G %l %D"`; put the partition, the account if one is required, and a GPU request that can only
   match GPUs the PyTorch wheel supports into `cluster/site.env`.
2. Decide where the environment and data go (`SCRATCH`, `VENV`, `DATA`). If that place is visible from the login
   node and the login node has Python 3.10 or newer with pip, `bash cluster/bootstrap.sh` can run there directly
   and `PYTHON` can stay empty. Otherwise keep the job route of section 1 and set `CPU_NODE` to the node that owns
   the scratch disk.
3. Run section 2 before anything else.

## What does not work here, for the record

- Running `cluster/bootstrap.sh` on the login node: no pip, Python too old, and not enough free space in home.
- `--gres=gpu:1` without a type.
- Piping a script to `ssh host 'bash -s'` with an `srun` inside it: `srun` reads the rest of the script from
  standard input unless it is given `--input=none`.
