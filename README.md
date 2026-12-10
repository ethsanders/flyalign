# flyalign

Run one whole-brain *Drosophila* model on different connectomes and measure how much, and why, the simulated
responses differ.

The model is the leaky integrate-and-fire model of Shiu et al. 2024
([paper](https://www.nature.com/articles/s41586-024-07763-9),
[reference code](https://github.com/philshiu/Drosophila_brain_model)). flyalign re-implements it as a NumPy simulator
that matches the reference Brian2 code spike for spike and a batched PyTorch simulator that matches the NumPy one, loads
FlyWire, the male CNS and BANC into one cell-type representation (the hemibrain through its study's scripts), and provides the predictors and
controls used in the accompanying paper.

**The paper.** *How much do simulated responses differ between fly connectomes, and why: one spiking model in three
connectome pairs* ([docs/manuscript.md](docs/manuscript.md); preprint link to be added). Its abstract, in short:

- Matched cell types in FlyWire and the male CNS respond differently to the same stimuli in this model; part of that
  difference comes from the male simulation sometimes switching into a second activity state (Results 1).
- A change of synapse detector on the same neurons produces part of the difference once weights are calibrated, and a
  difference the size of the one between connectomes when they are not. The larger share is in how strong shared
  connections are; which connections exist produces about half on its own (Results 5).
- A threshold-linear cell-type reduction with three fitted scalars, fitted on one connectome and run through the
  other's wiring, reproduces the other's response. Transfer is expected between connectomes that share a neuron model,
  as these do: the reduction is a surrogate of the model, not evidence about brains (Results 2).
- Its accuracy is established only within two synapses of the input (Results 4).

**What this is not.** It is not a realistic fly brain, and nothing here is a statement about real flies. None of the
nine planned tests against recorded fly activity held; across 25 auditory cell types the model ranked responses in the
opposite order to recordings, which an exploratory test found consistent with the model's inhibition by a few neurons.
A stimulation pattern chosen from the wiring difference did not reliably make one connectome respond more like the
other. The reduction did not transfer for vision, transferred only in part into BANC's brain, and
could not be tested beyond two synapses (Limits and negative results). Some analysis choices were made after results
were known; they are listed in Methods, "Deviations from the plans".

Numbers are not repeated here: they are in the paper, each checked against a result file, and on the project's
website, which is generated from the same result files (`site/`).

## Install and try it (CPU, no download, about a minute)

```bash
pip install -e ".[test]"                 # add ,gpu for PyTorch; ,reference for Brian2
pytest -q                                # library tests on tiny synthetic connectomes
flyalign predict --source synthetic:a --target synthetic:b --stimulus S2@80 --evaluate
```

[docs/tutorial.md](docs/tutorial.md) walks through the same steps on real connectomes.

## Commands

| Command | What it answers |
|---|---|
| `flyalign predict --source A --target B --stimulus TYPE[@HZ]` | If this stimulus is given to the other connectome, which cell types respond differently, and by how much? Fits the threshold-linear cell-type reduction (threshold, slope, input gain) on simulations of the source only, then runs it through the target's wiring. |
| `flyalign check-sides A B` | Cell types whose left and right labels match between two connectomes only when exchanged. |
| `flyalign match A B` | A confidence grade for each cell-type match (neuron counts, input pattern, side ambiguity). |
| `flyalign calibrate TARGET REF` | The weight scale that equalises typical input per neuron. |
| `flyalign detector REF ALT [--other X]` | Does a change of synapse detector make the model respond as differently as a different connectome? |
| `flyalign channels SPEC` | The sensory channels (cell types with at least five neurons per side) of a connectome. |
| `flyalign download flywire783\|malecns1.0 --dest DIR` | Fetches the public files from pinned commits and checks their SHA-256. |
| `flyalign validate [--device cuda]` | Checks the PyTorch simulator against the NumPy reference, spike for spike. |

`SPEC` is `flywire783:<folder>`, `malecns1.0:<folder>`, `tables:<folder>` or `synthetic:a|b|detector`
(`flyalign.datasets.load_brain`). `flyalign <command> --help` gives every option.

## In Python

| Module | Contents |
|---|---|
| `flyalign.brains` | `Brain`: one connectome as neurons, cell types, sides and weights, with constructors for FlyWire, the male CNS and BANC |
| `flyalign.datasets` | public file sources, checksums and licences, the downloader, and `load_brain` for the `SPEC` strings above |
| `flyalign.sim`, `flyalign.sim_torch` | the NumPy reference simulators and the batched PyTorch simulator |
| `flyalign.predict` | `Transfer`, the cell-type reduction: `Transfer.fit` on the source, prediction on the target |
| `flyalign.translate` | the learned maps and the wiring-informed predictor (W-diff) |
| `flyalign.qc` | side checks, match confidence, calibration, synapse-detector comparison |
| `flyalign.metrics` | the pattern correlation and its conventions |

Each module's docstring states its conventions; the tests in `tests/` show each in use.

## The research record

Every analysis followed a plan committed before its data were simulated or compared.
[docs/README.md](docs/README.md) indexes every document: each plan with its results and whether it was frozen before
them (checked from git history), the exploratory and diagnostic analyses, and the internal reviews (by an AI reviewer
given the code without the authors' conclusions; not journal peer review). Result files are in `results/`; large
arrays are not included and the scripts named in each results document regenerate them.

`tools/prereg-kit/` is a separate, dependency-free package for any field: it checks from git history that each
analysis plan was committed before the first results citing it, and that every number in a manuscript occurs in a
reference or result file. See its README.

`.github/workflows/ci.yml` runs the tests, the prereg-kit tests, and a check that the website's data and the
documents index regenerate unchanged from the committed files.

## Layout

```
src/flyalign/     the library
scripts/          one script per analysis step; each results document names the scripts that wrote it
results/          result files (JSON, small tables) cited by the paper
docs/             the paper, analysis plans, results, index (docs/README.md)
site/             the website; site/build/ regenerates site/data/ from results/
tools/prereg-kit/ plan-before-results and number checks, usable on other projects
cluster/          Slurm setup used for the GPU runs
tests/            library tests, including spike-for-spike checks against Brian2 when it is installed
```

## Data and licences

- Code and text of this repository: MIT (`LICENSE`).
- No connectome data are included or redistributed; `flyalign download` fetches them. FlyWire: CC BY-NC 4.0. Male
  CNS v1.0: CC BY 4.0. BANC, the hemibrain and the FlyWire annotations: see each release's terms. The Shiu et al. model
  code: MIT. Exact sources, commits and dates are in the paper's "Data and code availability".
- The website includes a rounded sample of cell-body positions from FlyWire (CC BY-NC 4.0) and the male CNS (CC BY
  4.0) to draw the 3D view.
- Recordings used for the tests against recorded activity (Baker et al. 2022; Pacheco et al. 2021; Churgin et al.
  2025) are not redistributed; only derived per-class statistics are.

## Citing

Cite the paper (preprint to be added), this software (`CITATION.cff`), the Shiu et al. model, and every connectome
dataset you use:

- Shiu, P. K., Sterne, G. R., Spiller, N., et al. A *Drosophila* computational brain model reveals sensorimotor
  processing. *Nature* **634**, 210–219 (2024). doi:10.1038/s41586-024-07763-9
- The connectome papers are listed in the paper's references.

The project's earlier working README (Phase 0 reproduction commands and the first hemisphere studies) is in the git
history; the scripts it named are still in `scripts/`.
