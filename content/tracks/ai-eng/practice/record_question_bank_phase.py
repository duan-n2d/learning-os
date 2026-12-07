"""Finalize a manually reviewed bank using current source/worker/browser receipts."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('config');parser.add_argument('report');args=parser.parse_args()
    cfg=read(ROOT/args.config);out=ROOT/'practice/runtime-evidence'/cfg['batch']
    before=read(out/'before.json');review=read(out/'review.json');check=read(out/'check.json')
    native=read(out/'native-references.json');prior=before['prior_chain'];source='questions/'+cfg['bank']+'.yaml'
    assert check['passed'] and native['passed'] and sha(ROOT/source)==review['source_sha256']==check['source_sha256']==native['source_sha256']
    assert sha(ROOT/args.config)==review['config_sha256']
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    assert check['ui_sha256']==prior['ui_sha256']==sha(ROOT.parents[2]/'src/screens/Exam.tsx')
    assert all(x['exit_code']==0 and sha(ROOT/x['log'])==x['sha256'] for x in check['commands'])
    report=ROOT/args.report;text=report.read_text(encoding='utf-8');marker='<!-- review-table -->'
    assert text.count(marker)==1,'Finalize a report template once; preserve prior finalized artifacts'
    table=['| Câu | Nhận xét | Trường thay đổi |','|---|---|---|']
    table += [f"| Q{r['number']} | {r['review_note']} | {', '.join(r['changed_fields']) or 'Giữ'} |" for r in review['rows']]
    report.write_text(text.replace(marker,'\n'.join(table)),encoding='utf-8')
    pairs=read(out/'semantic-candidates.json')['rows']
    current=dict(before['protected_sources']);current[source]=check['source_sha256']
    chain=copy.deepcopy(prior);chain['source_sha256']=current;chain['reviewed_banks'][cfg['bank']]=len(review['rows'])
    total=sum(chain['reviewed_banks'].values());assert total==prior['reviewed_questions']+len(review['rows'])
    chain.update(reviewed_questions=total,remaining_questions=350-total,
        worker_checks=prior['worker_checks']+check['worker_grading_checks'],
        browser_presentations=prior['browser_presentations']+check['browser_presentations'],
        semantic_candidate_groups=prior['semantic_candidate_groups']+len(pairs))
    chain['phases'].append(dict(name=cfg['bank'],check_sha256=sha(out/'check.json')))
    (ROOT/'practice/runtime-evidence/question-review-chain.json').write_text(json.dumps(chain,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    status_path=ROOT/'lecture-review-validation.json';status=read(status_path)
    status['latest_question_bank_review']=dict(bank=cfg['bank'],evidence=str((out/'check.json').relative_to(ROOT)).replace('\\','/'),
        reviewed_questions=len(review['rows']),explanations_changed=review['explanations_changed'],
        id_changes=0,worker_checks=check['worker_grading_checks'],browser_presentations=check['browser_presentations'])
    status['current_question_review_chain']=dict(evidence='practice/runtime-evidence/question-review-chain.json',
        reviewed_questions=total,total=350,remaining=350-total,semantic_candidates=chain['semantic_candidate_groups'],id_changes=0)
    status['full_track_review_complete']=False
    status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=ROOT/'review-progress.md';old=p.read_text(encoding='utf-8');stamp='<!-- '+cfg['bank']+'-bank-current -->';assert stamp not in old
    prefix=(stamp+'\n\nHiện hành: đã rà'+str(total)+'/350 câu, còn'+str(350-total)+'. Lô '+cfg['bank']+' rà đủ'+str(len(review['rows']))+' câu, sửa'+str(review['explanations_changed'])+' lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker'+str(check['worker_grading_checks'])+' lượt và UI'+str(check['browser_presentations'])+' lượt đạt; validate/content:check exit0. Có'+str(chain['semantic_candidate_groups'])+' nhóm nghi trùng đang mở. [Review chi tiết]('+args.report+'), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.\n\n')
    p.write_text(prefix+old,encoding='utf-8')
    bindings=dict(passed=True,reviewed_questions=total,remaining_questions=350-total,source_files_bound=len(current),
        question_id_changes=0,chain_sha256=sha(ROOT/'practice/runtime-evidence/question-review-chain.json'),
        receipt_sha256=sha(out/'check.json'),report_sha256=sha(report),config_sha256=sha(ROOT/args.config),
        recorder_sha256=sha(Path(__file__)),reporter_scope='Source-matched review chain, not full acceptance',
        full_track_review_complete=False,seeded=False,deployed=False)
    (out/'phase-bindings.json').write_text(json.dumps(bindings,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed=total,remaining=350-total,semantic_candidates=chain['semantic_candidate_groups'],ids_changed=0)))


if __name__=='__main__':main()
