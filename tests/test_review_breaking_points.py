"""Mechanism safeguards; independent assertions and brute-force small oracles."""
import itertools
import math
import random
import unittest
from dataclasses import asdict, replace
from research.review_breaking_points.core import Request, PotentialOutcome, plan, simulate
from research.review_breaking_points.experiments_ab import conditions, make_scenario


def request(name='a', **kwargs):
    values=dict(request_id=name,arrival=0.,deadline=2.,duration=1.,p=.5,c=.8,h=.1,weight=1.,authority=1.)
    values.update(kwargs)
    return Request(**values)


class ReviewBreakingPoints(unittest.TestCase):
    def test_public_boundary(self):
        self.assertRaises(ValueError,plan,'search',[{'initial_error':True}],0)
        self.assertRaises(ValueError,plan,'search',[request(arrival=1)],0)
        self.assertNotIn('initial_error',asdict(request()))
        self.assertNotIn('corrects',asdict(request()))

    def test_no_future_arrival_leakage(self):
        a=request('a',deadline=2)
        late=request('future',arrival=1,deadline=5,weight=100)
        initial=PotentialOutcome(True,True,False,1.)
        result=simulate([a,late],{'a':a,'future':late},{'a':initial,'future':initial},'search',record_events=True)
        self.assertEqual(result['events'][0]['request_id'],'a')
        self.assertEqual(result['events'][0]['time'],0.)

    def test_deadline_equality(self):
        r=request(deadline=1)
        self.assertEqual(plan('search',[r],0)[0],('a',))
        self.assertEqual(plan('search',[r],1e-9)[0],())
        outcome=PotentialOutcome(True,True,False,1)
        result=simulate([r],{'a':r},{'a':outcome},'search')
        self.assertEqual(result['corrections'],1)
        self.assertEqual(result['deadline_misses'],0)

    def test_harm_is_added_not_dropped(self):
        r=request(p=.9,c=.9,h=.9,weight=8)
        result=simulate([r],{'a':r},{'a':PotentialOutcome(False,False,True,1)},'search')
        self.assertEqual(result['loss'],8)
        self.assertEqual(result['harmful_changes'],1)
        self.assertEqual(result['realized_gain'],-8)

    def test_partial_authority_does_not_hide_harm(self):
        r=request(authority=.25,p=1.,weight=8)
        result=simulate([r],{'a':r},{'a':PotentialOutcome(True,True,False,1)},'search')
        self.assertEqual(result['loss'],6.)
        self.assertAlmostEqual(request(authority=.25,p=.5,c=.8,h=.1).gain,.05)

    def test_late_result_cannot_correct(self):
        r=request(deadline=1)
        result=simulate([r],{'a':r},{'a':PotentialOutcome(True,True,False,2)},'search')
        self.assertEqual(result['loss'],1)
        self.assertEqual(result['deadline_misses'],1)
        self.assertEqual(result['corrections'],0)

    def test_signed_admission_and_risk_ablation(self):
        r=request(p=.1,c=.1,h=.5)
        for p in ('fcfs','edf','greedy','search'):
            self.assertEqual(plan(p,[r],0)[0],())
            self.assertEqual(plan(p,[r],0,admission='risk')[0],('a',))

    def test_exact_small_instance_against_permutations(self):
        rng=random.Random(55)
        for _ in range(30):
            requests=[request(str(i),p=rng.random(),deadline=rng.choice((1.,2.,3.,4.)),
                              duration=rng.choice((1.,2.)),weight=rng.choice((1.,2.,4.))) for i in range(4)]
            selected,_=plan('search',requests)
            lookup={r.request_id:r for r in requests}
            finish=0.;got=0.
            for rid in selected:
                finish+=lookup[rid].duration;got+=lookup[rid].benefit(finish)
            best=0.
            for k in range(1,len(requests)+1):
                for order in itertools.permutations(requests,k):
                    finish=0.;value=0.
                    for r in order:
                        finish+=r.duration;value+=r.benefit(finish)
                    best=max(best,value)
            self.assertAlmostEqual(got,best)

    def test_replay_and_truth_fixed_across_perturbations(self):
        configs=[c for c in conditions() if c.get('axis')=='rank_reversal']
        base=make_scenario(configs[0],17)
        for c in configs[1:]:
            _,truth,latent=make_scenario(c,17)
            self.assertEqual(base[1],truth)
            self.assertEqual(base[2],latent)
        for policy in ('random','search'):
            a=simulate(*base,policy,random_seed=10,record_events=True)
            b=simulate(*base,policy,random_seed=10,record_events=True)
            self.assertEqual(a,b)

    def test_hidden_labels_do_not_change_dispatch(self):
        r=request()
        a=simulate([r],{'a':r},{'a':PotentialOutcome(False,False,True,1)},'search',record_events=True)
        b=simulate([r],{'a':r},{'a':PotentialOutcome(True,True,False,1)},'search',record_events=True)
        self.assertEqual(a['events'],b['events'])
        self.assertNotEqual(a['loss'],b['loss'])

    def test_invalid_numeric_inputs(self):
        for changes in ({'p':-1},{'c':2},{'h':float('nan')},{'duration':0},
                        {'authority':2},{'deadline':-1},{'weight':-1},{'arrival':float('inf')}):
            self.assertRaises(ValueError,request,**changes)
        self.assertRaises(ValueError,PotentialOutcome,True,True,False,float('nan'))

    def test_abundant_capacity_matches_expected_total_gain(self):
        rs=[request(str(i),deadline=20,weight=i+1) for i in range(6)]
        outcomes={r.request_id:PotentialOutcome(True,True,False,1) for r in rs}
        truth={r.request_id:r for r in rs}
        losses=[simulate(rs,truth,outcomes,p)['loss'] for p in ('edf','greedy','search')]
        self.assertEqual(losses,[0.,0.,0.])


if __name__=='__main__':
    unittest.main()
