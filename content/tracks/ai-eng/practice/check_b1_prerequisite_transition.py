"""Audit a declared two-article transition without rewriting frozen review chains."""
from pathlib import Path
import argparse
import hashlib
import json
from apply_card_stage_review import inventories

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'practice/runtime-evidence'
OUT = E / 'b1-prerequisite-review'
TARGETS = {'library/python-data-contracts.md', 'library/http-api-failures.md'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def verify():
    before = read(OUT/'before.json')
    chain = read(E/'content-review-chain.json')
    assert chain['source_sha256'] == before['source_sha256']
    assert len(before['source_sha256']) == 88
    for name, digest in before['historical_receipt_sha256'].items():
        assert sha(E/name) == digest
    current = {name:sha(ROOT/name) for name in before['source_sha256']}
    changes = {name:dict(before=digest,after=current[name]) for name,digest in before['source_sha256'].items() if digest != current[name]}
    assert set(changes) == TARGETS
    for name, archived in before['before_copies'].items():
        assert sha(OUT/archived) == before['source_sha256'][name]
    native, render = read(OUT/'native.json'), read(OUT/'render.json')
    for doc, helper in [(native,'check_b1_prerequisite_examples.py'),(render,'check_b1_prerequisite_render.py')]:
        assert doc['passed'] and doc['helper_sha256'] == sha(ROOT/'practice'/helper)
        assert doc['source_sha256'] == {name:current[name] for name in TARGETS}
    assert len(native['python_blocks']) == 4 and len(native['real_loopback_fault_cases']) == 3
    assert len(render['cases']) == 12 and not render['page_errors']
    assert render['all_api_requests_intercepted'] and render['real_database_writes'] == render['real_ai_requests'] == 0
    for name,digest in render['ui_sha256'].items():
        assert sha(ROOT.parents[2]/name) == digest
    for name,digest in render['screenshots_sha256'].items():
        assert sha(OUT/name) == digest
    cards, questions = inventories()
    snapshot = read(E/'b1-card-review/before.json')
    assert cards == snapshot['card_inventory'] and questions == snapshot['question_ids']
    assert len(cards) == len({c['id'] for c in cards}) == 324
    assert len(questions) == len(set(questions)) == 350
    node = read(OUT/'node-ids.json')
    assert node == dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
    assert read(OUT/'commands.json') == dict(validate=0,content_check=0)
    # Source equality above protects complete decks and banks, not merely counts/IDs.
    # Bind pending drafts and their original receipts; do not mark them approved.
    pending = {}
    for batch, proof_name in [('01','replacement-drafts-01-v2.json'),('02','replacement-drafts-02.json'),
                              ('03','replacement-drafts-03-final.json'),('04','replacement-drafts-04.json')]:
        path = ROOT/f'question-replacement-drafts-{batch}.json'
        draft = read(path)
        assert draft['approval_received'] is False and draft['applied'] is False
        proof_path = E/'question-semantic-review'/proof_name
        proof = read(proof_path)
        assert proof['passed'] and not proof['applied']
        assert proof.get('draft_sha256',proof.get('drafts_sha256')) == sha(path)
        pending[str(path.relative_to(ROOT))] = sha(path)
        pending[str(proof_path.relative_to(ROOT))] = sha(proof_path)
    cross = E/'question-semantic-review/cross-bank-ledger-01.json'
    assert read(cross)['source_sha256'] == before['source_sha256'] and not read(cross)['applied']
    pending[str(cross.relative_to(ROOT))] = sha(cross)
    return dict(passed=True,kind='two-article-teaching-transition',parent_chain_sha256=sha(E/'content-review-chain.json'),
                before_snapshot_sha256=sha(OUT/'before.json'),source_sha256=current,source_changes=changes,
                untouched_teaching_files=86,card_ID_changes=0,question_ID_changes=0,
                current_cards=324,current_questions=350,article_ID_changes=0,
                article_identity_basis='Unchanged track and relative filename/slug; no article added or removed.',
                historical_receipts_preserved=before['historical_receipt_sha256'],pending_draft_bindings=pending,
                evidence_sha256={n:sha(OUT/n) for n in ['native.json','render.json','node-ids.json','commands.json','validate.log','content-check.log']},
                helper_sha256=sha(Path(__file__)),python_blocks_executed=4,real_loopback_fault_cases=3,
                article_presentations=12,source_version_of_old_whole_track_guards='historical; not rerun or rewritten',
                first_three_draft_prerequisite_topics_taught=True,
                checkpoint_question_replacements_applied=False,full_track_review_complete=False,
                fully_duplicate_free=False,seeded=False,deployed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT/'transition.json'
    if args.record:
        assert not target.exists(), 'Keep the previous transition receipt'
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        assert read(target) == result
    print(json.dumps({k:result[k] for k in ['passed','untouched_teaching_files','card_ID_changes',
        'question_ID_changes','python_blocks_executed','real_loopback_fault_cases','article_presentations',
        'seeded','deployed']}))
