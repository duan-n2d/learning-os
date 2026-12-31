"""Index authored assessment kernels; equal keys are candidates, never duplicate verdicts."""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json

from check_question_replacement_catalog import verify as verify_catalog

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'
COUNTS = {'agents': 50, 'foundations': 50, 'graph': 30, 'llm-basics': 40,
    'llmops': 50, 'rag': 50, 'safety': 40, 'text-to-sql': 40}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def groups(rows, field):
    by_key = defaultdict(list)
    for row in rows:
        by_key[row[field]].append(row)
    output = []
    for kernel, members in sorted(by_key.items()):
        if len(members) < 2:
            continue
        output.append(dict(number=len(output) + 1, kernel=kernel,
            members=[dict(bank=row['bank'], number=row['number'], current_id=row['current_id'],
                projected_id=row['projected_id'], planned_replacement=row['planned_replacement']) for row in members],
            pair_count=len(members) * (len(members) - 1) // 2,
            cross_bank=len({row['bank'] for row in members}) > 1,
            manually_adjudicated=False))
    return output

def derive():
    catalog = verify_catalog()
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    authored_path = ROOT / 'question-skill-map.json'
    authored = read(authored_path)
    assert set(authored['banks']) == set(COUNTS)
    for bank, count in COUNTS.items():
        assert len(authored['banks'][bank]) == count, (bank, len(authored['banks'][bank]), count)
    assert set(map(int, authored['projected_replacement_kernels'])) == set(range(1, 30))
    drafts = {}
    draft_hashes = {}
    for batch in range(1, 5):
        path = ROOT / f'question-replacement-drafts-{batch:02d}.json'
        draft_hashes[path.name] = sha(path)
        for draft in read(path)['drafts']:
            assert draft['old_id'] not in drafts
            drafts[draft['old_id']] = draft
    assert len(drafts) == 29
    rows = []
    for original in ledger['questions']:
        bank, number, current_id = original['bank'], original['number'], original['id']
        kernel = authored['banks'][bank][number - 1]
        assert isinstance(kernel, str) and len(kernel) > 8
        draft = drafts.get(current_id)
        projected_kernel = authored['projected_replacement_kernels'][str(draft['semantic_pair'])] if draft else kernel
        projected_question = draft['question'] if draft else original['question']
        projected_id = qid(original['id_domain'], projected_question['stem'])
        rows.append(dict(bank=bank, number=number, current_id=current_id, projected_id=projected_id,
            current_kernel=kernel, projected_kernel=projected_kernel,
            current_question=original['question'], projected_question=projected_question,
            planned_replacement=bool(draft), applied=False))
    assert len(rows) == len({row['current_id'] for row in rows}) == len({row['projected_id'] for row in rows}) == 350
    current_groups = groups(rows, 'current_kernel')
    projected_groups = groups(rows, 'projected_kernel')
    return dict(scope='Authored skill/kernel index only. Equal labels surface candidates; different labels do not prove semantic independence.',
        source_sha256=ledger['source_sha256'], ledger_sha256=sha(ledger_path),
        authored_sha256=sha(authored_path), draft_sha256=draft_hashes,
        helper_sha256=sha(Path(__file__)), catalog_proof_sha256=catalog['proof_sha256'], rows=rows,
        current_groups=current_groups, projected_groups=projected_groups,
        questions_indexed=350, planned_replacements_in_projection=29,
        current_candidate_groups=len(current_groups), projected_candidate_groups=len(projected_groups),
        projected_candidate_pairs=sum(group['pair_count'] for group in projected_groups),
        current_question_id_changes=0, study_file_changes=0, proposals_applied=False,
        manual_adjudication_complete=False, fully_duplicate_free=False,
        cross_bank_semantic_audit_complete=False, seeded=False, deployed=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = derive()
    target = OUT / 'skill-index.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve earlier index snapshot'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in ['questions_indexed', 'current_candidate_groups',
        'projected_candidate_groups', 'projected_candidate_pairs', 'current_question_id_changes', 'proposals_applied']}))
    for group in result['projected_groups']:
        print(f"{group['number']:02d} | {group['kernel']} | " + ', '.join(f"{row['bank']} Q{row['number']}" for row in group['members']))
