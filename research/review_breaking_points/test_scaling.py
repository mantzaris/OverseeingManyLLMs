"""Independent small-instance correctness and time-unit checks for experiment C."""
import itertools
import json
from pathlib import Path
import math
import unittest
from dataclasses import replace

from research.review_breaking_points.scaling import Job, beam, exact, heuristic, order_value


class ScalingTests(unittest.TestCase):
    def jobs(self):
        return (Job(0,1,2,.6,.8,.1,4), Job(1,1,1,.6,.8,.1,2),
                Job(2,2,3,.6,.8,.1,3), Job(3,.5,1.5,.2,.8,.1,1))

    def test_small_exact_matches_independent_exhaustion(self):
        jobs=self.jobs()
        best=0
        for length in range(len(jobs)+1):
            for order in itertools.permutations(jobs,length):
                time=0
                values=[]
                for job in order:
                    time+=job.duration
                    if time>job.deadline:break
                    values.append(job.value)
                else:best=max(best,math.fsum(values))
        plan=exact(jobs,10)
        self.assertTrue(plan.complete)
        self.assertAlmostEqual(plan.value,best)

    def test_timeout_has_valid_incumbent(self):
        jobs=self.jobs()
        for function in (lambda:exact(jobs,0),lambda:beam(jobs,2,0)):
            plan=function()
            self.assertFalse(plan.complete)
            self.assertEqual(plan.value,order_value(jobs,plan.order)[0])
            self.assertGreaterEqual(plan.value,heuristic(jobs,'greedy').value)

    def test_deadline_equality_and_positive_delay(self):
        job=Job(0,1,1,1,1,0,1)
        self.assertEqual(order_value((job,),(0,),0)[0],1)
        self.assertEqual(order_value((job,),(0,),1e-9)[0],0)

    def test_skip_expired_job_preserves_later_opportunity(self):
        jobs=(Job(0,1,1,1,1,0,1),Job(1,1,3,1,1,0,2))
        value,done,service=order_value(jobs,(0,1),.5)
        self.assertEqual((value,done,service),(2,(1,),1))

    def test_harmful_review_is_not_admitted(self):
        job=Job(0,1,2,.1,.1,.9,10)
        for plan in (exact((job,),1),beam((job,),2,1),heuristic((job,),'edf')):
            self.assertEqual(plan.order,())
            self.assertEqual(plan.value,0)

    def test_nonnegative_delay_never_increases_fixed_order_value(self):
        # Skipping an expired low-value job can free capacity for a later job,
        # so only the frozen feasible plan (all initially planned jobs timely)
        # has the simple subset property used here.
        jobs=self.jobs()
        plan=exact(jobs,1)
        for delay in (.1,.5,1,10):
            value,done,_=order_value(jobs,plan.order,delay)
            self.assertLessEqual(value,plan.value)
            self.assertTrue(set(done)<=set(plan.order))

    def test_beam_incumbent_never_worse_than_greedy(self):
        jobs=self.jobs()
        self.assertGreaterEqual(beam(jobs,1,1).value,heuristic(jobs,'greedy').value)

    def test_saved_confirmation_replays(self):
        root=Path(__file__).resolve().parents[2]/'artifacts/review_breaking_points/scaling/raw'
        paths=sorted(root.glob('*.json'))
        if not paths:self.skipTest('No saved confirmation artifacts')
        for path in paths:
            payload=json.loads(path.read_text())
            jobs={j['id']:j for j in payload['jobs']}
            outcomes=payload['outcomes']
            for row in payload['rows']:
                clock=0 if row['seconds_per_tick']==0 else row['plan']['elapsed_seconds']/row['seconds_per_tick']
                loss=sum(j['weight']*outcomes[str(i)]['error'] for i,j in jobs.items())
                count=0
                for i in row['plan']['order']:
                    job=jobs[i]
                    if clock+job['duration']<=job['deadline']:
                        clock+=job['duration'];count+=1
                        outcome=outcomes[str(i)]
                        loss+=job['weight']*(int(outcome['harm'])-int(outcome['correction']))
                self.assertEqual(count,row['completed'],str(path))
                self.assertAlmostEqual(loss,row['realized_loss'],msg=str(path))


if __name__=='__main__':unittest.main()
