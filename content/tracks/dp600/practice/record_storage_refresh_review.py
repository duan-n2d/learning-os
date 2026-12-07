"""Bind unapplied review notes to source rows and merge coverage without modifying seed content."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    previous = read('technical-lecture-review-ledger.json')
    # Allow rerunning this phase, never silently regress an advanced cumulative ledger.
    assert previous['reviewed_lessons'] in [5, 6]
    assert previous['reviewed_questions'] in [62, 86]
    hashes = previous['source_sha256']
    for path, digest in hashes.items():
        assert sha(R / path) == digest, path
    initial = read('initial-inventory.json')
    audit_rows = []
    for item in initial['source_files']:
        path = item['path']
        if not path.startswith(('decks/', 'questions/')):
            continue
        before = yaml.safe_load(item['text'])
        after = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        assert before == after, path
        kind = 'cards' if path.startswith('decks/') else 'questions'
        if kind == 'cards':
            old = [identity(before['id'], row['front'].strip()) for row in before[kind]]
            new = [identity(after['id'], row['front'].strip()) for row in after[kind]]
        else:
            old = [identity('dp600', before['domain'], row['stem'].strip()) for row in before[kind]]
            new = [identity('dp600', after['domain'], row['stem'].strip()) for row in after[kind]]
        assert old == new
        audit_rows.append(dict(path=path, kind=kind, before=old, after=new, source_content_unchanged=True))
    cards_compared = sum(len(row['before']) for row in audit_rows if row['kind'] == 'cards')
    questions_compared = sum(len(row['before']) for row in audit_rows if row['kind'] == 'questions')
    assert (cards_compared, questions_compared) == (291, 148)
    write(E / 'storage-refresh-id-audit.json', dict(passed=True, baseline='initial-inventory.json',
        cards_compared=cards_compared, questions_compared=questions_compared,
        card_id_changes=0, question_id_changes=0, source_card_question_changes=0, rows=audit_rows))

    delta, native = read('delta-compaction-check.json'), read('refresh-reference-check.json')
    for proof in [delta, native]:
        assert proof['passed'] and proof['fixture_directory_removed']
        assert proof['source_edits'] == proof['ids_changed'] == proof['project_database_writes'] == 0
        assert not proof['seeded'] and not proof['deployed']
        for path, digest in proof['source_sha256'].items():
            assert hashes[path] == digest
    c = delta['compaction']
    assert [c['active_files_before'],c['active_files_after'],c['rows_before'],c['rows_after'],c['amount_before'],c['amount_after']] == [12,1,12,12,78,78]
    assert delta['snapshot']['pinned_before_refresh'] == [12,78]
    assert delta['snapshot']['after_update_incremental'] == [13,91]
    assert delta['vacuum']['old_version_referenced_removed_files']
    assert delta['vacuum']['current_snapshot_readable'] and delta['vacuum']['files_removed'] == 12
    assert delta['vacuum']['private_generated_fixture_only'] and not delta['vacuum']['production_recommendation']
    assert not delta['vorder_tested'] and not delta['fabric_fallback_tested']
    assert delta['cross_table']['mixed'] == dict(orders=150, lines=100)
    assert delta['cross_table']['aligned'] == dict(orders=150, lines=150)
    assert native['case_count'] == 11 and all(row['Passed'] for row in native['cases'])
    assert native['exit_code'] == 0 and not native['power_bi_service_refresh_tested'] and not native['dax_engine_tested']
    assert sha(R / native['raw_output']) == native['raw_output_sha256']
    assert sha(R / 'practice/refresh-window-cases.pq') == native['query_sha256']
    setup = read('pqtest-setup.json')
    assert setup['authenticode_status'] == 'Valid' and 'Microsoft Corporation' in setup['authenticode_signer']
    assert native['executable_sha256'] == setup['executable_sha256'] == sha(Path(setup['executable']))
    assert not native['external_data_sources_used'] and not native['user_credential_store_used']
    sources = read('storage-refresh-official-sources.json')
    assert len(sources['rows']) == 14 and all(row['status'] == 200 for row in sources['rows'])
    checks = read('storage-refresh-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']

    text = (R / 'storage-refresh-card-review.md').read_text(encoding='utf-8')
    blocks = re.split(r'\n## (dp600-lakehouse-delta|dp600-performance-monitoring)[^\n]*\n', text)
    cards = []
    for i in range(1,len(blocks),2):
        deck_name, body = blocks[i:i+2]
        path = 'decks/' + deck_name + '.yaml'
        doc = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        notes = {}
        for line in body.splitlines():
            match = re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$', line)
            if match:
                notes[int(match[1])] = (match[2].strip(), match[3].strip())
        assert len(notes) == len(doc['cards'])
        for number, row in enumerate(doc['cards'],1):
            front, note = notes[number]
            assert row['front'] == front, (deck_name,number,front)
            cards.append(dict(deck=deck_name, number=number, id=identity(doc['id'],front.strip()),
                source_row=row, review_note=note, changed=False, accepted_complete=False))
    assert len(cards) == 52
    old_cards = read('foundation-ingestion-card-review.json')['rows'] + read('modeling-context-card-review.json')['rows']
    assert len({row['id'] for row in old_cards + cards}) == 159
    write(E / 'storage-refresh-card-review.json',dict(reviewed=52,rows=cards,
        source_sha256={p:hashes[p] for p in ['decks/dp600-lakehouse-delta.yaml','decks/dp600-performance-monitoring.yaml']},
        source_edits=0,ids_changed=0,accepted_complete=False))

    questions=[]
    selections={'semantic-1':[1,2,3,4,5,18,19,20,21,22,23,24,25,26,27,28,29],'semantic-2':list(range(1,8))}
    for name,numbers in selections.items():
        path='questions/'+name+'.yaml'
        doc=yaml.safe_load((R/path).read_text(encoding='utf-8'))
        for number in numbers:
            row=doc['questions'][number-1]
            questions.append(dict(file=name,number=number,path=path,file_domain=doc['domain'],
                id=identity('dp600',doc['domain'],row['stem'].strip()),source_row=row,
                review_report='storage-refresh-review.md',changed=False,accepted_complete=False))
    assert len(questions)==24
    old_questions=read('foundation-ingestion-review-ledger.json')['question_rows']+read('modeling-context-review-ledger.json')['question_rows']
    assert len({row['id'] for row in old_questions+questions})==86
    text=(R/'storage-refresh-question-proposals.md').read_text(encoding='utf-8')
    blocks=re.split(r'\n## (semantic-1|semantic-2) Q(\d+)\n',text)
    proposals=[]
    for i in range(1,len(blocks),3):
        name,number,body=blocks[i],int(blocks[i+1]),blocks[i+2]
        row=next(q for q in questions if q['file']==name and q['number']==number)
        old=row['source_row']; proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',body)[1]
        match=re.search(r'- Stem đề xuất: “([^”]+)”',body)
        if match:proposed['stem']=match[1]
        assert all(old[k]==proposed[k] for k in old if k not in ['stem','explanation'])
        proposals.append(dict(file=name,number=number,old_id=row['id'],
            proposed_id=identity('dp600',row['file_domain'],proposed['stem'].strip()),old=old,proposed=proposed,
            changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=old['stem']!=proposed['stem'],
            approval_received=False,applied=False))
    assert len(proposals)==18 and sum(row['id_change_required'] for row in proposals)==4
    old_proposals=read('foundation-ingestion-question-proposals.json')['rows']+read('modeling-context-question-proposals.json')['rows']
    assert len({row['old_id'] for row in old_proposals+proposals})==45
    assert sum(row['id_change_required'] for row in old_proposals+proposals)==9
    write(E/'storage-refresh-question-proposals.json',dict(rows=proposals,source_sha256={q['path']:hashes[q['path']] for q in questions},
        source_edits=0,ids_changed=0,seeded=False,deployed=False))

    library=['semantic-storage-modes-direct-lake','incremental-refresh-aggregations','performance-tuning','calculation-groups']
    doc=yaml.safe_load((R/'learn/direct-lake-fallback.yaml').read_text(encoding='utf-8'))
    lesson=dict(slug='direct-lake-fallback',source_sha256=hashes['learn/direct-lake-fallback.yaml'],steps=len(doc['steps']),
        checks=len(doc['check']),review_report='storage-refresh-review.md',accepted_complete=False)
    assert (lesson['steps'],lesson['checks'])==(7,3)
    all_learn=[row for row in previous['rows'] if row['slug']!=lesson['slug']]+[lesson]
    all_library=list(dict.fromkeys(previous['library']+library))
    assert len(all_learn)==6 and sum(row['steps'] for row in all_learn)==42 and len(all_library)==14
    helpers=['practice/check_delta_compaction.py','practice/check_refresh_reference.py','practice/refresh-window-cases.pq']
    reports=['storage-refresh-review.md','storage-refresh-card-review.md','storage-refresh-question-proposals.md']
    phase=dict(scope='Source first-pass review with actual local Delta and native M checks;no Fabric/DAX acceptance',
        source_sha256=hashes,learn_rows=[lesson],library=library,question_rows=questions,reviewed_cards=52,reviewed_questions=24,
        pending_question_proposals=18,proposed_stem_changes=4,delta_runtime_receipt='delta-compaction-check.json',
        native_m_runtime_receipt='refresh-reference-check.json',native_m_cases=11,validation=checks,
        source_edits=0,ids_changed=0,actual_fabric_runtime_verified=False,actual_dax_engine_verified=False,
        full_track_review_complete=False,seeded=False,deployed=False,
        runtime_helper_sha256={p:sha(R/p) for p in helpers},review_report_sha256={p:sha(R/p) for p in reports})
    write(E/'storage-refresh-review-ledger.json',phase)
    total=copy.deepcopy(previous)
    total.update(rows=all_learn,reviewed_lessons=6,reviewed_steps=42,reviewed_checks=18,
        library=all_library,reviewed_library=14,reviewed_cards=159,reviewed_questions=86,
        pending_question_proposal_count=45,pending_question_stem_change_count=9,
        source_card_question_id_audit='storage-refresh-id-audit.json')
    for key,name in [('card_review_receipts','storage-refresh-card-review.json'),('question_review_receipts','storage-refresh-review-ledger.json')]:
        total[key]=list(dict.fromkeys(total[key]+[name]))
    write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json'
    status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='six-lessons-first-pass-reviewed-local-delta-and-native-m-verified-fixes-and-blueprint-pending',
        storage_refresh_review=dict(learn=1,steps=7,lesson_checks=3,library=4,cards=52,questions=24,
            native_delta_verified=True,native_m_cases=11,actual_fabric_runtime_verified=False,actual_dax_engine_verified=False,
            new_question_proposals=18,new_proposed_stem_changes=4,validation=checks,source_changed=False,ids_changed=0),
        cumulative_technical_review=total,full_track_review_complete=False)
    write(path,status)
    lines=['# Bốn old→new đề xuất lô storage/refresh','','Chưa áp dụng; cần duyệt trước đổi stem.','','| Câu | ID cũ | ID đề xuất |','|---|---|---|']
    for row in proposals:
        if row['id_change_required']:
            lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |")
    (R/'storage-refresh-id-map.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=6,reviewed_steps=42,reviewed_library=14,reviewed_cards=159,reviewed_questions=86,
        pending_proposals=45,pending_stems=9,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':
    main()
