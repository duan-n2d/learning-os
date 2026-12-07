"""Add cases/verbs checkpoints without changing any existing path lesson."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
CASES='''Điều kiện vào: hoàn thành “Mốc: Bậc 1”, rồi ba bài của chương “Cách (Kasus) và giới từ”. Chưa yêu cầu Perfekt, mệnh đề phụ hay đuôi tính từ.

Checklist:
- Tôi làm được: chỉ ra chủ ngữ và tân ngữ trong mẫu đã học trước khi chọn cách.
- Tôi làm được: chọn Akkusativ sau sehen/haben và Dativ sau helfen theo nghĩa câu.
- Tôi làm được: thay một danh từ bằng đại từ mà giữ đúng người/vật quy chiếu.
- Tôi làm được: phân biệt nơi diễn ra với đích đến ở nghĩa không gian của giới từ hai chiều.
- Tôi làm được: dùng zu + Dativ dù câu nói về hướng đi, không suy mọi hướng đều Akkusativ.
- Tôi làm được: viết den Kindern nhưng không thêm n vào den Autos.
- Tôi làm được: tra cả cụm warten auf thay vì đoán cách từ việc đứng yên/chuyển động.

Bài tự kiểm cố định: 10 câu/10 phút, mỗi câu 1 điểm, đạt ít nhất 8/10. Chọn hoặc viết đúng phần được hỏi; không cần dịch toàn câu.
1. Ich sehe ___ Mann. (Tôi nhìn thấy người đàn ông.) Chọn: dem / den / der.
2. Ich helfe ___ Frau. (Tôi giúp người phụ nữ.) Chọn: die / den / der.
3. Ich fahre mit ___ Auto. (Tôi đi bằng ô tô.) Chọn: dem / den / des.
4. Ich gehe ___ Arzt. (Tôi đi tới bác sĩ.) Chọn: ins / der / zum.
5. Wir laufen ___ Park. (Chúng tôi chạy bên trong công viên, không nói đi vào công viên.) Chọn: in den / im / ins.
6. Tôi đặt sách từ tay lên mặt bàn: Ich lege das Buch auf ___ Tisch. Chọn: dem / den / der.
7. Lan là nữ. Thay Lan: Ich helfe Lan. → Ich helfe ___. Chọn: sie / ihr / ihn.
8. Tom là nam. Thay Tom: Ich sehe Tom. → Ich sehe ___. Chọn: ihm / er / ihn.
9. Điền cả cụm Dativ: mit + die Kinder → mit ___.
10. Tôi đang chờ xe buýt: Ich warte ___. Chọn: auf den Bus / mit dem Bus / in den Bus.

Đáp án và lý do:
1. den: sehen + Akkusativ, giống đực.
2. der: helfen + Dativ, giống cái.
3. dem: mit + Dativ, giống trung.
4. zum: zu + dem, hướng đến nhưng vẫn Dativ.
5. im: in dem, nơi diễn ra hoạt động; có chạy không tự làm thành Akkusativ.
6. den: đích đặt sách lên mặt bàn trong nghĩa không gian.
7. ihr: Dativ nữ, quy chiếu Lan.
8. ihn: Akkusativ nam, quy chiếu Tom.
9. den Kindern: Dativ số nhiều với n thêm vào Kinder.
10. auf den Bus: warten auf + Akkusativ theo cụm động từ, không quyết định bằng đang đứng yên.

Nếu dưới 8/10: câu 1–2 và 9 ôn “Nominativ, Akkusativ và Dativ”; câu 7–8 ôn “Đại từ nhân xưng”; câu 3–6 và 10 ôn “Giới từ Akkusativ, Dativ và hai chiều”. Ghi một lý do cho mỗi câu sai, rồi đổi danh từ để làm lại sau buổi ôn.
Trong 25 phút: 10 phút làm, 5 phút đối chiếu, 10 phút sửa và ghi câu hỏi. Deck giới từ đính kèm dùng ôn; test ngẫu nhiên toàn ngữ pháp có thể chứa kiến thức bậc sau, không thay bài cố định này hoặc chứng minh đã qua mốc.
'''
VERBS='''Điều kiện vào: qua mốc cách/giới từ, học động từ tách, modal và phủ định ở Präsens. Đây là mốc bậc 2 nội bộ; không phải trình độ CEFR B2.

Checklist:
- Tôi làm được: tách tiền tố đúng trong câu chính và giữ nguyên mẫu liền sau modal.
- Tôi làm được: chia modal phù hợp chủ ngữ trong mẫu hiện tại đã học.
- Tôi làm được: phân biệt không cần làm với không được phép làm.
- Tôi làm được: chọn nicht/kein theo điều muốn phủ định, không chỉ theo một vị trí thuộc lòng.
- Tôi làm được: dùng doch để phản bác phủ định theo dữ kiện, không trả lời trái hồ sơ.
- Tôi làm được: biến hồ sơ bậc 1 thành câu về lịch, phương tiện và lời yêu cầu mà giữ đúng người/giờ.
- Tôi làm được: giải thích và tự sửa lỗi mà chưa cần dùng Perfekt hoặc mệnh đề phụ.

Bài tự kiểm cố định: 10 câu/12 phút, mỗi câu 1 điểm; đạt ít nhất 8/10. Tự làm trước phần đáp án.
1. Der Film ___ um acht Uhr an. (Phim bắt đầu lúc 8 giờ.) Điền dạng của anfangen: fangt / fängt / anfangen.
2. Ich muss morgen früh ___. (Mai tôi phải dậy sớm.) Chọn: aufstehen / stehe auf / aufsteht.
3. Ở đây cấm đỗ xe. Chọn câu đúng nghĩa: Hier muss man nicht parken. / Hier darf man nicht parken.
4. Du musst nicht kommen. Nghĩa nào đúng: bạn không được đến / bạn không cần đến?
5. Er ___ Arzt werden. (Anh ấy muốn trở thành bác sĩ.) Chọn: wollen / willst / will.
6. Du ___ heute arbeiten. (Hôm nay bạn phải làm việc.) Điền müssen: musst / muss / müssen.
7. Ngày mai tôi gọi điện cho bạn. Chọn: Ich rufe an dich morgen. / Ich rufe dich morgen an.
8. Ich bin ___ müde. (Tôi không mệt.) Chọn: kein / nicht / keine.
9. Ich habe ___ Zeit. (Tôi không có thời gian, phủ định trung tính.) Chọn: keinen / nicht / keine.
10. Hồ sơ: bạn đang đói. Người khác hỏi Hast du keinen Hunger? (Bạn không đói à?) Chọn lời đáp rõ đúng dữ kiện: Doch, ich habe Hunger. / Nein, ich habe keinen Hunger.

Mini-project nối tiếp: dùng lại ho-so-lan-b1.
Giữ Lan 24 tuổi, sinh viên nữ ở Hanoi, em gái Mai và lớp thứ Hai 09:15–10:45. Bổ sung: Lan đến lớp bằng xe buýt; Mai đưa sách cho Lan; Lan phải gọi cô giáo lúc 11:00; không bắt buộc mang nước; Lan không có ô tô.
Đầu ra: sáu câu kể đủ sáu nhóm dữ kiện lớp/phương tiện/người đưa và nhận sách/cuộc gọi/nước/ô tô, hai câu hỏi phù hợp và bảng ghi hai lỗi đã sửa. Không cần thêm thì quá khứ hay weil.
Mẫu để đối chiếu sau khi viết:
- Der Kurs beginnt am Montag um neun Uhr fünfzehn. (Lớp bắt đầu vào thứ Hai lúc 9 giờ 15.)
- Lan fährt mit dem Bus zur Schule. (Lan đến trường bằng xe buýt.)
- Mai gibt ihr das Buch. (Mai đưa sách cho cô ấy; ihr ở đây là Lan.)
- Lan muss um elf Uhr die Lehrerin anrufen. (Lan phải gọi cô giáo lúc 11 giờ.)
- Lan muss das Wasser nicht mitbringen. (Lan không bắt buộc mang nước theo.)
- Lan hat kein Auto. (Lan không có ô tô.)
Lan hỏi Mai: Kannst du mir das Buch geben? (Bạn đưa sách cho tôi được không?) Mai hỏi Lan: Wann rufst du die Lehrerin an? (Khi nào bạn gọi cô giáo?) Không biến nicht müssen thành darf nicht; không đổi người nhận sách thành cô giáo.

Tự chấm 10 điểm: mỗi nhóm dữ kiện đúng 1 điểm (6 điểm); ít nhất 5/6 câu có động từ chia/khung đúng (2 điểm, 3–4 câu đúng được 1 điểm); mỗi câu hỏi giữ đúng người và trật tự 1 điểm (2 điểm). Qua mốc cần sản phẩm ít nhất 8/10 và bài kiểm ít nhất 8/10; bắt buộc giữ lịch thứ Hai, gọi lúc 11:00, đúng người nhận sách và nghĩa không bắt buộc mang nước. Bản kết thúc lớp 10:45 vẫn giữ trong hồ sơ lịch dù không cần lặp mọi mốc trong sáu câu.
Nếu kẹt, khoanh người làm/người nhận/vật trong từng dữ kiện; viết câu chính không modal trước rồi thêm modal; đánh dấu tiền tố ở cuối hoặc nguyên mẫu liền. Sửa hai lỗi và giải thích, không chỉ chép mẫu. Lưu thành ho-so-lan-b2 để bậc sau thêm nhu cầu giao dịch đời sống.

Đáp án bài kiểm:
1. fängt, ngôi er/sie/es của anfangen.
2. aufstehen, nguyên mẫu liền sau muss.
3. Hier darf man nicht parken: phủ định sự cho phép.
4. Bạn không cần đến: phủ định nghĩa vụ.
5. will, ngôi er của wollen.
6. musst, ngôi du của müssen.
7. Ich rufe dich morgen an: dich Akkusativ và tiền tố cuối câu.
8. nicht, phủ định tính từ müde.
9. keine, phủ định danh từ Zeit giống cái trong mẫu trung tính.
10. Doch, ich habe Hunger: phản bác phủ định và giữ đúng hồ sơ.

Chưa đạt thì ôn theo lỗi: câu 1–2 và 7 → “Động từ tách”; câu 3–6 → “Động từ khuyết thiếu”; câu 8–10 → “Phủ định với nicht và kein”; sai ihr/kein hoặc giới từ ở sản phẩm → quay lại các bài cách/đại từ/giới từ. Đọc lại phần phạm vi phủ định trước khi làm lại bằng dữ kiện khác.
25 phút của mốc: 12 phút làm, 5 phút đối chiếu, 8 phút ghi lỗi. Mini-project khoảng 45–60 phút ở phiên thực hành riêng. Deck modal đính kèm có cả dạng quá khứ; giai đoạn này chỉ ôn mẫu hiện tại đã học. Domain grammar dùng ôn rộng, chưa lọc theo bậc nên không thay bài kiểm cố định và không tự động chấm sản phẩm.
'''
def main():
    target=E/'b2-path-review.json';assert not target.exists(),'Already applied'
    p=R/'path.yaml';text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);after=copy.deepcopy(before);previous=json.loads((E/'b1-path-review.json').read_text(encoding='utf-8'));assert before==previous['after']
    configs=[('cases',CASES,'de-prepositions','Mốc: Cách và giới từ',['cases-overview','personal-pronouns','prepositions-context-and-practice']),('verbs',VERBS,'de-modal-verbs','Mốc: Bậc 2 — Khung động từ và phủ định',['separable-verbs','modal-meaning-and-practice','negation-scope-and-practice'])]
    for chapter,guide,deck,title,slugs in configs:
        ch=next(c for c in after['chapters'] if c['id']==chapter)
        resources=[dict(title=yaml.safe_load((R/'library'/(slug+'.md')).read_text(encoding='utf-8').split('---',2)[1])['title'],url='/library/de/'+slug) for slug in slugs]
        ch['lessons'].append(dict(id=chapter+'-checkpoint',title=title,minutes=25,guide=guide,resources=resources,deck=deck,domain='grammar'))
    oldids={l['id'] for c in before['chapters'] for l in c['lessons']};newids={l['id'] for c in after['chapters'] for l in c['lessons']};assert len(oldids)==30 and len(newids)==32 and newids-oldids=={'cases-checkpoint','verbs-checkpoint'}
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest();p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    result=dict(status='applied-no-seed',before=before,after=after,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),existing_ids_preserved=30,new_ids=['cases-checkpoint','verbs-checkpoint'],existing_lesson_content_changed=False,seeded=False,deployed=False)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added2checkpoints;32lessons/800minutes;all30existinglessons unchanged.')
if __name__=='__main__':main()
