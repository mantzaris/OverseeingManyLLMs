"""Fallible terminal review; public scheduling and hidden evaluation are separate.

All times are abstract ticks. Completion exactly at the cutoff is timely.
No feedback-dependent language-model rollout is claimed by this simulator.
"""
from dataclasses import dataclass, replace
import math
import random

POLICIES = ('no_review', 'fcfs', 'edf', 'uncertainty', 'greedy', 'random', 'search')


@dataclass(frozen=True)
class Request:
    request_id: str
    arrival: float
    deadline: float
    duration: float
    p: float
    c: float
    h: float
    weight: float = 1.0
    authority: float = 1.0

    def __post_init__(self):
        numbers = (self.arrival,self.deadline,self.duration,self.p,self.c,self.h,self.weight,self.authority)
        if not all(math.isfinite(x) for x in numbers):
            raise ValueError('public numeric fields must be finite')
        if not all(0 <= x <= 1 for x in (self.p,self.c,self.h,self.authority)):
            raise ValueError('probabilities and corrective authority must lie in [0,1]')
        if self.duration <= 0 or self.weight < 0 or self.deadline < self.arrival:
            raise ValueError('positive duration, nonnegative weight and deadline >= arrival required')

    @property
    def gain(self):
        return self.weight * (self.authority*self.p*self.c - (1-self.p)*self.h)

    @property
    def tie(self):
        return self.arrival, self.request_id

    def benefit(self, finish):
        return self.gain if finish <= self.deadline else 0.0


@dataclass(frozen=True)
class PotentialOutcome:
    """Never passed to a scheduling function. One fixed draw per scenario/job."""
    initial_error: bool
    corrects: bool
    harms: bool
    duration: float

    def __post_init__(self):
        if not math.isfinite(self.duration) or self.duration <= 0:
            raise ValueError('realized duration must be finite and positive')


def plan(policy, requests, now=0.0, other_free=(), admission='signed', rng=None):
    """Plan only the released current queue; return selected order and effort.

    Search exactly maximizes the *estimated* additive objective under deterministic
    estimated durations, over positive feasible prefixes. For risk-only admission
    the admission/objective value is weight*authority*p*c: harm is ignored on purpose.
    Multi-server order assigns each next request to the earliest free server. The
    simulator dispatches only the first and replans, as in the historical paper.
    """
    if policy not in POLICIES:
        raise ValueError('unknown policy')
    if admission not in ('signed', 'risk'):
        raise ValueError('unknown admission')
    if any(type(r) is not Request or r.arrival > now for r in requests):
        raise ValueError('scheduler accepts released public Request objects only')
    if any(r.duration <= 0 for r in requests):
        raise ValueError('duration must be positive')
    public = tuple(sorted(requests, key=lambda r:r.tie))
    if admission == 'risk':
        public = tuple(replace(r, h=0.0) for r in public)
    eligible = tuple(r for r in public if r.benefit(now+r.duration) > 0)
    if policy == 'no_review' or not eligible:
        return (), 1
    if policy == 'fcfs':
        return (eligible[0].request_id,), len(eligible)
    if policy == 'edf':
        return (min(eligible,key=lambda r:(r.deadline,r.tie)).request_id,), len(eligible)
    if policy == 'uncertainty':
        return (min(eligible,key=lambda r:(-r.p,r.tie)).request_id,), len(eligible)
    if policy == 'greedy':
        return (min(eligible,key=lambda r:(-r.benefit(now+r.duration),r.tie)).request_id,), len(eligible)
    if policy == 'random':
        if rng is None:
            raise ValueError('random policy requires explicit seeded RNG')
        return (rng.choice(eligible).request_id,), len(eligible)
    if len(eligible) > 8:
        raise ValueError('A/B exact reference is bounded at eight eligible jobs')
    best_key = (0.0, 0, ())
    best_order = ()
    nodes = 0
    def visit(order, remaining, free, values):
        nonlocal best_key, best_order, nodes
        nodes += 1
        key = (-math.fsum(values), len(order), tuple(r.tie for r in order))
        if key < best_key:
            best_key, best_order = key, tuple(r.request_id for r in order)
        slot = min(range(len(free)), key=lambda k:(free[k],k))
        for j,r in enumerate(remaining):
            finish = free[slot] + r.duration
            benefit = r.benefit(finish)
            if benefit > 0:
                next_free = list(free)
                next_free[slot] = finish
                visit(order+(r,), remaining[:j]+remaining[j+1:], tuple(next_free), values+(benefit,))
    visit((), eligible, (now,)+tuple(other_free), ())
    return best_order, nodes


def simulate(requests, truth, outcomes, policy, capacity=1, admission='signed',
             random_seed=0, record_events=False):
    """Event simulation with actual service times, no future arrivals at dispatch.

    While a review runs, later releases wait. Active reviews continue; no planning
    delay is charged in A/B (C studies that separately). An expired running review
    still occupies its reviewer until completion, but cannot change terminal loss.
    True expected gain conditions on the selected schedule/durations; it is valid
    because A/B durations are independent of initial correctness/reviewer quality.
    """
    if capacity < 1 or int(capacity) != capacity:
        raise ValueError('capacity must be a positive integer')
    requests = tuple(requests)
    if len({r.request_id for r in requests}) != len(requests):
        raise ValueError('duplicate request IDs')
    truth = dict(truth)
    outcomes = dict(outcomes)
    if set(truth) != {r.request_id for r in requests} or set(outcomes) != set(truth):
        raise ValueError('public, true and potential-outcome IDs must match')
    pending = {r.request_id:r for r in requests}
    active = []
    completed = set()
    timely = set()
    events = []
    corrections = harms = 0
    realized_gain = true_gain = estimated_gain = 0.0
    review_time = 0.0
    nodes = 0
    now = min((r.arrival for r in requests), default=0.0)
    rng = random.Random(random_seed)
    final_time = max((r.deadline for r in requests), default=0.0)
    while pending or active:
        for finish, rid, start, expected_finish in sorted(active):
            if finish <= now:
                active.remove((finish,rid,start,expected_finish))
                completed.add(rid)
                r = truth[rid]
                o = outcomes[rid]
                is_timely = finish <= r.deadline
                if is_timely:
                    timely.add(rid)
                    corrected = o.initial_error and o.corrects
                    harmed = (not o.initial_error) and o.harms
                    corrections += int(corrected)
                    harms += int(harmed)
                    realized_gain += r.weight*(r.authority*int(corrected)-int(harmed))
                    true_gain += r.gain
                if record_events:
                    events.append(dict(event='finish',request_id=rid,time=finish,timely=is_timely))
        for rid in list(pending):
            if pending[rid].deadline < now:
                pending.pop(rid)
        for _ in range(capacity-len(active)):
            released = [r for r in pending.values() if r.arrival <= now]
            # Only expected finish times, not hidden realized durations, are public.
            other_free = [max(now,x[3]) for x in active] + [now]*(capacity-len(active)-1)
            order, effort = plan(policy,released,now,other_free,admission,rng)
            nodes += effort
            if not order:
                break
            r = pending.pop(order[0])
            o = outcomes[r.request_id]
            active.append((now+o.duration,r.request_id,now,now+r.duration))
            review_time += o.duration
            estimated_gain += (r.weight*r.authority*r.p*r.c if admission=='risk' else r.gain)
            if record_events:
                events.append(dict(event='start',request_id=r.request_id,time=now,
                                   finish=now+o.duration,deadline=r.deadline,
                                   estimated_gain=r.gain,true_gain=truth[r.request_id].gain))
        future = [x[0] for x in active if x[0] > now]
        future += [r.arrival for r in pending.values() if r.arrival > now]
        if not future:
            break
        now = min(future)
    initial_loss = math.fsum(r.weight*int(outcomes[rid].initial_error) for rid,r in truth.items())
    expected_initial = math.fsum(r.weight*r.p for r in truth.values())
    true_useful = {rid for rid,r in truth.items() if r.gain > 0}
    result = dict(loss=initial_loss-realized_gain,initial_loss=initial_loss,
                  expected_loss=expected_initial-true_gain,true_expected_gain=true_gain,
                  estimated_gain=estimated_gain,realized_gain=realized_gain,
                  corrections=corrections,harmful_changes=harms,completed_reviews=len(completed),
                  timely_reviews=len(timely),deadline_misses=len(completed-timely),
                  expired_opportunities=len(true_useful-timely),review_time=review_time,
                  utilization=review_time/(capacity*max(final_time,now,1e-12)),
                  plans_examined=nodes)
    if record_events:
        result['events'] = events
    return result
