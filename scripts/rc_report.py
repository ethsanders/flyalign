"""Results document for docs/analysis_plan_recon.md.  Reads results/recon/results.json only; writes docs/recon_results.md."""
import json
from pathlib import Path

R = json.load(open('results/recon/results.json')); S = R['sides']
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
cell = lambda e: 'n/a' if e['median'] is None else f"{e['median']:+.3f} (p = {fp(e['wilcoxon_p'])}; {e['n_better']} / {e['n_worse']} of {e['n_sets']})"
L = ['# A reconstruction-only pair (FlyWire v630 against v783): results\n',
     'Plan: `docs/analysis_plan_recon.md` (frozen before the v630 simulation). Written by `scripts/rc_report.py` from `results/recon/results.json`. The v783 and male simulations are those of the official rerun.\n',
     f"Neurons: v630 {R['neurons']['v630']:,}, v783 {R['neurons']['v783']:,}, {R['neurons']['shared_ids']:,} IDs in both. Eligible cell types: {R['n_types_eligible_with_v630']:,} "
     f"(of {R['n_types_eligible_official']:,} in the official analysis; the rest have no typed readout neuron on both sides in v630).\n",
     f"**R1 (the two proofreading states differ less in simulated activity than the two connectomes do): {'held' if R['R1_holds'] else 'DID NOT HOLD'}.**\n",
     table(['side', 'units', 'stimuli (channel sets)', 'v783 trial against trial', '**v630 against v783**', 'the same, neurons with the same ID only', '**male against v783**', 'v630 minus male, over channel sets', 'share of the shortfall (R2)', 'relative to the ceiling'],
           [[x['side'], x['n_units'], f"{x['n_stimuli']} ({x['n_channel_sets']})", f3(x['medians']['ceiling']), f"**{f3(x['medians']['recon'])}**", f3(x['medians']['recon_matched']), f"**{f3(x['medians']['animal'])}**",
             cell(x['R1_recon_minus_animal']), f3(x['R2_share_of_shortfall']['median']), f3(x['R2_share_of_shortfall']['median_relative_to_ceiling'])] for x in S]) + '\n',
     'All values are pattern correlations without any correction (r0), predicting v783; medians over stimuli. "Share of the shortfall" is (1 - recon) / (1 - animal), median over stimuli.\n',
     'Other direction (predicting v630 or the male brain from v783): ' + '; '.join(f"{x['side']}: v630 {f3(x['medians']['recon_reverse'])}, male {f3(x['medians']['animal_reverse'])}, difference {cell(x['R1_reverse_recon_minus_animal'])}" for x in S) + '.\n',
     'R3 (no prediction), the wiring correction from v630 to v783 against no correction: ' + '; '.join(f"{x['side']}: W-diff {f3(x['medians']['W_diff'])}, difference {cell(x['R3_W_diff_minus_r0'])}" for x in S)
     + '. The v630 group wiring leaves out the neurons that have no cell type there, so this is not a fair use of the correction.\n',
     'Stimuli: ' + '; '.join(f"{x['side']}: {x['not_run_in_v630']} not run in v630 (they contain LB1c), guard tripped in v630 {x['tripped_guard']['v630']}, v783 {x['tripped_guard']['v783']}, male {x['tripped_guard']['male']}" for x in S) + '.\n',
     '## By the plan\n',
     ('- R1 held: differences between two proofreading states of one brain change simulated activity less than the difference between the two connectomes does. Proofreading stage is removed as an explanation; synapse detection and imaging are not.'
      if R['R1_holds'] else '- **R1 did not hold: proofreading differences alone are as large as the difference between the two connectomes in this model. The claim can speak only of connectome datasets.**'),
     '- The documents keep saying "connectomes" or "connectome datasets", not "animals", until a pair that isolates synapse detection has been run.\n',
     '## Limits\n', '- Same synapse detection in both versions; this bounds proofreading only.',
     '- 21,180 v630 neurons have no cell type here because annotations exist for v783 IDs only; a v630 group is the mean over the neurons that kept their ID. That counts against R1.',
     '- Touch and taste stimuli, the same library as the official rerun.', '\n## Deviations from the plan\n', '- None.']
Path('docs/recon_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('R1 holds:', R['R1_holds'], '|', [(x['side'], x['medians']) for x in S])
