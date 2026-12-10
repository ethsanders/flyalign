# Changelog

Versions of the software. The research record (plans, results, deviations) is in `docs/README.md` and the paper.

## 1.0.0 (2026-12-10, tag v1.0)

- First release, with the preprint. Its contents are those listed under 0.2.0, which was never released on its own.

## 0.2.0 (version number since 2026-12-08; not yet released)

- `flyalign predict`: the threshold-linear cell-type reduction (threshold, slope and input gain fitted on the source
  connectome's simulations only), run through the target's wiring.
- Command line: `predict`, `check-sides`, `match`, `calibrate`, `detector`, `channels`, `download`, `validate`.
- `Brain` constructors for FlyWire v783, the male CNS v1.0 official files, BANC v888, the hemibrain v1.2, and
  the nerve cords of the male CNS and BANC; synthetic test brains.
- PyTorch simulator (`flyalign.sim_torch`), checked spike for spike against the NumPy reference (`flyalign validate`),
  with a deterministic integer delivery mode and a runaway-activity guard.
- `tools/prereg-kit/`: plan-before-results and number checks for any project.
- Website (`site/`), generated from the result files.

## 0.1.0 (2026-12-01, never released)

- NumPy simulators (`CompactLIF`, `BatchedLIF`) reproducing the reference Brian2 code of Shiu et al. 2024 spike for
  spike given the same input; stimulus, recording and metric modules.
