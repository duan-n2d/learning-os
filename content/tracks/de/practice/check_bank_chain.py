"""Emit current source fingerprints only after validating every registered edit ledger."""
from pathlib import Path
import hashlib,json
from question_review_state import verified_bank
from bank_batches import applied_batches,current_question_count,added_question_count,latest_batch,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,_=verified_bank();n=sum(len(d['questions']) for d in bank.values());assert n==current_question_count()
    ids={'s_'+hashlib.sha1(('de\0'+d['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16] for d in bank.values() for q in d['questions']}
    assert len(ids)==n
    difficulty=[sum(q['difficulty']==i for d in bank.values() for q in d['questions']) for i in [1,2,3]]
    assert difficulty==expected_difficulty()
    hashes={d['domain']:hashlib.sha256((R/name).read_bytes()).hexdigest() for name,d in bank.items()}
    essays=sum(q['type']=='essay' for d in bank.values() for q in d['questions'])
    fixtures={r['id']:dict(response=r['practice_response'],source=b['slug']) for b in applied_batches() for r in b['log']['rows'] if r['question']['type']=='essay'}
    result=dict(passed=True,current_questions=n,current_batch=latest_batch(),appended_questions=added_question_count(),unique_ids=n,difficulty=difficulty,essay_count=essays,essay_fixtures=fixtures,source_sha256=hashes,phases=[dict(slug=b['slug'],before=b['before'],added=b['added'],after=b['after']) for b in applied_batches()],seeded=False,deployed=False)
    (E/'bank-chain-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:result[k] for k in ['passed','current_questions','current_batch','appended_questions','unique_ids']}))
if __name__=='__main__':main()
