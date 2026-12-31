"""Prove coverage of current card identities and frozen phase evidence, not semantic uniqueness."""
from pathlib import Path
from collections import Counter
import hashlib
import json
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    chain=read(E/'content-review-chain.json');audit=read(E/'content-review-current-audit.json')
    assert audit['passed'] and audit['content_chain_sha256']==sha(E/'content-review-chain.json')
    assert all(sha(ROOT/p)==h for p,h in chain['source_sha256'].items())
    cards,questions=inventories();current={r['id']:r for r in cards}
    assert len(current)==len(cards)==324 and len(set(questions))==350
    assert [p['stage'] for p in chain['phases']]==['b1','b2','b3','b4','b5','b6','optional']
    coverage=Counter();presentations=Counter();phases=[];lists=0
    helper_names={'optional':'check_optional_card_references.py'}
    for phase in chain['phases']:
        stage=phase['stage'];folder=E/(stage+'-card-review')
        before=read(folder/'before.json');review=read(folder/'review.json');check=read(folder/'check.json')
        native=read(folder/'native-references.json');final=read(folder/'final-bindings.json')
        assert before['card_inventory']==cards and before['question_ids']==questions
        assert check['passed'] and native['passed'] and final['passed']
        assert final['report_sha256']==phase['report_sha256']==sha(ROOT/(stage+'-card-review.md'))
        assert final['check_sha256']==phase['check_sha256']==sha(folder/'check.json')
        assert final['native_sha256']==sha(folder/'native-references.json')
        assert check['review_sha256']==sha(folder/'review.json')
        assert final['config_sha256']==review['config_sha256']==sha(ROOT/(stage+'-card-review-config.json'))
        if 'immutable_current_audit' not in final:
            # B1 predates named immutable-file fields. Its recovered files must still
            # match the original recorded hashes exactly; do not rewrite that receipt.
            assert stage=='b1' and 'immutable_content_chain' not in final
            frozen_audit='current-audit-at-phase.json';frozen_chain='content-chain-at-phase.json'
        else:
            frozen_audit=final['immutable_current_audit'];frozen_chain=final['immutable_content_chain']
        assert final['current_audit_sha256']==sha(folder/frozen_audit)
        assert final['content_chain_sha256']==sha(folder/frozen_chain)
        assert final['mobile_screenshot_visually_inspected'] is True
        assert any(sha(p)==final['mobile_screenshot_sha256'] for p in folder.glob('mobile-*.png'))
        assert native['helper_sha256']==sha(ROOT/'practice'/helper_names.get(stage,'check_'+stage+'_card_references.py'))
        assert native['source_sha256']==check['source_sha256']==review['source_sha256']
        selected={r['id'] for r in review['rows']}
        assert len(selected)==len(review['rows'])==check['reviewed_cards']
        for row in review['rows']:
            assert current[row['id']]['front']==row['front'] and current[row['id']]['deck']==row['deck']
            coverage[row['id']]+=1
            assert row['old']['front']==row['after']['front']
            assert {k:v for k,v in row['old'].items() if k not in ['back','example']}=={k:v for k,v in row['after'].items() if k not in ['back','example']}
            assert row['after']['back'].strip() and row['after']['example'].strip()
        for row in check['rows']:
            assert row['id'] in selected and row['mode'] in ['desktop','mobile','dark']
            assert row['source_meaning_example_match'] and not row['front_back_overflow']
            presentations[(row['id'],row['mode'])]+=1
        assert check['presentations']==3*len(selected) and check['faces_checked']==6*len(selected)
        assert all(cmd['exit_code']==0 and sha(ROOT/cmd['log'])==cmd['sha256'] for cmd in check['commands'])
        lists+=check['deck_list_presentations']
        phases.append(dict(stage=stage,cards=len(selected),presentations=check['presentations'],faces=check['faces_checked'],
            native_sha256=sha(folder/'native-references.json'),check_sha256=sha(folder/'check.json'),
            final_bindings_sha256=sha(folder/'final-bindings.json')))
    assert set(coverage)==set(current) and set(coverage.values())=={1}
    assert set(presentations)=={(key,mode) for key in current for mode in ['desktop','mobile','dark']}
    assert set(presentations.values())=={1}
    assert chain['reviewed_card_count']==324 and chain['remaining_cards']==0
    assert lists==30
    pending={}
    for relative in ['b3-card-review/pending-fronts.json','b3-card-review/semantic-candidates.json',
                     'b6-card-review/semantic-candidates.json','optional-card-review/pending-fronts.json']:
        doc=read(E/relative)
        assert all(not r['applied'] and not r['approval_received'] for r in doc['rows'])
        pending[relative]=dict(rows=len(doc['rows']),sha256=sha(E/relative))
    lifecycle=read(E/'optional-card-review/server-lifecycle.json')
    assert lifecycle['listening_after_stop'] is False and lifecycle['scoped_nodes_and_constraints_cleaned_before_stop']
    result=dict(passed=True,scope='First-pass coverage of the current 324-card curriculum only; not legacy migration or semantic acceptance.',
        current_card_identities=324,current_question_identities_unchanged=350,reviewed_exactly_once=324,
        decks=len({c['deck'] for c in cards}),phase_count=len(phases),phases=phases,
        actual_react_presentations=972,faces_checked=1944,deck_list_presentations=30,
        source_files=88,source_sha256=chain['source_sha256'],content_chain_sha256=sha(E/'content-review-chain.json'),
        current_audit_sha256=sha(E/'content-review-current-audit.json'),pending_current_review_artifacts=pending,
        legacy_23_card_migrations_resolved=False,fully_duplicate_free=False,full_track_review_complete=False,
        helper_sha256=sha(Path(__file__)),full_curriculum_seeded=False)
    (E/'card-first-pass-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,cards_reviewed_once=324,presentations=972,faces=1944,
        fully_duplicate_free=False,legacy_migrations_resolved=False,full_track_review_complete=False)))

if __name__=='__main__':main()
