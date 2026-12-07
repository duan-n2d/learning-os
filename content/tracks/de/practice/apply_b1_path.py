"""Apply the first stage path batch and freeze an exact before/after receipt."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    target=E/'b1-path-review.json';assert not target.exists(),'Already applied'
    p=R/'path.yaml';text=p.read_text(encoding='utf-8');old=yaml.safe_load(text);new=copy.deepcopy(old);before_sha=hashlib.sha256(p.read_bytes()).hexdigest()
    chapters={c['id']:c for c in new['chapters']};new['chapters']=[chapters[k] for k in ['sound','cases','verbs','topics','a2-grammar','skills','goethe']]
    sound=chapters['sound'];lessons={l['id']:l for l in sound['lessons']}
    sound['lessons']=[lessons[k] for k in ['pronunciation','gender-plural','present-sein-haben','verb-position','numbers-time']]
    lessons['numbers-time']['resources'].insert(0,dict(title='Số, giờ và đọc lịch hẹn từ dữ kiện',url='/library/de/numbers-time-and-schedules'))
    lessons['numbers-time']['guide']='''Chuẩn bị: đã học phát âm; phần tự đặt câu cần Präsens và vị trí động từ. Đọc bài số–giờ trước khi ôn deck.
- Viết bằng chữ 11/16/17/21/30/60/70/47; đối chiếu thứ tự đơn vị–chục, không đoán theo tiếng Việt.
- Đọc 14:30 theo cách24giờ và giải thích vì sao halb drei cần ngữ cảnh để biết sáng hay chiều.
- Làm bài đổi lịch ở cuối bài: thứBa14:30–15:15, đến trước15phút; ghi giờ đến, thời lượng và một câu có beginnt um.
Đầu ra: bảng số, ba mốc giờ và lịch mới có lời tự sửa. Nếu sai giờ, vẽ khoảng phút trước mốc kế tiếp; nếu sai câu, quay lại Präsens/V2.
25phút là phiên đọc và thử mẫu; dành thêm35phút thực hành đổi số/giờ ở buổi khác. Không yêu cầu tự chia Perfekt, mệnh đề phụ hoặc đuôi ngày tháng.
'''
    checkpoint=dict(id='sound-checkpoint',title='Mốc: B1 — Câu cơ bản và lịch cá nhân',minutes=25,deck='de-numbers-time',domain='vocabulary',resources=[dict(title='Số, giờ và lịch hẹn: mẫu, bài đổi dữ kiện và lời giải',url='/library/de/numbers-time-and-schedules'),dict(title='Präsens: chia động từ và sein/haben',url='/library/de/present-sein-haben'),dict(title='Vị trí động từ và câu hỏi',url='/library/de/verb-position')],guide='''Điều kiện vào: hoàn thành năm lesson của chapter sound theo thứ tự; chuẩn bị giấy để tự làm trước khi mở đáp án. Đây là mốc nội bộ, không chứng nhận CEFR.

Checklist tự kiểm:
- Tôi làm được: đọc một từ theo IPA hướng dẫn và nhận ra phần cần nghe lại; không tự coi đọc to là đã được chấm phát âm.
- Tôi làm được: ghi danh từ đã học kèm mạo từ và một dạng số nhiều.
- Tôi làm được: chia sein/haben và một động từ thường ở câu cơ bản.
- Tôi làm được: đưa Heute lên đầu mà giữ động từ chia ở vị trí2.
- Tôi làm được: đặt một câu hỏi Ja/Nein và một câu W-Frage.
- Tôi làm được: phân biệt mốc giờ với thời lượng và không đổi dữ kiện lịch.
- Tôi làm được: giữ bản đầu, bản sửa và ghi bài cần ôn cho lỗi còn lại.

Bài kiểm10câu/12phút, mỗi câu1điểm. Tự làm không tra, sau đó mới mở đáp án ở cuối guide. Deck đính kèm dùng ôn số–giờ. Domain vocabulary là nơi ôn rộng; bài ngẫu nhiên toàn domain chưa được lọc theo bậc nên KHÔNG thay bài kiểm cố định này hoặc chứng minh qua mốc.
1. Viết16 bằng chữ tiếng Đức.
2. Viết47 bằng chữ tiếng Đức.
3. Halb vier là mấy giờ dạng12giờ? Chưa có ngữ cảnh sáng/chiều.
4. Giá12,50€ gồm bao nhiêu euro và bao nhiêu cent?
5. Điền: Ich ___ Lan. (sein)
6. Điền: Wir ___ hier. (wohnen)
7. Điền: Heute ___ ich in Hanoi. (wohnen)
8. Đổi thành câu hỏi Ja/Nein: Du wohnst in Hanoi.
9. Chọn số nhiều của das Kind: die Kinde / die Kinder / das Kinder.
10. Chọn mạo từ của Haus trong nghĩa ngôi nhà: der / die / das.

Mini-project: Hồ sơ và lịch học của Lan, tái dùng ở mốcB2.
Dữ kiện giả: Lan24tuổi, sinh viên nữ, sống ởHanoi; em gái tênMai. Lớp thứHai09:15–10:45, cần đến trước10phút.
Đầu ra: sáu câu giới thiệu, một dòng lịch có giờ đến/thời lượng và hai câu hỏi về hồ sơ. Không dùng dữ liệu riêng thật.
Mẫu đầu ra đủ ngữ pháp đã học: Ich bin Lan. Ich bin24Jahre alt. Ich bin Studentin. Ich wohne in Hanoi. Meine Schwester heißt Mai. Der Kurs beginnt um neun Uhr fünfzehn. (Tôi là Lan. Tôi24tuổi. Tôi là sinh viên nữ. Tôi sống ởHanoi. Em gái tôi tênMai. Lớp bắt đầu lúc9giờ15.) Khi viết, chừa khoảng trắng giữa từ và số.
Dòng lịch mẫu: Montag09:15–10:45; Ankunft09:05; Dauer90Minuten. (ThứHai09:15–10:45; đến09:05; kéo dài90phút.)
Tự chấm10điểm: giữ đúng4dữ kiện tên/tuổi/nơi sống/tên em gái(4đ); ít nhất5/6câu có chủ ngữ và động từ chia phù hợp(2đ); giờ đến và thời lượng đúng(2đ); hai câu hỏi có trật tự đúng(2đ). Mẫu hỏi: Wo wohnt Lan? Wohnt Lan in Hanoi? (Lan sống ở đâu? Lan có sống ởHanoi không?)
Nếu kẹt, bắt đầu bằng Ich bin…/Ich wohne… từ bài Präsens; gạch mỗi dữ kiện sau khi dùng, vẽ trục thời gian trước khi trừ phút. Lưu sản phẩm với tên ho-so-lan-b1 để bậc sau thêm nhu cầu và lịch hẹn.

Điều kiện qua mốc: bài kiểm ít nhất8/10 và sản phẩm ít nhất8/10; bắt buộc đúng ngày/giờ bắt đầu và tính đúng giờ đến. Nếu chưa đạt, không chỉ bấm đánh dấu đã nắm: câu1–4ôn numbers-time; câu5–6ôn present-sein-haben; câu7–8ôn verb-position; câu9–10ôn gender-plural. Sửa sản phẩm rồi làm lại bằng dữ kiện mới sau một buổi ôn.
25phút mốc:12phút kiểm,5phút đối chiếu,8phút ghi lỗi. Mini-project làm ở phiên thực hành riêng khoảng45phút; không cộng lẫn vào25phút của lesson.

Đáp án tự kiểm:1.sechzehn;2.siebenundvierzig;3.3:30;4.12euro50cent;5.bin;6.wohnen;7.wohne;8.Wohnst du in Hanoi?;9.die Kinder;10.das. Chấp nhận khác chữ hoa/dấu câu ở câu8 nếu trật tự và nghĩa giữ đúng; các câu điền phải đúng dạng từ.
''')
    sound['lessons'].append(checkpoint)
    # Readable spacing in generated guides,including German number phrases.
    checkpoint['guide']=checkpoint['guide'].replace('bin24Jahre','bin 24 Jahre').replace('Montag09:15','Montag 09:15').replace('Ankunft09:05','Ankunft 09:05').replace('Dauer90Minuten','Dauer 90 Minuten')
    oldids=[l['id'] for c in old['chapters'] for l in c['lessons']];newids=[l['id'] for c in new['chapters'] for l in c['lessons']]
    assert len(oldids)==29 and len(newids)==len(set(newids))==30 and set(oldids)<set(newids)
    p.write_text(yaml.safe_dump(new,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    result=dict(status='applied-no-seed',before=old,after=new,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),original_ids_preserved=29,new_ids=['sound-checkpoint'],changed_guide_ids=['numbers-time'],planned_other_stages_applied=False,seeded=False,deployed=False)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('B1 path applied:29 IDs preserved,1checkpoint added;30lessons/750minutes.')
if __name__=='__main__':main()
