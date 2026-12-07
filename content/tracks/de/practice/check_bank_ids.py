"""Compare all125 rows and separate approved ID edits from logged nonstem corrections."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import verified_bank
from bank_batches import applied_batches,current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    expected,stable=verified_bank();approved=json.loads((E/'approved-question-migrations.json').read_text(encoding='utf-8'));baseline=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files']
    logs=[b['log'] for b in applied_batches()];additions={'rows':[r for log in logs for r in log['rows']],'new_ids':[id for log in logs for id in log['new_ids']]};added_rows=[]
    beforeids=[];afterids=[];idchanges=[];contentchanges=[];difficulty_changes=[];unchanged=0;difficulty_before=Counter();difficulty_after=Counter()
    sid=lambda d,s:'s_'+hashlib.sha1(('de\0'+d+'\0'+s.strip()).encode()).hexdigest()[:16]
    migrations={(r['file'],r['index']):r for r in approved['migrations']};assert set(migrations)=={('questions/grammar.yaml',8),('questions/grammar.yaml',9)}
    for name,a in expected.items():
        b=yaml.safe_load(baseline[name]);assert a['domain']==b['domain'] and len(a['questions'])==len(b['questions'])+sum(r['domain']==a['domain'] for r in additions['rows'])
        for i,(old,new) in enumerate(zip(b['questions'],a['questions'])):
            oldid=sid(b['domain'],old['stem']);newid=sid(a['domain'],new['stem']);beforeids.append(oldid);afterids.append(newid)
            difficulty_before[(b['domain'],old['difficulty'])]+=1;difficulty_after[(a['domain'],new['difficulty'])]+=1;assert old['type']==new['type']
            if old['difficulty']!=new['difficulty']:difficulty_changes.append(dict(domain=a['domain'],row=i+1,before=old['difficulty'],after=new['difficulty'],id_changed=oldid!=newid))
            row=migrations.get((name,i))
            if row:
                assert old==row['old'] and new['stem']==row['proposed']['stem'] and oldid==row['old_id'] and newid==row['new_id']
                idchanges.append({'file':name,'row':i+1,'old_id':oldid,'new_id':newid,'old_stem':old['stem'],'new_stem':new['stem']})
            else:assert new['stem']==old['stem'] and oldid==newid
            if old==new:unchanged+=1
            else:contentchanges.append({'file':name,'row':i+1,'id_changed':oldid!=newid,'changed_fields':[k for k in new if new[k]!=old.get(k)]})
        for i,new in enumerate(a['questions'][len(b['questions']):],len(b['questions'])):
            id=sid(a['domain'],new['stem']);afterids.append(id);difficulty_after[(a['domain'],new['difficulty'])]+=1
            added_rows.append(dict(domain=a['domain'],row=i+1,id=id))
    oldset,newset=set(beforeids),set(afterids)
    assert len(beforeids)==125 and len(afterids)==current_question_count() and len(oldset)==123 and len(newset)==current_question_count() and len(idchanges)==2
    assert {r['id'] for r in added_rows}==set(additions['new_ids']) and len(added_rows)==added_question_count()
    assert not oldset-newset and newset-oldset=={r['new_id'] for r in approved['migrations']}|set(additions['new_ids'])
    assert {(r['domain'],r['row'],r['before'],r['after']) for r in difficulty_changes}=={('grammar',20,3,2),('grammar',28,3,2),('vocabulary',23,3,1),('vocabulary',25,3,2)}
    assert all(not r['id_changed'] for r in difficulty_changes)
    assert Counter(beforeids)[approved['shared_old_id']]==3 and Counter(afterids)[approved['shared_old_id']]==1
    bank=expected['questions/grammar.yaml'];original=yaml.safe_load(baseline['questions/grammar.yaml'])
    for index in [10,36]:assert bank['questions'][index]['stem']==original['questions'][index]['stem']
    lecture=(R/'library/sentence-frames-and-requests.md').read_text(encoding='utf-8');assert all(s in lecture for s in ['Öffne','Öffnet','Öffnen Sie','Öffnen wir'])
    result={'passed':True,'track':'de','question_rows_before':125,'question_rows_after':125,'unique_question_ids_before':123,'unique_question_ids_after':125,'changed_rows_scope':'Approved stem/ID changes only;content changes listed separately','changed_rows':idchanges,'unchanged_stem_rows':123,'unchanged_rows':unchanged,'content_changed_rows':contentchanges,'stable_field_changed_rows':len(stable['rows']),'stable_review_comparison':'All125 IDs unchanged relative to the bank immediately before40 nonstem edits','old_unique_ids_preserved':123,'old_ids_removed':[],'new_ids_added':sorted(newset-oldset),'shared_old_id_preserved_for_Q11':True,'Q11_stem_preserved_with_logged_option_explanation_update':True,'unapproved_id_changes':0,'difficulty_and_types_preserved':True,'exact_id_collisions_after':0,'seeded':False,'deployed':False,'limits':['Identity/edit-scope proof;ten pending stem proposals are not applied and bank acceptance is incomplete.','123 unchanged stems does not mean123 unchanged complete rows after nonstem edits.','No D1 state or learner history was read or migrated.']}
    result.update(question_rows_after=current_question_count(),unique_question_ids_after=current_question_count(),added_rows=added_rows,added_question_rows=added_question_count(),difficulty_and_types_preserved=False,question_types_preserved=True,difficulty_changes=difficulty_changes,difficulty_before=[sum(n for (domain,level),n in difficulty_before.items() if level==i) for i in [1,2,3]],difficulty_after=[sum(n for (domain,level),n in difficulty_after.items() if level==i) for i in [1,2,3]])
    (E/'question-migration-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='content_changed_rows'},ensure_ascii=False))
if __name__=='__main__':main()
