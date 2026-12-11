"""Align the remaining Perfekt overview objective with its reviewed explanation."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    p=R/'learn/perfekt.yaml';log=E/'verbs-learn-review.json'
    data=json.loads(log.read_text(encoding='utf-8'));row=next(r for r in data['rows'] if r['slug']=='perfekt')
    assert 'objective_followup' not in row,'Already applied'
    text=p.read_text(encoding='utf-8');assert hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
    old='Partizip II của động từ có quy tắc (ge-t) và bất quy tắc (ge-en)'
    new='Nhận dạng Partizip II nhóm yếu, mạnh, hỗn hợp và các dạng không thêm ge-'
    assert text.count(old)==1
    row['objective_followup']={'before_text':text,'before_sha256':row['after_sha256'],'reason':'Overview must include mixed forms and non-ge forms already explained in steps;not classify all irregular participles as ge-en.'}
    p.write_text(text.replace(old,new),encoding='utf-8')
    row['after']=yaml.safe_load(p.read_text(encoding='utf-8'));row['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    log.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Perfekt objective aligned;IDs,steps,checks and diagrams unchanged.')
if __name__=='__main__':main()
