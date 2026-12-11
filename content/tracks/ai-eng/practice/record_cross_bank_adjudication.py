"""Bind manual cross-bank judgments to a fixed current/projected question snapshot."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def alias(row):
    return f"{row['bank']}#{row['number']}"

def derive():
    index_path = OUT / 'skill-index.json'
    index = read(index_path)
    authored_path = ROOT / 'question-cross-bank-decisions-01.json'
    authored = read(authored_path)
    assert [group['number'] for group in authored['groups']] == list(range(1, 37))
    assert all(sha(ROOT / name) == digest for name, digest in index['source_sha256'].items())
    assert index['authored_sha256'] == sha(ROOT / 'question-skill-map.json')
    for name, digest in index['draft_sha256'].items():
        assert sha(ROOT / name) == digest
    current = {alias(row): row for row in index['rows']}
    previous_draft_targets = {row['current_id'] for row in index['rows'] if row['planned_replacement']}
    assert len(previous_draft_targets) == 29
    groups = []
    pairs = []
    replacement_targets = {}
    scope_targets = {}
    components = []
    for candidate, decision in zip(index['projected_groups'], authored['groups']):
        assert candidate['number'] == decision['number']
        assert decision['mode'] in ['duplicate', 'distinct', 'mixed']
        assert len(decision['why']) > 60 and len(decision['case']) > 60
        members = [current[alias(row)] for row in candidate['members']]
        assert all(not row['planned_replacement'] for row in members), 'Never silently replace one of the existing drafts again'
        aliases = {alias(row) for row in members}
        if decision['mode'] == 'duplicate':
            assert decision['keep'] in aliases
            duplicate_sets = [dict(keep=decision['keep'], replace=sorted(aliases - {decision['keep']}))]
            scope = set()
        elif decision['mode'] == 'distinct':
            duplicate_sets = []
            scope = set()
        else:
            duplicate_sets = decision['duplicate_sets']
            scope = set(decision['scope_revisions'])
            assert scope <= aliases
        used = set()
        component_for = {}
        for component in duplicate_sets:
            keys = {component['keep'], *component['replace']}
            assert len(keys) == 1 + len(component['replace']) and len(keys) > 1
            assert keys <= aliases and not keys & used and not keys & scope
            used |= keys
            for key in keys:
                component_for[key] = component['keep']
            keep = current[component['keep']]
            replace = [current[key] for key in component['replace']]
            components.append(dict(group=candidate['number'], keep=dict(bank=keep['bank'], number=keep['number'], id=keep['current_id']),
                replace=[dict(bank=row['bank'], number=row['number'], id=row['current_id']) for row in replace],
                approval_received=False, applied=False))
            for row in replace:
                assert row['current_id'] not in replacement_targets
                replacement_targets[row['current_id']] = dict(bank=row['bank'], number=row['number'], id=row['current_id'],
                    group=candidate['number'], keep_id=keep['current_id'], proposed_replacement_written=False,
                    proposed_new_id=None, approval_received=False, applied=False)
        for key in scope:
            row = current[key]
            assert row['current_id'] not in scope_targets
            scope_targets[row['current_id']] = dict(bank=row['bank'], number=row['number'], id=row['current_id'],
                group=candidate['number'], scope_revision_written=False, proposed_new_id=None,
                approval_received=False, applied=False)
        for left, right in combinations(members, 2):
            a, b = alias(left), alias(right)
            same_component = a in component_for and component_for.get(a) == component_for.get(b)
            verdict = 'duplicate' if same_component else 'revise-assessment' if a in scope or b in scope else 'distinct'
            pairs.append(dict(group=candidate['number'], kernel=candidate['kernel'],
                pair_key='|'.join(sorted([left['current_id'], right['current_id']])),
                left=dict(bank=left['bank'], number=left['number'], id=left['current_id'], question=left['projected_question']),
                right=dict(bank=right['bank'], number=right['number'], id=right['current_id'], question=right['projected_question']),
                verdict=verdict, why=decision['why'], case=decision['case'], applied=False))
        groups.append(dict(number=candidate['number'], kernel=candidate['kernel'], members=sorted(aliases),
            mode=decision['mode'], duplicate_sets=duplicate_sets, scope_revisions=sorted(scope),
            why=decision['why'], case=decision['case'], applied=False))
    assert len(pairs) == len({row['pair_key'] for row in pairs}) == index['projected_candidate_pairs'] == 67
    assert set(replacement_targets).isdisjoint(scope_targets)
    assert (set(replacement_targets) | set(scope_targets)).isdisjoint(previous_draft_targets)
    counts = dict(Counter(row['verdict'] for row in pairs))
    total_targets = len(previous_draft_targets) + len(replacement_targets) + len(scope_targets)
    return dict(scope='Manual review of 36 authored-kernel groups/67 candidate pairs in a hypothetical projection. Not all 61,075 possible question pairs.',
        source_sha256=index['source_sha256'], index_sha256=sha(index_path), authored_sha256=sha(authored_path),
        helper_sha256=sha(Path(__file__)), group_rows=groups, pair_rows=pairs,
        duplicate_components=components, additional_duplicate_question_targets=list(replacement_targets.values()),
        additional_assessment_scope_targets=list(scope_targets.values()),
        reviewed_groups=36, reviewed_pairs=67, pair_verdicts=counts,
        additional_duplicate_targets=len(replacement_targets), additional_scope_targets=len(scope_targets),
        previous_full_drafts=29, total_current_question_targets_including_prior_drafts=total_targets,
        pending_factual_stems_counted_here=False, current_questions=350,
        all_possible_question_pairs=350 * 349 // 2,
        source_files_verified=88, current_question_id_changes=0, study_file_changes=0,
        projection_applied=False, approval_received=False, applied=False,
        cross_bank_semantic_audit_complete=False, fully_duplicate_free=False,
        seeded=False, deployed=False)

def markdown(doc):
    def cell(value):
        return str(value).replace('|', '\\|').replace('\n', '<br>')
    lines = ['# Review xuyên bank: 36 nhóm kỹ năng, 67 cặp ứng viên', '',
        'Đã đọc stem, lựa chọn, đáp án và lời giải của mọi thành viên trong36 nhóm bằng snapshot hiện hành.',
        'Bối cảnh là phép chiếu giả định đã thay29 câu bằng các bản nháp; nguồn thật chưa áp dụng bất kỳ đề nào.',
        'Việc gom nhãn kỹ năng chỉ tìm ứng viên, không tự làm oracle kết luận trùng hoặc hết trùng.', '',
        f"Kết quả67 cặp: {doc['pair_verdicts'].get('duplicate', 0)} cùng quyết định được kiểm, "
        f"{doc['pair_verdicts'].get('distinct', 0)} khác mục tiêu, "
        f"{doc['pair_verdicts'].get('revise-assessment', 0)} cần làm rõ phép đánh giá.",
        f"Đề xuất xử lý thêm{doc['additional_duplicate_targets']} câu trùng và "
        f"{doc['additional_scope_targets']} câu cần sửa cách kiểm; chưa viết đề thay cho các mục mới này.",
        f"Tính theo tập ID riêng biệt, có{doc['total_current_question_targets_including_prior_drafts']} mục gồm29 bản nháp trước "
        'và các mục mới, chưa cộng bốn stem factual đang chờ riêng. Không phải số câu trùng cuối cùng toàn track.', '',
        '| Nhóm | Các câu | Kết luận và đề xuất | Lý do | Ca chung/ca phân biệt |',
        '|---:|---|---|---|---|']
    for row in doc['group_rows']:
        actions = []
        for component in row['duplicate_sets']:
            actions.append('Giữ ' + component['keep'] + '; đề xuất thay ' + ', '.join(component['replace']))
        if row['scope_revisions']:
            actions.append('Cần sửa phép đánh giá: ' + ', '.join(row['scope_revisions']))
        if not actions:
            actions.append('Khác mục tiêu; giữ riêng')
        elif row['mode'] == 'mixed':
            actions.append('Các quan hệ còn lại phân xử riêng trong ledger')
        values = [row['number'], ', '.join(row['members']), '<br>'.join(actions), row['why'], row['case']]
        lines.append('| ' + ' | '.join(cell(value) for value in values) + ' |')
    lines += ['', '## Phạm vi còn mở', '',
        '- Có350 câu được gán kernel và hai snapshot current/projected; chưa phải mọi61.075 cặp đều đã được đọc ngữ nghĩa. Khác nhãn không chứng minh khác năng lực, và một câu có thể chứa nhiều mục tiêu.',
        '- Cần đối chiếu thêm các câu đa mục tiêu/khác kernel và29 nháp với bank, không chỉ36 nhóm bằng nhãn. Không khóa số mục cần sửa từ một phương pháp tìm ứng viên.',
        '- Giữ bài giảng/practice cho các delivery vector, nested errors, cache, quyền và các mốc bậc. Đề xuất thay câu lặp không có nghĩa bỏ coverage khái niệm hoặc tự giảm chuẩn safety.',
        '- Các hướng thay/sửa mới cần đề cụ thể, prerequisite, oracle và old→new trước duyệt. Không thêm filler chỉ để giữ350 câu, cũng không tự giảm blueprint/domain hoặc xóa câu.',
        '- [Index350 câu](practice/runtime-evidence/question-semantic-review/skill-index.json) giữ hash88 nguồn,29 draft và receipts; [ledger phân xử](practice/runtime-evidence/question-semantic-review/cross-bank-ledger-01.json) chứa đủ67 cặp nguyên văn/ID.',
        '- `python content/tracks/ai-eng/practice/index_question_skills.py --check` kiểm index; `python content/tracks/ai-eng/practice/record_cross_bank_adjudication.py --check` kiểm lại số đếm, nguồn và đề xuất chưa áp dụng.',
        '- Không đổi YAML/ID, không viết lênD1, không seed/deploy; cross-bank-semantic-audit-complete và fully-duplicate-free vẫn false.', '']
    return '\n'.join(lines)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = derive()
    target = OUT / 'cross-bank-ledger-01.json'
    report = ROOT / 'question-cross-bank-review-01.md'
    if args.check:
        assert read(target) == result
        assert report.read_text(encoding='utf-8') == markdown(result)
    else:
        assert not target.exists() and not report.exists(), 'Preserve earlier adjudication'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        report.write_text(markdown(result), encoding='utf-8')
    print(json.dumps({key: result[key] for key in ['reviewed_groups', 'reviewed_pairs', 'pair_verdicts',
        'additional_duplicate_targets', 'additional_scope_targets',
        'total_current_question_targets_including_prior_drafts', 'current_question_id_changes', 'applied']}))
