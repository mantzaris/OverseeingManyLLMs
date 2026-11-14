import json
from pathlib import Path
import unittest
from research.review_breaking_points.reviewer import adapted_records, normalize_review
from research.review_breaking_points.empirical import estimates, transition_rows


class ReviewerEvidenceTests(unittest.TestCase):
    def test_prefix_adapter_does_not_search_past_prose_or_repair_truncation(self):
        self.assertEqual(normalize_review('prose {"diagnosis":"normal"}'), '')
        self.assertEqual(normalize_review('{"diagnosis":"normal","reason":'), '')
        self.assertEqual(normalize_review('{"diagnosis":"unsupported"}'), '')
        self.assertEqual(json.loads(normalize_review(' {"diagnosis":"normal"}\nextra'))['diagnosis'], 'normal')
        self.assertEqual(json.loads(normalize_review('{"diagnosis":"normal"}{"diagnosis":"heating_valve"}'))['diagnosis'], 'normal')

    def test_invalid_preserves_proposal_but_abstention_can_harm(self):
        case=dict(case_id='x',run_id='day',source_mode='mode',source_label='normal')
        for review, expected in [('malformed',0), ('{"diagnosis":"abstain"}',1)]:
            rows=transition_rows([case],{'x':dict(proposal='{"diagnosis":"normal"}',review=review)})
            self.assertEqual(rows[0]['harm'],expected)

    def test_new_fit_preserves_invalid_review_instead_of_inventing_harm(self):
        from research.review_breaking_points.reviewer import fit_with_preservation
        cases=[dict(case_id='x',split='development',source_label='normal')]
        rec={'x':dict(proposal='{"diagnosis":"normal"}',review='invalid')}
        self.assertEqual(fit_with_preservation(cases,rec)['pooled']['gain'],0)

    def test_prepared_public_inputs_exclude_evaluator_metadata(self):
        root=Path('artifacts/review_breaking_points/reviewer')
        cases=json.loads(Path('artifacts/stage7_empirical/cases.json').read_text())
        by_id={c['case_id']:c for c in cases}
        for split in ('development','evaluation'):
            for task in json.loads((root/(split+'_tasks.json')).read_text()):
                self.assertEqual(set(task),{'case_id','messages','proposal'})
                message=task['messages'][1]['content']
                for key in ('source_label','source_date','source_mode','signals'):
                    self.assertNotIn('"'+key+'"',message)
                self.assertNotIn(by_id[task['case_id']]['source_date'],message)
                self.assertEqual(task['messages'][0]['role'],'system')

    def test_bootstrap_retains_day_count_and_paired_transitions(self):
        rows=[dict(case_id=str(i),run_id='day'+str(i//3),mode='mode',initial_error=1,correction=i%2,harm=0,final_correct=i%2,invalid=0) for i in range(12)]
        summary, samples=estimates(rows,draws=50)
        self.assertEqual(summary['n_day_blocks'],4)
        self.assertEqual(summary['n_windows'],12)
        self.assertTrue((samples[:,3]==samples[:,1]).all())

if __name__=='__main__':unittest.main()
