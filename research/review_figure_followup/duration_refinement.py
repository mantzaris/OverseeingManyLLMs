"""Fresh, separately frozen duration-belief refinement using the unchanged core.

No GPU inference or historical output mutation. Times remain abstract ticks.
"""
import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time

import numpy as np

from research.review_breaking_points.core import simulate, plan
from research.review_breaking_points.experiments_ab import make_scenario

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'artifacts/review_figure_followup/duration_refinement'
POLICIES=('no_review','edf','greedy','search')
PILOT_RATIOS=(.5,.6,.7,.75,.8,.85,.9,.95,1.,1.1,1.25)
CONFIRM_RATIOS=(.5,.6,.7,.749,.75,.751,.8,.85,.9,.95,1.,1.1,1.25)
METRICS=('loss','expected_loss','true_expected_gain','estimated_gain','corrections',
         'harmful_changes','timely_reviews','deadline_misses','completed_reviews',
         'late_service_ticks','review_time','forecast_gain_gap',
         'initial_planned_reviews','initial_plan_timely_actual','initial_plan_expected_gain_gap')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()

def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    temporary.replace(path)


def condition(ratio):
    return dict(family='B',axis='duration_bias',level=ratio-1.,c=.7,h=.3,
                slack=3.,capacity=1,burst_spacing=0.,authority=1.,n=6)


def scenario(ratio,seed):
    return make_scenario(condition(ratio),seed)


def evaluate(ratio,seed,policy,events=False):
    public,truth,latent=scenario(ratio,seed)
    result=simulate(public,truth,latent,policy,capacity=1,admission='signed',
                    random_seed=seed+9181,record_events=True)
    starts=[e for e in result['events'] if e['event']=='start']
    result['late_service_ticks']=sum(e['finish']-e['time'] for e in starts if e['finish']>e['deadline'])
    result['forecast_gain_gap']=result['estimated_gain']-result['true_expected_gain']
    # Initial exact estimated plan is a mechanistic diagnostic shared by every
    # policy row. It is NOT the dynamically replanned realized review trajectory.
    order,_=plan('search',public,now=0.)
    now=0.;predicted_gain=actual_gain=0.;timely_actual=0
    for rid in order:
        predicted_gain+=truth[rid].gain
        now+=truth[rid].duration
        if now<=truth[rid].deadline:
            actual_gain+=truth[rid].gain;timely_actual+=1
    result.update(initial_planned_reviews=len(order),initial_plan_timely_actual=timely_actual,
                  initial_plan_expected_gain_gap=predicted_gain-actual_gain)
    if not events:result.pop('events')
    return result


def raw_path(folder,ratio):
    return folder/('ratio_%0.3f.csv.gz'%ratio)


def run(ratios,seeds,folder,label):
    folder.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    for ratio in ratios:
        path=raw_path(folder,ratio)
        if path.exists():continue
        temporary=path.with_suffix('.tmp')
        with gzip.open(str(temporary),'wt',newline='') as f:
            writer=None
            for seed in seeds:
                for policy in POLICIES:
                    row=dict(ratio=ratio,seed=seed,policy=policy,**evaluate(ratio,seed,policy))
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=list(row),lineterminator='\n');writer.writeheader()
                    writer.writerow(row)
        temporary.replace(path)
        print(label,'ratio',ratio,'complete',round(time.perf_counter()-start,2),'s',flush=True)
    save(folder/'completion.json',dict(completed_utc=utc(),label=label,ratios=list(ratios),
        independent_scenario_seeds=len(seeds),policy_rows=len(ratios)*len(seeds)*len(POLICIES),
        elapsed_seconds=time.perf_counter()-start,raw_sha256={p.name:sha(p) for p in sorted(folder.glob('*.csv.gz'))}))


def read_rows(path):
    with gzip.open(str(path),'rt') as f:
        return [{k:(v if k=='policy' else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]


def csv_rows(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def pilot(out):
    if (out/'pilot_declaration.json').exists():raise FileExistsError('pilot already declared')
    out.mkdir(parents=True,exist_ok=True)
    save(out/'pilot_declaration.json',dict(declared_utc=utc(),ratios=list(PILOT_RATIOS),
        seed_start=1714000,replications=64,source_sha256=sha(__file__),
        purpose='exploratory feasibility/shape check; fresh seeds, never pooled with confirmation'))
    run(PILOT_RATIOS,range(1714000,1714064),out/'pilot','pilot')
    result=[]
    for ratio in PILOT_RATIOS:
        data=read_rows(raw_path(out/'pilot',ratio));groups={p:{r['seed']:r for r in data if r['policy']==p} for p in POLICIES}
        diffs=[groups['search'][s]['loss']-groups['greedy'][s]['loss'] for s in sorted(groups['search'])]
        result.append(dict(ratio=ratio,mean_search_minus_greedy=float(np.mean(diffs))))
    save(out/'pilot_summary.json',dict(rows=result,
        decision='Retain original range and add the declared 0.749/0.751 equality-neighbor probes around the structural 0.75 service/cutoff ratio; fixed 1536 fresh confirmation seeds. No outcome-dependent stopping.'))


def freeze(out):
    if (out/'declaration.json').exists():raise FileExistsError('confirmation already frozen')
    assert (out/'pilot/completion.json').exists()
    sources=[Path(__file__),HERE/'DURATION_PROTOCOL.md',HERE/'test_duration_refinement.py',
             ROOT/'research/review_breaking_points/core.py',ROOT/'research/review_breaking_points/experiments_ab.py']
    declaration=dict(frozen_utc=utc(),base_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in sources},
        pilot_summary_sha256=sha(out/'pilot_summary.json'),ratios=list(CONFIRM_RATIOS),
        seed_start=1715000,replications=1536,policies=POLICIES,
        bootstrap=dict(resamples=4000,seed=1716114),
        primary='scenario-paired search minus previously development-selected greedy realized terminal loss across duration ratio',
        secondary='expected loss, missed reviews, late service and initial estimated-plan infeasibility; other policy contrasts',
        inference='pointwise percentile and simultaneous studentized bootstrap bands over the declared ratio grid; signs bracket sampled transitions, no continuous root claim',
        replication_unit='1536 independent scenario seeds paired across all ratios and policies',
        fixed_truth='same existing 6-job B generator, c=.7,h=.3,true risks .05/.1/.2/.4/.65/.9, service1or2, deadlines1.5/3/4.5; all released at0',
        time_semantics='abstract ticks; actual deterministic duration fixed; only public estimates change; no planning overhead, equality timely',
        status='new secondary follow-up motivated by previous independent study, frozen before its own confirmation')
    save(out/'declaration.json',declaration)
    (out/'declaration.sha256').write_text(sha(out/'declaration.json')+'\n')
    print('Frozen',out/'declaration.json',flush=True)


def validate_freeze(out):
    path=out/'declaration.json'
    assert sha(path)==(out/'declaration.sha256').read_text().strip()
    data=json.loads(path.read_text())
    for name,digest in data['source_sha256'].items():assert sha(ROOT/name)==digest,name
    return data


def confirm(out):
    cfg=validate_freeze(out)
    save(out/'run_started.json',dict(started_utc=utc(),python=platform.python_version(),numpy=np.__version__,
                                   platform=platform.platform(),declaration_sha256=sha(out/'declaration.json')))
    run(cfg['ratios'],range(cfg['seed_start'],cfg['seed_start']+cfg['replications']),out/'confirmation','confirmation')
    samples=[]
    for seed in (cfg['seed_start'],cfg['seed_start']+cfg['replications']//2,cfg['seed_start']+cfg['replications']-1):
        _,truth,latent=scenario(1.,seed)
        samples.append(dict(seed=seed,true_requests=[asdict(r) for r in truth.values()],
                            potential_outcomes={k:asdict(v) for k,v in latent.items()},
                            runs=[dict(ratio=ratio,policy=p,**evaluate(ratio,seed,p,events=True)) for ratio in cfg['ratios'] for p in POLICIES]))
    save(out/'trace_samples.json',samples)
    analyze(out)


def analyze(out):
    cfg=json.loads((out/'declaration.json').read_text())
    n=cfg['replications'];rng=np.random.default_rng(cfg['bootstrap']['seed'])
    indices=rng.integers(0,n,(cfg['bootstrap']['resamples'],n))
    summaries=[];paired=[];primary=[]
    def interval(a):
        a=np.asarray(a,dtype=float);values=a[indices].mean(1)
        return float(a.mean()),float(np.quantile(values,.025)),float(np.quantile(values,.975))
    for ratio in cfg['ratios']:
        data=read_rows(raw_path(out/'confirmation',ratio))
        groups={p:sorted([r for r in data if r['policy']==p],key=lambda r:r['seed']) for p in POLICIES}
        assert all(len(v)==n for v in groups.values())
        for p in POLICIES:
            for metric in METRICS:
                mean,low,high=interval([r[metric] for r in groups[p]])
                summaries.append(dict(ratio=ratio,policy=p,metric=metric,n=n,mean=mean,ci_low=low,ci_high=high))
        for ref in ('greedy','edf','no_review'):
            for metric in METRICS:
                values=np.array([a[metric]-b[metric] for a,b in zip(groups['search'],groups[ref])])
                mean,low,high=interval(values)
                paired.append(dict(ratio=ratio,comparison='search_minus_'+ref,metric=metric,n=n,mean=mean,ci_low=low,ci_high=high))
                if ref=='greedy' and metric=='loss':primary.append(values)
    matrix=np.stack(primary,axis=1);means=matrix.mean(0);se=matrix.std(0,ddof=1)/np.sqrt(n)
    maxima=np.zeros(len(indices))
    for k in range(matrix.shape[1]):
        if se[k]>0:
            bootstrap_means=matrix[indices,k].mean(1)
            maxima=np.maximum(maxima,np.abs(bootstrap_means-means[k])/se[k])
    cutoff=float(np.quantile(maxima,.95))
    for row,index in zip([r for r in paired if r['comparison']=='search_minus_greedy' and r['metric']=='loss'],range(len(primary))):
        row.update(simultaneous_low=float(means[index]-cutoff*se[index]),simultaneous_high=float(means[index]+cutoff*se[index]))
    # Use consistent CSV columns for all contrast rows; bands only for primary.
    for row in paired:
        row.setdefault('simultaneous_low','');row.setdefault('simultaneous_high','')
    csv_rows(out/'summary.csv',summaries);csv_rows(out/'paired.csv',paired)
    primary_rows=[r for r in paired if r['comparison']=='search_minus_greedy' and r['metric']=='loss']
    positive=[r['ratio'] for r in primary_rows if r['simultaneous_low']>0]
    negative=[r['ratio'] for r in primary_rows if r['simultaneous_high']<0]
    brackets=[dict(positive_ratio=a,negative_ratio=b,width=b-a) for a in positive for b in negative if a<b]
    closest=min(brackets,key=lambda x:x['width']) if brackets else None
    save(out/'findings.json',dict(primary=primary_rows,bootstrap_max_t_cutoff=cutoff,
        simultaneous_scope='search-minus-greedy realized loss, all13 ratios only; fixed-SE studentized bootstrap, approximate not finite-sample guaranteed',
        robust_positive_ratios=positive,robust_negative_ratios=negative,closest_opposite_sign_bracket=closest,
        warning='Discrete feasibility induces steps. Bracket describes sampled robust signs, not a fitted smooth zero or a universal threshold.',
        completed_utc=utc(),source_manifest='declaration.json',
        derived_sha256={p.name:sha(p) for p in (out/'summary.csv',out/'paired.csv')}))
    print('Results saved',out,flush=True)


def verify(out):
    cfg=validate_freeze(out);completion=json.loads((out/'confirmation/completion.json').read_text())
    count=sampled=0
    for ratio in cfg['ratios']:
        path=raw_path(out/'confirmation',ratio);assert sha(path)==completion['raw_sha256'][path.name]
        data=read_rows(path);assert len(data)==cfg['replications']*len(POLICIES)
        groups={}
        for row in data:
            groups.setdefault(int(row['seed']),[]).append(row)
            assert abs(row['loss']-row['initial_loss']+row['realized_gain'])<1e-10
        for seed,group in groups.items():
            assert len({r['initial_loss'] for r in group})==1
            assert {r['policy'] for r in group}==set(POLICIES)
        for seed in (cfg['seed_start'],cfg['seed_start']+cfg['replications']//2,cfg['seed_start']+cfg['replications']-1):
            for row in groups[seed]:
                actual=evaluate(ratio,seed,row['policy'])
                for metric,value in actual.items():assert abs(value-row[metric])<1e-10,(ratio,seed,metric)
                sampled+=1
        count+=len(data)
    result=dict(status='verified',raw_rows=count,independent_scenario_seeds=cfg['replications'],
                replayed_rows=sampled,ratios=len(cfg['ratios']),verified_utc=utc())
    save(out/'verification.json',result);print(json.dumps(result,indent=2))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('pilot','freeze','confirm','analyze','verify'))
    parser.add_argument('--out',type=Path,default=OUT);args=parser.parse_args()
    globals()[args.command](args.out)

if __name__=='__main__':main()
