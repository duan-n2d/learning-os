"""Keep two overview lines within the scope already explained in their articles."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
CHANGES={
'adjective-endings':('Tiếng Đức có hai cách dùng tính từ:','Trong bài này xét hai cách dùng tính từ thường gặp:'),
'subordinate-clauses':('| als | khi (một lần trong quá khứ) |','| als | khi (mốc hoặc giai đoạn xác định trong quá khứ) |'),
}
def main():
    p=E/'final-library-review.json';data=json.loads(p.read_text(encoding='utf-8'))
    for row in data['rows']:
        if row['slug'] not in CHANGES:continue
        assert 'scope_followup' not in row,'Already applied'
        old,new=CHANGES[row['slug']];article=R/'library'/(row['slug']+'.md');o=row['outputs'][0]
        text=article.read_text(encoding='utf-8');assert text==o['text'] and hashlib.sha256(article.read_bytes()).hexdigest()==o['sha256']
        row['scope_followup']={'before_text':text,'before_sha256':o['sha256'],'reason':'Scope introductory classification and als table wording consistently with the reviewed explanation.'}
        for key in ['reviewed','head']:assert row[key].count(old)==1;row[key]=row[key].replace(old,new)
        assert text.count(old)==1;article.write_text(text.replace(old,new),encoding='utf-8');o['text']=article.read_text(encoding='utf-8');o['sha256']=hashlib.sha256(article.read_bytes()).hexdigest();o['words']=len(o['text'].split())
        row['edits'].append({'old':old,'new':new})
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Two library overview lines scoped;complete split continuity retained.')
if __name__=='__main__':main()
