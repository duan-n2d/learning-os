"""Verify source identity and planning counts; not a curriculum acceptance test."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/professional-blueprint-2026-12-05'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def main():
    assert not (O/'verification.json').exists()
    plan=read(O/'proposal.json');before=read(R/'practice/runtime-evidence/professional-outline-2026-12-05.json')
    assert plan['source_sha256']==before['source_sha256'] and len(plan['source_sha256'])==31
    assert all(sha(R/n)==h for n,h in before['source_sha256'].items())
    expected=[]
    for p in sorted(R.glob('questions/*.yaml')):
        d=yaml.safe_load(p.read_text(encoding='utf-8'))
        for n,q in enumerate(d['questions'],1):
            row=next(r for r in plan['questions'] if r['bank']==p.stem and r['number']==n)
            assert row['stem']==q['stem'] and row['ID_anchor']==d['domain'] and row['difficulty']==q.get('difficulty',2) and row['type']==q['type']
            expected.append(sid('databricks-de',d['domain'],q['stem'].strip()))
    assert sorted(expected)==before['protected_IDs']['questions'] and len(set(expected))==131
    cards=[]
    for p in R.glob('decks/*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'))
        cards += [sid(d['id'],c['front'].strip()) for c in d['cards']]
    assert sorted(cards)==before['protected_IDs']['cards'] and len(set(cards))==211
    assert Counter(a['kind'] for a in plan['assets'])==dict(path=19,learn=5,library=12,deck=7,bank=5)
    assert len({(a['kind'],a['id']) for a in plan['assets']})==48
    oldpath=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));oldchap={c['id'] for c in oldpath['chapters']};oldlessons={l['id'] for c in oldpath['chapters'] for l in c['lessons']}
    assert {a['id'] for a in plan['assets'] if a['kind']=='path'}==oldlessons
    newchap={c['id'] for c in plan['chapter_map']};assert len(newchap)==9 and oldchap<=newchap
    assert {c['domain'] for c in plan['chapter_map']}=={p['domain'] for p in plan['question_pools']}
    assert all(c['checkpoint']==c['id']+'-checkpoint' for c in plan['chapter_map'])
    assert len({s['project_lesson'] for s in plan['stages']})==6 and not {s['project_lesson'] for s in plan['stages']}&oldlessons
    assert sum(s['lessons'] for s in plan['stages'])==102 and 102-len(oldlessons)==83
    assert abs(sum(s['study_hours'] for s in plan['stages'])-42.5)<1e-9
    assert sum(s['practice_hours'] for s in plan['stages'])==156 and plan['overall_hours']==198.5
    bystage=defaultdict(lambda:dict(new_questions=0,new_multi=0))
    for p in plan['question_pools']:
        selected=[r for r in plan['questions'] if r['counted_in_conditional_reuse'] and r['proposed_domain']==p['domain']]
        levels=[sum(r['difficulty']==i for r in selected) for i in [1,2,3]]
        assert levels==p['conditional_current_difficulty'] and len(selected)==p['conditional_current_candidates']
        assert p['target']>=40 and all(n>0 for n in p['target_difficulty'])
        assert sum(p['target_difficulty'])==p['target']
        assert sum(p['new_question_floor_by_difficulty'])==p['new_question_floor_total']==p['target']-len(selected)
        assert p['new_question_floor_by_difficulty']==[a-b for a,b in zip(p['target_difficulty'],levels)]
        assert p['conditional_current_multi']==sum(r['type']=='multi' for r in selected)
        bystage[p['stage']]['new_questions']+=p['new_question_floor_total'];bystage[p['stage']]['new_multi']+=p['multi_target']-p['conditional_current_multi']
    assert sum(p['target'] for p in plan['question_pools'])==490
    assert sum(v['new_questions'] for v in bystage.values())==418 and sum(v['new_multi'] for v in bystage.values())==68
    assert sum(r['alignment']=='foundation-only' for r in plan['questions'])==51
    assert sum(r['alignment']=='outline-alignment-candidate' for r in plan['questions'])==80
    assert sum(r['counted_in_conditional_reuse'] for r in plan['questions'])==72
    assert plan['Professional_accepted_questions']==0
    duplicates=[r for r in plan['questions'] if r['duplicate_replacement_pending']];assert len(duplicates)==16
    assert sum(r['alignment']=='outline-alignment-candidate' for r in duplicates)==8
    assert plan['card_retirement_proposals_pending']==len(read(R/'card-retirement-proposals.json')['rows'])==24
    group=plan['exact_front_duplicate_groups'];assert len(group)==1 and len(group[0])==2
    assert {c['id'] for c in group[0]}=={'s_6394941867b664e8','s_680d13d963019821'}
    assert read(O/'commands.json')==dict(validate=0,content_check=0)
    links=0
    for name in ['professional-blueprint-and-track-points.md','professional-existing-content-map.md']:
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',(R/name).read_text(encoding='utf-8')):
            if re.match(r'^[a-z]+:',target):continue
            assert (R/target.split('#')[0]).exists(),target;links+=1
    result=dict(passed=True,status='awaiting-blueprint-approval',mapped_assets=48,mapped_original_questions=131,source_files_unchanged=31,card_IDs_preserved=211,question_IDs_preserved=131,lesson_IDs_preserved=19,chapter_IDs_preserved=5,source_changes=0,ID_changes=0,Professional_questions_accepted=0,conditional_reuse_candidates=72,new_question_floor_conditional=418,new_multi_floor_conditional=68,by_stage=dict(bystage),planned_unnamed_additional_lessons=83-9-6,front_duplicate_groups_still_pending=1,local_links_checked=links,proposal_sha256=sha(O/'proposal.json'),report_sha256=sha(R/'professional-blueprint-and-track-points.md'),mapping_report_sha256=sha(R/'professional-existing-content-map.md'),helper_sha256=sha(Path(__file__)),validate=0,content_check=0,full_track_review_complete=False,real_platform_runtime_verified=False,seeded=False,deployed=False)
    (O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['passed','mapped_assets','mapped_original_questions','source_files_unchanged','ID_changes','conditional_reuse_candidates','new_question_floor_conditional','new_multi_floor_conditional','local_links_checked']}))
if __name__=='__main__':main()
