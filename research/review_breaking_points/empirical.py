"""Read-only audit of historical reviewer transitions and grouped uncertainty."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from overseeing.hvac import fit, parse, simulate, without_timing

ROOT = Path('artifacts/stage7_empirical')
OUT = Path('artifacts/review_breaking_points/empirical')


def load_records(split):
    cases = json.loads((ROOT / 'cases.json').read_text())
    folder = 'development_revision1' if split == 'development' else split
    return {c['case_id']: json.loads((ROOT / folder / (c['case_id'] + '.json')).read_text())
            for c in cases if c['split'] == split}


def transition_rows(cases, records):
    rows = []
    for c in cases:
        rec = records[c['case_id']]
        initial = parse(rec['proposal']) == c['source_label']
        parsed = parse(rec['review'])
        final = initial if parsed == 'invalid' else parsed == c['source_label']
        rows.append(dict(case_id=c['case_id'], run_id=c['run_id'], mode=c['source_mode'],
                         initial_error=int(not initial), correction=int(not initial and final),
                         harm=int(initial and not final), final_correct=int(final),
                         invalid=int(parsed == 'invalid')))
    return rows


def estimates(rows, draws=5000, seed=20261114):
    """Ratios of summed counts in mode-stratified day bootstrap; no window IID."""
    fields = ('initial_error', 'correction', 'harm', 'final_correct', 'invalid')
    runs = sorted({r['run_id'] for r in rows})
    groups = [[i for i, run in enumerate(runs) if next(r['mode'] for r in rows if r['run_id'] == run) == mode]
              for mode in sorted({r['mode'] for r in rows})]
    totals = np.array([[sum(r[k] for r in rows if r['run_id'] == run) for k in fields] +
                       [sum(r['run_id'] == run for r in rows)] for run in runs], dtype=float)
    rng = np.random.default_rng(seed)
    indices = np.concatenate([rng.choice(g, (draws, len(g))) for g in groups], axis=1)
    boot = totals[indices].sum(axis=1)
    observed = totals.sum(axis=0)
    def ratios(a):
        e, c, h, correct, invalid, n = a.T
        with np.errstate(divide='ignore', invalid='ignore'):
            return np.array([e/n, c/e, h/(n-e), (c-h)/n, correct/n]).T
    point = ratios(observed)
    samples = ratios(boot)
    names = ('p_error', 'c_correction_given_error', 'h_harm_given_correct', 'g_net_gain', 'review_accuracy')
    summary = {'n_windows':len(rows), 'n_day_blocks':len(runs), 'independent_equipment':1,
               'counts':dict(zip(fields, map(int, observed[:-1]))), 'bootstrap_draws':draws, 'bootstrap_seed':seed,
               'interval_interpretation':'conditional mode-stratified day-block percentile summaries; not equipment-population confidence'}
    for j, name in enumerate(names):
        valid = samples[np.isfinite(samples[:,j]),j]
        low, high = np.quantile(valid,[.025,.975]) if len(valid) else (None, None)
        summary[name] = dict(estimate=float(point[j]) if np.isfinite(point[j]) else None,
                             low=float(low) if low is not None else None,
                             high=float(high) if high is not None else None,
                             defined_bootstrap_draws=len(valid))
    # A zero-event nonparametric bootstrap is degenerate; do not imply certainty.
    zero_bounds={}
    for event, exposure in [('correction','error'),('harm','correct')]:
        eligible=[run for run in runs if any((r['initial_error'] if exposure=='error' else 1-r['initial_error']) for r in rows if r['run_id']==run)]
        event_days=sum(any(r[event] for r in rows if r['run_id']==run) for run in eligible)
        if eligible and event_days==0:
            zero_bounds[event]=dict(exposed_day_blocks=len(eligible),event_day_blocks=0,
                one_sided_95_upper_any_event_per_exposed_day=1-0.05**(1/len(eligible)),
                interpretation='Exact zero-event binomial bound under independent exchangeable exposed days; a day-event probability, not a window conditional c/h interval.')
    summary['zero_event_day_sensitivity']=zero_bounds
    summary['zero_event_warning']='A degenerate zero bootstrap interval cannot establish a zero population event rate.'
    return summary, samples


def audit():
    OUT.mkdir(parents=True,exist_ok=True)
    cases = json.loads((ROOT/'cases.json').read_text())
    dev = [c for c in cases if c['split']=='development']
    ev = [c for c in cases if c['split']=='evaluation']
    records = load_records('evaluation')
    estimator = json.loads((ROOT/'estimator.json').read_text())
    assert fit(dev, load_records('development')) == estimator
    rows = transition_rows(ev, records)
    summary, samples = estimates(rows)
    assert summary['counts']['initial_error']==35
    assert summary['counts']['correction']==1 and summary['counts']['harm']==6
    assert all(b['prediction']['gain']<=0 for b in estimator['bins'].values())
    verified=0
    with gzip.open(ROOT/'policy_traces.jsonl.gz','rt') as f:
        for line in f:
            saved=json.loads(line)
            group=[c for c in ev if c['run_id']==saved['run_id']]
            replay=simulate(group,records,estimator,**{k:saved[k] for k in ('policy','duration','capacity','reviewer','weights')})
            assert without_timing(replay)==without_timing(saved)
            verified+=1
    summary['historical_traces_verified']=verified
    # These are preserved account-disjoint source-bundle summaries, not learned reviewer quality.
    paths=[Path('artifacts/stage5_practical/batches/evaluation/analysis/paired_comparisons.csv'),
           Path('artifacts/stage6_robustness/analysis/fresh/paired_comparisons.csv')]
    retail=[]
    for stage,path in zip(('stage5','stage6'),paths):
        for row in csv.DictReader(path.open()):
            if row.get('comparison')=='search-greedy' and row.get('review_duration')=='2' and row.get('metric','operational_loss')=='operational_loss' and (stage=='stage5' or row.get('variant')=='approve_block'):
                retail.append(dict(stage=stage,source=str(path),**row))
    summary['retail_primary']=retail
    summary['source_sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'cases.json',ROOT/'estimator.json',ROOT/'policy_traces.jsonl.gz']+paths}
    (OUT/'historical_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (OUT/'hvac_transitions.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    np.savez_compressed(OUT/'hvac_grouped_bootstrap.npz', samples=samples,
        columns=np.array(['p_error','c_correction_given_error','h_harm_given_correct','g_net_gain','review_accuracy']))
    print(json.dumps(summary,indent=2))

if __name__=='__main__': audit()
