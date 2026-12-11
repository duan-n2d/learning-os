"""Bind authored question-pair judgments to current YAML without changing study files."""
from pathlib import Path
import argparse
import hashlib
import json
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'
ORDER = ['foundation', 'llm', 'rag', 'sql', 'safety', 'agents', 'llmops', 'graph']

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def question_id(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def derive():
    chain_path = ROOT / 'practice/runtime-evidence/content-review-chain.json'
    chain = read(chain_path)
    assert all(sha(ROOT / name) == digest for name, digest in chain['source_sha256'].items())
    authored_path = ROOT / 'question-semantic-decisions-01.json'
    authored = read(authored_path)
    assert [row['number'] for row in authored['rows']] == list(range(1, 30))
    questions = {}
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc.get('domain', path.stem)
        for number, question in enumerate(doc['questions'], 1):
            key = question_id(domain, question['stem'])
            assert key not in questions
            questions[key] = dict(id=key, bank=path.stem, number=number, id_domain=domain,
                question=question)
    assert len(questions) == 350
    # Match the unchanged ID anchor and every current question to the historical first pass.
    question_chain = read(ROOT / 'practice/runtime-evidence/question-review-chain.json')
    for name, digest in chain['source_sha256'].items():
        if name.startswith('questions/'):
            assert question_chain['source_sha256'][name] == digest
    rows = []
    bindings = {}
    for phase in ORDER:
        path = ROOT / f'practice/runtime-evidence/{phase}-question-review/semantic-candidates.json'
        bindings[str(path.relative_to(ROOT)).replace('\\', '/')] = sha(path)
        for candidate in read(path)['rows']:
            decision = authored['rows'][len(rows)]
            assert decision['verdict'] == 'replace-candidate'
            keep = questions[candidate['keep']['id']]
            replace = questions[candidate['candidate_replace']['id']]
            for side, current in [('keep', keep), ('candidate_replace', replace)]:
                assert candidate[side]['stem'] == current['question']['stem']
                if 'number' in candidate[side]:
                    assert candidate[side]['number'] == current['number']
            assert keep['id'] != replace['id']
            assert len(decision['why']) > 60 and len(decision['shared_test_case']) > 60
            rows.append(dict(number=decision['number'], keep=keep, candidate_replace=replace,
                verdict=decision['verdict'], why=decision['why'], shared_test_case=decision['shared_test_case'],
                replacement_objective=decision['replacement_objective'], replacement_question_written=False,
                new_id=None, approval_received=False, applied=False))
    keys = {'|'.join(sorted([row['keep']['id'], row['candidate_replace']['id']])) for row in rows}
    assert len(keys) == len(rows) == 29
    return dict(scope='Manual review of previously recorded 29 candidate pairs only; cross-bank/full-bank duplicate acceptance incomplete.',
        source_sha256=chain['source_sha256'], content_chain_sha256=sha(chain_path),
        question_chain_sha256=sha(ROOT / 'practice/runtime-evidence/question-review-chain.json'),
        authored_sha256=sha(authored_path), helper_sha256=sha(Path(__file__)),
        prior_candidate_sha256=bindings, questions=list(questions.values()), pair_rows=rows,
        question_count=350, candidate_pairs_reviewed=29, proposed_replacement_questions=29,
        questions_in_pairs=len({row[side]['id'] for row in rows for side in ['keep', 'candidate_replace']}),
        replacement_questions_written=0, id_changes=0, study_file_changes=0,
        fully_duplicate_free=False, cross_bank_semantic_audit_complete=False,
        approval_received=False, applied=False, seeded=False, deployed=False)

def markdown(doc):
    def cell(text):
        return str(text).replace('|', '\\|').replace('\n', '<br>')
    lines = ['# Đối chiếu ngữ nghĩa 29 cặp câu hỏi đã được ghi nhận', '',
        'Đã đọc đầy đủ stem, lựa chọn, đáp án và lời giải của 29 cặp ứng viên cũ, gồm 58 câu hiện hành.',
        'Đề xuất giữ câu tham chiếu và thay một câu mỗi cặp vì cùng quyết định được kiểm, không chỉ cùng keyword.',
        'Đây là proposal chưa duyệt, chưa thay YAML hoặc ID. Chưa rà xong ngữ nghĩa xuyên toàn bộ 350 câu.', '',
        'Mỗi hàng dưới đây có tình huống dùng cùng kiến thức để giải cả hai câu. Hướng thay là mục tiêu dự thảo,',
        'chưa phải câu hoàn chỉnh hoặc bằng chứng độ khó đã được hiệu chỉnh. Cần đối chiếu bài đã dạy, viết đủ đề/lựa chọn/',
        'oracle/lời giải, rà với toàn bank, kiểm thực hành và đưa old→new trước khi xin duyệt. Không xin duyệt chỉ từ bảng hướng này.', '',
        '| # | Giữ câu / ID | Câu đề xuất thay / ID | Vì sao cùng quyết định | Ca chung | Mục tiêu thay dự thảo |',
        '|---:|---|---|---|---|---|']
    for row in doc['pair_rows']:
        keep, replace = row['keep'], row['candidate_replace']
        values = [row['number'], f"{keep['bank']} Q{keep['number']}<br>`{keep['id']}`", 
            f"{replace['bank']} Q{replace['number']}<br>`{replace['id']}`", row['why'], row['shared_test_case'], row['replacement_objective']]
        lines.append('| ' + ' | '.join(cell(value) for value in values) + ' |')
    lines += ['', '## Giới hạn và bằng chứng', '',
        '- Snapshot giữ đủ nội dung 350 câu và file-domain dùng tính ID; `agents.yaml` dùng anchor `agents-mcp`, không phải tên file `agents`.',
        '- 29 là số cặp đã ghi từ các lô trước, không phải số trùng cuối cùng. Các nhóm mới xuyên bank có thể làm các cặp nối thành component lớn hơn; chưa cộng số câu cần thay theo suy đoán.',
        '- 29 mục tiêu thay chưa phải 29 stem/ID mới. Chưa có quyền coi các câu thay này đã được duyệt; không xóa câu để đủ số hoặc đổi ví dụ bề mặt.',
        '- Mục tiêu CSV/HTML output, notification MCP và RDF blank-node scope cần xác nhận prerequisite và nguồn/phiên bản trước khi viết câu. Chưa coi chúng sẵn sàng đưa vào bài test.',
        '- [Snapshot và quyết định](practice/runtime-evidence/question-semantic-review/ledger-01.json) nối hash tới 88 nguồn hiện hành và tám file ứng viên cũ; snapshot câu hỏi/lịch sử cũ không ghi đè.',
        '- `python content/tracks/ai-eng/practice/record_question_semantic_review.py --check` kiểm nguồn, ID, nội dung và proposal chưa áp dụng.',
        '- Full-track-review-complete và fully-duplicate-free vẫn false. Không seed/deploy lượt review này.', '']
    return '\n'.join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    doc = derive()
    target = OUT / 'ledger-01.json'
    report = ROOT / 'question-semantic-review-01.md'
    if args.check:
        assert read(target) == doc
        assert report.read_text(encoding='utf-8') == markdown(doc)
    else:
        assert not target.exists() and not report.exists(), 'Preserve earlier evidence'
        OUT.mkdir(exist_ok=True)
        target.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        report.write_text(markdown(doc), encoding='utf-8')
    print(json.dumps({key: doc[key] for key in ['candidate_pairs_reviewed', 'questions_in_pairs',
        'proposed_replacement_questions', 'replacement_questions_written', 'id_changes', 'study_file_changes', 'applied']}))

if __name__ == '__main__':
    main()
