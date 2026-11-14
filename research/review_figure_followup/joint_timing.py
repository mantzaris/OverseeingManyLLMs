"""Isolate quality/timing dependence with unchanged reviewer and service marginals.

This new secondary experiment uses independent, isolated review opportunities.
There is no competing queue, future-arrival problem, or empirical LLM inference.
"""
import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEFAULT_OUT = ROOT / 'artifacts/review_figure_followup/joint_timing'
POLICIES = ('no_review', 'marginal_admission', 'joint_reference')
THETAS = (-1., -.75, -.5, -1/3, -.25, 0., .2, .4, .6, .8, 1.)
METRICS = ('loss', 'gain', 'corrections', 'harmful_changes', 'timely_fraction',
           'review_fraction', 'deadline_misses', 'service_time', 'initial_error_rate')


def utc():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')
    temporary.replace(path)


def write_csv(path, rows):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def fast_probabilities(theta):
    """P(fast | potential signed change +1, -1, 0), not scheduler inputs."""
    if not math.isfinite(theta) or not -1 <= theta <= 1:
        raise ValueError('theta must be finite and in [-1,1]')
    if theta >= 0:
        return (.25 + theta * (5/6 - .25), .25*(1-theta), .25*(1-theta))
    return (.25*(1+theta), .25 - .75*theta, .25)


def analytic(theta):
    positive, negative, neutral = fast_probabilities(theta)
    timely_correction = .3*positive
    timely_harm = .1*negative
    fast_probability = .3*positive + .1*negative + .6*neutral
    # This representation produces exact zero at the declared theta=-1/3.
    gain = (1 + (3 if theta <= 0 else 4)*theta)/20
    return dict(p=.5, c=.6, h=.2, initial_error_rate=.5,
                eventual_correction_mass=.3, eventual_harm_mass=.1,
                timely_correction_mass=timely_correction,
                timely_harm_mass=timely_harm,
                timely_fraction=fast_probability,
                mean_duration=.5*fast_probability + 1.5*(1-fast_probability),
                full_timely_gain=.2, naive_product_gain=.05, joint_gain=gain)


def admitted(policy, theta, deadline=1.25):
    """Admission receives distribution parameters, never an outcome or latent draw."""
    if policy not in POLICIES:
        raise ValueError(policy)
    if not math.isfinite(deadline) or deadline < 0:
        raise ValueError('deadline must be finite and nonnegative')
    # Both potential durations must be considered for the joint calculation.
    positive, negative, _ = fast_probabilities(theta)
    if policy == 'no_review':
        return False
    if policy == 'marginal_admission':
        # The correct service mean is exactly at the inclusive cutoff. Equally,
        # the misspecified independence objective .25*.2 is positive.
        return 1.25 <= deadline
    joint_gain = .3*(positive*(.5 <= deadline)+(1-positive)*(1.5 <= deadline))
    joint_gain -= .1*(negative*(.5 <= deadline)+(1-negative)*(1.5 <= deadline))
    if deadline == 1.25:
        joint_gain = analytic(theta)['joint_gain']
    return joint_gain > 0


def potential_outcomes(seed, trials=32):
    if int(trials) != trials or trials < 1:
        raise ValueError('positive integer trial count required')
    draws = np.random.default_rng(seed).random((trials, 4))
    return dict(initial_error=draws[:, 0] < .5, correction=draws[:, 1] < .6,
                harm=draws[:, 2] < .2, duration_uniform=draws[:, 3])


def evaluate(latent, theta, policy, deadline=1.25):
    error = np.asarray(latent['initial_error'], dtype=bool)
    correction = error & latent['correction']
    harm = (~error) & latent['harm']
    positive, negative, neutral = fast_probabilities(theta)
    threshold = np.where(correction, positive, np.where(harm, negative, neutral))
    durations = np.where(latent['duration_uniform'] < threshold, .5, 1.5)
    review = admitted(policy, theta, deadline)
    timely = (durations <= deadline) & review
    corrected = correction & timely
    harmed = harm & timely
    gains = corrected.astype(int) - harmed.astype(int)
    loss = error.astype(int) - gains
    return dict(loss=float(np.mean(loss)), gain=float(np.mean(gains)),
                corrections=float(np.mean(corrected)), harmful_changes=float(np.mean(harmed)),
                timely_fraction=float(np.mean(timely)), review_fraction=float(review),
                deadline_misses=float(np.mean(review & ~timely)),
                service_time=float(np.mean(durations))*review,
                initial_error_rate=float(np.mean(error)),
                potential_correction_mass=float(np.mean(correction)),
                potential_harm_mass=float(np.mean(harm)),
                potential_fast_fraction=float(np.mean(durations == .5)))


def row_generator(seeds, trials, thetas):
    for seed in seeds:
        latent = potential_outcomes(seed, trials)
        for theta in thetas:
            for policy in POLICIES:
                yield dict(seed=seed, theta=theta, policy=policy, trials=trials,
                           **evaluate(latent, theta, policy))


def source_hashes():
    return {str(path.relative_to(ROOT)): sha(path) for path in
            (HERE/'joint_timing.py', HERE/'JOINT_PROTOCOL.md', HERE/'test_joint_timing.py')}


def pilot(out):
    path = out/'pilot.json'
    if path.exists():
        raise FileExistsError('pilot already exists; preserve it or choose a fresh --out')
    start = utc()
    rows = list(row_generator(range(510000, 510064), 32, (-1., 0., 1.)))
    summaries = []
    for theta in (-1., 0., 1.):
        block = [r for r in rows if r['theta']==theta and r['policy']=='marginal_admission']
        summaries.append(dict(theta=theta, mean_gain=float(np.mean([r['gain'] for r in block])),
                             analytic_gain=analytic(theta)['joint_gain'],
                             mean_timely_fraction=float(np.mean([r['timely_fraction'] for r in block]))))
    save_json(path, dict(started_utc=start, finished_utc=utc(), seeds=[510000,510064],
                        independent_batches=64, trials_per_batch=32,
                        purpose='arithmetic and run-feasibility pilot; never pooled with confirmation',
                        source_sha256=source_hashes(), summaries=summaries))
    print('Pilot complete:', summaries)


def freeze(out):
    target=out/'declaration.json'
    if target.exists():
        raise FileExistsError('declaration already exists; never overwrite a freeze')
    if not (out/'pilot.json').exists():
        raise ValueError('pilot required before freeze')
    cfg = dict(frozen_utc=utc(), study='secondary controlled quality/timing dependence',
               base_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
               source_sha256=source_hashes(), pilot_sha256=sha(out/'pilot.json'),
               seed_start=520000, seed_stop=522048, trials_per_scenario=32,
               thetas=list(THETAS), policies=list(POLICIES), p=.5,c=.6,h=.2,
               duration_support=[.5,1.5], duration_probabilities=[.25,.75], deadline=1.25,
               bootstrap_draws=2000, bootstrap_seed=721109,
               primary='paired gain of marginal_admission versus no_review along theta; all 11 cells retained',
               secondary='correction/harm/completion decomposition and joint-reference admission',
               analytic_boundary=-1/3,
               interval='pointwise paired scenario bootstrap; not simultaneous familywise bands',
               unit='one independent batch of 32 isolated review trials, no shared capacity; paired across theta/policies',
               selection='theta grid and sample size specified before pilot; no crossing-based stopping',
               scope='synthetic known-distribution mechanism; no empirical reviewer calibration or new LLM generations')
    save_json(target,cfg)
    (out/'declaration.sha256').write_text(sha(target)+'\n')
    print('Frozen:',target)


def load_frozen(out):
    path=out/'declaration.json'
    if sha(path)!=(out/'declaration.sha256').read_text().strip():
        raise ValueError('declaration hash changed')
    cfg=json.loads(path.read_text())
    for name,digest in cfg['source_sha256'].items():
        if sha(ROOT/name)!=digest:
            raise ValueError('source changed since freeze: '+name)
    return cfg


def run(out):
    cfg=load_frozen(out)
    if (out/'completed.json').exists():
        verify(out)
        print('Existing completed run verified; retained')
        return
    started=utc()
    save_json(out/'started.json',dict(started_utc=started,declaration_sha256=sha(out/'declaration.json'),
                                    python=platform.python_version(),numpy=np.__version__,platform=platform.platform()))
    destination=out/'raw.csv.gz'; temporary=out/'raw.csv.gz.tmp'
    rows=0
    with gzip.open(str(temporary),'wt',newline='') as stream:
        writer=None
        for row in row_generator(range(cfg['seed_start'],cfg['seed_stop']),cfg['trials_per_scenario'],cfg['thetas']):
            if writer is None:
                writer=csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
                writer.writeheader()
            writer.writerow(row);rows+=1
    temporary.replace(destination)
    # Store the actual shared random draws, not just a generation prescription.
    latents=[potential_outcomes(seed,cfg['trials_per_scenario']) for seed in range(cfg['seed_start'],cfg['seed_stop'])]
    np.savez_compressed(out/'potential_outcomes.npz',
                        seeds=np.arange(cfg['seed_start'],cfg['seed_stop']),
                        **{key:np.stack([x[key] for x in latents]) for key in latents[0]})
    save_json(out/'completed.json',dict(started_utc=started,completed_utc=utc(),raw_rows=rows,
              independent_scenarios=cfg['seed_stop']-cfg['seed_start'],
              isolated_trials_per_theta=(cfg['seed_stop']-cfg['seed_start'])*cfg['trials_per_scenario'],
              artifact_sha256={name:sha(out/name) for name in ('raw.csv.gz','potential_outcomes.npz')}))
    print('Run complete:',rows,'policy rows')


def read_raw(out):
    with gzip.open(str(out/'raw.csv.gz'),'rt') as stream:
        return [{key:(value if key=='policy' else float(value)) for key,value in row.items()}
                for row in csv.DictReader(stream)]


def analyze(out):
    cfg=load_frozen(out);data=read_raw(out)
    groups={}
    for row in data:groups.setdefault((row['theta'],row['policy']),[]).append(row)
    n=cfg['seed_stop']-cfg['seed_start']
    indices=np.random.default_rng(cfg['bootstrap_seed']).integers(0,n,(cfg['bootstrap_draws'],n))
    def interval(values):
        a=np.asarray(values,dtype=float)
        draws=a[indices].mean(axis=1)
        return float(a.mean()),float(np.quantile(draws,.025)),float(np.quantile(draws,.975))
    summaries=[];paired=[];analytic_rows=[]
    for theta in cfg['thetas']:
        exact=analytic(theta);analytic_rows.append(dict(theta=theta,**exact))
        for policy in cfg['policies']:
            block=sorted(groups[theta,policy],key=lambda x:x['seed'])
            admitted_=admitted(policy,theta)
            for metric in METRICS:
                mean,lo,hi=interval([r[metric] for r in block])
                expected=dict(loss=.5-exact['joint_gain']*admitted_,gain=exact['joint_gain']*admitted_,
                    corrections=exact['timely_correction_mass']*admitted_,harmful_changes=exact['timely_harm_mass']*admitted_,
                    timely_fraction=.25*admitted_,review_fraction=float(admitted_),
                    deadline_misses=.75*admitted_,service_time=1.25*admitted_,initial_error_rate=.5)[metric]
                summaries.append(dict(theta=theta,policy=policy,metric=metric,mean=mean,ci_low=lo,ci_high=hi,
                                      analytic=expected,independent_scenarios=n))
        for left,right in (('marginal_admission','no_review'),('joint_reference','marginal_admission'),('joint_reference','no_review')):
            left_rows=sorted(groups[theta,left],key=lambda x:x['seed'])
            right_rows=sorted(groups[theta,right],key=lambda x:x['seed'])
            for metric in ('loss','gain','timely_fraction','harmful_changes','corrections'):
                values=[a[metric]-b[metric] for a,b in zip(left_rows,right_rows)]
                mean,lo,hi=interval(values)
                paired.append(dict(theta=theta,comparison=left+'_minus_'+right,metric=metric,mean=mean,
                                   ci_low=lo,ci_high=hi,independent_scenarios=n))
    write_csv(out/'summary.csv',summaries);write_csv(out/'paired.csv',paired);write_csv(out/'analytic.csv',analytic_rows)
    save_json(out/'analysis.json',dict(analyzed_utc=utc(),raw_sha256=sha(out/'raw.csv.gz'),
               bootstrap_draws=cfg['bootstrap_draws'],bootstrap_seed=cfg['bootstrap_seed'],
               files_sha256={name:sha(out/name) for name in ('summary.csv','paired.csv','analytic.csv')}))
    print('Analysis complete:',out/'summary.csv')


def verify(out):
    cfg=load_frozen(out);done=json.loads((out/'completed.json').read_text())
    assert datetime.fromisoformat(cfg['frozen_utc'])<datetime.fromisoformat(done['started_utc'])
    for name,digest in done['artifact_sha256'].items():assert sha(out/name)==digest,name
    data=read_raw(out)
    assert len(data)==(cfg['seed_stop']-cfg['seed_start'])*len(cfg['thetas'])*len(cfg['policies'])
    seeds=(cfg['seed_start'],(cfg['seed_start']+cfg['seed_stop'])//2,cfg['seed_stop']-1)
    saved=np.load(out/'potential_outcomes.npz')
    checked=0
    for row in data:
        assert abs(row['loss']-(row['initial_error_rate']-row['gain']))<1e-12
        if int(row['seed']) not in seeds:continue
        latent=potential_outcomes(int(row['seed']),cfg['trials_per_scenario'])
        index=int(row['seed'])-cfg['seed_start']
        for key in latent:assert np.array_equal(latent[key],saved[key][index])
        reproduced=evaluate(latent,row['theta'],row['policy'])
        for metric,value in reproduced.items():assert value==row[metric],(row['seed'],metric)
        checked+=1
    result=dict(verified_utc=utc(),raw_rows=len(data),sampled_rows_replayed=checked,
                independent_scenarios=cfg['seed_stop']-cfg['seed_start'],
                all_raw_hashes_match=True,frozen_source_hashes_match=True,
                exact_marginals_preserved='population marginals analytically; finite sample rates fluctuate')
    save_json(out/'verification.json',result)
    print(json.dumps(result,indent=2))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=('pilot','freeze','run','analyze','verify','all'))
    parser.add_argument('--out',type=Path,default=DEFAULT_OUT)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.command=='all':
        for action in (pilot,freeze,run,analyze,verify):action(args.out)
    else:globals()[args.command](args.out)

if __name__=='__main__':main()
