"""Verify current sources through explicit card overlays on the frozen question review."""
from pathlib import Path
import hashlib
import json
import re
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    chain=read(E/'content-review-chain.json');baseline=read(E/'question-review-chain.json')
    assert sha(E/'question-review-chain.json')==chain['baseline_question_chain_sha256']
    assert sha(E/'question-first-pass-audit.json')==chain['baseline_question_audit_sha256']
    assert baseline['reviewed_questions']==350 and baseline['remaining_questions']==0
    current=dict(baseline['source_sha256']);faces=0;presentations=0
    cards,questions=inventories();reports=[]
    for phase in chain['phases']:
        folder=E/(phase['stage']+'-card-review')
        before=read(folder/'before.json');check=read(folder/'check.json')
        assert before['source_sha256']==current
        assert check['passed'] and sha(ROOT/phase['check'])==phase['check_sha256']
        assert check['review_sha256']==sha(folder/'review.json')
        assert check['native_receipt_sha256']==sha(folder/'native-references.json')
        assert before['card_inventory']==cards and before['question_ids']==questions
        assert check['card_id_changes']==check['question_id_changes']==0
        for name,change in phase['source_changes'].items():
            assert current[name]==change['before']
            assert check['source_sha256'][name]==change['after']
            current[name]=change['after']
        report=ROOT/(phase['stage']+'-card-review.md')
        assert sha(report)==phase['report_sha256']
        links=re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf-8'))
        assert all((ROOT/x).exists() for x in links if '://' not in x)
        assert not check['page_errors'] and check['faces_checked']==6*check['reviewed_cards']
        for name,h in check['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==h
        assert all(c['exit_code']==0 and sha(ROOT/c['log'])==c['sha256'] for c in check['commands'])
        faces+=check['faces_checked'];presentations+=check['presentations'];reports.append(str(report.relative_to(ROOT)))
    assert current==chain['source_sha256'] and len(current)==88
    assert all(sha(ROOT/name)==h for name,h in current.items())
    # All question-bank contents still match the frozen phase receipts. Card edits do not rewrite them.
    for phase in baseline['phases']:
        bank=phase['name'];batch={'foundations':'foundation','llm-basics':'llm','text-to-sql':'sql'}.get(bank,bank)+'-question-review'
        check=read(E/batch/'check.json')
        assert sha(E/batch/'check.json')==phase['check_sha256']
        assert sha(ROOT/'questions'/(bank+'.yaml'))==check['source_sha256']
        assert sha(ROOT.parents[2]/'src/screens/Exam.tsx')==check['ui_sha256']
    result=dict(passed=True,current_source_files=88,card_ids_unchanged=len(cards),question_ids_unchanged=len(questions),
        reviewed_cards=chain['reviewed_card_count'],remaining_cards=chain['remaining_cards'],card_presentations=presentations,
        card_faces_checked=faces,question_first_pass_count=350,question_receipts_preserved=True,
        reports=reports,content_chain_sha256=sha(E/'content-review-chain.json'),helper_sha256=sha(Path(__file__)),
        full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
    (E/'content-review-current-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
