"""Separately declared secondary Pareto and same-feasibility reference diagnostics.

This extension was specified after the main A/B freeze. It never changes those
outputs or source hashes. Pareto alpha=1.5, scale=mean/3: finite mean and infinite
variance, unlike the main experiment's bounded rare-slow mixture.
"""
import argparse
import csv
from dataclasses import replace
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import random

import numpy as np
from .core import POLICIES, simulate
from .experiments_ab import HERE, ROOT, OUT, conditions, interval, make_scenario, read_rows, save, sha

DEST=OUT/'duration_tail'
MULTIPLIERS=(1.,1.5,2.,3.)


def pareto(seed,multiplier):
    condition=dict(family='B',axis='duration_safety',level=multiplier,c=.7,h=.3,
                   slack=3.,capacity=1,burst_spacing=0.,authority=1.,n=6)
    public,truth,outcomes=make_scenario(condition,seed)
    rng=random.Random(seed+119381)
    outcomes={rid:replace(o,duration=truth[rid].duration/3.*rng.paretovariate(1.5))
              for rid,o in sorted(outcomes.items())}
    return public,truth,outcomes


def run(seeds,path):
    if path.exists():
        raise SystemExit('saved outputs already exist: '+str(path))
    with gzip.open(str(path),'wt') as stream:
        writer=None
        for seed in seeds:
            for multiplier in MULTIPLIERS:
                public,truth,outcomes=pareto(seed,multiplier)
                for policy in POLICIES+('true_benefit_same_feasibility','true_mean_search'):
                    actual_policy='search' if policy.startswith('true_') else policy
                    supplied=public
                    if policy=='true_benefit_same_feasibility':
                        supplied=tuple(replace(r,p=truth[r.request_id].p,c=truth[r.request_id].c,h=truth[r.request_id].h) for r in public)
                    if policy=='true_mean_search':supplied=tuple(truth.values())
                    r=simulate(supplied,truth,outcomes,actual_policy,random_seed=seed+9181)
                    row=dict(seed=seed,multiplier=multiplier,policy=policy,**r)
                    if writer is None:writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader()
                    writer.writerow(row)


def pilot():
    DEST.mkdir(parents=True,exist_ok=True)
    save(DEST/'pilot_declaration.json',dict(declared_utc=datetime.now(timezone.utc).isoformat(),
         seeds=list(range(47000,47064)),multipliers=MULTIPLIERS,
         selection='minimum mean realized loss of search; smallest multiplier breaks ties',
         alpha=1.5,scale='true_mean/3',source_sha256=sha(Path(__file__))))
    run(range(47000,47064),DEST/'pilot.csv.gz')
    rows=list(read_rows(DEST/'pilot.csv.gz'))
    means={m:float(np.mean([r['loss'] for r in rows if r['policy']=='search' and r['multiplier']==m])) for m in MULTIPLIERS}
    save(DEST/'selection.json',dict(mean_loss=means,selected_multiplier=min(MULTIPLIERS,key=lambda m:(means[m],m))))


def freeze():
    path=DEST/'declaration.json'
    if path.exists():raise SystemExit('declaration exists')
    main=json.loads((OUT/'confirmation_declaration.json').read_text())
    selected=json.loads((DEST/'selection.json').read_text())
    save(path,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),classification='secondary extension specified after main A/B freeze',
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__),HERE/'core.py',HERE/'experiments_ab.py')},
        main_declaration_sha256=sha(OUT/'confirmation_declaration.json'),
        seeds=list(range(48000,48384)),multipliers=MULTIPLIERS,selected_multiplier=selected['selected_multiplier'],
        alpha=1.5,scale='true mean / 3',replication_unit='paired independent scenario',
        bootstrap=main['bootstrap'],
        contrasts=['search at development-selected multiplier minus search at mean multiplier one',
                   'search minus greedy at each multiplier',
                   'search minus no_review at each multiplier'],
        matched_reference='main B duration axes replayed with estimated durations retained; p,c,h replaced by truth; no future labels/durations',
        matched_conditions=[c for c in main['conditions'] if c.get('axis') in ('duration_bias','duration_safety')],
        matched_seeds=main['seeds'],
        note='same-feasibility reference duplicates ordinary search in duration-only axes, because p,c,h were already correct; this exact tie is intentional'))
    (DEST/'declaration.sha256').write_text(sha(path)+'\n')


def confirm():
    path=DEST/'declaration.json'
    if sha(path)!=(DEST/'declaration.sha256').read_text().strip():raise SystemExit('declaration hash mismatch')
    declaration=json.loads(path.read_text())
    for path,expected in declaration['source_sha256'].items():
        if sha(ROOT/path)!=expected:raise SystemExit('frozen source changed')
    run(declaration['seeds'],DEST/'confirmation.csv.gz')
    path=DEST/'matched_feasibility.csv.gz'
    if path.exists():raise SystemExit('matched reference exists')
    with gzip.open(str(path),'wt') as stream:
        writer=None
        for c in declaration['matched_conditions']:
            for seed in declaration['matched_seeds']:
                public,truth,outcomes=make_scenario(c,seed)
                matched=tuple(replace(r,p=truth[r.request_id].p,c=truth[r.request_id].c,h=truth[r.request_id].h) for r in public)
                result=simulate(matched,truth,outcomes,'search',random_seed=seed+9181)
                row=dict(family='B',condition_id=c['condition_id'],seed=seed,policy='true_benefit_same_feasibility',admission='signed',**result)
                if writer is None:writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
    save(DEST/'completion.json',dict(completed_utc=datetime.now(timezone.utc).isoformat(),
         raw_sha256={p.name:sha(p) for p in (DEST/'confirmation.csv.gz',path)}))


def analyze():
    declaration=json.loads((DEST/'declaration.json').read_text())
    rows=list(read_rows(DEST/'confirmation.csv.gz'))
    metrics=('loss','expected_loss','timely_reviews','deadline_misses','harmful_changes','true_expected_gain')
    groups={}
    for r in rows:groups.setdefault((r['multiplier'],r['policy']),{})[int(r['seed'])]=r
    summary=[]
    for (m,p),group in sorted(groups.items()):
        r=dict(multiplier=m,policy=p,n=len(group))
        for metric in metrics:r[metric]=float(np.mean([x[metric] for x in group.values()]))
        summary.append(r)
    paired=[]
    comparisons=[((m,'search'),(m,p)) for m in MULTIPLIERS for p in ('greedy','no_review')]
    comparisons += [((declaration['selected_multiplier'],'search'),(1.,'search'))]
    for ka,kb in comparisons:
        a,b=groups[ka],groups[kb]
        for metric in metrics:
            mean,lo,hi=interval([a[s][metric]-b[s][metric] for s in sorted(a)],declaration['bootstrap']['seed'],declaration['bootstrap']['resamples'])
            paired.append(dict(multiplier=ka[0],policy=ka[1],reference_multiplier=kb[0],reference_policy=kb[1],metric=metric,mean=mean,ci_low=lo,ci_high=hi,n=len(a)))
    for name,data in (('summary.csv',summary),('paired.csv',paired)):
        with (DEST/name).open('w') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    # Assert the same-feasibility synthetic reference preserves ordinary duration
    # beliefs and equals search in these axes, where only duration was perturbed.
    matches={}
    for r in read_rows(DEST/'matched_feasibility.csv.gz'):
        matches.setdefault(r['condition_id'],{})[int(r['seed'])]=r
    for cid,group in matches.items():
        original={int(r['seed']):r for r in read_rows(OUT/'confirmation'/(cid+'.csv.gz')) if r['policy']=='search'}
        for seed,row in group.items():
            for metric in metrics:assert row[metric]==original[seed][metric],(cid,seed,metric)
    save(DEST/'matched_audit.json',dict(rows=sum(len(x) for x in matches.values()),all_metrics_equal=True,
        interpretation='same-feasibility true-benefit reference ties search because benefit estimates already true; main true_search additionally replaces mean-duration beliefs'))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('pilot','freeze','confirm','analyze'));args=parser.parse_args();globals()[args.command]()
