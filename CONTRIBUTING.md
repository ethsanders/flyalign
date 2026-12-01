# Contributing

1. `pip install -e ".[test,reference]"` and run `pytest -q` before and after your change.
2. Any change to simulator dynamics, or any new backend, must keep
   `tests/test_sim.py::test_spike_exact_vs_brian` passing in float64 and must be re-checked on the whole
   brain with `scripts/validate_vs_brian.py`. Approximate modes (float32, larger dt) must report
   rate-level agreement next to the seed-to-seed noise floor.
3. Results go in with the script that produces them and the raw outputs (or their SHA-256) they were
   computed from. Negative results are documented the same way as positive ones.
4. Record seeds, parameters and connectome checksums through `SpikeRecord` metadata; do not write
   ad-hoc output formats.
