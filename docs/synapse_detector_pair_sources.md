# Sources for a synapse-detection pair on FlyWire v783 (2026-12-02)

From a search by a research agent, which read landing pages, object metadata and the first 4 to 256 KB of each file.
Nothing was downloaded in full, nothing was signed into. I have not checked these facts myself; sizes and column
names are to be confirmed when the files are opened. No number here is a result.

## The pair

Same animal (FAFB), same segmentation and neuron IDs (v783), two synapse detectors. Both in the FlyWire Codex
storage folder `codex/data/fafb/783/` on storage.googleapis.com/flywire-data:

| file | detector | size (bytes) |
|---|---|---|
| `connections_princeton_no_threshold.csv.gz` | Yu, Bae, Matsliah et al. 2025 ("Princeton") | 275,679,780 |
| `connections_buhmann_no_threshold.csv.gz` | Buhmann et al. 2021 | 212,093,967 |

Columns in both: `pre_root_id, post_root_id, neuropil, syn_count, nt_type`. Rows are per pair and neuropil. No score
columns. Using the no-threshold files lets one rule be applied to both.

Reference for the newer detector: Yu, Bae, Matsliah et al., "New Synapse Detection in the Whole-Brain Connectome of
Drosophila", bioRxiv 10.1101/2025.07.11.664377 (CC BY). Full text not read (rate-limited).

## Open points

- **Access and terms.** The Codex download page asks for a Google sign-in and is where the citation terms are shown.
  The storage objects answer without sign-in. Whether to fetch them directly is Ethan's decision; no licence is
  stated on the files themselves.
- **Filtering inside each detector** is not documented in what was read (the Princeton table has a size, no cleft
  score). The two tables may not be filtered alike at the level of single synapses.
- **Neuron set.** Not confirmed that both tables cover the same proofread neurons; restrict both to the model's
  neurons (`Completeness_783.csv`).
- **How the model's own v783 file was built** (minimum synapse count per pair) is not stated by Shiu et al. Build
  both model inputs from the two tables with one rule; do not compare a Princeton table with the shipped file.
- Other files in the folder (thresholded versions, optic-lobe variants, the raw 2.7 GB Princeton synapse table, a
  v630 folder) are not needed. Zenodo 10676866 holds the Buhmann side with scores (CC BY 4.0) but no second detector.

## Prior use

Yad and Nabila (arXiv 2610.29205) used the Codex Princeton, unfiltered and Buhmann tables for a 433-neuron circuit,
with a minimum of 3 synapses per pair after summing neuropils. That is the only use of this pair found.
