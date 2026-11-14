import unittest
import numpy as np
from research.review_figure_followup.joint_timing import (
    THETAS, fast_probabilities, analytic, admitted, evaluate, potential_outcomes,
)


class JointTimingTests(unittest.TestCase):
    def test_population_marginals_fixed_despite_coupling(self):
        for theta in np.linspace(-1,1,101):
            plus,minus,neutral=fast_probabilities(theta)
            self.assertTrue(all(0<=x<=1 for x in (plus,minus,neutral)))
            self.assertAlmostEqual(.3*plus+.1*minus+.6*neutral,.25)
            a=analytic(theta)
            self.assertAlmostEqual(a['mean_duration'],1.25)
            self.assertAlmostEqual(a['joint_gain'],.3*plus-.1*minus)

    def test_marginal_product_can_predict_wrong_sign(self):
        a=analytic(-1)
        self.assertGreater(a['naive_product_gain'],0)
        self.assertAlmostEqual(a['joint_gain'],-.1)
        self.assertAlmostEqual(analytic(1)['joint_gain'],.25)
        self.assertAlmostEqual(analytic(0)['joint_gain'],.05)
        self.assertEqual(analytic(-1/3)['joint_gain'],0)

    def test_admission_has_no_hidden_outcome_argument(self):
        self.assertFalse(admitted('joint_reference',-1))
        self.assertFalse(admitted('joint_reference',-1/3))
        self.assertTrue(admitted('joint_reference',0))
        self.assertTrue(all(admitted('marginal_admission',x) for x in THETAS))
        self.assertFalse(admitted('no_review',1))

    def test_inclusive_deadline(self):
        self.assertTrue(admitted('marginal_admission',0,deadline=1.25))
        self.assertFalse(admitted('marginal_admission',0,deadline=1.25-1e-9))
        # Both durations fit at equality 1.5 and restore positive marginal value.
        self.assertTrue(admitted('joint_reference',-1,deadline=1.5))
        latent=dict(initial_error=np.array([True]),correction=np.array([True]),
                    harm=np.array([False]),duration_uniform=np.array([.99]))
        self.assertEqual(evaluate(latent,0,'marginal_admission',deadline=1.5)['gain'],1)
        self.assertEqual(evaluate(latent,0,'marginal_admission',deadline=1.5-1e-9)['gain'],0)

    def test_harmful_fast_review_accounting(self):
        latent=dict(initial_error=np.array([False,True]),correction=np.array([False,True]),
                    harm=np.array([True,False]),duration_uniform=np.array([.4,.4]))
        result=evaluate(latent,-1,'marginal_admission')
        self.assertEqual(result['gain'],-.5)
        self.assertEqual(result['loss'],1)
        self.assertEqual(result['harmful_changes'],.5)
        self.assertEqual(result['corrections'],0)
        self.assertEqual(result['timely_fraction'],.5)
        self.assertEqual(evaluate(latent,-1,'joint_reference')['loss'],.5)

    def test_replay_and_paired_potential_outcomes(self):
        latent=potential_outcomes(123,32)
        duplicate=potential_outcomes(123,32)
        for key in latent:self.assertTrue(np.array_equal(latent[key],duplicate[key]))
        for theta in THETAS:
            self.assertEqual(evaluate(latent,theta,'marginal_admission'),
                             evaluate(duplicate,theta,'marginal_admission'))
        # Coupling changes timing only; potential correction/harm mass remains fixed.
        rates=[evaluate(latent,t,'marginal_admission') for t in THETAS]
        for key in ('initial_error_rate','potential_correction_mass','potential_harm_mass'):
            self.assertEqual(len({r[key] for r in rates}),1)

    def test_invalid_coupling_rejected(self):
        for theta in (-1.01,1.01,float('nan'),float('inf')):
            self.assertRaises(ValueError,fast_probabilities,theta)

if __name__=='__main__':unittest.main()
