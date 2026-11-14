"""Constructed minimal witnesses, not sampled application examples.

Two jobs are minimal for an ordering or search-versus-EDF choice reversal
under common admission: one job offers no order choice. One job suffices for
incorrect admission versus no review. The service-time witness compares two jobs; one is sufficient merely to
show that timely mean completion does not imply timely actual completion.
"""
from dataclasses import asdict, replace
from pathlib import Path
import json
from .core import Request, PotentialOutcome, simulate


def evaluate(name, public, true=None):
    true = true or public
    truth = {r.request_id:r for r in true}
    outcomes = {r.request_id:PotentialOutcome(True,True,False,r.duration) for r in true}
    runs = {p:simulate(public,truth,outcomes,p,record_events=True) for p in ('edf','greedy','search')}
    return dict(name=name,label='constructed counterexample',public=[asdict(r) for r in public],
                truth=[asdict(r) for r in true],runs=runs)


def examples():
    a=Request('a',0,1,1,1,1,0,1)
    b=Request('b',0,2,1,1,1,0,2)
    greedy=evaluate('greedy_consumes_expiring_slot',[a,b])
    greedy['proof']='Greedy reviews b first: value 2; a then expires. Order (a,b) completes at (1,2) and has value 3.'
    a=Request('a',0,1,1,1,1,0,1)
    b=Request('b',0,1.5,1,1,1,0,3)
    edf=evaluate('edf_ignores_consequence',[a,b])
    edf['proof']='EDF reviews a first: value 1; b would finish at 2>1.5. Selecting b at time zero obtains value 3.'
    a=Request('a',0,1,1,.9,1,0,1)
    b=Request('b',0,1,1,.1,1,0,1)
    inaccurate=evaluate('search_optimizes_wrong_risks',[replace(a,p=.1),replace(b,p=.9)],[a,b])
    inaccurate['proof']='Only one job can finish. Estimated search selects b (estimated .9,true .1); EDF tie order selects a (true .9). Expected regret .8; correctness labels are never inputs.'
    inaccurate['warning']='Displayed deterministic realized outcomes are mechanics fixtures; only expected gains establish this witness.'
    variable=Request('a',0,2,2,1,1,0,2)
    reliable=Request('b',0,2,2,1,1,0,1.5)
    duration=evaluate('mean_duration_near_hard_cutoff',[variable,reliable])
    duration['duration_distribution']={'a':{'support':[.5,3.5],'probabilities':[.5,.5]},'b':{'support':[2.],'probabilities':[1.]}}
    duration['proof']='Both means equal 2. Mean planning chooses a (value 2) over b (1.5). a finishes timely with probability .5, so true expected value is 1 < 1.5. The tail consumes the only service slot; equality for b is timely.'
    duration['warning']='The displayed deterministic mean schedule is not the stochastic realization; the explicitly listed distribution defines this witness.'
    harmful=dict(name='one_job_harmful_admission',label='constructed counterexample',n=1,
        true_parameters={'p':.05,'c':.7,'h':.3},estimated_parameters={'p':.9,'c':.7,'h':.3},
        true_gain=-.25,estimated_gain=.6,
        proof='A timely unit-weight review has true gain .05*.7-.95*.3=-.25 but estimated gain .9*.7-.1*.3=.6. Search admits and raises expected loss .25 versus no review. One job is minimal for admission failure.')
    return [greedy,edf,inaccurate,duration,harmful]


if __name__=='__main__':
    path=Path('artifacts/review_breaking_points/ab/counterexamples.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(examples(),indent=2,sort_keys=True)+'\n')
