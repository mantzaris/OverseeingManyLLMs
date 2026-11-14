"""Finite exhaustive checks and witnesses for THEORY.md (not experimental evidence).

These checks catch assumption/sign errors; finite enumeration is not a substitute
for the general proofs in the supporting mathematical notes.
"""
import itertools
import math
import unittest
from dataclasses import replace

from research.review_breaking_points.core import Request, PotentialOutcome, plan, simulate
from research.review_breaking_points.counterexamples import examples


def physically_feasible_orders(durations, deadlines):
    result = [()]
    for size in range(1,len(durations)+1):
        for order in itertools.permutations(range(len(durations)),size):
            now=0
            for i in order:
                now+=durations[i]
                if now>deadlines[i]:
                    break
            else:
                result.append(order)
    return result


class TheoryTests(unittest.TestCase):
    def test_edf_prefix_equivalence_exhaustive_three_jobs(self):
        for durations in itertools.product((1,2),repeat=3):
            for deadlines in itertools.product((1,2,3,4),repeat=3):
                feasible=physically_feasible_orders(durations,deadlines)
                full=[order for order in feasible if len(order)==3]
                edf=tuple(sorted(range(3),key=lambda i:(deadlines[i],i)))
                self.assertEqual(bool(full),edf in feasible)
                if full:
                    weights=(1,3,8)
                    edf_value=sum(weights[i] for i in edf)
                    optimum=max(sum(weights[i] for i in order) for order in feasible)
                    self.assertEqual(edf_value,optimum)

    def test_shared_feasible_set_regret_bound_exhaustively(self):
        feasible=physically_feasible_orders((1,2,1),(1,3,2))
        k=max(map(len,feasible))
        epsilon=.25
        for truth in itertools.product((-1.,0.,1.,2.),repeat=3):
            for offsets in itertools.product((-epsilon,0.,epsilon),repeat=3):
                estimated=tuple(v+offset for v,offset in zip(truth,offsets))
                real_value=lambda order:math.fsum(truth[i] for i in order)
                est_value=lambda order:math.fsum(estimated[i] for i in order)
                chosen=max(feasible,key=est_value)
                regret=max(map(real_value,feasible))-real_value(chosen)
                self.assertGreaterEqual(regret,-1e-12)
                self.assertLessEqual(regret,2*k*epsilon+1e-12)

    def test_two_epsilon_constant_is_tight(self):
        # At most one of two jobs can finish. The common estimated tie is
        # deliberately resolved toward b; both estimated values are positive.
        epsilon=.25
        feasible=((),('b',),('a',))
        true={'a':2*epsilon,'b':0.}
        estimated={'a':epsilon,'b':epsilon}
        chosen=max(feasible,key=lambda x:sum(estimated[i] for i in x))
        regret=max(sum(true[i] for i in x) for x in feasible)-sum(true[i] for i in chosen)
        self.assertEqual(regret,2*epsilon)

    def test_changed_feasibility_breaks_zero_value_error_bound(self):
        true=Request('a',0,1,1,1,1,0,7)
        latent={'a':PotentialOutcome(True,True,False,1)}
        # Benefit estimates are exactly correct, but the feasible sets differ.
        for eta in (1e-3,1e-6,1e-9):
            estimated=replace(true,duration=1+eta)
            ordinary=simulate([estimated],{'a':true},latent,'search')
            reference=simulate([true],{'a':true},latent,'search')
            self.assertEqual(estimated.gain,true.gain)
            self.assertEqual(ordinary['expected_loss']-reference['expected_loss'],7)

    def test_joint_timing_quality_counterexample(self):
        # Atoms: probability, initial error, conditional correction, harm.
        atoms=((.5,True,True,False),(.5,False,False,True))
        p=sum(prob*error for prob,error,correct,harm in atoms)
        c=sum(prob*error*correct for prob,error,correct,harm in atoms)/p
        h=sum(prob*(not error)*harm for prob,error,correct,harm in atoms)/(1-p)
        marginal_gain=p*c-(1-p)*h
        self.assertEqual(marginal_gain,0)
        for timely,expected in (((True,False),.5),((False,True),-.5)):
            timely_mass=sum(a[0]*on_time for a,on_time in zip(atoms,timely))
            actual=sum(prob*on_time*(int(error and correct)-int((not error) and harm))
                       for (prob,error,correct,harm),on_time in zip(atoms,timely))
            self.assertEqual(timely_mass,.5)
            self.assertEqual(actual,expected)
            self.assertNotEqual(actual,timely_mass*marginal_gain)

    def test_constructed_greedy_edf_and_estimation_witnesses(self):
        by_name={example['name']:example for example in examples()}
        greedy=by_name['greedy_consumes_expiring_slot']
        edf=by_name['edf_ignores_consequence']
        estimation=by_name['search_optimizes_wrong_risks']
        self.assertEqual(greedy['runs']['greedy']['loss'],1)
        self.assertEqual(greedy['runs']['search']['loss'],0)
        self.assertEqual(edf['runs']['edf']['loss'],3)
        self.assertEqual(edf['runs']['search']['loss'],1)
        self.assertAlmostEqual(estimation['runs']['search']['expected_loss']-
                               estimation['runs']['edf']['expected_loss'],.8)
        self.assertIn('mechanics fixtures',estimation['warning'])

    def test_mean_duration_witness_integrates_distribution(self):
        variable=Request('a',0,2,2,1,1,0,2)
        reliable=Request('b',0,2,2,1,1,0,1.5)
        truth={r.request_id:r for r in (variable,reliable)}
        expected_gains=[]
        for duration in (.5,3.5):
            latent={'a':PotentialOutcome(True,True,False,duration),
                    'b':PotentialOutcome(True,True,False,2)}
            result=simulate([variable,reliable],truth,latent,'search')
            expected_gains.append(result['true_expected_gain'])
        self.assertEqual(sum((.5,3.5))/2,variable.duration)
        self.assertEqual(sum(expected_gains)/2,1.)
        self.assertLess(sum(expected_gains)/2,reliable.gain)

    def test_fixed_marginals_preserve_mean_but_not_tail(self):
        independent=[(.25,0),(.5,1),(.25,2)]
        shared=[(.5,0),(.5,2)]
        self.assertEqual(sum(p*loss for p,loss in independent),sum(p*loss for p,loss in shared))
        self.assertEqual(sum(p for p,loss in independent if loss==2),.25)
        self.assertEqual(sum(p for p,loss in shared if loss==2),.5)


if __name__=='__main__':unittest.main()
