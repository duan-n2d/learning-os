"""Fix spacing in one newly added explanation before freezing this batch."""
from pathlib import Path
import hashlib,json,yaml
from question_review_state import verified_bank
from add_b4_grammar_questions import V
from apply_b5_path import clean
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,_=verified_bank();receipt=E/'b4-grammar-question-additions.json';log=json.loads(receipt.read_text(encoding='utf-8'))
    assert not (E/'b4-grammar-bank-render-check.json').exists(),'Final phase already frozen'
    assert 'draft_polish' not in log,'Already polished'
    p=R/'questions/grammar.yaml';q=bank['questions/grammar.yaml']['questions'][73]
    old=q['explanation'];new=clean(V[3]['question']['explanation'])
    assert old!=new and old.replace('Dass hai chữs','Dass với hai chữ s').replace('das một chữs','das với một chữ s')==new
    q['explanation']=new
    p.write_text(yaml.safe_dump(bank['questions/grammar.yaml'],allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    row=next(r for r in log['rows'] if r['row']==74);assert row['question']['explanation']==old
    row['question']['explanation']=new
    f=next(f for f in log['files'] if f['path']=='questions/grammar.yaml')
    f['after_text']=p.read_text(encoding='utf-8');f['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    log['draft_polish']=[dict(row=74,field='explanation',before=old,after=new,reason='Separate the letter s from Vietnamese words;no stem/ID change')]
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    verified_bank();print('Polished G74 explanation only;222 prior rows and all232 IDs retained.')
if __name__=='__main__':main()
