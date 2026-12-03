"""Verify the first A2 revision batch against actual files and browser evidence."""
from pathlib import Path
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence/a2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return yaml.safe_load(p.read_text(encoding='utf-8-sig'))
def main():
    library=json.loads((E/'first-library/article-render-results.json').read_text(encoding='utf-8'))
    diagrams=json.loads((E/'final-first-diagrams/render-results.json').read_text(encoding='utf-8'))
    assert library['passed'] and diagrams['passed']
    assert set(library['source_sha256'])=={'passe-compose','futur-proche','imperatif','verbes-pronominaux-a2'}
    assert len(library['rows'])==12 and all(not x['page_overflow'] for x in library['rows'])
    for slug,digest in library['source_sha256'].items():assert sha(ROOT/'library'/(slug+'.md'))==digest,slug
    assert set(diagrams['source_sha256'])=={'passe-compose-lesson','futur-proche-en-train-de'}
    assert len(diagrams['states'])==30 and not diagrams['page_errors']
    assert all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in diagrams['states'])
    assert len(diagrams['animations'])==2 and all(r['moving_dot'] for r in diagrams['animations'])
    for slug,digest in diagrams['source_sha256'].items():assert sha(ROOT/'learn'/(slug+'.yaml'))==digest,slug
    path=load(ROOT/'path.yaml');a2=next(c for c in path['chapters'] if c['id']=='a2-grammar')
    assert [l['id'] for l in a2['lessons']]==['passe-compose-avoir','a2-pronominal-preparation','passe-compose-etre']
    reviewed_checks=0
    for slug in diagrams['source_sha256']:
        d=load(ROOT/'learn'/(slug+'.yaml'))
        for item in d['check']:
            assert len(item['options'])==4 and 0<=item['answer']<4 and item['why']
            assert len(set(item['options']))==4
            reviewed_checks+=1
        nodes={n['id'] for n in d['diagram']['nodes']};edges={e['id']:e for e in d['diagram']['edges']}
        for e in edges.values():assert e['from'] in nodes and e['to'] in nodes
        for step in d['steps']:
            assert set(step.get('show',[]))<=nodes and set(step.get('focus',[]))<=nodes
            assert set(step.get('flow',[]))<=edges.keys()
    links=0
    for p in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md')]:
        for track,slug in re.findall(r'/library/([a-z0-9-]+)/([a-z0-9-]+)',p.read_text(encoding='utf-8-sig')):
            assert (ROOT.parent/track/'library'/(slug+'.md')).is_file(),(p.name,slug)
            links+=1
    ids=json.loads((ROOT/'practice/runtime-evidence/approved-question-id-check.json').read_text(encoding='utf-8'))
    assert ids['passed'] and all(not x['unapproved_removed'] for x in ids['ids'].values())
    assert ids['ids']['lessons']['after']>=39 and ids['ids']['library']['after']>=21
    result={'stage':'A2','batch':'first','status':'partial-stage','library':4,'library_states':12,'learn':2,'diagram_states':30,'motion_checks':2,'learn_checks_reviewed':reviewed_checks,'internal_library_links':links,'current_source_hashes_checked':True,'original_ids_preserved_except_two_previously_approved_questions':True,'limits':['Seven learn checks were manually reviewed; structural validation is not an automatic French grammar judge.','Two other A2 learn lessons and four original A2 library articles remain unreviewed.','A2 forms, chained project, remaining prerequisites and checkpoints are still incomplete.','No learner listening/speaking assessment, AI grading, database writes, seed or deploy.'],'passed':True}
    (E/'first-batch-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
