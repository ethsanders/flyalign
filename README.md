# flyalign

Tools for comparing simulated fly brains: one whole-brain *Drosophila* model, the leaky integrate-and-fire model of
Shiu et al. 2024 ([paper](https://www.nature.com/articles/s41586-024-07763-9),
[reference code](https://github.com/philshiu/Drosophila_brain_model)), run on several connectomes (FlyWire, the male
CNS, BANC, the hemibrain). The accompanying study asks how much the simulated responses differ between connectomes, and
why.

**What this is not.** It is not a realistic fly brain. All activity is simulated with one model; the cell-type
reduction in `flyalign predict` describes that model, not brains. None of the study's planned tests against recorded
fly activity held, and for auditory cell types the model ranked responses in the opposite order to recordings. The
reduction did not carry over to vision, carried over only in part into BANC's brain (whose simulation switches into a
second activity state), and its accuracy beyond two synapses from the stimulus could not be tested. Every planned test
and its verdict is listed on the site (`site/data/verdicts.json`, generated from the result files).

## Install and try it (CPU, no download, about a minute)

```bash
pip install -e ".[test]"                 # add ,gpu for PyTorch; ,reference for Brian2
pytest -q                                # library tests on tiny synthetic connectomes
flyalign predict --source synthetic:a --target synthetic:b --stimulus S2@80 --evaluate
```

A walk-through is in [docs/tutorial.md](docs/tutorial.md).

## What is in the package

| Command | What it answers |
|---|---|
| `flyalign predict --source A --target B --stimulus TYPE[@HZ]` | If this stimulus is moved to the other connectome, which cell types respond differently, and by how much? Fits a cell-type threshold-linear reduction (threshold, slope and input gain) on simulations of the source, predicts both connectomes from their cell-type wiring. `--evaluate` simulates both and scores the prediction. |
| `flyalign validate [--device cuda]` | Checks the PyTorch simulator (`flyalign.sim_torch`) against the NumPy reference spike for spike. |
| `flyalign check-sides A B` | Cell types whose left/right labels match between two connectomes only when exchanged. |
| `flyalign match A B` | A confidence grade for each cell-type match (neuron counts, input pattern, side ambiguity). |
| `flyalign calibrate TARGET REF` | The weight scale that equalises typical input per neuron. |
| `flyalign detector REF ALT [--other X]` | Does a change of synapse detector make the model respond as differently as a different connectome? |
| `flyalign download flywire783\|malecns1.0 --dest DIR` | Fetches the public files from pinned commits and checks their SHA-256. |

The NumPy simulator (`CompactLIF`, `BatchedLIF`) reproduces the reference Brian2 code spike for spike given the same
input (tests in `tests/`, run when Brian2 is installed). The PyTorch simulator runs many instances in one batch on a
CPU or GPU; its "integer" delivery mode gives identical spikes from run to run and device to device.

`tools/prereg-kit/` is a separate, dependency-free package for any field: it checks from git history that each
analysis plan was frozen before the first results citing it, and that every number in a manuscript occurs in a
reference or result file. See its README.

## Related implementations

This is not the first port of the Shiu et al. model beyond the authors' Brian2 code. Known to us (from
`docs/related_work.md`; read from each project's README or abstract, not re-run here):

- Eon Systems, [fly-brain](https://github.com/eonsystemspbc/fly-brain): the model on FlyWire v783 across Brian2,
  Brian2CUDA, PyTorch, NEST GPU and GeNN, with Brian2 on CPU as reference.
- Ye 2026, arXiv 2610.38118: the male CNS as an LIF network on one FPGA.
- Asis 2026, arXiv 2611.09930: a whole-brain FlyWire LIF model with plastic Kenyon-cell output synapses.

What `flyalign.sim_torch` adds is narrower: many brains with different weights in one batched run, a runaway-activity
guard, a deterministic integer delivery mode, and a spike-for-spike test against a reference that is itself tested
against Brian2. Corrections to this list are welcome.

## Data and licences

Connectome data are not included or redistributed; `flyalign download` fetches them. FlyWire data: CC BY-NC 4.0.
Male CNS: CC BY 4.0. Shiu et al. model code: MIT. Cite the datasets' papers in any use. The licence of this
repository's code and text is in `LICENSE`.

## Research record

The rest of this file is the project's working README, kept as written. Every analysis followed a plan committed
before it ran (`docs/analysis_plan*.md`, table in `docs/preregistration_table.md`); results are in `docs/*_results.md`
and `results/`. Large arrays are not part of the public export; the scripts regenerate them.

---


An open testbed for cross-individual activity alignment and virtual stimulation on a whole-brain
*Drosophila* connectome model.

The neuron and synapse model is the leaky integrate-and-fire model of Shiu et al. 2024
([paper](https://www.nature.com/articles/s41586-024-07763-9),
[reference code](https://github.com/philshiu/Drosophila_brain_model)). This package re-implements it
as a batched NumPy/SciPy simulator that produces **the same spikes as the reference Brian2 code,
step for step, when given the same input**, and adds what the reference does not have: many brains
in one run, time-varying shared stimuli, per-brain wiring perturbations, a stepping API with
stimulation hooks, and checksummed outputs.

Status (2026-12-01): Phase 0 (reproduction, backend decision) is complete; the Phase 1 core exists and is tested.
The study now uses real wiring instances as individuals (left vs right hemisphere of FlyWire v783 first);
see `docs/study_design.md` for the design and the first results. Phases 2–4 are interface stubs.

## Quick start

```bash
git clone --depth 1 https://github.com/philshiu/Drosophila_brain_model ref   # data + reference code (MIT)
pip install -e ".[test]"            # add ",reference" to also install Brian2 for the validation tests
pytest -q                           # 15 tests; the Brian2 comparisons are skipped if Brian2 is absent
python examples/run_eight_brains.py --data ref
```

```python
from flyalign import Connectome, CompactLIF, LIFParams, Stimulus, Channel, SpikeRecord
from flyalign.populations import POPULATIONS

p = LIFParams()
con = Connectome.from_shiu_files("ref/2023_03_23_completeness_630_final.csv",
                                 "ref/2023_03_23_connectivity_630_final.parquet")
stim = Stimulus([Channel("sugar", con.index_of(POPULATIONS["sugar"]), 100.0)],
                n_steps=10_000, seed=0, shared=False, n_batch=30)        # 30 independent 1 s trials
sim = CompactLIF(con.weights(p.w_syn), p, n_batch=30, no_refractory_idx=stim.driven_neurons)
rec = sim.run(10_000, stim, SpikeRecord(30, con.n, p.dt))
print(rec.counts()[:, con.index_of([720575940660219265])[0]].mean())     # MN9 rate in Hz
```

## Reproducing Phase 0

```bash
python scripts/ref_det.py --rate 150 --seed 0 --out out/det.parquet          # Brian2, fixed input raster
python scripts/validate_vs_brian.py --ref out/det.parquet --compact          # spike-for-spike comparison
python scripts/ref_run.py --rate 100 --seeds 0 1 2 3 4 5 6 7 8 9 --out results/phase0/reference/ref_sugar100.parquet
python scripts/phase0_run.py                                                 # 35 conditions, 30 trials each
python scripts/phase0_analyze.py                                             # -> results/phase0/tables.{json,md}
python scripts/check_input_statistics.py                                     # input statistics, cascade counts
python scripts/benchmark.py                                                  # -> results/phase0/benchmark.json
```

Paths default to the layout used during development; pass `--data` to point at your clone of the
reference repository (the two `ref_*.py` scripts have the path at the top of the file). Brian2 caches
compiled code per trial index, so run `ref_run.py` in chunks of at most 10 seeds per process. Exact package versions used are in `requirements-lock.txt`.

## Hemisphere (mirror-twin) analyses

```bash
git clone --depth 1 https://github.com/flyconnectome/flywire_annotations annot    # cell types and sides (v783 IDs)
python scripts/hemisphere_structure.py     # left-vs-right wiring variability   -> results/twins/structure.json
python scripts/twin_pilot.py               # 0.2 s pilot of 110 bilateral stimuli -> results/twins/pilot.json
python scripts/twin_run.py --pilot results/twins/pilot.json --trials 4          # -> twin_counts.npz, twin_meta.json
python scripts/twin_analyze.py             # -> results/twins/twin_results.json
python scripts/ignition_sweep.py           # olfactory drive-rate sweep          -> results/twins/ignition_sweep.json
python scripts/sign_probe.py               # transmitter-sign variants vs ignition -> results/twins/sign_probe.json
# correction ladder (plan frozen in docs/analysis_plan.md; results in docs/ladder_results.md)
python scripts/mixture_run.py --side left & python scripts/mixture_run.py --side right; wait
python scripts/mixture_analyze.py          # -> results/mixtures/ladder_results.json
python scripts/mixture_exploratory.py      # exploratory stimulus-lookup baseline
# wiring-informed translation and synthetic individuals (docs/analysis_plan_wiring.md, docs/wiring_results.md)
python scripts/wiring_translation.py       # -> results/mixtures/wiring_results.json  (--control same|permuted)
python scripts/synthetic_run.py && python scripts/synthetic_analyze.py   # -> results/synthetic/
# stress tests and stimulation rung (docs/analysis_plan_stress.md, docs/analysis_plan_stim.md, docs/stress_stim_results.md)
python scripts/wiring_translation.py --variant size_only; python scripts/wiring_translation.py --variant pattern_only
python scripts/mixture_run.py --side left --signs literature --out results/mixtures_litsigns   # and --side right
python scripts/mixture_analyze.py --res results/mixtures_litsigns && python scripts/wiring_translation.py --res results/mixtures_litsigns --signs literature
for c in wiring shuffled oracle; do python scripts/stim_run.py --cond $c; done; python scripts/stim_analyze.py
```

## Layout

```
src/flyalign/   params, connectome, sim (BatchedLIF, CompactLIF), stimulus, record, metrics,
                align/ (Phase 2 interface), control/ (Phase 3 interface)
scripts/        reference runs, validation, Phase 0 simulations and analysis
tests/          unit tests incl. spike-exact comparison with Brian2 on small random networks
docs/           phase0_report.md, ADR-0001-backend.md, interfaces.md
results/        raw spike records, reference re-runs, generated tables
```

## Data and licences (as used in the study)

- Code: MIT (`LICENSE`). The project owner has approved moving to GPL if GPL-licensed simulator code is
  adopted later (see the amendment in `docs/ADR-0001-backend.md`).
- Cell-type and side annotations come from `flyconnectome/flywire_annotations` (Schlegel et al. 2024); they
  are read from a clone and not redistributed here. Check that repository for its terms.
- The reference model code and the two connectome files it ships are MIT-licensed by Shiu and Spiller.
  The connectome itself derives from FlyWire; follow the FlyWire terms and cite the FlyWire papers
  (Dorkenwald et al. 2024; Schlegel et al. 2024) and Shiu et al. 2024 in any use. This repository does
  not redistribute connectome files; it reads them from a clone of the reference repository and records
  their SHA-256 in every output.
- Male CNS v1.0 (Berg et al. 2026) is read from the official flat files (`Brain.malecns_official`); they are downloaded by
  `cluster/bootstrap.sh` and not redistributed here. Check the release for its terms and cite it in any use.

## Citing

Shiu, P. K., Sterne, G. R., Spiller, N., et al. A *Drosophila* computational brain model reveals
sensorimotor processing. *Nature* 634, 210–219 (2024).

## Two animals (added 2026-12-01)

`docs/analysis_plan_crossanimal.md` and `docs/crossanimal_results.md`: translation between FlyWire (female) and the
male CNS connectome. `src/flyalign/brains.py` holds the `Brain` abstraction both load into; `src/flyalign/translate.py`
the predictors; `scripts/xa_*.py` the study. `src/flyalign/sim_torch.py` is a PyTorch backend, spike for spike equal to
the NumPy reference on CPU and on an NVIDIA H200 (`results/validate_gpu/`, `results/gpu_check_prebuilt/`);
`cluster/README.md` says how to validate and use it under Slurm. The numbers to cite for the two-animal study are in
`docs/official_rerun_results.md` (male brain from the official files); `docs/claim.md` holds the state of the claim.
