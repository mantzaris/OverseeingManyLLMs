"""Reproducible, resumable pilot -> freeze -> confirm A/B experiments.

Run as ``python3 -m research.review_breaking_points.experiments_ab pilot``;
then ``freeze``, ``confirm``, or ``analyze``. Existing raw files are never replaced.
"""
import argparse
import csv
from dataclasses import asdict, replace
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import time

import numpy as np
from .core import Request, PotentialOutcome, POLICIES, simulate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/'artifacts/review_breaking_points/ab'
SIMPLE = ('fcfs','edf','uncertainty','greedy')
METRICS = ('loss','expected_loss','true_expected_gain','estimated_gain','realized_gain',
           'corrections','harmful_changes','timely_reviews','deadline_misses',
           'expired_opportunities','utilization','completed_reviews')


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def conditions():
    result = []
    for c in (0.0,0.15,0.4,0.7,1.0):
        for h in (0.0,0.1,0.25,0.4,0.6):
            for slack in (0.75,1.5,3.0,6.0,18.0):
                result.append(dict(family='A',p=.4,c=c,h=h,slack=slack,capacity=1,
                                   burst_spacing=0.0,authority=1.0,n=6))
    # Focused generality checks; not a Cartesian expansion or primary contrasts.
    for p in (.15,.4,.7):
        for capacity,spacing,authority in ((1,0.,1.),(2,0.,1.),(3,0.,1.),
                                           (1,2.,1.),(1,0.,.25)):
            result.append(dict(family='A_sensitivity',p=p,c=.7,h=.1,slack=3.,
                               capacity=capacity,burst_spacing=spacing,authority=authority,n=6))
    axes = {'risk_bias':(-.4,-.2,0.,.2,.4),
            'correction_bias':(-.4,-.2,0.,.2,.3),
            'harm_bias':(-.3,-.15,0.,.15,.3),
            'rank_reversal':(0.,.125,.25,.375,.5,.625,.75,.875,1.),
            'duration_bias':(-.5,-.25,0.,.25,.5,1.),
            'duration_safety':(.5,1.,1.5,2.,3.,5.5)}
    for axis,levels in axes.items():
        for level in levels:
            result.append(dict(family='B',axis=axis,level=level,c=.7,h=.3,
                               slack=3.,capacity=1,burst_spacing=0.,authority=1.,n=6))
    for i,r in enumerate(result):
        r['condition_id'] = '%s_%03d'%(r['family'],i)
    return result


def make_scenario(condition, seed):
    """Randomness is keyed only by scenario, never policy or perturbation level.

    The B truth process is identical across levels of each axis. The duration_safety
    axis uses a fixed heavy-tail process; other B axes use deterministic duration.
    Public risk heterogeneity is synthetic covariate information, not hidden labels.
    """
    rng = random.Random(seed)
    n = condition['n']
    weights = [rng.choice((1.,2.,4.,8.)) for _ in range(n)]
    durations = [rng.choice((1.,2.)) for _ in range(n)]
    cutoff_factors = [rng.choice((.5,1.,1.5)) for _ in range(n)]
    risk = [.05,.1,.2,.4,.65,.9]
    rng.shuffle(risk)
    draws = [(rng.random(),rng.random(),rng.random(),rng.random()) for _ in range(n)]
    true, public, latent = {}, [], {}
    for i in range(n):
        p = risk[i] if condition['family']=='B' else condition['p']
        arrival = condition['burst_spacing']*(i//2)
        r = Request('job%02d'%i,arrival,arrival+condition['slack']*cutoff_factors[i],
                    durations[i],p,condition['c'],condition['h'],weights[i],condition['authority'])
        u_error,u_correct,u_harm,u_duration = draws[i]
        actual_duration = r.duration
        if condition.get('axis') == 'duration_safety':
            actual_duration *= .5 if u_duration < .9 else 5.5 # mean exactly one
        o = PotentialOutcome(u_error<p,u_correct<r.c,u_harm<r.h,actual_duration)
        estimated = r
        if condition['family']=='B':
            axis,level = condition['axis'],condition['level']
            clip = lambda x:max(0.,min(1.,x))
            if axis=='risk_bias': estimated=replace(r,p=clip(r.p+level))
            elif axis=='correction_bias': estimated=replace(r,c=clip(r.c+level))
            elif axis=='harm_bias': estimated=replace(r,h=clip(r.h+level))
            elif axis=='rank_reversal': estimated=replace(r,p=(1-level)*r.p+level*(1-r.p))
            elif axis=='duration_bias': estimated=replace(r,duration=r.duration*(1+level))
            elif axis=='duration_safety': estimated=replace(r,duration=r.duration*level)
        true[r.request_id],latent[r.request_id] = r,o
        public.append(estimated)
    return tuple(public),true,latent


def read_rows(path):
    with gzip.open(str(path),'rt') as stream:
        for row in csv.DictReader(stream):
            yield {k:(v if k in ('family','condition_id','policy','admission') else float(v))
                   for k,v in row.items()}


def run(condition_list, seeds, destination, stage):
    destination.mkdir(parents=True,exist_ok=True)
    started = time.perf_counter()
    for index,c in enumerate(condition_list):
        path = destination/(c['condition_id']+'.csv.gz')
        if path.exists():
            continue
        temporary = path.with_suffix('.tmp')
        with gzip.open(str(temporary),'wt') as stream:
            writer = None
            for seed in seeds:
                requests,truth,latent = make_scenario(c,seed)
                # Risk-only admission is a separate A ablation; all scheduling
                # comparisons within an admission share precisely the same rule.
                admissions = ('signed','risk') if c['family']=='A' else ('signed',)
                for admission in admissions:
                    policies = POLICIES if admission=='signed' else ('no_review','greedy','search')
                    for policy in policies + (('true_search',) if c['family']=='B' else ()):
                        public = tuple(truth.values()) if policy=='true_search' else requests
                        result = simulate(public,truth,latent,
                                          'search' if policy=='true_search' else policy,
                                          c['capacity'],admission,random_seed=seed+9181)
                        row = dict(family=c['family'],condition_id=c['condition_id'],seed=seed,
                                   policy=policy,admission=admission,**result)
                        if writer is None:
                            writer = csv.DictWriter(stream,fieldnames=list(row))
                            writer.writeheader()
                        writer.writerow(row)
        temporary.rename(path)
        if index%20==0:
            print(stage,index+1,'/',len(condition_list),'seconds',round(time.perf_counter()-started,1),flush=True)
    save(destination/'completion.json',dict(stage=stage,completed_utc=datetime.now(timezone.utc).isoformat(),
         elapsed_seconds=time.perf_counter()-started,n_conditions=len(condition_list),n_scenarios_per_condition=len(seeds),
         files={p.name:sha(p) for p in sorted(destination.glob('*.csv.gz'))}))


def pilot():
    if (OUT/'pilot/completion.json').exists():
        raise SystemExit('pilot exists; preserved')
    config = json.loads((HERE/'configs_ab.json').read_text())
    selected = [c for c in conditions() if (c['family']=='A' and c['c']==.7 and c['h']==.1)
                or (c['family']=='B' and c['axis'] in ('rank_reversal','duration_safety'))]
    save(OUT/'pilot/configuration.json',dict(conditions=selected,seeds=list(range(*config['pilot_seed_range'])),
         declared_utc=datetime.now(timezone.utc).isoformat()))
    run(selected,range(*config['pilot_seed_range']),OUT/'pilot','exploratory pilot')
    scores = {p:[] for p in SIMPLE}
    for path in sorted((OUT/'pilot').glob('*.csv.gz')):
        for row in read_rows(path):
            if row['family']=='A' and row['admission']=='signed' and row['policy'] in SIMPLE:
                scores[row['policy']].append(row['loss'])
    means = {p:float(np.mean(v)) for p,v in scores.items()}
    selected_simple = min(SIMPLE,key=lambda p:(means[p],SIMPLE.index(p)))
    save(OUT/'pilot/selection.json',dict(simple_mean_loss=means,selected_simple=selected_simple,
         rule='lowest average realized loss across five A pilot slack cells; declared SIMPLE order breaks ties',
         pilot_interpretation='ranges include impossible, competitive and abundant capacity; no evaluation rows examined'))


def freeze():
    path = OUT/'confirmation_declaration.json'
    if path.exists():
        raise SystemExit('declaration already exists; preserved')
    config = json.loads((HERE/'configs_ab.json').read_text())
    selected = json.loads((OUT/'pilot/selection.json').read_text())
    payload = dict(frozen_utc=datetime.now(timezone.utc).isoformat(),
                   source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip(),
                   source_sha256={str(p.relative_to(ROOT)):sha(p) for p in
                       (HERE/'core.py',HERE/'experiments_ab.py',HERE/'configs_ab.json',HERE/'AB_PROTOCOL.md',ROOT/'tests/test_review_breaking_points.py')},
                   conditions=conditions(),seeds=list(range(*config['confirmation_seed_range'])),
                   selected_simple=selected['selected_simple'],bootstrap=config['bootstrap'],
                   primary_contrasts=['A signed search minus development-selected simple across slack at c=.7,h=.1',
                                      'A risk-only search minus no_review across quality/slack',
                                      'B signed search minus selected_simple and no_review across rank_reversal'],
                   secondary='all other cells, axes and contrasts; unadjusted pointwise intervals',
                   replication_unit='independent synthetic scenario, paired across policies and perturbations')
    save(path,payload)
    (OUT/'confirmation_declaration.sha256').write_text(sha(path)+'\n')


def confirm():
    path = OUT/'confirmation_declaration.json'
    if sha(path) != (OUT/'confirmation_declaration.sha256').read_text().strip():
        raise SystemExit('declaration changed')
    config = json.loads(path.read_text())
    for name,expected in config['source_sha256'].items():
        if sha(ROOT/name) != expected:
            raise SystemExit('frozen source changed: '+name)
    run(config['conditions'],config['seeds'],OUT/'confirmation','confirmation')


def interval(values, seed, draws):
    values = np.asarray(values,dtype=float)
    # Paired scenario bootstrap; identical resampling indices for same length/seed.
    rng = np.random.RandomState(seed)
    means = np.mean(values[rng.randint(0,len(values),size=(draws,len(values)))],axis=1)
    lo,hi = np.percentile(means,[2.5,97.5])
    return float(np.mean(values)),float(lo),float(hi)


def analyze():
    config = json.loads((OUT/'confirmation_declaration.json').read_text())
    summaries,paired = [],[]
    for c in config['conditions']:
        rows = list(read_rows(OUT/'confirmation'/(c['condition_id']+'.csv.gz')))
        groups = {}
        for r in rows:
            groups.setdefault((r['admission'],r['policy']),{})[int(r['seed'])]=r
        for (admission,policy),group in groups.items():
            summary=dict(condition_id=c['condition_id'],family=c['family'],admission=admission,policy=policy,n=len(group))
            for metric in METRICS:
                vals=[r[metric] for _,r in sorted(group.items())]
                summary[metric]=float(np.mean(vals))
            summaries.append(summary)
        for admission in sorted({k[0] for k in groups}):
            references = (config['selected_simple'],'no_review','true_search') if c['family']=='B' else (config['selected_simple'],'no_review')
            for ref in references:
                if (admission,ref) not in groups:
                    continue
                a,b=groups[(admission,'search')],groups[(admission,ref)]
                assert set(a)==set(b)
                for metric in ('loss','expected_loss','true_expected_gain','timely_reviews','harmful_changes','deadline_misses'):
                    values=[a[s][metric]-b[s][metric] for s in sorted(a)]
                    mean,lo,hi=interval(values,config['bootstrap']['seed'],config['bootstrap']['resamples'])
                    paired.append(dict(condition_id=c['condition_id'],family=c['family'],admission=admission,
                                       comparison='search_minus_'+ref,metric=metric,n=len(values),
                                       mean=mean,ci_low=lo,ci_high=hi))
    for name,rows in (('summary.csv',summaries),('paired.csv',paired)):
        with (OUT/name).open('w') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    save(OUT/'conditions.json',config['conditions'])
    save(OUT/'analysis_environment.json',dict(python=subprocess.check_output(['python3','--version']).decode().strip(),numpy=np.__version__,
         analyzed_utc=datetime.now(timezone.utc).isoformat(),raw_manifest_sha256=sha(OUT/'confirmation/completion.json')))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('pilot','freeze','confirm','analyze'))
    args=parser.parse_args();globals()[args.command]()


if __name__=='__main__':
    main()
