"""Record an initial read of all grammar rows;do not edit the question bank."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
SKILLS='''Akkusativ giống đực sau sehen
Dativ giống cái trong mẫu geben
mit Dativ nói phương tiện
Perfekt của aufstehen với ich
Präteritum sein theo wir
ob ở câu hỏi gián tiếp có/không
weil chọn liên từ nêu nguyên nhân
deshalb ở đầu câu chính
V2 khi Morgen đứng đầu,câu đã duyệt
Imperativ theo người nhận du,câu đã duyệt
anrufen trong câu chính
Partizip II gemacht
Partizip II geschrieben
Partizip II aufgestanden
Partizip II không ge với bezahlen
đọc biển cấm và dürfen nicht
kein- với Zeit
nicht phủ định vị ngữ müde
đuôi tính từ ein/Nom.trung
đuôi tính từ einen/Akk.đực
đuôi tính từ der/Nom.đực
in Akkusativ khi Kino là đích
auf Dativ với vị trí Buch
auf Akkusativ khi bàn là đích đặt đèn
Perfekt fahren theo wir
ihm trong mẫu geben
sie Akkusativ cho Lena
du siehst trong aussehen
nhận diện hai danh ngữ Akkusativ đúng
phân loại mit/bei so với für/durch
Präteritum sein theo ich
Präsens haben theo er
eine Schwester sau haben
aus nói nguồn gốc quốc gia
nguyên mẫu anrufen sau modal
ob trong câu hỏi gián tiếp có/không
modal trong mệnh đề weil
Perfekt besuchen theo wir
Partizip II gelesen
Präteritum konnte theo ich
đuôi tính từ eine/Akk.cái
nicht trước meine Tasche
kein với Auto/Akk.trung
mir Dativ với gehören
in Akkusativ khi túi là đích đặt điện thoại
doch phản bác câu hỏi phủ định'''.splitlines()
FINDINGS={
2:('explanation-scope','Giới hạn cách nói geben cần Dativ vào mẫu có người nhận trong câu;không khẳng định mọi cách dùng geben đều bắt buộc nói người nhận.'),
4:('explanation-scope','Giải thích chọn trợ động từ theo nghĩa/cấu trúc đang dùng,không suy mọi chuyển động/đổi trạng thái đều sein.'),
5:('context-and-distractor','sind có thể xuất hiện trong kể chuyện bằng Präsens;stem chưa yêu cầu Präteritum. Không giữ giải thích rằng sind luôn bắt buộc có gewesen.'),
6:('context-and-coverage','Cần làm rõ đây là câu hỏi có/không;đối chiếu Q36 cùng mục tiêu ob trước khi chốt giữ/thay.'),
9:('explanation-scope','Giữ thay đổi stem đã duyệt;đổi always V2 thành V2 của câu trần thuật đang hỏi nếu sửa giải thích sau này.'),
11:('context-check','Giữ ID dùng chung tại Q11;rà phương án trật tự từ theo mẫu trung tính,không coi mọi Nachfeld/trọng tâm là sai tuyệt đối.'),
14:('explanation-scope','Quy tắc chèn ge phải có phạm vi theo gốc;đã có ngoại lệ ausprobiert trong bài giảng.'),
17:('contrast-check','Rà nicht Zeit ở lối đối chiếu/đánh dấu trọng tâm;không tự kết luận mọi nicht trước danh từ đều sai.'),
20:('difficulty-review','Một ô đuôi sau einen là thao tác bảng cơ bản;nhãn3 cần đối chiếu rubric bậc,không đổi chỉ để làm đẹp phân bố.'),
22:('location-versus-goal','im và in dem đồng nghĩa vị trí;gehen không tự loại mọi cách nói đi lại bên trong rạp. Cần nêu rõ mục tiêu Wohin hoặc ngữ cảnh trước khi chốt sửa.'),
24:('location-versus-goal','Cần xác định bề mặt bàn là đích đặt đèn,không dạy rằng mọi câu có stellen chỉ có thể đi Akkusativ bất kể nghĩa vị trí.'),
25:('confirmed-second-tense','waren gefahren là Plusquamperfekt đúng ngữ pháp;câu chưa yêu cầu Perfekt nên không được chấm waren sai chỉ từ cấu trúc. Cần giữ chất lượng distractor khi chọn cách sửa.'),
36:('semantic-overlap','So với Q6,cả hai chỉ chọn ob cho câu hỏi có/không;đổi wissen thành möchte wissen không tạo năng lực mới. Chưa thay stem hoặc ID.'),
37:('explanation-scope','Giới hạn động từ chia cuối trong mẫu modal Präsens đã chọn,không tổng quát cho mọi cụm động từ nhiều tầng.'),
38:('explanation-scope','besuchen dùng haben trong mẫu có tân ngữ;đừng biến không-chuyển-động thành cách đoán trợ động từ duy nhất.'),
39:('explanation-correction','Không nói gelest là dạng đúng của động từ yếu;gelest không phải Partizip II chuẩn của lesen. Nêu dạng cần học là gelesen.'),
45:('location-versus-goal','Tương tự Q24,cần phân biệt đích đưa điện thoại vào túi với nơi hành động diễn ra;không suy chỉ từ chữ legen.'),
46:('response-context','Doch là lời phản bác rõ;đối chiếu ngữ cảnh/ngữ điệu của ja trước khi dùng như distractor tuyệt đối sai.'),
}
def main():
    p=R/'questions/grammar.yaml';text=p.read_text(encoding='utf-8');d=yaml.safe_load(text);assert len(d['questions'])==len(SKILLS)==46
    rows=[]
    for i,(q,skill) in enumerate(zip(d['questions'],SKILLS),1):
        finding=FINDINGS.get(i);sid='s_'+hashlib.sha1(('de\0grammar\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        rows.append({'row':i,'id':sid,'stem':q['stem'],'current_question':q,'skill_checked':skill,'status':'followup-required' if finding else 'initial-read-no-critical-finding','finding_type':finding[0] if finding else None,'note':finding[1] if finding else 'Đã đọc stem,phương án/đáp án,lời giải;chưa thấy lỗi trọng yếu ở lượt đọc đầu,không thay thế lần chốt rubric và đối chiếu toàn ngân hàng.'})
    result={'status':'initial-read-not-bank-acceptance','domain':'grammar','rows_read':46,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bank_edits_applied':0,'rows':rows,'potential_duplicate_groups':[{'rows':[6,36],'reason':'Same ob yes/no embedding decision;review alongside other domains before selecting any stem replacement'}],'references':['https://grammis.ids-mannheim.de/progr@mm/5267','https://grammis.ids-mannheim.de/fragen/6706','https://grammis.ids-mannheim.de/progr@mm/6858','https://www.duden.de/sprachwissen/sprachratgeber/Ja-Nein-Doch-Antworten-auf-Entscheidungsfragen'],'limits':['Other79 question rows still need reading.','Context concerns are recorded for review;this file does not assert every suggested alternative is equally natural.','No additional old-to-new ID proposal is approved or applied here.'],'seeded':False}
    (E/'grammar-initial-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'rows_read':46,'followups':len(FINDINGS),'bank_edits':0,'other_rows_unread':79}))
if __name__=='__main__':main()
