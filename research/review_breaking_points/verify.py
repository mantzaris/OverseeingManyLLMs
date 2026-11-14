"""Read-only audit of the new evidence package; historical files are not written."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
from datetime import datetime

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'artifacts/review_breaking_points'
BASE_REVISION='70899b8de473778b7563fcfc327ec009e7ae078c'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def verify():
    # Compare against the starting revision, including after the final commit.
    changed=subprocess.check_output(['git','diff',BASE_REVISION,'--name-only','--',
        'paper','overseeing','configs','artifacts/stage7_empirical','artifacts/stage5_practical',
        'artifacts/stage6_robustness'],cwd=ROOT,text=True).splitlines()
    assert not changed,('historical paths changed',changed)
    ab=BASE/'ab'; decl=read(ab/'confirmation_declaration.json')
    assert sha(ab/'confirmation_declaration.json')==(ab/'confirmation_declaration.sha256').read_text().strip()
    for name,digest in decl['source_sha256'].items():
        assert sha(ROOT/name)==digest,name
    completed=read(ab/'confirmation/completion.json')
    assert datetime.fromisoformat(decl['frozen_utc'])<datetime.fromisoformat(completed['completed_utc'])
    total=0
    for condition in decl['conditions']:
        path=ab/'confirmation'/(condition['condition_id']+'.csv.gz')
        assert sha(path)==completed['files'][path.name],path
        with gzip.open(str(path),'rt') as f: data=list(csv.DictReader(f))
        policies=10 if condition['family']=='A' else (8 if condition['family']=='B' else 7)
        assert len(data)==policies*len(decl['seeds']),path
        groups={}
        for row in data:
            seed=int(row['seed']);groups.setdefault(seed,[]).append(row)
            for key in ('loss','initial_loss','expected_loss','true_expected_gain','estimated_gain','realized_gain'):
                assert math.isfinite(float(row[key])),(path,key)
            assert math.isclose(float(row['loss']),float(row['initial_loss'])-float(row['realized_gain']),abs_tol=1e-10)
            if row['policy']=='no_review':
                assert float(row['loss'])==float(row['initial_loss'])
                assert float(row['timely_reviews'])==float(row['harmful_changes'])==0
        assert set(groups)==set(decl['seeds'])
        for group in groups.values():
            assert len({float(row['initial_loss']) for row in group})==1
            assert len({(row['admission'],row['policy']) for row in group})==policies
        total+=len(data)
    scaling=BASE/'scaling';cfg=read(scaling/'frozen_configuration.json')
    assert read(ROOT/'research/review_breaking_points/configs_scaling.json')==cfg
    assert sha(ROOT/'research/review_breaking_points/scaling.py')==cfg['source_sha256']
    start=read(scaling/'run_started.json')
    assert start['config_sha256']==sha(ROOT/'research/review_breaking_points/configs_scaling.json')
    assert datetime.fromisoformat(cfg['frozen_utc'])<=datetime.fromisoformat(start['environment']['utc'])
    n_scaling=len(list((scaling/'raw').glob('*.json')))
    assert n_scaling==len(set(cfg['exact_sizes']+cfg['large_sizes']))*cfg['confirmation_replicates']
    for name,digest in read(scaling/'run_completed.json')['artifact_sha256'].items():
        assert sha(scaling/name)==digest,name
    empirical=read(BASE/'empirical/historical_summary.json')
    assert empirical['historical_traces_verified']==3888
    assert empirical['counts']['correction']==1 and empirical['counts']['harm']==6
    for name,digest in empirical['source_sha256'].items():assert sha(ROOT/name)==digest,name
    result={'status':'verified','historical_paths_unchanged':True,'ab_policy_rows':total,
            'ab_conditions':len(decl['conditions']),'ab_independent_seed_count':len(decl['seeds']),
            'scaling_independent_queues':n_scaling,'historical_hvac_traces_replayed':3888}
    reviewer=BASE/'reviewer'
    if (reviewer/'summary.json').exists():
        freeze=read(reviewer/'evaluation_freeze.json')
        files=list((reviewer/'development').glob('*.json'))+list((reviewer/'evaluation').glob('*.json'))
        assert len(files)==78
        for file in files:
            record=read(file)
            split=file.parent.name
            runtime=read(reviewer/(split+'_runtime.json'))
            assert record['config_sha256']==runtime['config_sha256']
            assert sha(reviewer/'source_snapshot'/(split+'_config.json'))==runtime['config_sha256']
            assert sha(reviewer/'source_snapshot'/(split+'_reviewer.py'))==runtime['inference_code_sha256']
            if file.parent.name=='evaluation':
                assert record['config_sha256']==freeze['configuration_sha256']
                assert datetime.fromisoformat(record['started_utc'])>datetime.fromisoformat(freeze['frozen_utc'])
            else:
                assert sha(file)==freeze['development_records_sha256'][file.name]
                assert datetime.fromisoformat(record['finished_utc'])<datetime.fromisoformat(freeze['frozen_utc'])
        snapshots=list((reviewer/'source_snapshot').glob('*reviewer.py'))
        assert any(sha(p)==freeze['inference_code_sha256'] for p in snapshots),'frozen inference source missing'
        result['new_reviewer_calls']=len(files)
    print(json.dumps(result,indent=2,sort_keys=True))
    return result

if __name__=='__main__':verify()
