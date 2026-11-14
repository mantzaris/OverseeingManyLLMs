"""After-main-freeze secondary: corrupt ranks while preserving risk multiset."""
import csv
from dataclasses import replace
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import random
import numpy as np
from .core import POLICIES, simulate
from .experiments_ab import OUT, ROOT, HERE, interval, make_scenario, save, sha

MODES=('accurate','shuffle_2','shuffle_4','shuffle_6','reversed')


def corrupt(public, mode, seed):
    """Only public synthetic risk values are permuted; latent labels are absent."""
    public=list(public)
    risks=[r.p for r in public]
    changed=list(risks)
    if mode=='reversed':
        values=sorted(risks)
        changed=[values[-1-values.index(p)] for p in risks]
    elif mode.startswith('shuffle_'):
        k=int(mode.split('_')[1])
        subset=list(range(len(public)))
        random.Random(seed+332).shuffle(subset)
        subset=subset[:k]
        values=[risks[i] for i in subset]
        random.Random(seed+333).shuffle(values)
        for i,p in zip(subset,values):changed[i]=p
    assert sorted(changed)==sorted(risks)
    tau=sum(1 if (risks[i]-risks[j])*(changed[i]-changed[j])>0 else -1
            for i in range(len(risks)) for j in range(i))/(len(risks)*(len(risks)-1)/2)
    return tuple(replace(r,p=p) for r,p in zip(public,changed)),tau


def main():
    dest=OUT/'rank_noise';dest.mkdir(parents=True,exist_ok=True)
    if (dest/'declaration.json').exists():raise SystemExit('secondary already declared, evidence preserved')
    baseline=json.loads((OUT/'pilot/selection.json').read_text())['selected_simple']
    declaration=dict(frozen_utc=datetime.now(timezone.utc).isoformat(),classification='secondary declared after main A/B results were available',
         seeds=list(range(68000,68384)),modes=MODES,baseline=baseline,
         mechanism='randomly permute a seeded subset of 2,4,6 public risks; uniform full permutation has expected Kendall tau zero; reversal preserves risk multiset',
         source_sha256={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'core.py',HERE/'experiments_ab.py')},
         contrasts=['search minus development-selected simple','search minus no_review','search minus true_search'],
         bootstrap={'resamples':2000,'seed':771903},unit='paired independent synthetic scenario')
    save(dest/'declaration.json',declaration);(dest/'declaration.sha256').write_text(sha(dest/'declaration.json')+'\n')
    rows=[]
    for seed in declaration['seeds']:
        condition=dict(family='B',axis='rank_reversal',level=0.,c=.7,h=.3,slack=3.,capacity=1,burst_spacing=0.,authority=1.,n=6)
        accurate,truth,outcomes=make_scenario(condition,seed)
        for mode in MODES:
            public,tau=corrupt(accurate,mode,seed)
            for policy in POLICIES+('true_search',):
                provided=accurate if policy=='true_search' else public
                row=dict(seed=seed,mode=mode,kendall_tau=tau,policy=policy,
                         **simulate(provided,truth,outcomes,'search' if policy=='true_search' else policy,random_seed=seed+9181))
                rows.append(row)
    with gzip.open(str(dest/'raw.csv.gz'),'wt') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    groups={}
    for r in rows:groups.setdefault((r['mode'],r['policy']),{})[r['seed']]=r
    summary=[];paired=[]
    metrics=('loss','expected_loss','true_expected_gain','harmful_changes','timely_reviews')
    for (mode,policy),group in groups.items():
        row=dict(mode=mode,policy=policy,n=len(group),kendall_tau=np.mean([r['kendall_tau'] for r in group.values()]))
        for metric in metrics:row[metric]=float(np.mean([r[metric] for r in group.values()]))
        summary.append(row)
    for mode in MODES:
        for reference in (baseline,'no_review','true_search'):
            a,b=groups[(mode,'search')],groups[(mode,reference)]
            for metric in metrics:
                mean,lo,hi=interval([a[s][metric]-b[s][metric] for s in sorted(a)],771903,2000)
                paired.append(dict(mode=mode,comparison='search_minus_'+reference,metric=metric,n=len(a),mean=mean,ci_low=lo,ci_high=hi))
    for name,data in (('summary.csv',summary),('paired.csv',paired)):
        with (dest/name).open('w') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    save(dest/'completion.json',dict(completed_utc=datetime.now(timezone.utc).isoformat(),rows=len(rows),raw_sha256=sha(dest/'raw.csv.gz')))


if __name__=='__main__':main()
