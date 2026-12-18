"""Small synthetic brief-query regression, not evidence of model learning.

Fixed before execution; separate development and held-out task wording. No threshold tuning.
"""
import json, tempfile, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from runtime.engine import MEM, head, query_terms

RECORDS=[
 ('atlas','dependency sequencing','A dependency graph and acceptance criteria prevent premature integration and unnecessary delegation.'),
 ('sage','source corroboration','Check independent evidence and direct counterexamples before trusting a repeated claim.'),
 ('echo','provenance curation','Preserve source provenance and label disputed memory before generalizing a lesson.'),
 ('forge','inventory boundary','Validate inventory quantities at exclusive upper boundaries before awarding rewards.'),
 ('forge','atomic persistence','Use atomic persistence and duplicate event detection to avoid awarding rewards twice.'),
 ('atlas','resource estimation','Separate measured resource usage from projected engineering estimates.'),
]
# Each item: role, brief, matching record title or None. Generic objective is held fixed.
DEV=[('atlas','Review dependency sequencing and integration acceptance criteria.','dependency sequencing'),
     ('sage','Assess independent evidence and source corroboration.','source corroboration'),
     ('echo','Examine disputed memory and preserve source provenance.','provenance curation'),
     ('forge','Test inventory boundary and exclusive upper quantity.','inventory boundary'),
     ('forge','Create a village music theme.',None),('atlas','Describe a winter landscape.',None)]
HELD=[('atlas','Integration acceptance criteria must reflect the dependency graph.','dependency sequencing'),
      ('atlas','Projected engineering resource estimation versus measured resource usage.','resource estimation'),
      ('sage','The packet repeats a claim: seek counterexamples and independent evidence.','source corroboration'),
      ('echo','A disputed memory needs provenance before generalization.','provenance curation'),
      ('forge','Handle duplicate events and atomic persistence of rewards.','atomic persistence'),
      ('forge','Inventory quantities must reject the exclusive upper boundary.','inventory boundary'),
      ('echo','Write a birthday invitation.',None),('sage','Describe the sunset colors.',None),
      ('atlas','Suggest names for fictional towns.',None),('forge','Compose a poem about clouds.',None)]

def main():
    with tempfile.TemporaryDirectory(prefix='noah-brief-eval-') as store:
        ids={}
        for role,title,content in RECORDS:
            payload={'scope':'agent:'+role,'project_id':'sample','kind':'procedural','type':'engineering_solution','title':title,'content':content,
                     'tags':[], 'source':{'agent':role,'assignment':'synthetic-retrieval-fixture'},'evidence':['synthetic labelled observation'],'confidence':'medium'}
            r=MEM.cmd_propose(store,payload,head(store,'inbox/ledger.jsonl'));MEM.cmd_curate(store,r['id'],None,None,head(store,'inbox/ledger.jsonl'))
            rel='agents/'+role+'/ledger.jsonl';w,_=MEM.cmd_promote(store,r['id'],'curated',None,None,{rel:head(store,rel),'inbox/ledger.jsonl':head(store,'inbox/ledger.jsonl')});ids[title]=w['id']
        def run(data,include_brief):
            positive=hit=negative=false=0
            for role,brief,title in data:
                q=query_terms('Complete assignment',brief if include_brief else '')
                res=MEM.search(store,q,'sample',role,k=3,min_terms=MEM.AUTO_MIN_TERMS)['results']
                found={r['record']['id'] for r in res}
                if title: positive+=1;hit+=ids[title] in found
                else:negative+=1;false+=bool(found)
            return {'relevant_queries_retrieved':hit,'relevant_queries':positive,'unrelated_queries_injected':false,'unrelated_queries':negative}
        print(json.dumps({'dev':{'objective_only':run(DEV,False),'objective_plus_brief':run(DEV,True)},'heldout':{'objective_only':run(HELD,False),'objective_plus_brief':run(HELD,True)},'limitation':'Small hand-written synthetic diagnostic; no live model calls or broad retrieval guarantee.'},indent=2))
if __name__=='__main__':main()
