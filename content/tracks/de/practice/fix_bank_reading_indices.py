"""Correct a pre-validation row-index mistake;preserve the first candidate as history."""
from pathlib import Path
import copy,hashlib,json,yaml
from review_bank_stable_fields import EXPLANATIONS
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    p=E/'bank-stable-field-review.json';data=json.loads(p.read_text(encoding='utf-8'));history=E/'bank-stable-field-review-before-reading-index-fix.json';assert not history.exists()
    f=next(r for r in data['files'] if r['domain']=='reading');source=R/f['path'];assert source.read_text(encoding='utf-8')==f['after_text']
    history.write_bytes(p.read_bytes())
    for item in data['files']:
        actual=R/item['path'];assert actual.read_text(encoding='utf-8')==item['after_text']
        item['after_sha256']=hashlib.sha256(actual.read_bytes()).hexdigest()
    data['hash_followup']='Compute SHA from actual written bytes;the first candidate predicted LF bytes before Windows newline conversion.'
    b=yaml.safe_load(f['before_text']);a=copy.deepcopy(b)
    signatures={10:'Was gehört zur Wohnung? (zwei Antworten)',24:'Was soll Sara mitbringen?',26:'Am Mittwochnachmittag ist die Praxis ...',32:'Wie viel kostet das Zimmer im Monat?'}
    rows=[]
    for n,explanation in EXPLANATIONS['reading'].items():
        assert b['questions'][n-1]['stem'].split('\n\n')[-1]==signatures[n]
        old=copy.deepcopy(a['questions'][n-1]);a['questions'][n-1]['explanation']=explanation
        rows.append({'domain':'reading','index':n-1,'row':n,'before':old,'after':copy.deepcopy(a['questions'][n-1]),'changed_fields':['explanation']})
    class D(yaml.SafeDumper):pass
    D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
    text=yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105);source.write_text(text,encoding='utf-8');f['after_text']=text;f['after_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
    data['rows']=[r for r in data['rows'] if r['domain']!='reading']+rows
    data['reading_index_followup']={'previous_candidate':history.name,'sha256':hashlib.sha256(history.read_bytes()).hexdigest(),'reason':'Initial candidate placed three reading explanations one row too late. Restored those unrelated rows and applied the explanations to stem-checked rows24,26,32 before validation;no seed/deploy.'}
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Three reading explanations realigned by exact question text;unrelated rows restored.')
if __name__=='__main__':main()
