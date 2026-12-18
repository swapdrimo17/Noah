"""Operator-authored checks against a real workspace; no model-generated commands are executed.
Read-only file/JSON checks or explicitly authorized local test commands. No security sandbox.
"""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time
from .engine import check_id, digest, digest_bytes, learn, read_json, verify_run, write_new, MEM


def safe_path(root, rel):
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or '..' in Path(rel).parts:
        raise ValueError('Use a relative workspace path without traversal')
    p = (root / rel).resolve()
    if p != root and root not in p.parents:
        raise ValueError('Path escapes workspace')
    return p


def check_command(workspace, check, allow_execution):
    if not allow_execution:
        raise ValueError('Command checks require explicit --allow-execution; inspect the operator manifest first')
    argv = check.get('argv')
    if not isinstance(argv,list) or not 1 <= len(argv) <= 30 or any(not isinstance(x,str) or not x or len(x)>1000 or '\x00' in x for x in argv):
        raise ValueError('argv must be a bounded list of strings')
    if type(check.get('exit_code',0)) is not int or not 0 <= check.get('exit_code',0) <= 255:
        raise ValueError('Invalid expected exit code')
    timeout = check.get('timeout',60)
    if type(timeout) is not int or not 1 <= timeout <= 300:
        raise ValueError('Timeout must be 1-300 seconds')
    cwd = safe_path(workspace,check.get('cwd','.'))
    # Environment is intentionally sparse; trusted tests still have the operator's OS permissions.
    env = {k:os.environ[k] for k in ('PATH','HOME','LANG','LC_ALL','TMPDIR','SYSTEMROOT') if k in os.environ}
    with tempfile.TemporaryFile() as log:
        start=time.monotonic()
        try:
            p = subprocess.Popen(argv,cwd=cwd,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try: rc = p.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait(); return False,'Test command timed out',{'status':'timeout','seconds':round(time.monotonic()-start,3)}
        except OSError as e:
            return False,'Test command could not start',{'status':'launch_failed','error_type':type(e).__name__}
        size=log.tell(); log.seek(0); sample=log.read(65536)
        expected=check.get('exit_code',0)
        return rc==expected, f'Process exited {rc}; expected {expected}', {'status':'exited','exit_code':rc,'seconds':round(time.monotonic()-start,3),'output_bytes':size,'first_64k_sha256':digest_bytes(sample),'output_prefix_only':size>65536}


def run_checks(run_dir, workspace, manifest, allow_execution=False):
    run_dir=Path(run_dir); workspace=Path(workspace).resolve(strict=True)
    if not workspace.is_dir(): raise ValueError('Workspace must be a directory')
    result=verify_run(run_dir)
    if manifest.get('run_id')!=result['run_id'] or not isinstance(manifest.get('reviewer'),str) or not manifest['reviewer'].strip():
        raise ValueError('Trusted manifest must identify the actual run and reviewer')
    checks=manifest.get('checks')
    if not isinstance(checks,list) or not 1<=len(checks)<=30: raise ValueError('Specify 1-30 operator-authored checks')
    reports={r['file']:r for r in result['reports']}; ids=set(); prepared=[]
    # Validate the complete manifest before any command is run.
    for c in checks:
        if not isinstance(c,dict): raise ValueError('Invalid check')
        cid=check_id(c.get('id'))
        if cid in ids: raise ValueError('Duplicate check ID')
        ids.add(cid)
        role=c.get('role'); filename=c.get('report_file')
        if role not in ('atlas','sage','echo','forge') or filename not in reports or reports[filename]['role']!=role:
            raise ValueError('Check must refer to the responsible role report')
        if c.get('category') not in MEM.CATEGORIES or not re.fullmatch(r'[a-z][a-z0-9-]{2,63}',c.get('mistake_key','')):
            raise ValueError('Provide a known category and stable mistake key')
        description=c.get('description','')
        if not isinstance(description,str) or not description.strip() or len(description)>500: raise ValueError('Describe the independently verified behavior in 1-500 characters')
        kind=c.get('kind')
        if kind not in ('file_exists','sha256','json_equals','command'): raise ValueError('Unknown check kind')
        if kind=='command':
            if not allow_execution: raise ValueError('Command checks require --allow-execution')
            argv=c.get('argv'); timeout=c.get('timeout',60); code=c.get('exit_code',0)
            if not isinstance(argv,list) or not 1<=len(argv)<=30 or any(not isinstance(a,str) or not a or len(a)>1000 or '\x00' in a for a in argv): raise ValueError('Invalid argv')
            if type(timeout) is not int or not 1<=timeout<=300 or type(code) is not int or not 0<=code<=255: raise ValueError('Invalid command limits')
            safe_path(workspace,c.get('cwd','.'))
        else:
            safe_path(workspace,c.get('path'))
            if kind=='sha256' and not re.fullmatch(r'[0-9a-f]{64}',c.get('expected','')): raise ValueError('Invalid hash')
            if kind=='json_equals' and (not isinstance(c.get('key_path'),list) or not all(isinstance(k,str) for k in c['key_path']) or 'expected' not in c): raise ValueError('Invalid JSON comparison')
        prepared.append(c)
    observations=[]; details=[]
    for c in prepared:
        kind=c['kind']; evidence={}
        if kind=='command':
            passed,observed,evidence=check_command(workspace,c,allow_execution)
            expected=f'Operator test command exits {c.get("exit_code",0)}'
        else:
            p=safe_path(workspace,c['path']); expected={'file_exists':'Expected file exists','sha256':'File hash equals approved reference','json_equals':'JSON value equals approved expectation'}[kind]
            try:
                if kind=='file_exists': passed=p.is_file()
                elif kind=='sha256':
                    if p.stat().st_size>64*1024*1024: raise ValueError('File exceeds 64 MiB check limit')
                    evidence['actual_sha256']=digest_bytes(p.read_bytes());passed=evidence['actual_sha256']==c['expected']
                else:
                    if p.stat().st_size>1024*1024: raise ValueError('JSON exceeds 1 MiB check limit')
                    value=read_json(p)
                    for k in c['key_path']: value=value[k]
                    passed=type(value) is type(c['expected']) and value==c['expected']
                    evidence['value_digest']=digest(value)
                observed='Check passed' if passed else 'Check failed'
            except (OSError, ValueError, TypeError, KeyError) as e:
                passed=False;observed='Check could not read or match expected artifact';evidence['error_type']=type(e).__name__
        obs={'id':c['id'],'role':c['role'],'report_file':c['report_file'],'status':'pass' if passed else 'fail','expected':c['description']+' — '+expected,'observed':observed}
        if not passed: obs.update(category=c['category'],mistake_key=c['mistake_key'])
        observations.append(obs);details.append({'id':c['id'],'kind':kind,'status':obs['status'],'evidence':evidence})
    return {'run_id':result['run_id'],'reviewer':manifest['reviewer'],'observations':observations,'manifest_digest':digest(manifest),'check_details':details}


def verify_and_learn(backend,run_dir,workspace,manifest,store,allow_execution=False):
    """Run approved checks once; persist observations before any model request. Retry learning separately."""
    path=Path(run_dir)/'verification.auto.json'
    if path.exists(): raise ValueError('Verification already exists; use learn to review saved outcomes')
    if (Path(run_dir)/'learning.json').exists(): raise ValueError('Run already learned')
    evidence=run_checks(run_dir,workspace,manifest,allow_execution)
    write_new(path,evidence)
    return learn(backend,run_dir,evidence,store)
