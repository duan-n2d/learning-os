"""Prepare explicit proposals; never mutate the question bank or seed."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
bank=yaml.safe_load((R/'questions/grammar.yaml').read_text(encoding='utf-8'))
sid=lambda text:'s_'+hashlib.sha1(('de\0grammar\0'+text.strip()).encode()).hexdigest()[:16]
rows=[]
for index,proposal,reason in [
    (8,{'stem':'Wie lautet der Aussagesatz mit „Morgen“ am Satzanfang?'},'Làm rõ bài kiểm trật tự câu chính; tách ID khỏi hai câu có cùng stem.'),
    (9,{'stem':'Welche Aufforderung ist an eine einzelne Person mit „du“ gerichtet?','options':['Öffne bitte das Fenster.','Öffnet bitte das Fenster.','Öffnen Sie bitte das Fenster.','Öffnen wir bitte das Fenster.'],'answer':0,'explanation':'Với một người được xưng du, dùng Öffne bitte das Fenster. (Hãy mở cửa sổ.) Öffnet hướng tới ihr; Öffnen Sie là cách xưng hô lịch sự; Öffnen wir là lời đề nghị cùng làm. Ba phương án sau không sai ngữ pháp, nhưng không đúng người nhận đề yêu cầu.'},'Câu cũ trùng ý weil + wollen với Q37; thay bằng nhận diện người nhận của lời yêu cầu, đồng thời tách ID đang va chạm.'),
]:
    old=bank['questions'][index];new={**old,**proposal}
    rows.append({'file':'questions/grammar.yaml','index':index,'old_id':sid(old['stem']),'new_id':sid(new['stem']),'old':old,'proposed':new,'reason':reason,'type_preserved':new['type'],'difficulty_preserved':new['difficulty']})
assert bank['questions'][10]['stem']=='Welcher Satz ist richtig?'
doc={'track':'de','status':'pending-explicit-approval-not-applied','migrations':rows,'shared_old_id_kept_for_index':10,'shared_old_id':sid(bank['questions'][10]['stem']),'old_question_rows':125,'old_unique_ids':123,'proposed_question_rows':125,'proposed_unique_ids':125,'seeded':False}
target=E/'pending-question-replacements.json';assert not target.exists();target.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in doc.items() if k!='migrations'},ensure_ascii=False));print(json.dumps([{'old':r['old_id'],'new':r['new_id'],'index':r['index']} for r in rows]))
