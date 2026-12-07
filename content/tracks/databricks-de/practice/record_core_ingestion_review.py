"""Record target-independent first-pass notes and native Delta evidence,without applying content changes."""
from pathlib import Path
import copy,hashlib,json,re
import yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def identity(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    base=read('initial-inventory.json');amendment=read('auto-loader-inline-wrap-amendment.json')
    hashes={};prior_changes=[]
    for item in base['files']:
        path=item['path'];digest=sha(R/path);hashes[path]=digest
        if digest!=item['sha256']:
            assert path==amendment['path'] and digest==amendment['after_sha256'],path
            prior_changes.append(path)
    assert prior_changes==['learn/auto-loader-ingestion.yaml'] and len(hashes)==31
    initial_cards={(x['path'],x['row']):x['id'] for x in base['cards']}
    initial_questions={(x['path'],x['row']):x['id'] for x in base['questions']}
    all_cards=[];all_questions=[];audit=[]
    for path in hashes:
        if path.startswith('decks/'):
            doc=yaml.safe_load((R/path).read_text(encoding='utf-8'));ids=[];before=[]
            for number,row in enumerate(doc['cards'],1):
                sid=identity(doc['id'],row['front'].strip());expected=initial_cards[(path,number)];assert sid==expected
                all_cards.append(dict(path=path,deck=doc['id'],number=number,id=sid,source_row=row,changed=False,accepted_complete=False))
                ids.append(sid);before.append(expected)
            audit.append(dict(path=path,kind='cards',before=before,after=ids,source_sha256=hashes[path]))
        elif path.startswith('questions/'):
            doc=yaml.safe_load((R/path).read_text(encoding='utf-8'));anchor=str(doc.get('domain',Path(path).stem));ids=[];before=[]
            for number,row in enumerate(doc['questions'],1):
                sid=identity('databricks-de',anchor,row['stem'].strip());expected=initial_questions[(path,number)];assert sid==expected
                all_questions.append(dict(path=path,file=Path(path).stem,file_domain=anchor,number=number,id=sid,source_row=row,
                    changed=False,accepted_complete=False));ids.append(sid);before.append(expected)
            audit.append(dict(path=path,kind='questions',before=before,after=ids,source_sha256=hashes[path]))
    assert len(all_cards)==len({x['id'] for x in all_cards})==211
    assert len(all_questions)==len({x['id'] for x in all_questions})==131
    write(E/'core-ingestion-id-audit.json',dict(passed=True,baseline='initial-inventory.json',cards_compared=211,questions_compared=131,
        card_id_changes=0,question_id_changes=0,card_question_source_hash_changes=0,prior_presentation_changes=prior_changes,
        source_edits_this_batch=0,rows=audit))
    runtime=read('delta-merge-reference.json')
    assert runtime['passed'] and runtime['fixture_directory_removed']
    assert runtime['unguarded']['unmatched_delete_inserted']['id']=='D'
    assert runtime['unguarded']['stale_update']['version']==9 and runtime['unguarded']['resurrected']['version']==11
    assert runtime['guarded']['latest_visible']==[dict(id='A',amount=130,version=13,is_deleted=False)]
    assert runtime['guarded']['equal_version_replay_updated_rows']==0 and runtime['uncommitted_parquet_ignored']
    assert not runtime['databricks_runtime_tested'] and not runtime['auto_loader_tested'] and not runtime['unity_catalog_tested']
    assert runtime['source_edits']==runtime['ids_changed']==runtime['project_database_writes']==0
    for path,digest in runtime['source_sha256'].items():assert hashes[path]==digest
    sources=read('core-ingestion-official-sources.json')
    assert len(sources['rows'])==14 and all(x['status']==200 for x in sources['rows'])
    checks=read('core-ingestion-checks.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:assert row['exit_code']==0 and sha(R/row['log'])==row['log_sha256']

    cards=[x for x in all_cards if x['deck']=='dbx-delta-lake']
    notes=json.loads((R/'core-delta-card-notes.json').read_text(encoding='utf-8'))['notes']
    assert len(cards)==len(notes)==30
    lines=['# 30 thẻ Delta được đọc/review — chưa sửa','','Giữ front/ID nguồn; nhận xét pending, không nhận nội dung deck đã đạt.','','| # | Front | ID | Nhận xét |','|---|---|---|---|']
    for row,note in zip(cards,notes):
        row['review_note']=note;lines.append(f"| {row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
    (R/'core-delta-card-review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write(E/'core-delta-card-review.json',dict(rows=cards,reviewed=30,source_edits=0,ids_changed=0,accepted_complete=False))
    selections={'ingestion':list(range(1,14)),'processing':list(range(1,15))}
    questions=[dict(x,review_report='core-ingestion-review.md') for x in all_questions if x['file'] in selections and x['number'] in selections[x['file']]]
    assert len(questions)==27 and len({x['id'] for x in questions})==27
    text=(R/'core-ingestion-question-proposals.md').read_text(encoding='utf-8');blocks=re.split(r'\n## (ingestion|processing) Q(\d+)\n',text)
    proposals=[]
    for i in range(1,len(blocks),3):
        name,number,body=blocks[i],int(blocks[i+1]),blocks[i+2]
        row=next(x for x in questions if x['file']==name and x['number']==number);old=row['source_row'];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',body)[1]
        match=re.search(r'- Stem đề xuất: “([^”]+)”',body)
        if match:proposed['stem']=match[1]
        assert all(old[k]==proposed[k] for k in old if k not in ['stem','explanation'])
        proposals.append(dict(file=name,number=number,old_id=row['id'],proposed_id=identity('databricks-de',row['file_domain'],proposed['stem'].strip()),
            old=old,proposed=proposed,changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=old['stem']!=proposed['stem'],
            approval_received=False,applied=False))
    assert len(proposals)==14 and sum(x['id_change_required'] for x in proposals)==1
    new=next(x for x in proposals if x['id_change_required']);assert new['proposed_id'] not in {x['id'] for x in all_questions}
    write(E/'core-ingestion-question-proposals.json',dict(rows=proposals,source_edits=0,ids_changed=0,seeded=False,deployed=False))
    learn=[]
    for slug in ['delta-transaction-log','auto-loader-ingestion']:
        path='learn/'+slug+'.yaml';doc=yaml.safe_load((R/path).read_text(encoding='utf-8'))
        learn.append(dict(slug=slug,path=path,source_sha256=hashes[path],steps=len(doc['steps']),checks=len(doc['check']),
            review_report='core-ingestion-review.md',accepted_complete=False))
    assert sum(x['steps'] for x in learn)==17 and sum(x['checks'] for x in learn)==7
    library=['delta-lake-essentials','auto-loader-and-copy-into','medallion-architecture','pyspark-dataframe-essentials']
    total=dict(scope='Target-independent technical first-pass reading;not stage or full-track acceptance',source_sha256=hashes,
        rows=learn,reviewed_lessons=2,reviewed_steps=17,reviewed_checks=7,library=library,reviewed_library=4,reviewed_cards=30,
        question_rows=questions,reviewed_questions=27,pending_question_proposal_count=14,pending_question_stem_change_count=1,
        source_card_question_id_audit='core-ingestion-id-audit.json',prior_presentation_changes=prior_changes,source_edits_this_batch=0,
        card_ids_changed=0,question_ids_changed=0,local_delta_reference_verified=True,actual_databricks_runtime_verified=False,
        actual_auto_loader_verified=False,actual_unity_catalog_verified=False,exam_target_confirmation_pending=True,
        full_track_review_complete=False,seeded=False,deployed=False,validation=checks,
        runtime_helper_sha256={'practice/check_delta_merge_reference.py':sha(R/'practice/check_delta_merge_reference.py')},
        report_sha256={p:sha(R/p) for p in ['core-ingestion-review.md','core-ingestion-question-proposals.md','core-delta-card-notes.json','core-delta-card-review.md']})
    write(E/'core-ingestion-review-ledger.json',total);write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json';status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='two-target-independent-lessons-first-pass-reviewed-native-delta-reference-target-and-fixes-pending',
        core_ingestion_first_pass_review=total,full_track_review_complete=False)
    write(path,status)
    (R/'core-ingestion-id-map.md').write_text('# Processing Q6 old→new đề xuất\n\nChưa áp dụng; cần duyệt trước đổi stem.\n\n| Câu | ID cũ | ID đề xuất |\n|---|---|---|\n'+
        f"| processing Q6 | `{new['old_id']}` | `{new['proposed_id']}` |\n",encoding='utf-8')
    print(json.dumps(dict(reviewed_learn=2,reviewed_steps=17,reviewed_library=4,reviewed_cards=30,reviewed_questions=27,
        pending_question_proposals=14,pending_stems=1,cards_preserved=211,questions_preserved=131,ids_changed=0,
        actual_databricks_runtime_tested=False,full_track_complete=False)))


if __name__=='__main__':main()
