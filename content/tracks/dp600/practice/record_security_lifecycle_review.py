"""Record bounded first-pass notes and native references;never apply pending source/ID changes."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
REPO=R.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((E/name).read_text(encoding='utf-8'))


def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def identity(*parts):
    return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    prior=read('technical-lecture-review-ledger.json')
    assert (prior['reviewed_lessons'],prior['reviewed_questions']) in [(6,86),(8,125)]
    hashes=prior['source_sha256']
    for path,digest in hashes.items():assert sha(R/path)==digest,path
    audit=read('storage-refresh-id-audit.json')
    initial={x['path']:yaml.safe_load(x['text']) for x in read('initial-inventory.json')['source_files']
        if x['path'].startswith(('decks/','questions/'))}
    for row in audit['rows']:
        doc=yaml.safe_load((R/row['path']).read_text(encoding='utf-8'))
        assert doc==initial[row['path']]
        ids=[identity(doc['id'],c['front'].strip()) for c in doc['cards']] if row['kind']=='cards' else [identity('dp600',doc['domain'],q['stem'].strip()) for q in doc['questions']]
        assert ids==row['before']==row['after']
    assert audit['cards_compared']==291 and audit['questions_compared']==148
    write(E/'security-lifecycle-id-audit.json',audit)
    pg,reuse,git=read('security-postgres-reference.json'),read('security-postgres-reuse.json'),read('lifecycle-git-reference.json')
    assert pg['passed'] and pg['denied_checks']==12 and pg['mapping_scoped'] and not pg['tcp_enabled']
    assert pg['visible_count_paid_cents']==dict(maria='2|16000',tuan='2|3000',nomap='0|0')
    assert [pg[k] for k in ['owner_before_force','owner_after_force','bypass_after_force','superuser_after_force']]==[4,0,4,4]
    assert reuse['passed'] and reuse['exit_code']==0 and sha(R/reuse['log'])==reuse['log_sha256']
    for path,digest in reuse['shared_source_sha256'].items():assert sha(REPO/path)==digest,path
    assert git['passed'] and git['merge_conflict_detected'] and git['abort_preserved_main'] and git['revert_restored_source_text']
    assert git['no_remotes'] and git['fixture_directory_removed'] and not git['dax_engine_tested']
    assert sum(row['exit_code']!=0 for row in git['commands'])==1
    failed=read('security-postgres-first-failed.json')
    assert not failed['passed'] and failed['exit_code']!=0 and sha(R/failed['log'])==failed['log_sha256']
    checks=read('security-lifecycle-checks.json')
    assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:assert row['exit_code']==0 and sha(R/row['log'])==row['log_sha256']
    sources=read('security-lifecycle-official-sources.json')
    assert len(sources['rows'])==20 and all(row['status']==200 for row in sources['rows'])

    card_text=(R/'security-lifecycle-card-review.md').read_text(encoding='utf-8')
    blocks=re.split(r'\n## (dp600-security-governance|dp600-lifecycle-devops)[^\n]*\n',card_text)
    cards=[]
    for i in range(1,len(blocks),2):
        name,body=blocks[i:i+2]
        doc=yaml.safe_load((R/'decks'/(name+'.yaml')).read_text(encoding='utf-8'))
        notes={}
        for line in body.splitlines():
            match=re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$',line)
            if match:notes[int(match[1])]=(match[2].strip(),match[3].strip())
        assert len(notes)==len(doc['cards'])
        for number,row in enumerate(doc['cards'],1):
            assert row['front']==notes[number][0],(name,number)
            cards.append(dict(deck=name,number=number,id=identity(doc['id'],row['front'].strip()),source_row=row,
                review_note=notes[number][1],changed=False,accepted_complete=False))
    old_cards=[]
    for receipt in prior['card_review_receipts']:
        if receipt!='security-lifecycle-card-review.json':old_cards+=read(receipt)['rows']
    assert len(cards)==51 and len({x['id'] for x in old_cards+cards})==210
    write(E/'security-lifecycle-card-review.json',dict(rows=cards,reviewed=51,source_edits=0,ids_changed=0,accepted_complete=False))
    questions=[]
    for name in ['maintain-1','maintain-2']:
        path='questions/'+name+'.yaml'
        doc=yaml.safe_load((R/path).read_text(encoding='utf-8'))
        for number,row in enumerate(doc['questions'],1):
            questions.append(dict(file=name,number=number,path=path,file_domain=doc['domain'],
                id=identity('dp600',doc['domain'],row['stem'].strip()),source_row=row,
                review_report='security-lifecycle-review.md',changed=False,accepted_complete=False))
    old_questions=[]
    for receipt in prior['question_review_receipts']:
        if receipt!='security-lifecycle-review-ledger.json':old_questions+=read(receipt)['question_rows']
    assert len(questions)==39 and len({x['id'] for x in old_questions+questions})==125
    text=(R/'security-lifecycle-question-proposals.md').read_text(encoding='utf-8')
    blocks=re.split(r'\n## (maintain-1|maintain-2) Q(\d+)\n',text)
    proposals=[]
    for i in range(1,len(blocks),3):
        name,number,body=blocks[i],int(blocks[i+1]),blocks[i+2]
        row=next(x for x in questions if x['file']==name and x['number']==number)
        old=row['source_row'];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',body)[1]
        match=re.search(r'- Stem đề xuất: “([^”]+)”',body)
        if match:proposed['stem']=match[1]
        match=re.search(r'- Options đề xuất: (\[[^\n]+\])',body)
        if match:proposed['options']=json.loads(match[1])
        assert all(old[k]==proposed[k] for k in ['type','difficulty','answer'])
        proposals.append(dict(file=name,number=number,old_id=row['id'],
            proposed_id=identity('dp600',row['file_domain'],proposed['stem'].strip()),old=old,proposed=proposed,
            changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=old['stem']!=proposed['stem'],
            approval_received=False,applied=False))
    assert len(proposals)==24 and sum(x['id_change_required'] for x in proposals)==6
    old_proposals=[]
    for name in ['foundation-ingestion','modeling-context','storage-refresh']:
        old_proposals+=read(name+'-question-proposals.json')['rows']
    assert len({x['old_id'] for x in old_proposals+proposals})==69
    assert sum(x['id_change_required'] for x in old_proposals+proposals)==15
    existing={value for row in audit['rows'] if row['kind']=='questions' for value in row['after']}
    new_ids=[x['proposed_id'] for x in old_proposals+proposals if x['id_change_required']]
    assert len(set(new_ids))==15 and not set(new_ids)&existing
    write(E/'security-lifecycle-question-proposals.json',dict(rows=proposals,source_edits=0,ids_changed=0,seeded=False,deployed=False))
    learn=[]
    for slug in ['rls-ols-security','deployment-pipelines-git']:
        path='learn/'+slug+'.yaml';doc=yaml.safe_load((R/path).read_text(encoding='utf-8'))
        learn.append(dict(slug=slug,source_sha256=hashes[path],steps=len(doc['steps']),checks=len(doc['check']),
            review_report='security-lifecycle-review.md',accepted_complete=False))
    assert sum(x['steps'] for x in learn)==15 and sum(x['checks'] for x in learn)==6
    library=['rls-ols-cls','workspace-roles-item-permissions','sensitivity-labels-endorsement','git-deployment-pipelines','xmla-external-tools']
    old_learn=[x for x in prior['rows'] if x['slug'] not in {row['slug'] for row in learn}]
    all_learn=old_learn+learn;all_library=list(dict.fromkeys(prior['library']+library))
    assert len(all_learn)==8 and sum(x['steps'] for x in all_learn)==57 and len(all_library)==19
    phase=dict(scope='First-pass notes and native PostgreSQL/Git references;Fabric,DAX,Entra,XMLA not executed',
        source_sha256=hashes,learn_rows=learn,library=library,reviewed_cards=51,question_rows=questions,reviewed_questions=39,
        pending_question_proposals=24,proposed_stem_changes=6,validation=checks,source_edits=0,ids_changed=0,
        runtime_helper_sha256={'practice/check_security_lifecycle_reference.py':sha(Path(__file__).with_name('check_security_lifecycle_reference.py'))},
        review_report_sha256={p:sha(R/p) for p in ['security-lifecycle-review.md','security-lifecycle-card-review.md','security-lifecycle-question-proposals.md']},
        actual_postgresql_reference_verified=True,actual_native_git_reference_verified=True,actual_fabric_runtime_verified=False,
        actual_dax_engine_verified=False,actual_xmla_verified=False,full_track_review_complete=False,seeded=False,deployed=False)
    write(E/'security-lifecycle-review-ledger.json',phase)
    total=copy.deepcopy(prior)
    total.update(rows=all_learn,library=all_library,reviewed_lessons=8,reviewed_steps=57,reviewed_checks=24,
        reviewed_library=19,reviewed_cards=210,reviewed_questions=125,pending_question_proposal_count=69,
        pending_question_stem_change_count=15,source_card_question_id_audit='security-lifecycle-id-audit.json')
    for key,name in [('card_review_receipts','security-lifecycle-card-review.json'),('question_review_receipts','security-lifecycle-review-ledger.json')]:
        total[key]=list(dict.fromkeys(total[key]+[name]))
    write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json';status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='all-eight-learn-first-pass-reviewed-remaining-banks-library-and-pending-fixes',
        security_lifecycle_review=dict(learn=2,steps=15,lesson_checks=6,library=5,cards=51,questions=39,
            native_postgresql_reference=True,native_git_reference=True,actual_fabric_runtime_verified=False,actual_xmla_verified=False,
            new_question_proposals=24,new_proposed_stem_changes=6,validation=checks,source_changed=False,ids_changed=0),
        cumulative_technical_review=total,full_track_review_complete=False)
    write(path,status)
    lines=['# Sáu old→new đề xuất lô security/lifecycle','','Chưa áp dụng; cần duyệt trước đổi stem.','','| Câu | ID cũ | ID đề xuất |','|---|---|---|']
    for row in proposals:
        if row['id_change_required']:lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |")
    (R/'security-lifecycle-id-map.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=8,reviewed_steps=57,reviewed_library=19,reviewed_cards=210,reviewed_questions=125,
        pending_proposals=69,pending_stems=15,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':main()
