"""Bind final first-pass source rows, pending proposals and bounded runtime checks;not acceptance."""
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
    prior=read('technical-lecture-review-ledger.json')
    assert (prior['reviewed_cards'],prior['reviewed_questions']) in [(210,125),(291,148)]
    hashes=prior['source_sha256']
    for path,digest in hashes.items():assert sha(R/path)==digest,path
    initial=read('initial-inventory.json');audit=[];all_cards=[];all_questions=[]
    for item in initial['source_files']:
        path=item['path']
        if not path.startswith(('decks/','questions/')):continue
        old=yaml.safe_load(item['text']);now=yaml.safe_load((R/path).read_text(encoding='utf-8'));assert old==now,path
        kind='cards' if path.startswith('decks/') else 'questions'
        rows=[]
        for number,row in enumerate(now[kind],1):
            sid=identity(now['id'],row['front'].strip()) if kind=='cards' else identity('dp600',now['domain'],row['stem'].strip())
            entry=dict(number=number,id=sid,source_row=row,path=path,changed=False,accepted_complete=False)
            if kind=='cards':entry.update(deck=now['id']);all_cards.append(entry)
            else:entry.update(file=Path(path).stem,file_domain=now['domain']);all_questions.append(entry)
            rows.append(sid)
        audit.append(dict(path=path,kind=kind,before=rows,after=rows,source_content_unchanged=True))
    assert (len(all_cards),len(all_questions))==(291,148)
    assert len({x['id'] for x in all_cards})==291 and len({x['id'] for x in all_questions})==148
    missing_examples=[dict(deck=x['deck'],number=x['number'],id=x['id'],front=x['source_row']['front'])
        for x in all_cards if not x['source_row'].get('example')]
    write(E/'missing-example-inventory.json',dict(scope='Current seed cards without a nonempty example field;no content added',
        count=len(missing_examples),rows=missing_examples,source_edits=0,ids_changed=0))
    write(E/'remaining-content-id-audit.json',dict(passed=True,baseline='initial-inventory.json',cards_compared=291,
        questions_compared=148,card_id_changes=0,question_id_changes=0,source_card_question_changes=0,rows=audit))
    old_cards=[];old_questions=[]
    for receipt in prior['card_review_receipts']:
        if receipt!='remaining-card-review.json':old_cards+=read(receipt)['rows']
    for receipt in prior['question_review_receipts']:
        if receipt!='remaining-content-review-ledger.json':old_questions+=read(receipt)['question_rows']
    old_card_ids={x['id'] for x in old_cards};old_q_ids={x['id'] for x in old_questions}
    cards=[x for x in all_cards if x['id'] not in old_card_ids]
    questions=[x for x in all_questions if x['id'] not in old_q_ids]
    assert (len(cards),len(questions))==(81,23)
    notes=json.loads((R/'remaining-card-notes.json').read_text(encoding='utf-8'))
    lines=['# Review 81 thẻ nguồn còn lại — chưa sửa nội dung','','Mỗi dòng gắn front/ID nguồn và nhận xét riêng; không nhận các deck đã sửa/đạt.','']
    for deck in ['dp600-dax','dp600-rti-kql','dp600-warehouse-tsql']:
        rows=[x for x in cards if x['deck']==deck];assert len(rows)==len(notes[deck])
        lines+=['## '+deck+' — '+str(len(rows))+' thẻ','','| # | Front | ID | Nhận xét |','|---|---|---|---|']
        for row,note in zip(rows,notes[deck]):
            row['review_note']=note
            lines.append('| '+str(row['number'])+' | '+row['source_row']['front'].replace('|','\\|')+' | `'+row['id']+'` | '+note+' |')
        lines.append('')
    (R/'remaining-card-review.md').write_text('\n'.join(lines),encoding='utf-8')
    write(E/'remaining-card-review.json',dict(rows=cards,reviewed=81,source_edits=0,ids_changed=0,accepted_complete=False))
    for row in questions:row['review_report']='remaining-content-review.md'
    text=(R/'remaining-question-proposals.md').read_text(encoding='utf-8')
    blocks=re.split(r'\n## (prepare-3|prepare-4) Q(\d+)\n',text);proposals=[]
    for i in range(1,len(blocks),3):
        name,number,body=blocks[i],int(blocks[i+1]),blocks[i+2]
        row=next(x for x in questions if x['file']==name and x['number']==number);old=row['source_row'];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',body)[1]
        match=re.search(r'- Stem đề xuất: “([^”]+)”',body)
        if match:proposed['stem']=match[1]
        match=re.search(r'- Options đề xuất: (\[[^\n]+\])',body)
        if match:proposed['options']=json.loads(match[1])
        assert all(old[k]==proposed[k] for k in ['type','difficulty','answer'])
        proposals.append(dict(file=name,number=number,old_id=row['id'],proposed_id=identity('dp600',row['file_domain'],proposed['stem'].strip()),
            old=old,proposed=proposed,changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=old['stem']!=proposed['stem'],
            approval_received=False,applied=False))
    assert len(proposals)==18 and sum(x['id_change_required'] for x in proposals)==1
    old_proposals=[]
    for prefix in ['foundation-ingestion','modeling-context','storage-refresh','security-lifecycle']:
        old_proposals+=read(prefix+'-question-proposals.json')['rows']
    assert len({x['old_id'] for x in old_proposals+proposals})==87
    new_ids=[x['proposed_id'] for x in old_proposals+proposals if x['id_change_required']]
    assert len(set(new_ids))==16 and not set(new_ids)&{x['id'] for x in all_questions}
    write(E/'remaining-question-proposals.json',dict(rows=proposals,source_edits=0,ids_changed=0,seeded=False,deployed=False))

    kql=read('kql-language-check.json');spark=read('prepare-nulls-check.json');invocation=read('prepare-nulls-invocation.json')
    assert kql['passed'] and kql['package_version']=='12.4.1' and kql['case_count']==20
    assert all(x['Passed'] for x in kql['cases']) and not kql['kusto_cluster_executed']
    source_cases=[x for x in kql['cases'] if not x['Source'].startswith('reviewer-only')]
    assert len(source_cases)==13 and sum(x['Errors']>0 for x in source_cases)==1
    assert next(x for x in source_cases if x['Name']=='library-block-2')['Errors']==2
    assert sha(R/kql['raw_output'])==kql['raw_output_sha256'] and sha(R/kql['log'])==kql['log_sha256']
    for path,digest in kql['helper_sha256'].items():assert sha(R/path)==digest
    for proof in [kql,spark]:
        assert proof['source_edits']==proof['project_database_writes']==0
        for path,digest in proof['source_sha256'].items():assert hashes[path]==digest
    assert spark['passed'] and spark['source_expression_counts_nulls']==1 and spark['proposed_expression_null_rate']==0.25
    assert spark['non_null_filter_retains']==3 and spark['empty_rate'] is None and spark['spark_stopped'] and spark['fixture_directory_removed']
    assert invocation['exit_code']==0 and sha(R/invocation['log'])==invocation['log_sha256']
    checks=read('remaining-content-checks.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:assert row['exit_code']==0 and sha(R/row['log'])==row['log_sha256']
    sources=read('remaining-content-official-sources.json');assert len(sources['rows'])==18 and all(x['status']==200 for x in sources['rows'])
    pair=[next(x for x in all_cards if x['deck']==deck and x['number']==number) for deck,number in [('dp600-warehouse-tsql',22),('dp600-performance-monitoring',16)]]
    write(E/'duplicate-review-proposals.json',dict(scope='One observed same-intent card pair;not exhaustive semantic deduplication',
        rows=[dict(keep=pair[0],proposed_archive=pair[1],reason='Both test Query Insights views for Warehouse query history',
            approval_received=False,applied=False)],source_edits=0,ids_changed=0,fully_duplicate_free=False))
    library=['monitoring-capacity','kql-real-time-intelligence','exam-strategy-4-week-plan']
    assert len(set(prior['library']+library))==22
    helpers=['practice/KqlReview.cs','practice/check_kql_language.py','practice/check_prepare_nulls.py']
    reports=['remaining-content-review.md','remaining-card-review.md','remaining-card-notes.json','remaining-question-proposals.md']
    phase=dict(scope='Final source first-pass tranche;KQL parse/bind and Spark null cases only,not track acceptance',
        source_sha256=hashes,question_rows=questions,library=library,reviewed_cards=81,reviewed_questions=23,
        pending_question_proposals=18,proposed_stem_changes=1,validation=checks,source_edits=0,ids_changed=0,
        native_kusto_language_parser_verified=True,kql_source_cases_without_errors=12,kql_source_cases_with_errors=1,
        actual_kusto_query_engine_verified=False,actual_fabric_runtime_verified=False,actual_dax_engine_verified=False,
        local_spark_null_rate_verified=True,full_track_review_complete=False,seeded=False,deployed=False,
        source_cards_without_example=sum(not x['source_row'].get('example') for x in all_cards),
        runtime_helper_sha256={p:sha(R/p) for p in helpers},review_report_sha256={p:sha(R/p) for p in reports})
    write(E/'remaining-content-review-ledger.json',phase)
    total=copy.deepcopy(prior);total.update(library=list(dict.fromkeys(prior['library']+library)),reviewed_library=22,reviewed_cards=291,
        reviewed_questions=148,pending_question_proposal_count=87,pending_question_stem_change_count=16,
        source_card_question_id_audit='remaining-content-id-audit.json',all_existing_learn_library_cards_questions_first_pass_read=True,
        path_guides_review_complete=False,semantic_duplicates_audited=False,fully_duplicate_free=False)
    for key,name in [('card_review_receipts','remaining-card-review.json'),('question_review_receipts','remaining-content-review-ledger.json')]:
        total[key]=list(dict.fromkeys(total[key]+[name]))
    write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json';status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='all-existing-learn-library-cards-questions-first-pass-read-fixes-path-and-blueprint-pending',
        remaining_content_review=phase,cumulative_technical_review=total,full_track_review_complete=False)
    write(path,status)
    row=next(x for x in proposals if x['id_change_required'])
    (R/'remaining-id-map.md').write_text('# Một old→new đề xuất phần bank còn lại\n\nChưa áp dụng; cần duyệt trước đổi stem.\n\n| Câu | ID cũ | ID đề xuất |\n|---|---|---|\n'+
        f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |\n",encoding='utf-8')
    print(json.dumps(dict(first_pass_cards=291,first_pass_questions=148,first_pass_library=22,source_cards_without_example=phase['source_cards_without_example'],
        pending_proposals=87,pending_stems=16,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':main()
