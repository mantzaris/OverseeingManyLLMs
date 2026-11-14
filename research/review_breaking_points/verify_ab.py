"""Check immutable manifests and deterministic saved-output replay samples."""
import json
from datetime import datetime, timezone
from .core import simulate
from .experiments_ab import OUT, ROOT, make_scenario, read_rows, save, sha


def main():
    declaration=json.loads((OUT/'confirmation_declaration.json').read_text())
    assert sha(OUT/'confirmation_declaration.json')==(OUT/'confirmation_declaration.sha256').read_text().strip()
    for name,expected in declaration['source_sha256'].items():assert sha(ROOT/name)==expected,name
    manifest=json.loads((OUT/'confirmation/completion.json').read_text())
    for name,expected in manifest['files'].items():assert sha(OUT/'confirmation'/name)==expected,name
    chosen={declaration['seeds'][0],declaration['seeds'][len(declaration['seeds'])//2],declaration['seeds'][-1]}
    rows_checked=total_rows=0
    for c in declaration['conditions']:
        for r in read_rows(OUT/'confirmation'/(c['condition_id']+'.csv.gz')):
            total_rows+=1
            seed=int(r['seed'])
            if seed not in chosen:continue
            public,truth,latent=make_scenario(c,seed)
            result=simulate(tuple(truth.values()) if r['policy']=='true_search' else public,truth,latent,
                            'search' if r['policy']=='true_search' else r['policy'],c['capacity'],r['admission'],random_seed=seed+9181)
            for metric,value in result.items():
                assert abs(value-r[metric])<1e-10,(c['condition_id'],seed,r['policy'],metric,value,r[metric])
            rows_checked+=1
    save(OUT/'replay_audit.json',dict(verified_utc=datetime.now(timezone.utc).isoformat(),all_manifests_match=True,
        conditions=len(declaration['conditions']),total_rows=total_rows,sampled_rows_replayed=rows_checked,
        seed_selection='first, middle and last declared confirmation scenario in every condition; every policy/admission',
        limitation='manifest checks all raw files; deterministic recomputation is a declared sample, not every confirmation row'))
    print('Verified',total_rows,'raw rows;',rows_checked,'sampled rows replay exactly')


if __name__=='__main__':main()
