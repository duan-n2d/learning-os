"""Combine unchanged-source evidence with a fresh run for the only changed lesson."""
from pathlib import Path
import copy,hashlib,json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def combine(base,fresh,kind):
    assert base['passed'] and fresh['passed']
    assert set(fresh['source_sha256'])=={'perfekt'}
    objective=next(r for r in read(E/'verbs-learn-review.json')['rows'] if r['slug']=='perfekt')
    assert base['source_sha256']['perfekt']==objective['objective_followup']['before_sha256']
    assert fresh['source_sha256']['perfekt']==objective['after_sha256']
    for slug,old in base['source_sha256'].items():
        assert sha(R/'learn'/(slug+'.yaml'))==(fresh['source_sha256'][slug] if slug=='perfekt' else old)
    result=copy.deepcopy(base);result['source_sha256'].update(fresh['source_sha256'])
    for key in (['states','animations'] if kind=='render' else ['quiz_runs']):
        result[key]=[r for r in base[key] if r['lesson']!='perfekt']+fresh[key]
    result['page_errors']=base['page_errors']+fresh['page_errors'];assert not result['page_errors']
    result['api_calls']=[c for c in base['api_calls'] if '/learn/de/perfekt' not in c['path']]+fresh['api_calls']
    if kind=='render':
        assert len(result['states'])==234 and len(result['animations'])==14
        assert all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in result['states'])
        assert all(a['moving_dot'] for a in result['animations']);result['geometry_issue_count']=0
    else:
        assert len(result['quiz_runs'])==16 and result['answer_selections']==48
    return result
def main():
    base_render=E/'verbs-final-all-diagrams/render-results.json'
    fresh_render=E/'verbs-objective-perfekt/render-results.json'
    base_quiz=E/'verbs-quiz-before-objective.json';current_quiz=E/'verbs-quiz-check.json'
    assert not base_quiz.exists(),'Already refreshed'
    base_quiz.write_bytes(current_quiz.read_bytes())
    fresh_quiz=E/'verbs-objective-perfekt-quiz-check.json'
    render=combine(read(base_render),read(fresh_render),'render')
    quiz=combine(read(base_quiz),read(fresh_quiz),'quiz')
    for result,base,fresh in [(render,base_render,fresh_render),(quiz,base_quiz,fresh_quiz)]:
        result['composition']={'method':'Retain evidence only for byte-identical source files;replace all Perfekt rows with fresh actual-browser runs after its overview objective changed.','base':str(base.relative_to(E)),'base_sha256':sha(base),'fresh':str(fresh.relative_to(E)),'fresh_sha256':sha(fresh),'refreshed_lessons':['perfekt'],'source_sha256_current':True}
    write(E/'verbs-current-all-diagrams/render-results.json',render);write(current_quiz,quiz)
    print('Current composite evidence:14 diagrams/234 states/14 motions;four verb quizzes/16 runs/48 selections. Unchanged source hashes verified.')
if __name__=='__main__':main()
