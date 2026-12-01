# Phase 0 report: reference reproduction and backend decision

Date: 2026-12-01 · Reference: `philshiu/Drosophila_brain_model` @ 91bdd1e (MIT) · Connectome: FlyWire v630
(127,400 neurons, 14,687,178 connections, 52,793,639 synapses)

All numbers below are regenerated from raw outputs by the scripts named next to them. The generated
tables are in `results/phase0/tables.md`; this file is the narrative around them.

## Summary

- **Reproduction.** Sugar GRN activation drives MN9 at 68.0 Hz (100 Hz drive) and 93.2 Hz (200 Hz drive)
  in flyalign; the spike files shipped by the authors give 67.0 and 93.3 Hz (Welch p = 0.51 and 0.92).
  Bitter co-activation suppresses sugar-evoked MN9 firing from 93 Hz to 10 Hz, monotonically.
- **Validation.** Driven by the same input raster, flyalign and the reference Brian2 model emit identical
  spikes on the whole brain: 13,975 of 13,975 (150 Hz sugar) and 10,091 of 10,091 (a 100 Hz trial that
  contains a rare cascade). Four dense random networks match as well and run in CI.
- **Speed** (2 CPU cores, 7 GB, no GPU; 1 s of model time): Brian2 8.4 s per brain with a warm compile
  cache; flyalign 1.2 s per brain at batch 30.
- **Design consequence.** The model is deterministic given its input raster. "Individuals" must be
  defined explicitly: independent input realisations, perturbed wiring, or different connectomes.
- **Decision.** flyalign's NumPy/SciPy simulator is the primary backend; Brian2 stays as the test oracle
  (`docs/ADR-0001-backend.md`).

## What was run

| Step | Script | Output |
|---|---|---|
| Unmodified reference, fixed seeds, 30 trials at 100 Hz, 200 Hz, 200 Hz + 100 Hz bitter; 60 more at 100 Hz | `scripts/ref_run.py` | `results/phase0/reference/*.parquet` |
| Reference with a pre-drawn input raster | `scripts/ref_det.py` | `results/phase0/validation/det_*.parquet` |
| Spike-for-spike comparison | `scripts/validate_vs_brian.py` | `results/phase0/validation/val*.json` |
| 35 flyalign conditions, 30 trials each (60 for the replication) | `scripts/phase0_run.py` | `results/phase0/raw/*.npz` |
| All tables and tests | `scripts/phase0_analyze.py` | `results/phase0/tables.{json,md}` |
| Input statistics and cascade counts | `scripts/check_input_statistics.py` | `results/phase0/input_statistics.json` |
| Wall-clock benchmark | `scripts/benchmark.py` | `results/phase0/benchmark.json` |
| Eight perturbed brains, shared input (smoke test) | `examples/run_eight_brains.py` | `results/phase1_preview/` |

## Statistical comparison

Three sources are compared at the two rates for which the authors ship raw spikes: their files, our
re-run of their code under Brian2 2.11, and flyalign. Per-neuron mean rates correlate at r >= 0.9995
between any two sources. Per-neuron tests are not independent (downstream neurons share each trial's
input fluctuation), so the population-level test is a permutation test over trials.

Three of 24 tests fall below 0.05, all involving the first 30 Brian2 re-run trials at 100 Hz, which were
about 2% busier than both other sources (none survives Bonferroni). The comparison was repeated on fresh
seeds with 60 trials per simulator: 9,680 vs 9,682 spikes per trial (p = 0.98), MN9 67.95 vs 67.58 Hz
(p = 0.68). We read the first result as chance. That same Brian2 batch has an unexplained low Fano
factor of its input counts (0.79, against 0.91 to 1.01 in the other seven data sets).

## Findings that shape later phases

1. **No intrinsic noise.** All randomness is the Poisson input. Same wiring + same input raster = same spikes.
2. **Narrow stimuli touch little of the brain.** Under 150 Hz sugar drive 11,178 neurons (8.8%) ever receive
   a synaptic event and about 400 spike.
3. **Refractory neurons discard input**, including stimulation; nothing is queued for 2.2 ms after a spike.
4. **Driven neurons are relays** (68.75 mV per event, refractory period 0). An event landing on a spike step
   is lost: 100 Hz drive gives 99.0 Hz, 200 Hz gives 196.8 Hz.
5. **Rare cascades exist.** In 1 of 60 replication trials a neuron with 2,597 output partners
   (FlyWire 720575940626872932) fired once and 23 otherwise silent neurons fired once. Brian2 reproduces
   that trial spike for spike. The authors' 100 Hz file contains a smaller one (7 neurons).
6. **float32 is not spike-faithful**: 4,089 of 13,975 spikes at the exact step on the validation raster;
   totals over 30 trials within 0.14%, per-neuron rate correlation 0.995.
7. **Reference housekeeping.** The shipped `sugarR.parquet` is a 200 Hz run (code default is 150 Hz);
   `silence()` zeroes outgoing synapses only; Brian2 recompiles per trial index (44 to 104 s cold,
   7 to 9 s warm); two whole-brain Brian2 processes do not fit in 7 GB.

## Limits

- Two paper results reproduced (sugar to MN9 with dose response and silencing; bitter suppression). Water,
  Ir94e, the shuffled-weight control and antennal grooming were not run.
- Comparisons use the five spike files shipped in the reference repository and statements in the paper's
  text, not the paper's archived raw outputs or figure values.
- Brian2 2.11 / Python 3.13 was used instead of the pinned Brian2 2.5.1 / Python 3.10.
- Only FlyWire v630 was simulated. MaleCNS was not touched.
- Spike-exactness was shown for two whole-brain rasters and four small networks.
- No GPU measurements; no third-party implementation was installed or run.
- The eight-brain run (mean pairwise correlation 0.85 in 50 ms bins, 344 neurons, 5% synapse loss) has no
  noise ceiling yet and should not be interpreted.
- FlyWire data licence terms were not reviewed in detail; no connectome files are redistributed here.

## Sources

- Shiu et al. 2024, Nature 634:210-219, https://pmc.ncbi.nlm.nih.gov/articles/PMC11446845/ (first 100,000
  characters of the page were read; the data-availability section was not)
- https://github.com/philshiu/Drosophila_brain_model
- https://github.com/eonsystemspbc/fly-brain (README)
- https://raw.githubusercontent.com/dsbaha/flybrain/HEAD/README.md
- Wang et al. 2025, https://arxiv.org/abs/2508.16792 (abstract and search excerpt only)
