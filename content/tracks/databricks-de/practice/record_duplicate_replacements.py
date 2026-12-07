"""Build review-only replacement and supersession records, preserving teaching source."""
import copy
import json
from pathlib import Path

import yaml

from record_governance_review import ROOT, E, load, write, sha, identity


def main():
    base = load(E / 'path-review-ledger.json')
    for field in ['source_sha256', 'report_sha256', 'runtime_helper_sha256',
                  'spark_execution_receipts_sha256', 'path_execution_receipts_sha256']:
        for name, digest in base[field].items():
            assert sha(ROOT / name) == digest, name
    cases = load(ROOT / 'duplicate-replacement-cases.json')
    assert not cases['approval_received'] and not cases['applied']
    assert len(cases['rows']) == 16
    prior = load(E / 'effective-question-proposals.json')
    assert len(prior['rows']) == prior['pending'] == 84
    assert prior['pending_stem_changes'] == 2
    pairs = load(E / 'platform-semantic-duplicate-pairs.json')['rows']
    assert len(pairs) == 16
    pair_by_key = {(x['proposed_replace']['file'], x['proposed_replace']['number']): x for x in pairs}
    initial = load(E / 'initial-inventory.json')
    originals = {}
    audit = []
    for kind, collection in [('card', 'cards'), ('question', 'questions')]:
        for before in initial[collection]:
            doc = yaml.safe_load((ROOT / before['path']).read_text(encoding='utf-8'))
            row = doc[collection][before['row'] - 1]
            anchor = doc['id'] if kind == 'card' else doc.get('domain', Path(before['path']).stem)
            sid = identity(anchor, row['front'].strip()) if kind == 'card' else identity(
                'databricks-de', anchor, row['stem'].strip())
            assert before['id'] == sid
            audit.append(dict(kind=kind, path=before['path'], number=before['row'],
                              old_id=before['id'], current_id=sid))
            if kind == 'question':
                originals[(Path(before['path']).stem, before['row'])] = (sid, row, anchor)
    assert len(audit) == 342 and len(originals) == 131
    path_doc = yaml.safe_load((ROOT / 'path.yaml').read_text(encoding='utf-8'))
    path_ids = [l['id'] for c in path_doc['chapters'] for l in c['lessons']]
    assert path_ids == [slug for c in initial['chapters'] for slug in c['lessons']]
    native = load(E / 'duplicate-local-reference.json')
    assert native['passed'] and native['helper_sha256'] == sha(ROOT / 'practice/check_duplicate_references.py')
    assert native['mark_before_effect']['target_effects'] == 0
    assert native['same_database_atomic_protocol']['after_retry_and_replay'] == [1, 100]
    delta = load(E / 'delta-constraints.json')
    spark = load(E / 'spark-processing-reference.json')
    assert delta['passed'] and delta['null_check']['committed_version_unchanged']
    assert {'quantity': None} in delta['nullable_policy_rows']
    assert spark['passed'] and spark['safe_zero_based_get'] == ['a', None, None]
    assert spark['explode_counts']['explode_outer'] == 4
    proposals = []
    for case in cases['rows']:
        key = (case['file'], case['number'])
        pair = pair_by_key[key]
        sid, old, anchor = originals[key]
        assert pair['proposed_replace']['id'] == sid and pair['proposed_replace']['source_row'] == old
        assert old['type'] == 'single' and 0 <= case['answer'] < 4 and len(set(case['options'])) == 4
        proposed = copy.deepcopy(old)
        for field in ['stem', 'options', 'answer', 'explanation']:
            proposed[field] = case[field]
        new_id = identity('databricks-de', anchor, proposed['stem'].strip())
        assert new_id != sid and new_id not in {v[0] for v in originals.values()}
        for field in ['type', 'domain', 'difficulty']:
            assert proposed.get(field) == old.get(field)
        proposals.append(dict(
            file=key[0], number=key[1], file_domain_anchor=anchor, old_id=sid,
            proposed_id=new_id, old=old, proposed=proposed,
            changed_fields=[k for k in old if old[k] != proposed[k]],
            canonical=dict(file=pair['canonical']['file'], number=pair['canonical']['number'],
                           id=pair['canonical']['id'], stem=pair['canonical']['source_row']['stem']),
            distinct_skill=case['distinct_skill'], why_not_repeat=case['why_not_repeat'],
            verification_kind=case['verification_kind'], sources=case['sources'],
            id_change_required=True, approval_received=False, applied=False,
        ))
    assert {(p['file'], p['number']) for p in proposals} == set(pair_by_key)
    effective = {(p['file'], p['number']): p for p in prior['rows']}
    superseded = []
    for p in proposals:
        key = (p['file'], p['number'])
        if key in effective:
            superseded.append(dict(file=key[0], number=key[1], old_proposal=effective[key],
                                   replacement_proposed_id=p['proposed_id']))
        effective[key] = p
    rows = list(effective.values())
    stems = [p for p in rows if p['id_change_required']]
    assert len(superseded) == 5 and len(rows) == 95 and len(stems) == 18
    assert len({p['proposed_id'] for p in rows}) == 95
    assert len({p['proposed']['stem'] for p in rows}) == 95
    assert not {p['proposed_id'] for p in stems} & {v[0] for v in originals.values()}
    write(E / 'duplicate-replacement-proposals.json', dict(rows=proposals, pending=16,
          approval_received=False, applied=False, source_edits=0))
    write(E / 'post-dedup-effective-question-proposals.json', dict(
        rows=rows, pending=95, pending_stem_changes=18, superseded=superseded,
        baseline_registry='effective-question-proposals.json',
        baseline_registry_sha256=sha(E / 'effective-question-proposals.json'),
        applied=False, seeded=False, deployed=False))
    updated_pairs = copy.deepcopy(pairs)
    for pair in updated_pairs:
        key = (pair['proposed_replace']['file'], pair['proposed_replace']['number'])
        p = next(p for p in proposals if (p['file'], p['number']) == key)
        pair.update(replacement_stem_proposed=True, proposed_id=p['proposed_id'],
                    approval_received=False, applied=False)
    write(E / 'proposed-semantic-duplicate-decisions.json', dict(
        rows=updated_pairs, pairs_pending=16, applied=0, fully_duplicate_free=False))
    write(E / 'duplicate-id-audit.json', dict(passed=True, cards_compared=211,
        questions_compared=131, path_lessons_compared=19, source_files_compared=len(base['source_sha256']),
        card_id_changes=0, question_id_changes=0, path_id_changes=0, source_edits_this_batch=0,
        rows=audit, pending_stem_changes=18, proposed_ids_unique=True))
    lines = ['# Đề xuất thay 16 câu trùng quyết định', '',
        'Chưa áp dụng, chưa được duyệt. Đây là bản review để duyệt đổi ID; không phải blueprint hay nội dung đã nghiệm thu.', '',
        'Giữ type, domain hiệu lực và difficulty của từng câu. ID được tính bằng domain cấp file, kể cả khi domain của câu khác domain file.', '',
        '95 đề xuất hiệu lực trên 131 câu: 84 đề xuất trước + 16 bản thay thế − 5 bản cũ bị thay thế = 95; có 18 stem cần duyệt (2 trước + 16 mới). Các receipt trước được giữ nguyên.', '',
        '## Bảng quyết định', '',
        '| Thay câu | Giữ câu | ID cũ → mới (đề xuất) | Kỹ năng khác biệt |',
        '|---|---|---|---|']
    for p in proposals:
        c = p['canonical']
        lines.append(f"| {p['file']} Q{p['number']} | {c['file']} Q{c['number']} | `{p['old_id']}` → `{p['proposed_id']}` | {p['distinct_skill']} |")
    for p in proposals:
        lines += ['', f"## {p['file']} Q{p['number']}", '',
                  f"**Cũ:** {p['old']['stem']}", '', f"**Đề xuất:** {p['proposed']['stem']}", '']
        lines += [f"{i + 1}. {option}" for i, option in enumerate(p['proposed']['options'])]
        lines += ['', f"**Đáp án:** {p['proposed']['answer'] + 1}. {p['proposed']['explanation']}", '',
                  p['why_not_repeat'], '',
                  f"Giữ domain `{p['old'].get('domain', p['file_domain_anchor'])}`, difficulty {p['old']['difficulty']}; cách kiểm: `{p['verification_kind']}`.", '',
                  'Nguồn: ' + ', '.join(f'[Tài liệu {i+1}]({url})' for i, url in enumerate(p['sources'])) + '.']
    lines += ['', '## Bằng chứng và giới hạn', '',
        '- SQLite: flag commit trước effect làm replay bỏ sót và target có 0 effects; transaction cùng database rollback cả hai bảng, retry/replay chỉ giữ 1 effect.',
        '- DuckDB: CAST N/A báo lỗi; TRY_CAST trả NULL; rule tường minh chỉ nhận 12.5, loại N/A, -2 và NULL. Đây là policy của fixture, không áp cho mọi cột nullable.',
        '- Tái dùng receipt Delta NULL CHECK và Spark array đã chạy, không chạy lại hay gán chúng cho DBR. Hash receipt được gắn trong ledger mới.',
        '- Đã đọc đối chiếu stem của toàn bộ 131 câu để thiết kế kỹ năng khác; kiểm duy nhất stem/ID không chứng minh không trùng ý toàn bộ ngân hàng tương lai.',
        '- Các quy tắc dịch vụ được đối chiếu tài liệu chính thức. Chưa chạy managed Auto Loader, Lakeflow, Photon hoặc UC principal thật.',
        '- Nguồn dạy vẫn chứa 16 cặp trùng vì chưa được phép đổi ID. 24 đề xuất archive thẻ cũng chưa áp dụng; key-facts còn vấn đề kích thước deck cần blueprint.', '',
        '## Toàn bộ stem đang chờ duyệt', '', '| Câu | ID cũ | ID đề xuất |', '|---|---|---|']
    lines += [f"| {p['file']} Q{p['number']} | `{p['old_id']}` | `{p['proposed_id']}` |" for p in stems]
    (ROOT / 'duplicate-replacement-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    ledger = copy.deepcopy(base)
    ledger.update(scope='All existing source first-pass plus review-only concrete duplicate replacements; approval pending',
        pending_question_proposal_count=95, pending_question_stem_change_count=18,
        effective_question_proposal_registry='practice/runtime-evidence/post-dedup-effective-question-proposals.json',
        semantic_duplicate_pairs_pending=16, fully_duplicate_free=False, full_track_review_complete=False)
    receipt_names = ['duplicate-local-reference.json', 'duplicate-replacement-proposals.json',
                     'post-dedup-effective-question-proposals.json', 'proposed-semantic-duplicate-decisions.json',
                     'duplicate-id-audit.json', 'delta-constraints.json', 'spark-processing-reference.json']
    ledger['duplicate_review_receipts_sha256'] = {
        str((E / n).relative_to(ROOT)).replace('\\', '/'): sha(E / n) for n in receipt_names}
    for n in ['duplicate-replacement-cases.json', 'duplicate-replacement-review.md']:
        ledger['report_sha256'][n] = sha(ROOT / n)
    for n in ['check_duplicate_references.py', 'record_duplicate_replacements.py']:
        ledger['runtime_helper_sha256']['practice/' + n] = sha(ROOT / 'practice' / n)
    write(E / 'duplicate-review-ledger.json', ledger)
    write(E / 'technical-lecture-review-ledger.json', ledger)
    status = load(ROOT / 'lecture-review-validation.json')
    status.update(status='existing-source-first-pass-and-16-replacements-proposed-target-blueprint-and-approval-pending',
        latest_duplicate_review=dict(ledger='practice/runtime-evidence/duplicate-review-ledger.json',
                                    pending_question_proposals=95, pending_stem_changes=18,
                                    source_edits=0, applied=False), full_track_review_complete=False)
    write(ROOT / 'lecture-review-validation.json', status)
    marker = '<!-- current-duplicate-proposals -->'
    prefix = (marker + '\n\nHiện tại: **95 đề xuất câu hỏi hiệu lực, 18 stem chờ duyệt**, '
              'gồm 16 đề thay câu trùng. Xem [bảng chi tiết và old→new](duplicate-replacement-review.md). '
              'Chưa sửa YAML, ID hiện hành không đổi; chưa seed/deploy. Các số trong phần lịch sử bên dưới thuộc từng lô trước.\n\n')
    for name in ['question-review-decisions.md', 'review-progress.md']:
        p = ROOT / name
        text = p.read_text(encoding='utf-8')
        if marker not in text:
            p.write_text(prefix + text, encoding='utf-8')
    print(json.dumps(dict(passed=True, effective_proposals=95, pending_stems=18,
                          superseded=5, cards_ids_changed=0, question_ids_changed=0)))


if __name__ == '__main__':
    main()
