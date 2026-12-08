# Tutorial

Fifteen minutes, on a laptop CPU. Part 1 uses tiny synthetic connectomes, so nothing is downloaded. Part 2 runs the same
commands on FlyWire and the male CNS.

## Part 1: synthetic connectomes

```bash
pip install -e ".[test]"
pytest -q
```

`synthetic:a` and `synthetic:b` are two small connectomes made by `flyalign.synthetic.make_pair`: six sensory cell
types (`S0`..`S5`) and forty interneuron types (`T00`..`T39`), on two sides, with the same cell types but different
wiring between them.

### Predict where two connectomes differ

```bash
flyalign predict --source synthetic:a --target synthetic:b --stimulus S2@80 --evaluate --out change.csv
```

What happens:

1. The source is simulated on a few stimulus channels (not `S2`) to fit a threshold and a slope: a cell type's rate is
   `slope * max(drive - theta, 0)`, where drive is its synaptic input per neuron.
2. The stimulus (`S2` at 80 Hz per neuron) is pushed through each connectome's cell-type wiring with that function.
3. `change.csv` lists every cell type and side with the predicted rate in each connectome and the difference, sorted
   by the size of the difference.
4. With `--evaluate`, both connectomes are also simulated with the full spiking model, and the printed summary scores
   three predictions of the target against that simulation: assuming matched types respond alike (`assume_alike`),
   the reduction given only the stimulus and the target wiring (`stimulus_only`), and the reduction given the source
   simulation as well (`wiring_model`). The scores are correlations over the active cell types.

Read the result as a guide to where to look, not as a measurement: it is a reduction of one model. Simulate to check.

To reuse a fitted function: `--save-transfer t.json` once, then `--transfer t.json`.

### Quality checks

```bash
flyalign check-sides synthetic:a synthetic:b      # left/right labels that match only when exchanged
flyalign match synthetic:a synthetic:b            # a confidence grade per cell-type match
flyalign calibrate synthetic:b synthetic:a        # weight scale that equalises input per neuron
flyalign detector synthetic:detector synthetic:a  # synthetic pair with only the synapse detector changed
```

The synthetic pair has no exchanged sides, so `check-sides` reports none. To see one flagged, build a pair with
`make_pair(flip_types=("T05",))` in Python and pass it to `flyalign.qc.side_label_check`.

### In Python

```python
from flyalign.synthetic import make_pair
from flyalign.predict import PairModel, parse_stimulus, predict

a, b = make_pair(seed=0)
model = PairModel(a, b)
table, summary = predict(model, parse_stimulus("S2@80"), side="left", evaluate=True)
print(table.head())
print(summary["scores_vs_simulated_target"])
```

## Part 2: FlyWire and the male CNS

```bash
flyalign download flywire783 --dest data      # about 135 MB, checked against pinned SHA-256
flyalign download malecns1.0 --dest data      # about 1.1 GB; loading it needs 16 GB RAM or more
flyalign channels flywire783:data/flywire783  # sensory channels available as stimuli
```

Licences: FlyWire data are CC BY-NC 4.0 and the male CNS is CC BY 4.0; read the terms on the source pages
(`src/flyalign/datasets.py` lists them) and cite the datasets' papers.

```bash
flyalign check-sides flywire783:data/flywire783 malecns1.0:data/malecns1.0
flyalign predict --source flywire783:data/flywire783 --target malecns1.0:data/malecns1.0 \
  --stimulus JO-EV1@60 --fix-sides --confidence --evaluate --out change.csv
```

`--fix-sides` exchanges the target's side labels for the cell types `check-sides` flags; `--confidence` adds the grade
from `match` to each row. On a CPU a full-brain `--evaluate` takes minutes per stimulus. With a GPU:

```bash
pip install -e ".[gpu]"
flyalign validate --device cuda      # must print VALIDATION PASSED before GPU results are trusted
flyalign predict ... --backend torch --device cuda
```

## What the tools cannot tell you

All activity is simulated with one model (Shiu et al. 2024). A prediction that two connectomes differ is a statement
about the model on those wiring diagrams, not about flies. In the study this package comes from, tests on a third
connectome and against recorded activity did not pass; see the limits in the README.
