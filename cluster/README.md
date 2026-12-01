# Running flyalign on a Slurm cluster with GPUs

Everything here was written and checked on a CPU-only machine. The PyTorch backend reproduces the NumPy reference
spike for spike there (tests/test_sim_torch.py, and four whole-brain FlyWire runs via `gpu_run.py --check`).
**It has never run on a GPU.** The first job to submit is the validation job; nothing else should be trusted before
it passes on the actual hardware.

Nothing below runs on the login node except `git`, `pip` and `sbatch`.

## 1. One-time setup (login node)

    git clone <this repo> flyalign && cd flyalign          # or copy the tarball
    bash cluster/bootstrap.sh                              # venv, PyTorch, data downloads, checksums
    sinfo -o "%P %G %l %D"                                 # find a GPU partition; put it in cluster/site.env

`cluster/site.env` holds the site-specific settings (partition, account, GPU request). Edit it once.

## 2. Validate (one GPU, about 15 minutes)

    bash cluster/submit.sh validate

Passes only if (a) the unit tests pass on the GPU, (b) GPU spike counts equal the NumPy reference files shipped in
`results/crossanimal/` for the pilot of all four instances, (c) two GPU runs of the same batch are identical.
Read `logs/validate-*.out`; the last line is `VALIDATION PASSED` or `VALIDATION FAILED`.

## 3. Benchmark (one GPU, about 20 minutes)

    bash cluster/submit.sh benchmark

Writes `results/benchmark_gpu.json`: instances per second by batch size, for both brains. This is the number that
decides how large the next experiments can be. No speed-up is claimed until this exists.

## 4. Production runs

    bash cluster/submit.sh mix results/crossanimal/library.json results/crossanimal_gpu

Job array, one task per (brain, side). Output files have the same names and format as the NumPy runner's, so the
analysis scripts read either.

## 5. Rebuild the male brain from the official files

`bootstrap.sh` downloads the three official male CNS tables (the build machine could not reach them). Then

    python cluster/malecns_from_official.py --raw data/malecns_raw --prebuilt data/malecns_prebuilt

rebuilds the male connectome from them and compares it, connection by connection, with the one used so far
(recovered from a third-party build). Any difference is printed and must be reported in the paper's methods.
This script has not been run against the real files yet.
