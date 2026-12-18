"""Local outcome journal. Tracks observed failures even when no lesson is accepted.
Contains only role, project, counts, keyed error fingerprints, and evidence hashes.
This is a cooperating-writer integrity check, not tamper-proof or a model training log.
"""
from pathlib import Path
import json, os
from .engine import canonical, digest, check_id

GENESIS='0'*64

def read_events(store):
    p=Path(store)/'runtime-events'/'outcomes.jsonl'
    if not p.exists(): return []
    if p.is_symlink(): raise ValueError('Outcome journal symlink refused')
    rows=[]; prev=GENESIS; seen=set()
    with p.open(encoding='utf-8') as f:
        for n,line in enumerate(f,1):
            r=json.loads(line); h=r.pop('hash',None)
            if r.get('seq')!=n or r.get('previous')!=prev or digest(r)!=h or r.get('run_id') in seen:
                raise ValueError('Outcome journal failed integrity check')
            r['hash']=h; rows.append(r); prev=h; seen.add(r['run_id'])
    return rows


def record(store,result,observations):
    """Caller holds store_lock. Idempotent on same run and evidence; refuses conflicting evidence."""
    existing=read_events(store)
    obs_digest=digest(observations)
    for r in existing:
        if r['run_id']==result['run_id']:
            if r['observation_digest']!=obs_digest or r['project']!=result['project']:
                raise ValueError('Conflicting outcome evidence for existing run')
            return r
    project=check_id(result['project']); run=check_id(result['run_id'])
    prior={(r['project'],o['role'],o['category'],o['key']) for r in existing for o in r['observations'] if o['status']=='fail' and o['key']}
    rows=[]
    for o in observations:
        failed=o['status']=='fail'; key=digest(o['mistake_key']) if failed and o.get('mistake_key') else None
        category=o.get('category') if failed else None
        rows.append({'id':o['id'],'role':o['role'],'status':o['status'],'category':category,'key':key,
                     'repeat_in_project':bool(key and (project,o['role'],category,key) in prior),
                     'repeat_across_projects':bool(key and any(p!=project and (ro,ca,k)==(o['role'],category,key) for p,ro,ca,k in prior))})
    r={'seq':len(existing)+1,'previous':existing[-1]['hash'] if existing else GENESIS,
       'project':project,'run_id':run,'observation_digest':obs_digest,'observations':rows}
    r['hash']=digest(r); p=Path(store)/'runtime-events'/'outcomes.jsonl';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='utf-8') as f:
        f.write(canonical(r)+'\n');f.flush();os.fsync(f.fileno())
    return r


def summarize(store,project=None):
    if project is not None: check_id(project)
    rows=[r for r in read_events(store) if project is None or r['project']==project]
    roles={}; run_history=[]
    for r in rows:
        local={}
        for o in r['observations']:
            a=roles.setdefault(o['role'],{'checks':0,'passed':0,'failed':0,'keyed_failures':0,'repeated_within_project':0,'repeated_across_projects':0,'categories':{}})
            b=local.setdefault(o['role'],{'checks':0,'passed':0,'failed':0});a['checks']+=1;b['checks']+=1
            if o['status']=='pass': a['passed']+=1;b['passed']+=1
            else:
                a['failed']+=1;b['failed']+=1;a['keyed_failures']+=bool(o['key'])
                a['repeated_within_project']+=o['repeat_in_project'];a['repeated_across_projects']+=o['repeat_across_projects']
                a['categories'][o['category']]=a['categories'].get(o['category'],0)+1
        run_history.append({'run_id':r['run_id'],'project':r['project'],'roles':local})
    for a in roles.values():
        a['observed_pass_rate']=a['passed']/a['checks']
        a['within_project_repeat_rate_among_keyed_failures']=a['repeated_within_project']/a['keyed_failures'] if a['keyed_failures'] else None
    return {'runs':len(rows),'roles':roles,'history':run_history,'note':'Operator-checked outcomes; changing task difficulty and unobserved errors prevent causal intelligence claims. Across-project counts are private analytics, never injected into model context.'}
