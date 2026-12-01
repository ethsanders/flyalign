# Analysis plan: trying to break the wiring-informed translation result (frozen before running)

Written 2026-12-01, sitting 4, committed before any of the analyses below. Result under attack
(`docs/wiring_results.md`): on unknown-channel mixtures, W-diff reaches 0.905 (left to right) and 0.895
(right to left) against 0.750 and 0.769 for anatomical matching. Metric, units, splits and the W-diff
predictor are unchanged from `docs/analysis_plan_wiring.md`; W-diff is the only wiring predictor carried
forward, with its hyper-parameters re-selected on training mixtures in every variant.

## S1. Corrected transmitter signs

The 360 mixtures are re-simulated on both sides on FlyWire v783 with literature-corrected signs
(`Connectome.with_signs(Annotations.literature_sign())`, 2,890 neurons flipped), and the group wiring
matrix used by the predictor is built from the same corrected signs. Ignition guard as before; ignited
mixtures are excluded and counted. Everything else is rerun unchanged: rung 0, rung 2, rung 3, W-diff.

The result counts as surviving if W-diff beats rung 0 on unknown channels in both directions (paired
Wilcoxon p < 0.01) and its median stays above the learned ridge map's.

## S2. Is it only an input-population-size correction?

Left and right differ in how many sensory neurons a channel has (for example 20 against 12 sugar neurons).
For each sensory group p let s_p = (total output synapses of p on the target side) / (the same on the
source side). Two modified target wirings, as-released signs, existing simulations:

- size-only: the source wiring with each sensory row multiplied by s_p. It knows how much stronger or
  weaker each channel's total input is on the other side, and nothing about where it goes.
- pattern-only: the target wiring with each sensory row divided by s_p. It keeps every difference in
  where synapses go, with each channel's total input equalised.

Reported next to rung 0 and the full W-diff. Readings fixed in advance: if size-only recovers most of the
gain (more than two thirds of the distance from rung 0 to full W-diff, in both directions), the headline
is restated as an input-size correction. If pattern-only recovers most of it, the gain comes from
differences in connectivity pattern. Anything in between is reported as mixed.

## S3. Single-channel versus multi-channel mixtures

Unknown-channel mixtures are split into k = 1 and k >= 2 channels. For k = 1 a gain applied to the whole
channel cannot change a correlation across units, so any improvement there must be unit-specific.
Reported: medians of rung 0 and W-diff and the paired comparison, per subset and direction.

## Expectations stated in advance

- S1: survives, with a somewhat smaller margin.
- S2: mixed, with size-only explaining a substantial minority of the gain.
- S3: the gain is larger for k >= 2 than for k = 1, and still positive for k = 1.

## Stimulation rung

Only if time remains after S1 to S3, under its own plan file committed before it runs.
