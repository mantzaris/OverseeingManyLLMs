"""Separate, bounded Phi reviewer intervention; never regenerates the saved proposer.

prepare runs locally; infer runs on the verified GPU; analyze runs locally.
No historical GPU launcher, hardware guard, output or deadline is modified.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

BASE = Path('artifacts/review_breaking_points/reviewer')
SOURCE = Path('artifacts/stage7_empirical')
CONFIG = Path('research/review_breaking_points/configs_reviewer.json')


def now(): return datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')



def normalize_review(text):
    """Development-frozen adapter: one complete initial JSON object only.

    Trailing prose is ignored, never searched for a preferred later diagnosis.
    Incomplete initial objects, leading prose, bad categories and invalid JSON fail.
    """
    from overseeing.hvac import parse
    try:
        obj, end = json.JSONDecoder().raw_decode(text.lstrip())
        candidate = json.dumps(obj)
        return candidate if parse(candidate) != 'invalid' else ''
    except (ValueError, TypeError):
        return ''


def adapted_records(records):
    return {key: dict(rec, review=normalize_review(rec['review'])) for key,rec in records.items()}



def fit_with_preservation(cases, records):
    """Use the deployed invalid-response fallback in development gain targets."""
    from overseeing.hvac import fit, parse
    fit_records={key:dict(rec,review=rec['proposal'] if parse(rec['review'])=='invalid' else rec['review'])
                 for key,rec in records.items()}
    return fit(cases,fit_records)

def prepare():
    import runpy
    historical = runpy.run_path("scripts/hvac_infer.py")
    SYSTEM, REVIEW = historical["SYSTEM"], historical["REVIEW"]
    cases=json.loads((SOURCE/'cases.json').read_text())
    names={'sat':'supply_air_temperature','heat_sp':'supply_heating_setpoint','cool_sp':'supply_cooling_setpoint','outdoor':'outdoor_temperature','mixed':'mixed_air_temperature','return':'return_air_temperature','fan':'fan_speed_command','damper':'outdoor_damper_command','cool_valve':'cooling_valve_command','heat_valve':'heating_valve_command'}
    sources={str(SOURCE/'cases.json'):sha(SOURCE/'cases.json')}
    for split in ('development','evaluation'):
        tasks=[]
        for case in cases:
            if case['split']!=split:continue
            path=SOURCE/('development_revision1' if split=='development' else split)/(case['case_id']+'.json')
            record=json.loads(path.read_text());sources[str(path)]=sha(path)
            public=dict(case['public'])
            public['readings']={names[k]:dict(zip(public['statistic_order'],v)) for k,v in public['readings'].items()}
            public.pop('statistic_order')
            message=REVIEW+'\nEvidence: '+json.dumps(public,separators=(',',':'))+'\nProposal: '+record['proposal']
            tasks.append(dict(case_id=case['case_id'],proposal=record['proposal'],messages=[dict(role='system',content=SYSTEM),dict(role='user',content=message)]))
        write(BASE/(split+'_tasks.json'),tasks)
    write(BASE/'preparation.json',dict(created_utc=now(),source_sha256=sources,
        scope='78 new reviewer calls only; fixed saved proposer; evaluation explicitly retrospective',
        public_task_files=['development_tasks.json','evaluation_tasks.json']))


def infer(split, directory):
    import torch
    import transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM
    directory=Path(directory); cfg=json.loads((directory/'configs_reviewer.json').read_text())
    tasks=json.loads((directory/(split+'_tasks.json')).read_text())
    assert len(tasks)==cfg['n_development' if split=='development' else 'n_evaluation']
    gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total,memory.used,driver_version','--format=csv,noheader,nounits'],text=True).strip()
    rows=list(csv.reader(gpu.splitlines(),skipinitialspace=True))
    assert len(rows)==1 and rows[0][0] in ('NVIDIA RTX 6000 Ada Generation','NVIDIA L40S')
    assert float(rows[0][1])>=45000 and torch.cuda.device_count()==1
    assert torch.cuda.is_bf16_supported() and torch.cuda.get_device_capability(0)[0]>=8
    with torch.inference_mode():
        x=torch.ones((32,32),device='cuda',dtype=torch.bfloat16)
        assert (x@x)[0,0].item()==32
    if split=='evaluation':
        freeze=json.loads((directory/'evaluation_freeze.json').read_text())
        assert freeze['configuration_sha256']==sha(directory/'configs_reviewer.json')
        assert freeze['inference_code_sha256']==sha(directory/'reviewer.py')
        assert freeze['tasks_sha256']==sha(directory/'evaluation_tasks.json')
    deadline=time.monotonic()+cfg['max_wall_seconds']
    out=directory/split;out.mkdir(exist_ok=True)
    metadata=dict(started_utc=now(),gpu=gpu,torch=torch.__version__,transformers=transformers.__version__,
       python=platform.python_version(),cuda=torch.version.cuda,model=cfg['model'],revision=cfg['revision'],
       precision='bfloat16',device='cuda:0',cpu_offload=False,quantization=False,attention='sdpa',
       hardware_checks='one allowed GPU >=45000 MiB, native CUDA BF16, BF16 matmul',
       config_sha256=sha(directory/'configs_reviewer.json'),tasks_sha256=sha(directory/(split+'_tasks.json')),
       inference_code_sha256=sha(directory/'reviewer.py'))
    write(directory/(split+'_runtime.json'),metadata)
    tokenizer=AutoTokenizer.from_pretrained(cfg['model'],revision=cfg['revision'],trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(cfg['model'],revision=cfg['revision'],trust_remote_code=False,
        torch_dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda:0').eval()
    assert all(p.device.type=='cuda' and p.dtype==torch.bfloat16 for p in model.parameters())
    successes=0
    for task in tasks:
        path=out/(task['case_id']+'.json')
        if path.exists():continue
        if time.monotonic()>=deadline:raise RuntimeError('Declared wall-time budget exhausted')
        seed=int(hashlib.sha256(('phi-review-'+task['case_id']).encode()).hexdigest()[:8],16)%2147483647
        torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
        inputs=tokenizer.apply_chat_template(task['messages'],add_generation_prompt=True,tokenize=True,return_dict=True,return_tensors='pt').to('cuda')
        assert inputs['input_ids'].shape[1]<=cfg['max_input_tokens']
        started=now();tick=time.perf_counter()
        with torch.inference_mode():
            output=model.generate(**inputs,max_new_tokens=cfg['max_new_tokens'],do_sample=True,
               temperature=cfg['temperature'],top_p=cfg['top_p'],top_k=0,pad_token_id=tokenizer.eos_token_id)
        torch.cuda.synchronize()
        continuation=output[0,inputs['input_ids'].shape[1]:]
        text=tokenizer.decode(continuation,skip_special_tokens=True)
        write(path,dict(case_id=task['case_id'],proposal=task['proposal'],review=text,messages=task['messages'],
            seed=seed,started_utc=started,finished_utc=now(),elapsed_seconds=time.perf_counter()-tick,
            prompt_tokens=int(inputs['input_ids'].shape[1]),completion_tokens=len(continuation),
            config_sha256=metadata['config_sha256'],attempt=1))
        successes+=1
        print(task['case_id'],len(continuation),flush=True)
    metadata.update(finished_utc=now(),new_calls=successes,total_records=len(list(out.glob('*.json'))),
        peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved())
    write(directory/(split+'_runtime.json'),metadata)
    (directory/'requirements.actual.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))


def freeze():
    # Only after the development outputs exist; no evaluation result may exist.
    assert len(list((BASE/'development').glob('*.json')))==24
    assert not list((BASE/'evaluation').glob('*.json'))
    write(BASE/'evaluation_freeze.json',dict(frozen_utc=now(),configuration_sha256=sha(CONFIG),
      inference_code_sha256=sha(__file__),tasks_sha256=sha(BASE/'evaluation_tasks.json'),
      source_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
      decision='Keep exact historical review instructions and decoding; dev-only format adapter reads a complete leading JSON object and ignores trailing prose. Strict parser is retained as sensitivity.',
      development_records_sha256={p.name:sha(p) for p in sorted((BASE/'development').glob('*.json'))},
      parser_development_evidence={'strict_invalid':20,'prefix_invalid':4,'development_windows':24},
      analysis_label='retrospective model-family intervention on previously examined evaluation cases',
      primary_metric='day-block paired review-everything final correctness difference vs historical Qwen reviewer',
      uncertainty='5000 mode-stratified day-block bootstrap draws, seed 20261114',
      secondary_metrics=['correction probability given initial error','harm probability given initially correct','signed-gain admission replay one slot two ticks']))



def verify():
    """Offline provenance audit against executed snapshots, not edited analysis code."""
    freeze=json.loads((BASE/'evaluation_freeze.json').read_text())
    assert sha(BASE/'source_snapshot/evaluation_reviewer.py')==freeze['inference_code_sha256']
    assert sha(BASE/'source_snapshot/evaluation_config.json')==freeze['configuration_sha256']
    assert sha(BASE/'evaluation_tasks.json')==freeze['tasks_sha256']
    allrows=[]
    for split in ('development','evaluation'):
        metadata=json.loads((BASE/(split+'_runtime.json')).read_text())
        tasks=json.loads((BASE/(split+'_tasks.json')).read_text())
        expected={t['case_id']:t for t in tasks}
        records=[json.loads(p.read_text()) for p in sorted((BASE/split).glob('*.json'))]
        assert {r['case_id'] for r in records}==set(expected)
        assert len(records)==len(tasks)
        assert metadata['inference_code_sha256']==sha(BASE/('source_snapshot/'+split+'_reviewer.py'))
        assert metadata['config_sha256']==sha(BASE/('source_snapshot/'+split+'_config.json'))
        assert metadata['tasks_sha256']==sha(BASE/(split+'_tasks.json'))
        for record in records:
            assert record['messages']==expected[record['case_id']]['messages']
            assert record['proposal']==expected[record['case_id']]['proposal']
            assert record['attempt']==1
            assert record['config_sha256']==metadata['config_sha256']
            if split=='evaluation':
                assert record['started_utc']>freeze['frozen_utc']
            else:
                assert record['finished_utc']<freeze['frozen_utc']
                assert sha(BASE/split/(record['case_id']+'.json'))==freeze['development_records_sha256'][record['case_id']+'.json']
        allrows.extend(records)
    assert len(allrows)==78
    result=dict(verified_utc=now(),records=78,development=24,evaluation=54,
        freeze_precedes_all_evaluation_generations=True,all_development_precedes_freeze=True,
        prompts_match_public_tasks=True,executed_source_config_hashes_match=True,
        all_attempt_numbers_one=True,total_prompt_tokens=sum(r['prompt_tokens'] for r in allrows),
        total_completion_tokens=sum(r['completion_tokens'] for r in allrows),
        total_generation_seconds=sum(r['elapsed_seconds'] for r in allrows))
    write(BASE/'verification.json',result)
    return result

def analyze():
    import numpy as np
    from overseeing.hvac import simulate
    from research.review_breaking_points.empirical import estimates,transition_rows,load_records
    cases=json.loads((SOURCE/'cases.json').read_text()); result={}
    records={}
    strict_records={}
    for split in ('development','evaluation'):
        subset=[c for c in cases if c['split']==split]
        rec={c['case_id']:json.loads((BASE/split/(c['case_id']+'.json')).read_text()) for c in subset}
        strict_records[split]=rec
        result[split+'_strict_parser'],_=estimates(transition_rows(subset,rec))
        rec=adapted_records(rec)
        records[split]=rec
        rows=transition_rows(subset,rec); summary,samples=estimates(rows)
        result[split]=summary
        np.savez_compressed(BASE/(split+'_grouped_bootstrap.npz'),samples=samples)
        with (BASE/(split+'_transitions.csv')).open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    estimator=fit_with_preservation([c for c in cases if c['split']=='development'],records['development'])
    write(BASE/'development_estimator.json',estimator)
    ev=[c for c in cases if c['split']=='evaluation'];runs=sorted({c['run_id'] for c in ev})
    policies=('no_review','fcfs','edf','uncertainty','greedy','search');replays=[]
    for run in runs:
        for policy in policies:
            replays.append(simulate([c for c in ev if c['run_id']==run],records['evaluation'],estimator,policy,2,1,'model'))
    (BASE/'policy_replays.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in replays))
    result['parsing']='complete initial JSON object, trailing prose ignored; development-frozen; invalid preserves proposal'
    result['policy_means']={p:{k:float(np.mean([r[k] for r in replays if r['policy']==p])) for k in ('loss','completed_reviews','corrections','harmful_reviews')} for p in policies}
    old=transition_rows(ev,adapted_records(load_records('evaluation')));new=transition_rows(ev,records['evaluation'])
    delta=np.array([sum(n['final_correct']-o['final_correct'] for n,o in zip(new,old) if n['run_id']==run)/3 for run in runs])
    groups=[[i for i,run in enumerate(runs) if next(c['source_mode'] for c in ev if c['run_id']==run)==mode] for mode in ('SZCAV','SZVAV')]
    rng=np.random.default_rng(20261114);indices=np.concatenate([rng.choice(g,(5000,len(g))) for g in groups],axis=1)
    result['retrospective_paired_accuracy_difference_phi_minus_qwen']=dict(estimate=float(delta.mean()),low=float(np.quantile(delta[indices].mean(1),.025)),high=float(np.quantile(delta[indices].mean(1),.975)))
    write(BASE/'summary.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('prepare','infer','freeze','analyze','verify'));parser.add_argument('--split',choices=('development','evaluation'));parser.add_argument('--directory',default=str(BASE));args=parser.parse_args()
    if args.command=='prepare':prepare()
    elif args.command=='infer':infer(args.split,args.directory)
    elif args.command=='freeze':freeze()
    elif args.command=='verify':print(json.dumps(verify(),indent=2))
    else:analyze()
