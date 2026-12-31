"""Append a verified card phase to the current manifest; keep question receipts historical."""
from pathlib import Path
import argparse
import copy
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage');args=parser.parse_args()
    stage=args.stage;assert stage in ['b1','b2','b3','b4','b5','b6','optional']
    out=E/(stage+'-card-review');before=read(out/'before.json');review=read(out/'review.json');check=read(out/'check.json')
    assert check['passed'] and check['source_sha256']==review['source_sha256']
    assert all(sha(ROOT/n)==h for n,h in {**before['protected_sources'],**review['source_sha256']}.items())
    assert check['native_receipt_sha256']==sha(out/'native-references.json')
    assert all(c['exit_code']==0 and sha(ROOT/c['log'])==c['sha256'] for c in check['commands'])
    config=ROOT/(stage+'-card-review-config.json');assert sha(config)==review['config_sha256']
    report=ROOT/(stage+'-card-review.md');text=report.read_text(encoding='utf-8');marker='<!-- card-review-table -->'
    assert text.count(marker)==1,'Finalize a report template once'
    table=['| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |','|---|---|---|---|']
    table += [f"| {r['deck']} / {r['number']} | {r['front']} | {r['review_note']} | {', '.join(r['changed_fields'])} |" for r in review['rows']]
    report.write_text(text.replace(marker,'\n'.join(table)),encoding='utf-8')
    if before['prior_chain_kind']=='content':
        chain=copy.deepcopy(before['prior_chain'])
    else:
        chain=dict(baseline_kind='completed-question-first-pass',baseline_question_chain='question-review-chain.json',
            baseline_question_chain_sha256=sha(E/'question-review-chain.json'),
            baseline_question_audit_sha256=sha(E/'question-first-pass-audit.json'),
            phases=[],reviewed_cards={},question_first_pass_count=350,question_receipts_are_historical=True)
    assert stage not in [p['stage'] for p in chain['phases']]
    changes={n:dict(before=before['source_sha256'][n],after=h) for n,h in review['source_sha256'].items()}
    chain['source_sha256']={**before['source_sha256'],**review['source_sha256']}
    chain['phases'].append(dict(kind='card',stage=stage,check=str((out/'check.json').relative_to(ROOT)).replace('\\','/'),
        check_sha256=sha(out/'check.json'),report_sha256=sha(report),source_changes=changes))
    for deck,doc in before['before'].items():
        assert deck not in chain['reviewed_cards']
        chain['reviewed_cards'][deck]=len(doc['cards'])
    chain.update(reviewed_card_count=sum(chain['reviewed_cards'].values()),total_cards=324,
        remaining_cards=324-sum(chain['reviewed_cards'].values()),card_id_changes=0,question_id_changes=0,
        fully_duplicate_free=False,full_track_review_complete=False,seeded=False,deployed=False)
    (E/'content-review-chain.json').write_text(json.dumps(chain,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    status_path=ROOT/'lecture-review-validation.json';status=read(status_path)
    status['current_content_review_chain']=dict(evidence='practice/runtime-evidence/content-review-chain.json',
        reviewed_cards=chain['reviewed_card_count'],total_cards=324,remaining_cards=chain['remaining_cards'],
        question_first_pass_count=350,card_id_changes=0,question_id_changes=0,fully_duplicate_free=False)
    status['full_track_review_complete']=False
    status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'phase-bindings.json').write_text(json.dumps(dict(passed=True,report_sha256=sha(report),
        content_chain_sha256=sha(E/'content-review-chain.json'),check_sha256=sha(out/'check.json'),
        native_sha256=sha(out/'native-references.json'),config_sha256=sha(config),recorder_sha256=sha(Path(__file__)),
        reviewed_cards=chain['reviewed_card_count'],remaining_cards=chain['remaining_cards'],seeded=False,deployed=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed_cards=chain['reviewed_card_count'],remaining_cards=chain['remaining_cards'],source_files=88)))


if __name__=='__main__':main()
