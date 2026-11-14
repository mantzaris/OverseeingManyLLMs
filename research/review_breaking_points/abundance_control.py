"""Separately declared guaranteed-capacity null control, after main A/B freeze."""
import csv
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
from .core import POLICIES, simulate
from .experiments_ab import OUT, ROOT, HERE, interval, make_scenario, save, sha


def main():
    dest=OUT/'abundance_control'
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'declaration.json').exists():raise SystemExit('control already declared; saved evidence preserved')
    condition=dict(family='A_abundance',p=.4,c=.7,h=.1,slack=24.,capacity=1,burst_spacing=0.,authority=1.,n=6)
    config=dict(frozen_utc=datetime.now(timezone.utc).isoformat(),classification='secondary after main freeze',
         condition=condition,seeds=list(range(58000,58384)),
         proof='Every duration <=2 and every cutoff >=12; six jobs total <=12, so every order finishes every review timely.',
         source_sha256={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'core.py',HERE/'experiments_ab.py')},
         primary='Exact equality of loss, harm and corrections across all six review policies, with paired no-review contrast',
         bootstrap={'resamples':2000,'seed':771903})
    save(dest/'declaration.json',config)
    (dest/'declaration.sha256').write_text(sha(dest/'declaration.json')+'\n')
    rows=[]
    for seed in config['seeds']:
        public,truth,outcomes=make_scenario(condition,seed)
        for policy in POLICIES:
            rows.append(dict(seed=seed,policy=policy,**simulate(public,truth,outcomes,policy,random_seed=seed+9181)))
    with gzip.open(str(dest/'raw.csv.gz'),'wt') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    groups={p:{r['seed']:r for r in rows if r['policy']==p} for p in POLICIES}
    for p in POLICIES[1:]:
        for seed in config['seeds']:
            for metric in ('loss','corrections','harmful_changes','timely_reviews','true_expected_gain'):
                # fsum order is exact here for simple integer realized metrics;
                # expected gain may differ at roundoff precision across orders.
                assert abs(groups[p][seed][metric]-groups['search'][seed][metric])<1e-10
            assert groups[p][seed]['timely_reviews']==6
    delta=[groups['search'][s]['loss']-groups['no_review'][s]['loss'] for s in config['seeds']]
    mean,lo,hi=interval(delta,771903,2000)
    save(dest/'result.json',dict(completed_utc=datetime.now(timezone.utc).isoformat(),all_review_policies_equal=True,
         scenarios=384,rows=len(rows),all_six_reviews_timely=True,
         search_minus_no_review={'mean':mean,'ci_low':lo,'ci_high':hi},raw_sha256=sha(dest/'raw.csv.gz')))


if __name__=='__main__':main()
