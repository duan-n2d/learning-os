"""Verify full row coverage, immutable bank IDs and arithmetic of the proposed pools."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import verified_bank
from bank_batches import current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    verified_bank() # Strict reconstruction against the original+approved+logged edits.
    d=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert d['current_rows']==current_question_count() and len(d['rows'])==current_question_count()
    current={};counts={};held={(x['domain'],x['row']) for x in json.loads((E/'pending-bank-stem-replacements.json').read_text(encoding='utf-8'))['rows']}
    for p in (R/'questions').glob('*.yaml'):
        assert d['source_sha256'][str(p.relative_to(R))]==hashlib.sha256(p.read_bytes()).hexdigest()
        bank=yaml.safe_load(p.read_text(encoding='utf-8'))
        for i,q in enumerate(bank['questions'],1):current[(bank['domain'],i)]=q
    assert set(current)=={(r['domain'],r['row']) for r in d['rows']}
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));lessons={l['id'] for c in path['chapters'] for l in c['lessons']}
    assert d['path_sha256']==hashlib.sha256((R/'path.yaml').read_bytes()).hexdigest()
    for r in d['rows']:
        key=(r['domain'],r['row']);q=current[key]
        assert q['stem']==r['stem'] and q['difficulty']==r['difficulty'] and q['type']==r['type']
        assert r['id']=='s_'+hashlib.sha1(('de\0'+r['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        assert r['pending_stem']==(key in held) and r['eligible_for_new_automatic_gate']==(key not in held)
        assert r['remediation_lesson'] in lessons and r['primary_stage'] in ['B1','B2','B3','B4','B5','B6']
        assert not r['automatic_filter_implemented']
        counts.setdefault((r['primary_stage'],r['domain']),Counter())[r['difficulty']]+=1
    assert len({r['id'] for r in d['rows']})==current_question_count()
    for m in d['matrix']:
        assert m['current']==[counts.get((m['stage'],m['domain']),Counter())[i] for i in [1,2,3]]
        assert sum(m['ratio'])==100 and sum(m['target'])==m['target_total'] and m['target_total']>=m['minimum_inventory']
        assert m['target']==[m['target_total']*p//100 for p in m['ratio']]
        assert all(m['target_total']*p%100==0 for p in m['ratio'])
        assert m['additions_if_pending_resolved']==[t-c for t,c in zip(m['target'],m['current'])] and min(m['additions_if_pending_resolved'])>=0
        assert m['additions_without_using_pending']==[t-c for t,c in zip(m['target'],m['current_gate_eligible'])]
        n=m['target_total']-10
        if n>=m['minimum_inventory']:
            assert any(n*p%100 or n*p//100<c for p,c in zip(m['ratio'],m['current']))
    assert sum(sum(m['current']) for m in d['matrix'])==current_question_count()
    added=sum(sum(m['additions_if_pending_resolved']) for m in d['matrix'])
    assert added==d['planned_additions'] and sum(m['target_total'] for m in d['matrix'])==current_question_count()+added
    assert sum(sum(m['additional_reserve_if_pending_unresolved']) for m in d['matrix'])==10
    assert d['current_difficulty']==expected_difficulty() and d['questions_added']==added_question_count() and d['ids_changed']==0 and not d['new_domains']
    eligible=[sum(r['difficulty']==i and not r['pending_stem'] for r in d['rows']) for i in [1,2,3]]
    assert sum(eligible)==current_question_count()-10 and eligible[2]==expected_difficulty()[2]-1
    result=dict(passed=True,mapped_rows=current_question_count(),unique_ids=current_question_count(),primary_ownership_is_disjoint=True,unmapped_rows=0,source_hashes_current=True,current_difficulty=expected_difficulty(),eligible_difficulty=eligible,pending_rows_excluded_from_new_gates=10,projected_additions_preserving_current_labels=added,projected_final_rows=sum(m['target_total'] for m in d['matrix']),extra_reserve_if_pending_unresolved=10,actual_questions_added=added_question_count(),ids_changed=0,automatic_filter_implemented=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'bank-stage-map-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
