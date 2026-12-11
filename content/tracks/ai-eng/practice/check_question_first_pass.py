"""Audit all eight bank-review phases without overwriting historical receipts."""
from pathlib import Path
import hashlib
import json
import yaml

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'practice/runtime-evidence'


def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,q):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]


def main():
    chain=read(EVIDENCE/'question-review-chain.json')
    assert chain['reviewed_questions']==350 and chain['remaining_questions']==0
    assert len(chain['reviewed_banks'])==8
    assert len(chain['source_sha256'])==88
    assert all(sha(ROOT/name)==value for name,value in chain['source_sha256'].items())
    rows=[];old_ids=[];new_ids=[]
    for phase in chain['phases']:
        bank=phase['name']
        batch={'foundations':'foundation','llm-basics':'llm','text-to-sql':'sql'}.get(bank,bank)+'-question-review'
        folder=EVIDENCE/batch
        before=read(folder/'before.json')['before']
        current=yaml.safe_load((ROOT/'questions'/(bank+'.yaml')).read_text(encoding='utf-8'))
        check=read(folder/'check.json');grading=read(folder/'worker-grading.json')
        assert check['passed'] and grading['passed']
        assert sha(folder/'check.json')==phase['check_sha256']
        assert sha(ROOT/'questions'/(bank+'.yaml'))==check['source_sha256']
        assert check['worker_grading_sha256']==sha(folder/'worker-grading.json')
        assert before['domain']==current['domain'] and len(before['questions'])==len(current['questions'])
        for old,new in zip(before['questions'],current['questions']):
            for field in ['stem','type','difficulty']:assert old[field]==new[field]
            old_ids.append(sid(before['domain'],old));new_ids.append(sid(current['domain'],new))
        assert check['reviewed_questions']==len(current['questions'])==chain['reviewed_banks'][bank]
        assert check['browser_presentations']==3*len(current['questions'])
        assert not check['page_errors'] and check['id_changes']==0
        assert all(c['exit_code']==0 and sha(ROOT/c['log'])==c['sha256'] for c in check['commands'])
        rows.append(dict(bank=bank,questions=len(current['questions']),worker_checks=check['worker_grading_checks'],
            browser_presentations=check['browser_presentations'],receipt=str((folder/'check.json').relative_to(ROOT)).replace('\\','/'),
            receipt_sha256=sha(folder/'check.json')))
    assert sorted(old_ids)==sorted(new_ids) and len(new_ids)==len(set(new_ids))==350
    assert sum(r['worker_checks'] for r in rows)==chain['worker_checks']==2514
    assert sum(r['browser_presentations'] for r in rows)==chain['browser_presentations']==1050
    pending=[EVIDENCE/'llm-question-review/pending-stem.json',EVIDENCE/'agents-question-review/pending-stems.json',
        EVIDENCE/'llmops-question-review/pending-stem.json']
    receipt=dict(passed=True,scope='First manual/field-level review of all 350 current questions, not curriculum completion or dedup acceptance',
        reviewed_questions=350,question_ids_before=350,question_ids_after=350,id_changes=0,source_files_bound=88,
        worker_checks=2514,browser_presentations=1050,phase_rows=rows,source_sha256=chain['source_sha256'],
        chain_sha256=sha(EVIDENCE/'question-review-chain.json'),helper_sha256=sha(Path(__file__)),
        pending_stem_artifacts={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in pending},
        recorded_semantic_candidate_groups=29,cross_bank_semantic_audit_complete=False,fully_duplicate_free=False,
        original_card_migration_cases_still_pending=23,full_track_review_complete=False,seeded=False,deployed=False,
        limits=['ID comparison is against each bank before this review, not the legacy card migration baseline.',
                'UI and worker totals sum source-matched phase receipts, not a new simultaneous 350-question UI run.',
                'Fixture/replay/model-judge stubs do not demonstrate live model quality or learner proficiency.'])
    (EVIDENCE/'question-first-pass-audit.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,questions=350,id_changes=0,worker_checks=2514,browser_presentations=1050,pending_semantic_groups=29)))


if __name__=='__main__':main()
