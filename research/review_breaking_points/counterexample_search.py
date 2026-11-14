"""Exhaust bounded tiny grids; retain first witness under declared ordering."""
from dataclasses import asdict, replace
from itertools import product
import json
from pathlib import Path
from .core import Request, PotentialOutcome, simulate


def result(requests, policy, truth=None):
    truth = truth or requests
    return simulate(requests,{r.request_id:r for r in truth},
                    {r.request_id:PotentialOutcome(True,True,False,r.duration) for r in truth},
                    policy,record_events=True)


def main():
    witnesses=[]
    counts={}
    # Exhaust one-job before two-job cases. Inputs have integral units, so the
    # first witness also minimizes lexicographic duration/deadline/weight tuple
    # within n. This is grid-minimal, not a claim about all real-valued instances.
    for target in ('greedy','edf'):
        examined=0
        found=None
        for n in (1,2):
            grid=list(product((1,2),(1,2,3),(1,2,3))) # duration,deadline,weight
            for parameters in product(grid,repeat=n):
                if any(s>d for s,d,w in parameters):
                    continue
                if target=='edf' and n==2 and parameters[0][1]==parameters[1][1]:
                    continue # avoid relying on an EDF deadline tie
                examined+=1
                rs=[Request(chr(97+i),0,d,s,1,1,0,w) for i,(s,d,w) in enumerate(parameters)]
                baseline=result(rs,target)
                exact=result(rs,'search')
                if exact['true_expected_gain'] > baseline['true_expected_gain']+1e-12:
                    found=dict(name=target+'_grid_minimal',n=n,public=[asdict(r) for r in rs],
                               baseline=baseline,search=exact,examined=examined,
                               advantage=exact['true_expected_gain']-baseline['true_expected_gain'])
                    break
            if found:break
        assert found
        witnesses.append(found)
        counts[target]=examined
    # Risk-reversal witness with fixed feasible set; two jobs are the first size
    # permitting disagreement between exact search and EDF.
    examined=0
    for p_a,p_b in product((.1,.5,.9),repeat=2):
        examined+=1
        truth=[Request('a',0,1,1,p_a,1,0),Request('b',0,1,1,p_b,1,0)]
        public=[replace(r,p=1-r.p) for r in truth]
        edf=result(public,'edf',truth);search=result(public,'search',truth)
        if edf['true_expected_gain']>search['true_expected_gain']+1e-12:
            witnesses.append(dict(name='wrong_risk_grid_minimal',n=2,public=[asdict(r) for r in public],
                truth=[asdict(r) for r in truth],baseline=edf,search=search,examined=examined,
                expected_regret=edf['true_expected_gain']-search['true_expected_gain']))
            break
    # Lexicographic two-point support then weights, mean exactly 2, both cutoffs2.
    for low,high,w_variable,w_constant in product((.5,1.,1.5),(2.5,3.,3.5),(1.,2.,3.),(1.,1.5,2.)):
        if (low+high)/2 != 2:continue
        if w_variable > w_constant > .5*w_variable:
            witnesses.append(dict(name='mean_service_grid_minimal',n=2,
                support=[low,high],probability=[.5,.5],mean=2,deadline=2,
                variable_weight=w_variable,reliable_weight=w_constant,
                mean_planner_value=w_variable,actual_expected_value=.5*w_variable,
                alternative_expected_value=w_constant))
            break
    output=dict(label='constructed bounded-grid counterexamples, not empirical cases',
       selection='ascending n, then lexicographic product(duration, deadline, weight); first strict expected loss reversal',
       grid={'duration':[1,2],'deadline':[1,2,3],'weight':[1,2,3]},
       minimality='one job cannot produce ordering-policy disagreement; all valid one-job grid cases checked. Real-valued global minimality is not claimed.',
       witnesses=witnesses)
    Path('artifacts/review_breaking_points/ab/counterexample_search.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':main()
