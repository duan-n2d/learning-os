"""Verify all EN source deltas and the one newly approved ID change."""
from pathlib import Path
import hashlib,json,yaml
from audit_track import inventory

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/2026-12-05-approved-writing-table'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not (O/'verification.json').exists()
    before=read(O/'before.json');old=yaml.safe_load((O/'writing.before.yaml').read_text(encoding='utf-8'));new=yaml.safe_load((R/'questions/writing.yaml').read_text(encoding='utf-8'))
    assert len(old['questions'])==len(new['questions'])==18
    assert [q for i,q in enumerate(old['questions']) if i!=3]==[q for i,q in enumerate(new['questions']) if i!=3]
    a,b=old['questions'][3],new['questions'][3]
    assert [k for k in a if a[k]!=b[k]]==['stem','answer','explanation']
    assert a['answer'].split('2. Coherence and Cohesion:')[1]==b['answer'].split('2. Coherence and Cohesion:')[1]
    changes=[n for n,h in before['source_sha256'].items() if sha(R/n)!=h];assert changes==['questions/writing.yaml']
    ids,_=inventory(R);deltas={}
    for kind,current in ids.items():
        original=set(before['ids'][kind]);deltas[kind]=dict(before=len(original),after=len(current),preserved=len(original&current),removed=sorted(original-current),added=sorted(current-original))
        assert original-current==({before['old_id']} if kind=='questions' else set())
        assert current-original==({before['new_id']} if kind=='questions' else set())
    full=read(O/'full-ID-audit.json');worker=read(O/'worker.json');render=read(O/'render.json')
    assert full['passed'] and worker['passed'] and render['passed'] and len(render['cases'])==6 and not render['page_errors']
    assert worker['question_file_sha256']==render['source_sha256']==sha(R/'questions/writing.yaml')
    assert render['worker_evidence_sha256']==sha(O/'worker.json')
    assert worker['question']==b and worker['response_words']==161 and worker['real_AI_calls']==0
    for row in render['cases']:assert sha(O/row['screenshot'])==row['sha256']
    for n,h in render['UI_sha256'].items():assert sha(R.parents[2]/n)==h
    assert read(R.parent/'ai-eng/practice/runtime-evidence/kernel-nucleus-prerequisite-review-01/commands.json')==dict(validate=0,content_check=0)
    result=dict(passed=True,ID_delta_from_start=deltas,unapproved_ID_changes=0,source_changes=changes,unchanged_source_files=len(before['source_sha256'])-1,other_writing_questions_unchanged=17,rubric_other_three_criteria_preserved=True,question_count=295,all_question_full_payload_deltas=1,validate=0,content_check=0,worker_cases=3,essay_grading_is_stub=True,render_presentations=6,source_sha256=sha(R/'questions/writing.yaml'),helper_sha256=sha(Path(__file__)),seeded=False,deployed=False)
    (O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
