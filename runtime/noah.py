"""CLI: python3 -m runtime.noah --help (run from repository root)."""
import argparse, json
from pathlib import Path
from .engine import Ollama, Manual, run_project, learn, approve_general, read_json
from . import exams, assessment, verification, experience


def backend(a):
    return Manual() if a.manual else Ollama(a.model, a.num_ctx)


def model_args(p):
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--model');g.add_argument('--manual',action='store_true')
    p.add_argument('--num-ctx',type=int,default=8192)


def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    r=s.add_parser('run',help='Prepare a team or solo implementation proposal');model_args(r)
    r.add_argument('--project',required=True);r.add_argument('--brief',type=Path,required=True);r.add_argument('--out',type=Path,required=True)
    r.add_argument('--store',type=Path);r.add_argument('--mode',choices=['team','solo','full'],default='team')
    l=s.add_parser('learn',help='Learn from independently verified observations');model_args(l)
    l.add_argument('--run',type=Path,required=True);l.add_argument('--verification',type=Path,required=True);l.add_argument('--store',type=Path,required=True)
    a=s.add_parser('approve-general',help='Explicit founder approval for project-neutral lesson');a.add_argument('--store',type=Path,required=True);a.add_argument('--id',required=True);a.add_argument('--quote',required=True);a.add_argument('--at',required=True)
    e=s.add_parser('prepare-exam');e.add_argument('--out',type=Path,required=True);e.add_argument('--seed',type=int,required=True);e.add_argument('--cases',type=int,default=3);e.add_argument('--roles',nargs='+',choices=['atlas','sage','echo','forge','team'],default=['atlas','sage','echo','forge','team'])
    x=s.add_parser('exam');model_args(x);x.add_argument('--exam',type=Path,required=True);x.add_argument('--store',type=Path);x.add_argument('--project',default='diagnostic');x.add_argument('--seed',type=int,default=0)
    v=s.add_parser('verify-learn',help='Run independently specified workspace checks and learn from saved observations');model_args(v)
    v.add_argument('--run',type=Path,required=True);v.add_argument('--workspace',type=Path,required=True);v.add_argument('--checks',type=Path,required=True);v.add_argument('--store',type=Path,required=True);v.add_argument('--allow-execution',action='store_true',help='Explicitly authorize operator-authored commands; not sandboxed')
    h=s.add_parser('progress',help='Summarize verified outcomes and repeat errors');h.add_argument('--store',type=Path,required=True);h.add_argument('--project')
    aa=s.add_parser('prepare-assessment',help='Preregister practice or held-out individual/team diagnostics');aa.add_argument('--out',type=Path,required=True);aa.add_argument('--seed',type=int,required=True);aa.add_argument('--cases',type=int,default=4);aa.add_argument('--phase',choices=['practice','heldout'],default='heldout');aa.add_argument('--roles',nargs='+',choices=['atlas','sage','echo','forge','team'])
    ax=s.add_parser('assess',help='Run preregistered diagnostics with matched control and same-call-count team comparison');model_args(ax);ax.add_argument('--assessment',type=Path,required=True);ax.add_argument('--store',type=Path);ax.add_argument('--project',default='diagnostic');ax.add_argument('--seed',type=int,default=0)
    ap=s.add_parser('practice-learn',help='Review only practice results, not held-out keys');model_args(ap);ap.add_argument('--assessment',type=Path,required=True);ap.add_argument('--store',type=Path,required=True);ap.add_argument('--project',required=True);ap.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.cmd=='run': result=run_project(backend(args),args.project,args.brief.read_text(),args.out,args.store,args.mode)
    elif args.cmd=='learn':result=learn(backend(args),args.run,read_json(args.verification),args.store)
    elif args.cmd=='approve-general':result={'promoted':approve_general(args.store,args.id,args.quote,args.at)}
    elif args.cmd=='prepare-exam':result=exams.prepare(args.out,args.seed,args.cases,args.roles)
    elif args.cmd=='exam':result=exams.evaluate(backend(args),args.exam,args.store,args.project,args.seed)
    elif args.cmd=='verify-learn':result=verification.verify_and_learn(backend(args),args.run,args.workspace,read_json(args.checks),args.store,args.allow_execution)
    elif args.cmd=='progress':result=experience.summarize(args.store,args.project)
    elif args.cmd=='prepare-assessment':result=assessment.prepare(args.out,args.seed,args.cases,args.roles or (['atlas','sage','echo','forge'] if args.phase=='practice' else ['atlas','sage','echo','forge','team']),args.phase)
    elif args.cmd=='assess':result=assessment.evaluate(backend(args),args.assessment,args.store,args.project,args.seed)
    else:result=assessment.practice_feedback(args.assessment,args.store,backend(args),args.project,args.out)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
