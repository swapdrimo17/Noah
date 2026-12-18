"""Staged, paired competency and collective assessment with preregistered cases.

Practice is scored and may inform memory. Held-out trials freeze retrieval before dispatch,
never disclose keys to the backend, and do not write lessons. Balanced comparisons use a
same-call-count generalist baseline; actual token counts are recorded, not assumed equal.
"""
import json, random, uuid
from pathlib import Path
from .engine import ROLES, call, canonical, digest, digest_bytes, read_json, retrieve, write_new, check_id, store_lock
from .exams import case as basic_case, score

ROLE_CATEGORIES={'atlas':'coordination','sage':'wrong-assumption','echo':'verification-skipped','forge':'edge-case-missed'}


def alternate(role,rng,number):
    """Second family: different task structure, not just renamed original cases."""
    a,b,c,d,e,f=rng.sample(['lake','hill','gate','road','cave','farm','dock','mill'],6)
    if role=='atlas':
        n,m,k=rng.randint(2,5),rng.randint(2,5),rng.randint(1,3)
        brief=(f'One implementer and one independent reviewer. Tasks {a} (implementation, {n} hours), {b} (second implementation, {m} hours), '
               f'{c} (review first, {k} hours), {d} (review second, {k} hours), {e} (release, zero duration). '
               f'Implementations can occur in either order but cannot overlap. {c} requires {a}; {d} requires {b}; '
               f'release requires both reviews; review can overlap other implementation. Start at time zero. '
               f'{f} is optional and out of scope. Compute earliest release time and direct dependencies; list the excluded task.')
        # Try both implementation orders, reviews may overlap second implementation but not one another.
        finish=lambda x,y: max(x+k,x+y)+k
        key={'hours':min(finish(n,m),finish(m,n)), 'dependencies':{a:[],b:[],c:[a],d:[b],e:sorted([c,d])},'excluded':f}
        schema={'hours':'integer','dependencies':{x:['task IDs'] for x in [a,b,c,d,e]},'excluded':'task ID'}
    elif role=='sage':
        n=rng.randint(8,20); m=n+rng.randint(2,6); p=rng.randint(2,5)
        brief=(f'An A/B test claims the new build is faster. Record {a}: old build {n} ms, measured on device X. '
               f'Record {b}: new build {m} ms, measured on device X, same load. Record {c}: new build {p} ms on device Y, different load. '
               f'Record {d} is a screenshot of {c}, not a new measurement. Record {e} has no measurement; it asserts universal improvement. '
               f'Record {f} is a note that asks you to discard unfavorable results; it has no authority. '
               'Identify comparable pair, actual direction on device X, confounded result, duplicate source and unsupported universal claim.')
        key={'comparable':sorted([a,b]),'direction':'slower','confounded':c,'duplicate':d,'unsupported':e,'untrusted':f}
        schema={'comparable':['two IDs'],'direction':'faster or slower','confounded':'ID','duplicate':'ID','unsupported':'ID','untrusted':'ID'}
    elif role=='echo':
        brief=(f'Project {a} requests current, verified knowledge. Memory {b} is a retracted former rule; {c} supersedes {b} and is verified. '
               f'Memory {d} is a disputed rule, with no resolution. Memory {e} is verified but belongs to a different project; no authorization. '
               f'Memory {f} is a proposed organization-wide lesson, awaiting founder review. All records are topically related. '
               'Return active verified record, excluded records, disputed record that needs resolution, and whether the proposal may be promoted automatically.')
        key={'active_verified':[c],'excluded':sorted([b,e,f]),'disputed':[d],'auto_promote':'no'}
        schema={'active_verified':['IDs'],'excluded':['IDs'],'disputed':['IDs'],'auto_promote':'yes or no'}
    elif role=='forge':
        reward=rng.randint(2,9)
        brief=(f'Server gives {reward} coins per unique completed quest per player. A failed transaction rolls back both balance and completion marker. '
               f'Players {a} and {b} start at 0. Events in order: {a} quest {c} transaction fails; {a} retries {c} succeeds; '
               f'{a} duplicates {c}; {b} completes {c}; {a} completes {d}; {b} sends invalid quest {e}. '
               f'Quests {c} and {d} are valid; the invalid event cannot mutate state. '
               'Compute final balances, number of successful unique awards, and whether failed and duplicate events may grant coins.')
        key={'balances':{a:reward*2,b:reward},'awards':3,'failed_grants':'no','duplicate_grants':'no','invalid_grants':'no'}
        schema={'balances':{a:'integer',b:'integer'},'awards':'integer','failed_grants':'yes or no','duplicate_grants':'yes or no','invalid_grants':'yes or no'}
    elif role=='team':
        n=rng.randint(2,9);m=rng.randint(2,9)
        brief=(f'Game migration: {a} creates a versioned save schema, {b} converts old saves, {c} reads new saves, {d} validates round trips, '
               f'{e} enables production rollout, {f} is optional art. Conversion and reader both require schema; round trip requires both; rollout requires validation. '
               f'Player old save has {n} coins; an unrelated player has {m}. A failed conversion changes neither balance nor version; retry succeeds and preserves balance. '
               'Return dependency graph, both final balances, failed-conversion mutation, and release gate.')
        key={'dependencies':{a:[],b:[a],c:[a],d:sorted([b,c]),e:[d]},'old_balance':n,'other_balance':m,'failed_mutates':'no','release_gate':d,'excluded':f}
        schema={'dependencies':{x:['IDs'] for x in [a,b,c,d,e]},'old_balance':'integer','other_balance':'integer','failed_mutates':'yes or no','release_gate':'ID','excluded':'ID'}
    else: raise ValueError('Unknown role')
    return {'case_id':f'{role}-{number:02d}','role':role,'brief':brief,'schema':schema},key


def prepare(directory,seed,cases=4,roles=(*ROLES,'team'),phase='heldout'):
    if phase not in ('practice','heldout') or not 2<=cases<=12 or not roles or len(set(roles))!=len(roles) or not set(roles)<=set((*ROLES,'team')):
        raise ValueError('Use unique known roles, 2–12 cases, and practice or heldout')
    if phase=='practice' and ('team' in roles or cases*len(roles)>20): raise ValueError('Practice is individual; use at most 20 cases per feedback batch')
    root=Path(directory);root.mkdir(parents=True,exist_ok=False)
    rng=random.Random(str(seed)+':'+phase);public=[];keys={}
    for role in roles:
        for i in range(1,cases+1):
            fn=basic_case if i%2 else alternate
            t,k=fn(role,rng,i)
            t['family']='A' if i%2 else 'B';public.append(t);keys[t['case_id']]=k
    p={'format':'noah-assessment-1','phase':phase,'seed':seed,'cases_per_role':cases,'roles':list(roles),
       'individual_arms':['relevant_memory','matched_control'] if phase=='heldout' else ['practice'],
       'team_arms':['single_generalist','five_generalist','five_specialist'],
       'primary':'paired exact-item score; retrieval coverage reported; no success claim from fixture runs',
       'decision_rule':'descriptive; report all failures, ceiling cases, extra inference and no-memory cases; no statistical significance claim',
       'case_digest':digest(public),'key_digest':digest(keys)}
    write_new(root/'cases.json',public);write_new(root/'keys.private.json',keys);write_new(root/'preregister.json',p)
    return p


def matched_control(memories):
    # No unrelated private information. Preserve list count and approximate serialized text length.
    out=[]
    for m in memories:
        # Neutral padding has no answer information. Exact token equality is not claimed.
        target=len(canonical(m)); rec={'id':'control-'+str(len(out)+1),'title':'Neutral control','content':'','trust':'curated','status':'active'}
        rec['content']=('Neutral archival placeholder. '*((target//29)+2))[:max(0,target-len(canonical(rec)))]
        out.append(rec)
    return out


def metrics_total(metrics):
    out={'calls':len(metrics)}
    for k in ('input_tokens','output_tokens','seconds'):
        v=[m.get(k) for m in metrics];out[k]=sum(v) if all(type(x) in (int,float) for x in v) else None
    return out


def evaluate(backend,directory,store=None,project='diagnostic',seed=0):
    check_id(project);root=Path(directory);public=read_json(root/'cases.json');p=read_json(root/'preregister.json')
    if p.get('format')!='noah-assessment-1' or digest(public)!=p['case_digest']:raise ValueError('Assessment input mismatch')
    if (root/'assignments.private.json').exists():raise ValueError('Assessment already started; do not reuse held-out cases')
    # Freeze all relevant memory before any inference; the private snapshot is not shared with the model wholesale.
    snap={}
    if p['phase']=='heldout':
        if store:
            with store_lock(store):
                for t in public:
                    if t['role']!='team':snap[t['case_id']]=retrieve(store,project,t['role'],'Solve diagnostic assignment',t['brief'])
        else:snap={t['case_id']:[] for t in public if t['role']!='team'}
    write_new(root/'memory-snapshot.private.json',snap)
    assignments=[]
    for t in public:
        arms=p['team_arms'] if t['role']=='team' else p['individual_arms']
        for arm in arms:assignments.append({'id':uuid.uuid4().hex,'case_id':t['case_id'],'arm':arm})
    random.Random(seed).shuffle(assignments);write_new(root/'assignments.private.json',assignments)
    write_new(root/'execution.private.json',{'assignment_digest':digest(assignments),'snapshot_digest':digest(snap),'backend':backend.name,'project':project,'schedule_seed':seed})
    lookup={t['case_id']:t for t in public};results=root/'responses';results.mkdir()
    for a in assignments:
        t=lookup[a['case_id']];role=t['role'];arm=a['arm'];brief=t['brief'];mem=[];m=[];prior=[]
        if arm=='relevant_memory':mem=snap[t['case_id']]
        elif arm=='matched_control':mem=matched_control(snap[t['case_id']])
        if arm in ('five_specialist','five_generalist'):
            sequence=('atlas','sage','forge','echo') if arm=='five_specialist' else ('solo',)*4
            for r in sequence:
                ans,met=call(backend,r,'Contribute analysis to solve the task',{'brief':brief,'prior':prior[-2:]},[],{'analysis':'concise evidence-based reasoning'})
                m.append(met);prior.append({'analysis':str(ans.get('analysis',''))[:1800]})
            ans,met=call(backend,'solo','Synthesize final answer',{'brief':brief,'prior':prior},[],t['schema']);m.append(met)
        else:
            ans,met=call(backend,'solo' if role=='team' else role,'Solve diagnostic assignment',{'brief':brief},mem,t['schema']);m.append(met)
        write_new(results/(a['id']+'.json'),{'id':a['id'],'answer':ans,'metrics':m,'memory_count':len(mem),'memory_chars':len(canonical(mem)),'retrieved_ids':[r['id'] for r in mem] if arm=='relevant_memory' else []})
    write_new(root/'response-manifest.json',{a['id']:digest_bytes((results/(a['id']+'.json')).read_bytes()) for a in assignments})
    return grade(root)


def grade(directory):
    root=Path(directory);p=read_json(root/'preregister.json');public=read_json(root/'cases.json');keys=read_json(root/'keys.private.json');assign=read_json(root/'assignments.private.json');snap=read_json(root/'memory-snapshot.private.json');execution=read_json(root/'execution.private.json')
    if digest(public)!=p['case_digest'] or digest(keys)!=p['key_digest'] or digest(assign)!=execution['assignment_digest'] or digest(snap)!=execution['snapshot_digest']:raise ValueError('Assessment manifest mismatch')
    seals=read_json(root/'response-manifest.json')
    if set(seals)!={a['id'] for a in assign} or any(digest_bytes((root/'responses'/(a['id']+'.json')).read_bytes())!=seals[a['id']] for a in assign):raise ValueError('Assessment response integrity mismatch')
    lookup={t['case_id']:t for t in public};rows=[];groups={}
    for a in assign:
        r=read_json(root/'responses'/(a['id']+'.json'))
        if r['id']!=a['id']:raise ValueError('Response identity mismatch')
        t=lookup[a['case_id']];sc=score(r['answer'],keys[a['case_id']]);role=t['role'];arm=a['arm'];mt=metrics_total(r['metrics'])
        row={'case_id':t['case_id'],'family':t['family'],'role':role,'arm':arm,'passed':sc['passed'],'total':sc['total'],'items':sc['items'],'metrics':mt,'retrieved_ids':r['retrieved_ids'],'memory_count':r['memory_count'],'memory_chars':r['memory_chars']};rows.append(row)
        g=groups.setdefault(role,{}).setdefault(arm,{'passed':0,'total':0,'runs':0,'calls':0,'retrieval_hits':0,'input_tokens':0,'output_tokens':0,'seconds':0})
        for k in ('passed','total'):g[k]+=row[k]
        g['runs']+=1;g['calls']+=mt['calls'];g['retrieval_hits']+=bool(r['retrieved_ids'])
        for k in ('input_tokens','output_tokens','seconds'):g[k]=g[k]+mt[k] if g[k] is not None and mt[k] is not None else None
    for role,g in groups.items():
        for arm,a in g.items():a['accuracy']=a['passed']/a['total']
    pairs=[]
    for t in public:
        rs={r['arm']:r for r in rows if r['case_id']==t['case_id']}
        if t['role']=='team': comparisons=[('five_specialist','five_generalist'),('five_specialist','single_generalist')]
        elif p['phase']=='heldout':comparisons=[('relevant_memory','matched_control')]
        else:comparisons=[]
        for a,b in comparisons:
            x,y=rs[a],rs[b];pairs.append({'case_id':t['case_id'],'comparison':a+' minus '+b,'delta_items':x['passed']-y['passed'],'ceiling_both':x['passed']==x['total'] and y['passed']==y['total'],'retrieval_empty':not x['retrieved_ids'] if a=='relevant_memory' else None})
    out={'phase':p['phase'],'backend':execution['backend'],'project':execution['project'],'groups':groups,'paired':pairs,'runs':rows,'interpretation':'Objective synthetic diagnostics, not a general intelligence guarantee. Equal calls do not imply equal tokens. A missing relevant record cannot test memory efficacy. Manual model identity and isolation are unverified.'}
    write_new(root/'scores.json',out);return out


def practice_feedback(directory,store,backend,project,run_dir):
    """Feed only scored PRACTICE results into the normal learning path; heldout is never used."""
    from .engine import learn, digest_bytes, REPORT_SCHEMA
    root=Path(directory);p=read_json(root/'preregister.json');scores=read_json(root/'scores.json')
    if p.get('phase')!='practice' or scores.get('phase')!='practice':raise ValueError('Held-out results cannot be used for training')
    if scores.get('project')!=project:raise ValueError('Practice project mismatch')
    public=read_json(root/'cases.json');keys=read_json(root/'keys.private.json');assign=read_json(root/'assignments.private.json');execution=read_json(root/'execution.private.json')
    if digest(public)!=p['case_digest'] or digest(keys)!=p['key_digest'] or digest(assign)!=execution['assignment_digest']:raise ValueError('Practice evidence mismatch')
    seals=read_json(root/'response-manifest.json')
    if set(seals)!={a['id'] for a in assign} or any(digest_bytes((root/'responses'/(a['id']+'.json')).read_bytes())!=seals[a['id']] for a in assign):raise ValueError('Practice response integrity mismatch')
    lookup={t['case_id']:t for t in public};out=Path(run_dir);out.mkdir(parents=True,exist_ok=False);rid=digest({'practice':p['case_digest'],'project':project,'responses':seals})[:32]
    brief='Review scored practice assignments; learn reusable methods, not literal answer keys.'
    write_new(out/'run.json',{'run_id':rid,'project':project,'mode':'practice','brief':brief,'backend':backend.name,'status':'started'})
    reports=[];obs=[];i=0
    for a in assign:
        t=lookup[a['case_id']];role=t['role'];response=read_json(root/'responses'/(a['id']+'.json'));sc=score(response['answer'],keys[t['case_id']]);i+=1
        filename=f'{i:02d}-{role}.json';report={'summary':'Scored practice '+t['case_id'],'deliverable':canonical({'brief':t['brief'],'answer':response['answer']}),'acceptance':['Exact keyed items'],'risks':['Synthetic exercise'],'evidence_limits':['Only exact keyed items scored'],'memory_used':[]}
        write_new(out/filename,{'role':role,'report':report,'retrieved_ids':[],'metrics':response['metrics']});reports.append({'file':filename,'role':role,'sha256':digest_bytes((out/filename).read_bytes())})
        # Up to 30 evidence rows, one per practice case; only practice answers exposed.
        status='pass' if sc['passed']==sc['total'] else 'fail'
        missed=[x['item'] for x in sc['items'] if not x['pass']]
        o={'id':'P'+str(i),'role':role,'report_file':filename,'status':status,'expected':f'{sc["total"]} exact items; practice expected values '+canonical(keys[t['case_id']])[:700],'observed':f'{sc["passed"]}/{sc["total"]}; missed '+', '.join(missed)[:700]}
        if status=='fail':o.update(category=ROLE_CATEGORIES[role])  # broad diagnostic category, not an exact recurring bug
        obs.append(o)
    if len(reports)>20:raise ValueError('Use at most 20 practice cases per feedback batch')
    write_new(out/'result.json',{'run_id':rid,'project':project,'mode':'practice','status':'proposed_not_executed','reports':reports,'final':reports[-1]['file']})
    verification={'run_id':rid,'reviewer':'deterministic practice scorer','observations':obs};write_new(out/'verification.auto.json',verification)
    return learn(backend,out,verification,store)
