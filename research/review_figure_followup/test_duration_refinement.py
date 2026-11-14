import json
from dataclasses import replace
from pathlib import Path
import unittest

from research.review_breaking_points.core import Request, PotentialOutcome, simulate
from research.review_figure_followup.duration_refinement import scenario, evaluate, condition, validate_freeze, OUT


class DurationRefinementTests(unittest.TestCase):
    def test_true_process_fixed_across_estimates(self):
        public,truth,latent=scenario(1.,1715000)
        for ratio in (.5,.749,.75,.751,1.25):
            changed,other_truth,other_latent=scenario(ratio,1715000)
            self.assertEqual(truth,other_truth);self.assertEqual(latent,other_latent)
            for a,b in zip(public,changed):
                self.assertEqual(replace(a,duration=b.duration),b)
                self.assertAlmostEqual(b.duration,a.duration*ratio)

    def test_scenario_draws_are_replayable(self):
        for ratio in (.5,.75,1.):
            self.assertEqual(evaluate(ratio,1715001,'search',True),evaluate(ratio,1715001,'search',True))

    def test_known_durations_never_create_late_service(self):
        for seed in range(1715000,1715024):
            for policy in ('edf','greedy','search'):
                row=evaluate(1.,seed,policy)
                self.assertEqual(row['deadline_misses'],0)
                self.assertEqual(row['late_service_ticks'],0)
                self.assertAlmostEqual(row['forecast_gain_gap'],0)
                self.assertEqual(row['initial_planned_reviews'],row['initial_plan_timely_actual'])

    def test_false_feasibility_and_full_late_service(self):
        request=Request('a',0,1.5,1.5,1,1,0,3)
        truth={'a':replace(request,duration=2)}
        latent={'a':PotentialOutcome(True,True,False,2)}
        result=simulate([request],truth,latent,'search',record_events=True)
        self.assertEqual(result['deadline_misses'],1)
        self.assertEqual(result['loss'],3)
        self.assertEqual(result['review_time'],2)
        # Inclusive equality admits at1.5; a slightly higher estimate refuses.
        no=simulate([replace(request,duration=1.502)],truth,latent,'search')
        self.assertEqual(no['completed_reviews'],0)

    def test_saved_freeze_keeps_historical_sources_unchanged(self):
        if (OUT/'declaration.json').exists():
            cfg=validate_freeze(OUT)
            self.assertIn('research/review_breaking_points/core.py',cfg['source_sha256'])

if __name__=='__main__':unittest.main()
