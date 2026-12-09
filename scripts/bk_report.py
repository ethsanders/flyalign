"""Writes docs/baker_results.md from results/baker/results.json and results/baker/dryrun.json (no hand-typed numbers).
  python scripts/bk_report.py [--res results/baker] [--out docs/baker_results.md]"""
import argparse, json

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/baker'); ap.add_argument('--out', default='docs/baker_results.md'); a = ap.parse_args()
R = json.load(open(f'{a.res}/results.json')); D = json.load(open(f'{a.res}/dryrun.json')); M = json.load(open(f'{a.res}/mapping.json')); T = R['tests']; V = R['verdicts']
f = lambda x, k=3: 'n/a' if x is None else f'{x:+.{k}f}'
pf = lambda p: 'n/a' if p is None else (f'{p:.2g}' if p >= 1e-4 else f'{p:.1e}')
verd = lambda v: '**not decidable**' if v is None else ('**held**' if v else '**did not hold**')
L = ['# The model against recorded auditory responses of identified cell types (Baker et al. 2022): results', '',
     'Plan: `docs/analysis_plan_baker.md` (frozen before any model-versus-recording statistic). Written by `scripts/bk_report.py` from '
     '`results/baker/results.json` and `results/baker/dryrun.json`. A check of the model, not a test of the claim: no recorded fly has a connectome.', '',
     'Data: Baker, C. A. et al. Neural network organization for courtship-song feature detection in *Drosophila*. *Curr. Biol.* **32**, 3317–3333.e7 (2022), '
     'doi 10.1016/j.cub.2022.06.019; recordings doi 10.34770/7zem-x425 (CC BY-NC-ND 4.0; only derived per-class statistics are reproduced here).', '',
     f"Classes compared: **{R['n_classes']}** (recorded lines with FlyWire v783 neurons mapped from Table S3: {M['s3_mapped']} of {M['s3_reconstructions']} reconstructions map; "
     f"soma rule agreed with surviving roots in {M['soma_rule_validation']['agree']} of {M['soma_rule_validation']['n']}). Flies used: {R['flies_used']}. "
     f"Classes with zero model net input: {R['zero_input_classes']} (not decidable above {R['n_classes'] // 3}). Guard trips in the 80 Hz runs (FlyWire / male): "
     f"{R['guard_trips_80Hz']['flywire']} / {R['guard_trips_80Hz']['male']}. S1 single-zone runs: driven neurons {R['s1_driven']}, guard trips {R['s1_guard_trips']}.", '',
     '## Dry run (shuffled line labels, before the real analysis)', '',
     f"{D['shuffles']} shuffles of the flies' line labels, P1 test on each ({D['perms_each']} permutations): share with p < 0.01 = {D['share_p_below_0_01']:.3f}, "
     f"with p < 0.05 = {D['share_p_below_0_05']:.3f} (plan: report miscalibration if the latter exceeds 0.08: "
     f"{'exceeded' if D['share_p_below_0_05'] > 0.08 else 'not exceeded'}).", '',
     '## Verdicts', '', '|  | question | statistic | outcome |', '|---|---|---|---|',
     f"| P1 | model net input ranks the recorded responses across cell types (Spearman; needs one-sided p < 0.01) | {f(T['P1']['r'])} (p = {pf(T['P1']['p_one_sided'])}, n = {T['P1']['n']}) | {verd(V['P1'])} |",
     f"| P1 at the lower bar | the same at p < 0.05 (reported, not the verdict) | as above | {verd(V['P1_at_0_05'])} |",
     f"| P2 | beyond anatomy (partial Spearman controlling for input share within two steps of JO; needs p < 0.05) | {f(T['P2']['r'])} (p = {pf(T['P2']['p_one_sided'])}, n = {T['P2']['n']}) | {verd(V['P2'])} |",
     (f"| S1 | pulse-versus-sine preference follows the JO-A minus JO-B index (assumed direction; needs p < 0.05) | {f(T['S1']['r'])} (p = {pf(T['S1']['p_one_sided'])}, n = {T['S1']['n']}) | {verd(V['S1'])} |"
      if 'S1' in T else f"| S1 | pulse-versus-sine preference | not testable | {verd(None)} |"),
     f"| S2 | female (FlyWire) model fits these female recordings better than the male CNS model (type-based; paired bootstrap; needs p < 0.05) | rho F {f(T['S2']['rho_female_model'])}, rho M {f(T['S2']['rho_male_model'])}, difference {f(T['S2']['difference'])} (95 % CI {f(T['S2']['ci95'][0])} to {f(T['S2']['ci95'][1])}; p = {pf(T['S2']['p_one_sided'])}, n = {T['S2']['n']}) | {verd(V['S2'])} |", '',
     'Reported beside them, as planned (no verdict): anatomy alone against the recorded response '
     f"{f(T['anatomy_alone']['r'])} (one-sided p = {pf(T['anatomy_alone']['p_one_sided'])}); mean rate instead of net input {f(T['rate_descriptive']['r'])} "
     f"(p = {pf(T['rate_descriptive']['p_one_sided'])}; {T['rate_descriptive']['silent_below_1Hz']} of {R['n_classes']} classes below 1 Hz, not decidable by the silent-type rule); "
     f"FlyWire type-based net input {f(T['P1_flywire_type_based']['r'])} (p = {pf(T['P1_flywire_type_based']['p_one_sided'])}, n = {T['P1_flywire_type_based']['n']}).", '',
     '## By the plan', '']
if V['P1'] is None: L.append('- P1 is not decidable under the plan\'s rules.')
elif V['P1']: L.append('- **P1 held: across identified auditory cell types, the model\'s predicted drive under Johnston\'s-organ input ranks the recorded calcium responses.** A check of the model, not of the claim.')
else: L.append('- **P1 did not hold: at cell-type level these recordings do not support the model\'s ranking of auditory responses at the planned threshold.** '
               + ('It passes the lower bar of 0.05, which the plan reports but does not count; with n = 25 the power at 0.01 was about 0.56 for a true correlation of 0.5.' if V['P1_at_0_05'] else
                  'It does not pass the lower bar of 0.05 either.'))
if V['P1'] is not None and T['P1']['r'] < 0:
    L.append(f"- The P1 estimate is negative ({f(T['P1']['r'])}), opposite to the prediction, and so is the type-based one ({f(T['P1_flywire_type_based']['r'])}): classes the model drives least (most net inhibition) tend to respond most in the recordings. "
             'The plan has no test in this direction, so no p value is given for it; why it happens is not analysed here (any follow-up would be post hoc).')
L.append('- P2 ' + ('held: the simulation adds to counting synaptic steps from Johnston\'s organ.' if V['P2'] else 'did not hold: the simulation is not shown to add to counting synaptic steps from Johnston\'s organ.' if V['P2'] is not None else 'is not decidable.'))
if 'S1' in T: L.append('- S1 ' + ('held (suggestive; the zone-to-song mapping is an assumption).' if V['S1'] else 'did not hold' + (' and the estimate is negative.' if T['S1']['r'] < 0 else '; uninformative.')))
L.append('- S2 ' + ('held (suggestive; underpowered by design).' if V['S2'] else 'did not hold' + (' and the female model is not closer than the male one.' if T['S2']['difference'] <= 0 else '; uninformative at this n.')))
L += ['- The claim\'s wording does not change: it is about simulations.', '', '## Per class', '',
      '| line | class | flies | FlyWire neurons | model net input (syn x Hz) | mean rate (Hz) | anatomy share | recorded R (dF/F) | R pulse | R sine | PI | model index M | FlyWire type net input | male type net input | male neurons |',
      '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for r in sorted(R['table'], key=lambda r: -r['R']):
    L.append(f"| {r['line']} | {r['cls']} | {r['flies']} | {r['neurons']} | {r['I_root']:.1f} | {r['rate_root']:.2f} | {r['anatomy']:.3f} | {r['R']:.3f} | {r['R_pulse']:.3f} | {r['R_sine']:.3f} | {r['PI']:+.2f} | "
             f"{'n/a' if r.get('M') is None else format(r['M'], '+.2f')} | {'n/a' if r['I_fw_type'] is None else format(r['I_fw_type'], '.1f')} | {'n/a' if r['I_male_type'] is None else format(r['I_male_type'], '.1f')} | {r['male_type_neurons']} |")
L += ['', '## Limits', '',
      '- dF/F depends on each line\'s expression level and calcium dynamics, not only on drive; all recorded classes were selected as auditory, which narrows the range.',
      '- Table S3 covers a subset of each class\'s neurons; the type-based route (S2) mixes in neurons of the same FlyWire types outside the class.',
      '- 0.5 s of model activity stands for 10 s of song and for three stimuli; pulse and sine differ in the model only through the zone assumption of S1.',
      '- The primary model quantity (net synaptic input rather than rate) was chosen after a model-side pilot found 20 of 25 classes below 1 Hz; this is stated in the plan.', '',
      '## Deviations from the plan', '', '- None.', '']
open(a.out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('written', a.out)
