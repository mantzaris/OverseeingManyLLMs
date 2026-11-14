"""Bounded static-queue planning experiment; no historical scheduler is modified.

All jobs are released at zero. Values are expected reductions in terminal loss.
Exact search enumerates feasible positive-value prefixes, retaining an incumbent.
Wall time is measured separately from the declared simulation time conversion.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import subprocess
import time

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEFAULT_OUT = ROOT / 'artifacts/review_breaking_points/scaling'


@dataclass(frozen=True)
class Job:
    id: int
    duration: float
    deadline: float
    p: float
    c: float
    h: float
    weight: float

    @property
    def value(self):
        return self.weight * (self.p * self.c - (1 - self.p) * self.h)


@dataclass(frozen=True)
class Plan:
    order: tuple[int, ...]
    value: float
    examined: int
    complete: bool
    elapsed_seconds: float
    peak_frontier: int


def eligible(jobs, now=0.):
    return tuple(j for j in jobs if j.value > 0 and now + j.duration <= j.deadline)


def order_value(jobs, order, delay=0.):
    """Revalidate at dispatch; skip expired jobs without consuming review time."""
    by_id = {j.id: j for j in jobs}
    t = delay
    done = []
    for ident in order:
        job = by_id[ident]
        if t + job.duration <= job.deadline:
            t += job.duration
            done.append(ident)
    return math.fsum(by_id[i].value for i in done), tuple(done), t - delay


def heuristic(jobs, policy):
    start = time.perf_counter()
    pending = list(eligible(jobs))
    order = []
    now = 0.
    examined = 0
    while pending:
        pending = list(eligible(pending, now))
        if not pending:
            break
        if policy == 'edf':
            key = lambda j: (j.deadline, j.id)
        elif policy == 'greedy':
            key = lambda j: (-j.value, j.id)
        else:
            raise ValueError(policy)
        examined += len(pending)
        chosen = min(pending, key=key)
        order.append(chosen.id)
        now += chosen.duration
        pending.remove(chosen)
    value = order_value(jobs, order)[0]
    return Plan(tuple(order), value, examined, True, time.perf_counter()-start, len(jobs))


def incumbent(jobs):
    options = [heuristic(jobs, x) for x in ('edf', 'greedy')]
    return min(options, key=lambda x: (-x.value, len(x.order), x.order))


def exact(jobs, budget_seconds=1.):
    """Every feasible ordered subset unless deadline reached; never claim timeout optimality.

    Prefix pruning is exact here: all service times are positive, and terminal
    gains are nonincreasing in completion time. An infeasible/negative job cannot
    enable a subsequent job. No value upper-bound or memoization is used.
    """
    start = time.perf_counter()
    initial = incumbent(jobs)
    best_order, best_value = initial.order, initial.value
    admitted = eligible(jobs)
    examined, complete = 1, True

    def visit(pending, now, order, terms):
        nonlocal best_order, best_value, examined, complete
        if time.perf_counter() - start >= budget_seconds:
            complete = False
            return
        for k, job in enumerate(pending):
            end = now + job.duration
            if end > job.deadline:
                continue
            examined += 1
            seq = order + (job.id,)
            gains = terms + (job.value,)
            value = math.fsum(gains)
            if (-value, len(seq), seq) < (-best_value, len(best_order), best_order):
                best_order, best_value = seq, value
            visit(pending[:k] + pending[k+1:], end, seq, gains)
            if not complete:
                return
    visit(admitted, 0., (), ())
    return Plan(best_order, best_value, examined, complete, time.perf_counter()-start, len(admitted)+1)


def beam(jobs, width=16, budget_seconds=.05):
    """Bounded-width prefix search with EDF/greedy incumbent and explicit wall cap."""
    start = time.perf_counter()
    initial = incumbent(jobs)
    best_order, best_value = initial.order, initial.value
    admitted = eligible(jobs)
    frontier = [((), 0., 0, ())]  # order, completion, used bit mask, value terms
    examined, peak, complete = 1, 1, True
    while frontier:
        candidates = []
        for order, now, used, terms in frontier:
            for k, job in enumerate(admitted):
                if time.perf_counter() - start >= budget_seconds:
                    complete = False
                    break
                if (used >> k) & 1 or now + job.duration > job.deadline:
                    continue
                seq = order + (job.id,)
                gains = terms + (job.value,)
                value = math.fsum(gains)
                examined += 1
                if (-value, len(seq), seq) < (-best_value, len(best_order), best_order):
                    best_order, best_value = seq, value
                candidates.append((seq, now + job.duration, used | (1 << k), gains))
            if not complete:
                break
        peak = max(peak, len(candidates))
        if not complete:
            break
        # Prioritize accumulated benefit, then shorter elapsed service. This is
        # a heuristic, not a valid bound or optimality certificate.
        candidates.sort(key=lambda state: (-math.fsum(state[3]), state[1], state[0]))
        frontier = candidates[:width]
    return Plan(best_order, best_value, examined, complete, time.perf_counter()-start, peak)


def scenario(n, seed):
    rng = random.Random(seed)
    jobs, outcomes = [], {}
    for i in range(n):
        p = rng.uniform(.12, .85)
        job = Job(i, rng.choice((.5, 1., 1.5)),
                  rng.uniform(max(1.5, .12*n), max(2., .65*n)) + .25,
                  p, .8, .04, rng.choice((1., 2., 4., 8.)))
        jobs.append(job)
        initial_error = rng.random() < p
        correction = initial_error and rng.random() < job.c
        harm = (not initial_error) and rng.random() < job.h
        outcomes[i] = {'error': initial_error, 'correction': correction, 'harm': harm}
    return tuple(jobs), outcomes


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')
    tmp.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def environment():
    cpu = next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines()
                if x.startswith('model name')), 'unknown')
    return {'utc': utc(), 'platform': platform.platform(), 'processor': cpu,
            'python': platform.python_version(), 'numpy': np.__version__,
            'cpu_affinity': sorted(os.sched_getaffinity(0)),
            'source_sha256': sha(__file__),
            'git_head': subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
            'memory_metric': 'ru_maxrss cumulative process high-water KiB, not per-planner allocation',
            'timing': 'perf_counter wall time, serial calls, one CPU affinity, other system load uncontrolled'}


def pilot(out):
    path = out / 'pilot.json'
    if path.exists():
        raise FileExistsError(path)
    rows = []
    for n in (4,6,8,10,12):
        block = []
        for replicate in range(4):
            jobs, _ = scenario(n, 42000 + 100*n + replicate)
            result = exact(jobs, .15)
            row = {'n': n, 'replicate': replicate, **asdict(result)}
            rows.append(row)
            block.append(row)
        if all(not r['complete'] for r in block):
            break
    large = []
    for n in (12,24,48,96):
        jobs, _ = scenario(n, 43000+n)
        result = beam(jobs, 16, .05)
        large.append({'n': n, **asdict(result)})
    write_json(path, {'environment': environment(), 'exact': rows, 'beam': large})
    print(f'Pilot saved: {path}', flush=True)


def freeze(out):
    path = HERE / 'configs_scaling.json'
    if path.exists():
        raise FileExistsError(path)
    pilot_path = out / 'pilot.json'
    data = json.loads(pilot_path.read_text())
    sizes = sorted(set(r['n'] for r in data['exact']))
    config = {'frozen_utc': utc(), 'study': 'C static released queue; terminal loss',
              'pilot_sha256': sha(pilot_path), 'source_sha256': sha(__file__),
              'exact_sizes': sizes, 'large_sizes': [12,24,48,96],
              'confirmation_replicates': 32, 'confirmation_seed': 920000,
              'exact_budget_seconds': .15, 'beam_width': 16,
              'beam_budgets_seconds': [.001,.01,.05],
              'seconds_per_tick': [.001,.01,.1,1.,10.],
              'bootstrap_resamples': 2000, 'bootstrap_seed': 112233,
              'primary': 'exact_or_incumbent minus greedy paired expected operational loss at each exact-tested n, seconds_per_tick=0.01',
              'secondary': 'realized loss, other mappings, beam budgets, large queues; pointwise intervals, no multiplicity correction',
              'interpretation': 'all released at t=0; single nonpreemptive reviewer; one static plan; overhead once before dispatch; no ongoing review; skip newly infeasible jobs without service; no future or labels supplied',
              'generator': {'p':'Uniform(0.12,0.85)', 'c':.8, 'h':.04, 'weight':[1,2,4,8],
                            'duration_ticks':[.5,1,1.5], 'deadline':'Uniform(max(1.5,0.12*n),max(2,0.65*n))+0.25',
                            'authority':1, 'arrivals':0}}
    write_json(path, config)
    write_json(out / 'frozen_configuration.json', config)
    print(f'Frozen configuration: {path}, sha256={sha(path)}', flush=True)


def metrics(jobs, outcomes, plan, seconds_per_tick):
    delay = 0. if seconds_per_tick == 0 else plan.elapsed_seconds/seconds_per_tick
    value, done, service = order_value(jobs, plan.order, delay)
    by_id = {j.id:j for j in jobs}
    base_expected = math.fsum(j.weight*j.p for j in jobs)
    base_realized = math.fsum(j.weight*outcomes[j.id]['error'] for j in jobs)
    corrections = sum(outcomes[i]['correction'] for i in done)
    harms = sum(outcomes[i]['harm'] for i in done)
    realized_gain = math.fsum(by_id[i].weight*(int(outcomes[i]['correction'])-int(outcomes[i]['harm'])) for i in done)
    return {'seconds_per_tick': seconds_per_tick, 'delay_ticks': delay,
            'expected_loss': base_expected-value, 'realized_loss': base_realized-realized_gain,
            'no_review_expected_loss':base_expected,'no_review_realized_loss':base_realized,
            'completed':len(done), 'corrections':corrections, 'harms':harms,
            'expired':len(jobs)-len(done), 'service_ticks':service,
            'utilization':service/max(j.deadline for j in jobs),
            'timely_expected_gain':value}


def run(out):
    config_path = HERE/'configs_scaling.json'
    cfg = json.loads(config_path.read_text())
    if cfg['source_sha256'] != sha(__file__):
        raise ValueError('Source differs from pre-confirmation freeze; create a separately declared run')
    if not (out/'run_started.json').exists():
        write_json(out/'run_started.json', {'environment':environment(), 'config_sha256':sha(config_path)})
    sizes = sorted(set(cfg['exact_sizes']+cfg['large_sizes']))
    for n in sizes:
        for replicate in range(cfg['confirmation_replicates']):
            target = out/'raw'/f'n{n:03d}_s{replicate:03d}.json'
            if target.exists():
                continue
            seed = cfg['confirmation_seed']+1000*n+replicate
            jobs, outcomes = scenario(n,seed)
            planners = [('edf',lambda:heuristic(jobs,'edf')),('greedy',lambda:heuristic(jobs,'greedy'))]
            if n in cfg['exact_sizes']:
                planners.append(('exact',lambda:exact(jobs,cfg['exact_budget_seconds'])))
            for budget in cfg['beam_budgets_seconds']:
                planners.append((f'beam_{budget:g}',lambda b=budget:beam(jobs,cfg['beam_width'],b)))
            # Rotate order by scenario to reduce systematic warming/order bias.
            rotate = replicate % len(planners)
            planners = planners[rotate:]+planners[:rotate]
            rows = []
            for name, function in planners:
                result = function()
                for mapping in [0.]+cfg['seconds_per_tick']:
                    rows.append({'n':n,'replicate':replicate,'seed':seed,'planner':name,
                                 'plan':asdict(result),'rss_highwater_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                 **metrics(jobs,outcomes,result,mapping)})
            write_json(target, {'seed':seed,'jobs':[asdict(j) for j in jobs],
                                'outcomes':outcomes,'rows':rows})
        print(f'Finished n={n}, {cfg["confirmation_replicates"]} independent scenarios',flush=True)
    summarize(out)


def interval(values, cfg):
    values=np.asarray(values,dtype=float)
    rng=np.random.default_rng(cfg['bootstrap_seed'])
    means=values[rng.integers(0,len(values),(cfg['bootstrap_resamples'],len(values)))].mean(axis=1)
    return float(values.mean()),*map(float,np.quantile(means,[.025,.975]))


def write_csv(path, rows):
    if not rows:return
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def summarize(out):
    cfg=json.loads((out/'frozen_configuration.json').read_text())
    rows=[]
    for path in sorted((out/'raw').glob('*.json')):
        for row in json.loads(path.read_text())['rows']:
            plan=row.pop('plan')
            row.update({f'plan_{k}':v for k,v in plan.items() if k!='order'})
            row['plan_order']=' '.join(map(str,plan['order']))
            rows.append(row)
    write_csv(out/'raw_metrics.csv',rows)
    timing=[]
    for n,planner in sorted(set((r['n'],r['planner']) for r in rows)):
        block=[r for r in rows if r['n']==n and r['planner']==planner and r['seconds_per_tick']==0]
        latency=np.array([r['plan_elapsed_seconds'] for r in block])
        timing.append({'n':n,'planner':planner,'scenarios':len(block),'median_seconds':float(np.median(latency)),
                       'p90_seconds':float(np.quantile(latency,.9)),'p95_seconds':float(np.quantile(latency,.95)),
                       'timeouts':sum(not r['plan_complete'] for r in block),
                       'median_plans_examined':float(np.median([r['plan_examined'] for r in block])),
                       'max_frontier':max(r['plan_peak_frontier'] for r in block),
                       'max_process_rss_kib':max(r['rss_highwater_kib'] for r in block)})
    write_csv(out/'latency_summary.csv',timing)
    effects=[]
    lookup={(r['n'],r['replicate'],r['planner'],r['seconds_per_tick']):r for r in rows}
    keys=sorted(set((r['n'],r['planner'],r['seconds_per_tick']) for r in rows))
    for n,planner,mapping in keys:
        block=[r for r in rows if (r['n'],r['planner'],r['seconds_per_tick'])==(n,planner,mapping)]
        for metric in ('expected_loss','realized_loss','completed','harms','corrections'):
            differences=[r[metric]-lookup[(n,r['replicate'],'greedy',mapping)][metric] for r in block]
            mean,lo,hi=interval(differences,cfg)
            effects.append({'n':n,'planner':planner,'seconds_per_tick':mapping,'metric':metric,'comparator':'greedy',
                            'difference':mean,'ci_low':lo,'ci_high':hi,'scenarios':len(block),
                            'absolute_mean':float(np.mean([r[metric] for r in block]))})
    write_csv(out/'paired_effects.csv',effects)
    quality=[]
    for n,planner,mapping in keys:
        if mapping!=0 or n not in cfg['exact_sizes']:continue
        block=[r for r in rows if r['n']==n and r['planner']==planner and r['seconds_per_tick']==0
               and lookup[(n,r['replicate'],'exact',0)]['plan_complete']]
        if not block:continue
        differences=[lookup[(n,r['replicate'],'exact',0)]['plan_value']-r['plan_value'] for r in block]
        mean,lo,hi=interval(differences,cfg)
        quality.append({'n':n,'planner':planner,'finished_exact_reference_scenarios':len(block),
                        'objective_gap':mean,'ci_low':lo,'ci_high':hi})
    write_csv(out/'solution_quality.csv',quality)
    write_json(out/'run_completed.json',{'utc':utc(),'raw_rows':len(rows),'independent_scenarios':len(list((out/'raw').glob('*.json'))),
                                       'artifact_sha256':{p.name:sha(p) for p in out.glob('*.csv')}})


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=('pilot','freeze','run','summarize'))
    parser.add_argument('--out',type=Path,default=DEFAULT_OUT)
    args=parser.parse_args()
    # Bind only this process, not other users or experiments.
    if hasattr(os,'sched_setaffinity'):
        os.sched_setaffinity(0,{max(os.sched_getaffinity(0))})
    args.out.mkdir(parents=True,exist_ok=True)
    globals()[args.command](args.out)


if __name__=='__main__':main()
