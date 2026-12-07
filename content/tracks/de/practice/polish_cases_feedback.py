"""Make three feedback explanations address the learner,rather than editorial decisions."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
WHY=[
'Trong phủ định trung tính của haben+Zeit, dùng keine Zeit: Zeit giống cái, Akkusativ. keinem là Dativ đực/trung; kein không đúng đuôi ở cụm này. Trong câu đối chiếu, nicht cũng có thể đứng trước Zeit; ở đây ta luyện cách nói trung tính.',
'Người trả lời thực sự mệt nên Doch, ich bin müde (Có chứ, tôi mệt) phản bác phủ định rõ ràng. Nein, ich bin nicht müde trái dữ kiện; du đổi sang người khác. Doch làm ý phản bác rõ hơn một lời đáp ja có thể gây mơ hồ.',
'Er ist kein Lehrer (Anh ấy không phải giáo viên) dùng kein ở Nominativ giống đực. keine/keinen không đúng dạng với Lehrer số ít ở câu này. Khi đối chiếu như nicht Lehrer, sondern Arzt (không phải giáo viên mà là bác sĩ), cách dùng nicht có thể đúng.',
]
class D(yaml.SafeDumper):pass
D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
p=R/'learn/negation-nicht-kein.yaml';ledger=E/'cases-learn-review.json';doc=json.loads(ledger.read_text(encoding='utf-8'));row=next(r for r in doc['rows'] if r['slug']=='negation-nicht-kein');assert 'feedback_followup' not in row
before=p.read_text(encoding='utf-8');a=yaml.safe_load(before);assert a==row['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
row['feedback_followup']={'before_text':before,'before_sha256':row['after_sha256'],'reason':'Explain neutral/contrast meaning directly to learners,without referring to which options editors removed.'}
for i,why in enumerate(WHY):a['check'][i]['why']=why
p.write_text(yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8');row['after']=a;row['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
ledger.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Three learner-facing explanations polished;stems,options,answer indices unchanged')
