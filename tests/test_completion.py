"""Regression coverage for v1.4.4 standalone companion. No model-based claims."""
import json, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from runtime import engine as E, assessment as A, verification as V, experience as H
from test_takeover import FixtureBackend

class TestCompletion(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.store=self.root/'store';self.backend=FixtureBackend()
    def tearDown(self):self.tmp.cleanup()
    def run_project(self,name='run',project='alpha',mode='team'):
        out=self.root/name;r=E.run_project(self.backend,project,'Inventory boundary validation and quantity awards',out,self.store,mode);return out,r
    def obs(self,r,status='fail'):
        o={'id':'O1','role':'forge','report_file':'03-forge.json','status':status,'expected':'Reject upper limit','observed':'Verified behavior'}
        if status=='fail':o.update(category='boundary-off-by-one',mistake_key='inclusive-upper-limit')
        return {'run_id':r['run_id'],'reviewer':'fixture operator','observations':[o]}
    def checks(self,r):
        return {'run_id':r['run_id'],'reviewer':'fixture operator','checks':[{'id':'Q1','role':'forge','report_file':'03-forge.json','kind':'json_equals','path':'results.json','key_path':['passed'],'expected':True,'description':'Inventory boundary check passes','category':'boundary-off-by-one','mistake_key':'inclusive-upper-limit'}]}
    def test_full_all_roles(self):
        out,r=self.run_project(mode='full');self.assertEqual(len(r['reports']),6);self.assertEqual({x['role'] for x in r['reports']},set(E.ROLES));E.verify_run(out)
    def test_tamper_non_cited_report(self):
        out,r=self.run_project();(out/'01-atlas.json').write_text('{}');
        with self.assertRaises(ValueError):E.learn(self.backend,out,self.obs(r),self.store)
    def test_fake_memory_used(self):
        r={'summary':'s','deliverable':'d','acceptance':['x'],'risks':[],'evidence_limits':[],'memory_used':['invented']}
        with self.assertRaises(ValueError):E.validate_report(r,[])
    def test_verified_check_pass_and_fail(self):
        out,r=self.run_project();work=self.root/'game';work.mkdir();(work/'results.json').write_text('{"passed":false}')
        evidence=V.run_checks(out,work,self.checks(r));self.assertEqual(evidence['observations'][0]['status'],'fail');self.assertIn('Inventory boundary',evidence['observations'][0]['expected'])
        (work/'results.json').write_text('{"passed":true}');self.assertEqual(V.run_checks(out,work,self.checks(r))['observations'][0]['status'],'pass')
    def test_verify_learn_retrieves(self):
        out,r=self.run_project();work=self.root/'game';work.mkdir();(work/'results.json').write_text('{"passed":false}')
        result=V.verify_and_learn(self.backend,out,work,self.checks(r),self.store);self.assertTrue(result['project_owned_agent_curated']);self.assertTrue((out/'verification.auto.json').exists());self.assertEqual(H.summarize(self.store)['roles']['forge']['failed'],1)
        with self.assertRaises(ValueError):V.verify_and_learn(self.backend,out,work,self.checks(r),self.store)
    def test_refuse_path_traversal(self):
        out,r=self.run_project();v=self.checks(r);v['checks'][0]['path']='../outside.json'
        with self.assertRaises(ValueError):V.run_checks(out,self.root,v)
    def test_refuse_symlink_escape(self):
        out,r=self.run_project();work=self.root/'game';work.mkdir();outside=self.root/'outside.json';outside.write_text('{}');(work/'results.json').symlink_to(outside)
        with self.assertRaises(ValueError):V.run_checks(out,work,self.checks(r))
    def test_command_explicit_approval(self):
        out,r=self.run_project();v=self.checks(r);v['checks'][0].update(kind='command',argv=[sys.executable,'-c','raise SystemExit(0)'])
        with self.assertRaises(ValueError):V.run_checks(out,self.root,v)
        result=V.run_checks(out,self.root,v,True);self.assertEqual(result['observations'][0]['status'],'pass')
    def test_prevalidate_before_command(self):
        out,r=self.run_project();v=self.checks(r);p=self.root/'marker';v['checks'][0].update(kind='command',argv=[sys.executable,'-c',f'open({str(p)!r},"w").close()']);v['checks'].append({'id':'bad'})
        with self.assertRaises(ValueError):V.run_checks(out,self.root,v,True)
        self.assertFalse(p.exists())
    def test_outcomes_record_even_if_no_lessons(self):
        class Empty(FixtureBackend):
            def generate(self,system,prompt):
                data=json.loads(prompt)
                if 'lessons' in data['required_output']: return {'lessons':[]},{'backend':self.name}
                return super().generate(system,prompt)
        out,r=self.run_project();E.learn(Empty(),out,self.obs(r),self.store);out2,r2=self.run_project('run2');E.learn(Empty(),out2,self.obs(r2),self.store);out3,r3=self.run_project('run3','beta');E.learn(Empty(),out3,self.obs(r3),self.store)
        stats=H.summarize(self.store);self.assertEqual(stats['roles']['forge']['failed'],3);self.assertEqual(stats['roles']['forge']['repeated_within_project'],1);self.assertEqual(stats['roles']['forge']['repeated_across_projects'],1);self.assertFalse(E.retrieve(self.store,'alpha','forge','Inventory boundary validation','Quantity awards'))
    def test_outcome_idempotency_and_tamper(self):
        out,r=self.run_project();o=self.obs(r)['observations'];a=H.record(self.store,r,o);self.assertEqual(a,H.record(self.store,r,o));self.assertEqual(len(H.read_events(self.store)),1)
        with self.assertRaises(ValueError):H.record(self.store,r,self.obs(r,'pass')['observations'])
        p=self.store/'runtime-events'/'outcomes.jsonl';p.write_text(p.read_text().replace('alpha','omega'))
        with self.assertRaises(ValueError):H.summarize(self.store)
    def test_assessment_pairs_and_budget(self):
        root=self.root/'assess';A.prepare(root,42,2,roles=['atlas','sage','echo','forge','team']);r=A.evaluate(self.backend,root,project='alpha');self.assertEqual(len(r['runs']),22);self.assertEqual(r['groups']['team']['five_specialist']['calls'],10);self.assertEqual(r['groups']['team']['five_generalist']['calls'],10);self.assertEqual(r['groups']['team']['single_generalist']['calls'],2);self.assertEqual(len(r['paired']),12)
        self.assertFalse(any('keys.private' in json.dumps(c) for c in self.backend.calls));self.assertTrue(all(p['retrieval_empty'] for p in r['paired'] if 'relevant_memory' in p['comparison']))
    def test_practice_feedback_and_heldout_refusal(self):
        p=self.root/'practice';A.prepare(p,42,2,roles=['forge'],phase='practice');A.evaluate(self.backend,p,project='alpha');r=A.practice_feedback(p,self.store,self.backend,'alpha',self.root/'learn');self.assertTrue(r['project_owned_agent_curated']);self.assertEqual(H.summarize(self.store)['roles']['forge']['failed'],2)
        held=self.root/'heldout';A.prepare(held,43,2,roles=['forge']);A.evaluate(self.backend,held,self.store,'alpha')
        with self.assertRaises(ValueError):A.practice_feedback(held,self.store,self.backend,'alpha',self.root/'bad')
    def test_memory_snapshot_and_control(self):
        out,r=self.run_project();E.learn(self.backend,out,self.obs(r),self.store);root=self.root/'assess';A.prepare(root,42,2,roles=['forge']);result=A.evaluate(self.backend,root,self.store,'alpha');rows=result['runs'];mem=[x for x in rows if x['arm']=='relevant_memory'];ctl=[x for x in rows if x['arm']=='matched_control'];self.assertTrue(any(x['memory_count'] for x in mem));self.assertTrue(all(not x['retrieved_ids'] for x in ctl));self.assertTrue((root/'memory-snapshot.private.json').exists())
    def test_response_tamper(self):
        root=self.root/'assess';A.prepare(root,42,2,roles=['sage']);A.evaluate(self.backend,root);p=next((root/'responses').glob('*.json'));p.write_text('{}')
        with self.assertRaises(ValueError):A.grade(root)
    def test_grade_tamper(self):
        root=self.root/'assess';A.prepare(root,42,2,roles=['atlas']);A.evaluate(self.backend,root);(root/'keys.private.json').write_text('{}')
        with self.assertRaises(ValueError):A.grade(root)

if __name__=='__main__':unittest.main()
