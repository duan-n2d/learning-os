"""Read-only audit of versioned article revisions following the frozen first pass."""
from pathlib import Path
import hashlib
import json
from apply_card_stage_review import inventories

ROOT = Path(__file__).resolve().parents[1]
E = ROOT/'practice/runtime-evidence'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def verify():
    index = read(E/'teaching-review-chain.json')
    baseline = read(E/'content-review-chain.json')
    assert index['baseline_sha256'] == sha(E/'content-review-chain.json')
    current = dict(baseline['source_sha256'])
    changed = set()
    previous_receipt = None
    phases = []
    for entry in index['phases']:
        receipt_path = E/entry['receipt']
        assert receipt_path.parent.parent == E and receipt_path.name == 'transition.json'
        assert sha(receipt_path) == entry['receipt_sha256']
        receipt = read(receipt_path)
        folder = receipt_path.parent
        before = read(folder/'before.json')
        assert receipt['passed'] and receipt['before_snapshot_sha256'] == sha(folder/'before.json')
        assert before['source_sha256'] == current
        if previous_receipt is None:
            assert receipt['parent_chain_sha256'] == index['baseline_sha256']
            for name,digest in before['historical_receipt_sha256'].items():
                assert sha(E/name) == digest
        else:
            assert E/before['parent_receipt'] == previous_receipt
            assert before['parent_receipt_sha256'] == sha(previous_receipt)
        changes = receipt['source_changes']
        assert changes and set(changes) == set(before['before_copies'])
        for name,change in changes.items():
            assert name.startswith('library/') and name.endswith('.md')
            assert current[name] == change['before'] != change['after']
            assert sha(folder/before['before_copies'][name]) == change['before']
            current[name] = change['after']
            changed.add(name)
        assert receipt['source_sha256'] == current
        assert receipt['card_ID_changes'] == receipt['question_ID_changes'] == receipt['article_ID_changes'] == 0
        for name,digest in receipt['evidence_sha256'].items():
            assert sha(folder/name) == digest
        for name,digest in receipt.get('pending_draft_bindings',{}).items():
            assert sha(ROOT/name) == digest
        for name,digest in receipt.get('additional_helper_sha256',{}).items():
            assert Path(name).name == name
            assert sha(ROOT/'practice'/name) == digest
        for name,digest in receipt.get('additional_repo_file_sha256',{}).items():
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            assert sha(ROOT.parents[2]/name) == digest
        native,render = read(folder/'native.json'),read(folder/'render.json')
        for proof,helper in [(native,entry['native_helper']),(render,entry['render_helper'])]:
            assert proof['passed'] and proof['helper_sha256'] == sha(ROOT/'practice'/helper)
            assert proof['source_sha256'] == {name:current[name] for name in changes}
        assert len(native['python_blocks']) == entry['python_blocks']
        assert len(render['cases']) == entry['article_presentations'] and not render['page_errors']
        assert render['all_api_requests_intercepted'] and render['real_database_writes'] == render['real_ai_requests'] == 0
        for name,digest in render['ui_sha256'].items():
            assert sha(ROOT.parents[2]/name) == digest
        for name,digest in render['screenshots_sha256'].items():
            assert sha(folder/name) == digest
        assert read(folder/'commands.json') == dict(validate=0,content_check=0)
        assert read(folder/'node-ids.json') == dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
        assert not receipt['seeded'] and not receipt['deployed']
        previous_receipt = receipt_path
        phases.append(dict(receipt=entry['receipt'],changed_articles=len(changes),python_blocks=entry['python_blocks'],article_presentations=entry['article_presentations']))
    actual = {'track.yaml','path.yaml'}
    for folder in ['decks','questions','library','learn']:
        actual.update(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/folder).iterdir() if p.suffix in ['.yaml','.md'])
    assert actual == set(current) and len(current) == 88
    assert all(sha(ROOT/name) == digest for name,digest in current.items())
    cards,questions = inventories()
    original = read(E/'b1-card-review/before.json')
    assert cards == original['card_inventory'] and questions == original['question_ids']
    assert len(cards) == 324 and len(questions) == len(set(questions)) == 350
    return dict(passed=True,phases=phases,current_source_files=88,
                revised_articles_since_card_first_pass=len(changed),unchanged_source_files=88-len(changed),
                card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,
                current_source_sha256=current,historical_receipts_preserved=True,
                current_source_version='teaching-review-chain.json',
                full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)


if __name__ == '__main__':
    result = verify()
    print(json.dumps({k:v for k,v in result.items() if k != 'current_source_sha256'}))
