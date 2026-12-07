"""Add evidence-based reading and the B5 writing portfolio; no bank/card edits."""
from pathlib import Path
import copy,hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GUIDES={
'reading-practice':'''Chuẩn bị: đọc giờ, phủ định và mệnh đề đã học ở bậc4. Đọc bài “Đọc văn bản ngắn và trả lời bằng bằng chứng” trước khi mở ngân hàng toàn domain.
Làm riêng ba văn bản A/B/C: ghi chủ thể, mốc thời gian và trạng thái; trả lời mười nhận định rồi dẫn một cụm nguồn cho mỗi câu. Không mang dữ kiện giữa ba hồ sơ độc lập.
Phân biệt sai với chưa nêu: lịch chưa được xác nhận là trái với đã xác nhận; thời lượng không có giờ kết thúc thì chưa biết. Chưa nêu không phải một đáp án mặc định khi chưa hiểu từ.
Sau khi đối chiếu lời giải, đổi lịch theo biến thể cuối bài và tự viết ba nhận định: đúng, sai, chưa nêu. Với câu chưa nêu, gọi tên đúng dữ kiện còn thiếu. Ngân hàng đọc dùng ôn thêm, chưa lọc theo bậc và không thay phiếu cố định.
25 phút đọc và trả lời; thêm30–40 phút thực hành tìm bằng chứng, đổi dữ kiện và ghi loại lỗi ở phiên riêng. Nếu sai giờ, ôn “Số, ngày và giờ”; nếu bỏ sót phủ định, ôn bài phủ định trước khi tăng tốc.
''',
'useful-phrases':'''Chuẩn bị: biết người nhận là ai và việc muốn người nhận làm gì. Đọc phần tin nhắn/email trong bài viết A2; chọn ba cụm trong deck de-phrases-a2 theo chức năng, không chỉ theo độ dài.
Viết hai cặp lời mở/lời kết: bạn Mai dùng Hallo Mai và Viele Grüße; bà Becker ở văn phòng dùng Sehr geehrte Frau Becker và Mit freundlichen Grüßen. (Chào Mai/Thân mến; Kính gửi bà Becker/Trân trọng.) Lời chào tên không thay cho việc kiểm nội dung và cách xưng hô trong thân thư.
Đối chiếu Kannst du mir bitte antworten? và Können Sie mir bitte antworten? (Bạn/bà có thể vui lòng trả lời tôi không?) Đánh dấu du/Sie và động từ chia, rồi thay đúng người nhận cho một lời đề nghị lịch. Không ghép du và Sie khi vẫn gửi cùng một người.
Viết Bitte bestätigen Sie mir den Termin. (Xin bà xác nhận lịch hẹn cho tôi.) Đây là yêu cầu xác nhận, chưa phải bằng chứng lịch đã được xác nhận. Gắn cụm vào một tình huống có dữ kiện trước khi dùng cho bài viết tiếp.
25 phút chọn cụm và đối chiếu; thêm25–35 phút thực hành thay người nhận/ý định riêng. Nếu kẹt, lập bảng người nhận–việc cần làm–cụm nói trước, không học thuộc một email rồi thay tên.
''',
'writing-email':'''Chuẩn bị: đã làm bài đọc và cụm theo người nhận; dùng hồ sơ Lan bậc4 để giữ sự kiện quá khứ nhất quán. Đọc bài “Viết tin nhắn và email A2 theo nhiệm vụ”, nhất là kiểm ý, lời chào/kết và ngày giờ.
Viết một tin nhắn cho bạn và một email cho văn phòng theo phiếu của skills-checkpoint. Trước khi viết, lập bảng người nhận, việc đã xảy ra, việc đang đề nghị và điều chưa được xác nhận. Việc Lan lỡ tàu hôm thứBảy không tự trở thành nguyên nhân cô ấy bận thứBa.
Dùng câu chính ngắn nếu đủ ý; weil/Perfekt đã học chỉ dùng khi chức năng câu cần chúng. Sau lời chào email có dấu phẩy, mẫu dùng ich viết thường ở dòng thân thư; kết Mit freundlichen Grüßen không thêm dấu phẩy, tên ở dòng riêng.
Đếm từ theo khoảng trắng của phiếu nội bộ, rồi tự kiểm đúng người nhận, đủ ý, đúng ngày/giờ và trạng thái đề nghị. Khoảng từ ở bài này không phải quy tắc chung của mọi đề Goethe; luôn đọc yêu cầu của từng đề.
25 phút lập bảng và viết nháp; thêm45–60 phút sửa hai văn bản ở phiên thực hành riêng. Giữ bản đầu, bản sửa và lý do; nếu bản đầu đúng, đổi hai dữ kiện rồi chỉ rõ những câu phải cập nhật. Không nhận một điểm số tự chấm là bằng chứng đã được giáo viên hoặc AI chấm.
''',
}
SMS='Hallo Mai, gestern habe ich den Zug verpasst, weil der Bus zwanzig Minuten Verspätung hatte. Können wir uns am Montag um achtzehn Uhr vor der Bibliothek treffen? Viele Grüße Lan'
EMAIL='''Sehr geehrte Frau Becker,
ich habe gestern den Zug verpasst. Der Bus hatte zwanzig Minuten Verspätung. Am Dienstag um vierzehn Uhr habe ich leider keine Zeit. Ich arbeite dann. Kann ich die Unterlagen am Mittwoch um zehn Uhr abholen? Bitte bestätigen Sie mir den Termin.
Mit freundlichen Grüßen
Lan'''
CHECKPOINT='''Điều kiện vào: qua mốc bậc4; làm ba bài đọc, cụm theo người nhận và viết email. Bậc5 là chặng nội bộ, không tương đương chứng nhận CEFR.

Checklist:
- Tôi làm được: gắn ngày/giờ với đúng lớp, văn phòng hoặc hạn trả lời.
- Tôi làm được: chỉ một cụm nguồn cho câu đúng hoặc sai, và gọi tên thông tin còn thiếu khi chưa nêu.
- Tôi làm được: phân biệt lời đề nghị với lịch đã được xác nhận.
- Tôi làm được: chọn lời chào, đại từ và lời kết theo người nhận.
- Tôi làm được: giữ câu chuyện quá khứ nhất quán khi chuyển từ đoạn kể sang tin nhắn/email.
- Tôi làm được: kiểm đủ ý và khoảng từ theo nhiệm vụ cụ thể, không áp một mẫu cho mọi đề.
- Tôi làm được: lưu hai sửa đổi có lý do hoặc hai biến thể dữ kiện nếu bản đầu đã đúng.

Bài tự kiểm cố định:10 câu/15 phút, mỗi câu1 điểm; đạt ít nhất8/10. Câu cần giải thích phải có cả kết luận và căn cứ. Hai thông báo giả dưới đây độc lập với bài library và dự án Lan.

Thông báo D: Der Leseklub trifft sich am Mittwoch von 16 bis 17 Uhr in Raum 6. Das Büro ist mittwochs ab 9 Uhr geöffnet. Bitte melden Sie sich bis Montag, 12 Uhr, an. Für das Treffen brauchen Sie kein eigenes Buch. (Câu lạc bộ đọc gặp thứTư16–17giờ ở phòng6. Văn phòng mở thứTư từ9giờ. Xin đăng ký chậm nhất thứHai12giờ. Không cần sách riêng cho buổi gặp.)
Thông báo E: Wir bieten Ihnen eine Abholung am Freitag um 11 Uhr an. Bitte antworten Sie bis Donnerstag, 15 Uhr. Der Termin ist noch nicht bestätigt. Die Abholung kostet nichts. (Chúng tôi đề nghị đến nhận thứSáu11giờ. Xin trả lời chậm nhất thứNăm15giờ. Lịch chưa được xác nhận. Việc đến nhận không mất phí.)
1. Buổi câu lạc bộ bắt đầu9giờ: đúng, sai hay chưa nêu? Dẫn căn cứ.
2. Buổi câu lạc bộ kéo dài bao nhiêu phút? Ghi mốc đầu và cuối làm căn cứ.
3. Hạn đăng ký câu lạc bộ là ngày/giờ nào?
4. Người tham gia bắt buộc mang sách riêng: đúng, sai hay chưa nêu? Dẫn căn cứ.
5. Câu lạc bộ chuyển sang phòng6 vì phòng cũ hỏng: đúng, sai hay chưa nêu? Nêu thông tin còn thiếu nếu cần.
6. Trong E,11giờ thứSáu và15giờ thứNăm lần lượt là hai mốc gì?
7. E đã xác nhận lịch nhận: đúng, sai hay chưa nêu? Dẫn căn cứ.
8. E thu phí cho việc nhận giấy tờ: đúng, sai hay chưa nêu? Dẫn căn cứ.
9. Thay du bằng Sie trong Kannst du mir bitte antworten? Viết cả câu khi gửi bà Becker và dịch ý.
10. Chọn lời kết phù hợp email trang trọng cho bà Becker: Mit freundlichen Grüßen / Hallo Mai. Nêu vị trí tên người gửi.

Mini-project nối tiếp: mở ho-so-lan-b4. Trong phiên bài giả, hôm nay là Chủ nhật; hôm qua thứBảy Lan đã đến ga10:50 và lỡ tàu khởi hành đúng10:45, vì xe buýt chậm20phút. Chưa biết giờ tàu tiếp.
Dữ kiện mới cho bậc5: Lan rảnh thứHai18:00, muốn gặp Mai trước thư viện nhưng chưa biết Mai có rảnh không. Văn phòng khóa học của bà Becker đề nghị Lan đến nhận giấy tờ thứBa14:00; Lan làm việc thứBa14–17giờ nên muốn đề nghị thứTư10:00. Cả lịch gặp Mai và lịch nhận mới đều chưa được xác nhận. Việc lỡ tàu thứBảy là thông tin riêng, không phải nguyên nhân bận thứBa.
Đầu ra: một tin nhắn cho Mai25–35từ; một email cho bà Becker45–60từ; bảng dữ kiện và hai sửa đổi có lý do. Đếm từ theo khoảng trắng, tính cả lời chào/lời kết/tên, không tính dòng tiêu đề email. Đây là khoảng từ luyện nội bộ, không phải số từ bắt buộc của mọi đề thi.
Tin nhắn: kể đã lỡ tàu và lý do; đề nghị gặp thứHai18:00 trước thư viện dưới dạng hỏi, không báo đã hẹn xong. Email: kể ngắn sự cố đã qua; từ chối lịch thứBa14:00 vì làm việc; đề nghị thứTư10:00 đến nhận giấy tờ và yêu cầu xác nhận. Dùng người gửi Lan, giữ đúng người nhận và trạng thái đề nghị.

Mẫu sau khi tự viết (không phải đáp án duy nhất):
'''+'> '+SMS+'''

Dịch tin nhắn: Chào Mai, hôm qua mình đã lỡ tàu vì xe buýt chậm20phút. Chúng mình có thể gặp nhau thứHai18giờ trước thư viện không? Thân mến, Lan.

'''+ '\n'.join('> '+line+'  ' for line in EMAIL.splitlines())+'''

Dịch email: Kính gửi bà Becker, hôm qua tôi đã lỡ tàu. Xe buýt chậm20phút. Tiếc là thứBa14giờ tôi không rảnh. Khi đó tôi làm việc. Tôi có thể đến nhận giấy tờ thứTư10giờ không? Xin bà xác nhận lịch hẹn cho tôi. Trân trọng, Lan.
Mẫu tin nhắn30từ, email49từ theo cách đếm trên. Email đề nghị giờ mới bằng câu hỏi; không tự ghi lịch mới đã được đồng ý. Có thể viết cách khác nếu giữ dữ kiện, đủ ý và xưng hô phù hợp.

Tự chấm20điểm: tin nhắn6đ (sự cố1, nguyên nhân1, đúng ngày/giờ2, địa điểm1, hỏi thay vì báo đã xác nhận1); email8đ (sự cố và lý do quá khứ2, từ chối đúng lịch2, lý do bận1, đề nghị đúng ngày/giờ/việc nhận2, yêu cầu xác nhận1); lời chào/xưng hô/kết và câu hiểu được2đ; khoảng từ1đ (mỗi văn bản đúng khoảng0,5đ); hai sửa đổi có lý do3đ (mỗi sửa1,5đ). Nếu bản đầu không lỗi, đổi hai dữ kiện rồi giải thích các câu cần đổi thay vì tạo lỗi giả.
Qua mốc: bài kiểm ít nhất8/10 và dự án ít nhất16/20; bắt buộc không đổi sai ngày/giờ hoặc người nhận và không biến đề nghị thành lịch đã xác nhận. Lưu ho-so-lan-b5 với hai văn bản và nhật ký sửa để bậc cuối tự kiểm lại. Rubric do người học tự chấm; chưa có giáo viên hoặc bộ chấm tự động xác nhận chất lượng bài viết.
Nếu kẹt: tách bảng dữ kiện thành chuyện cũ/lịch đề nghị/lý do bận; viết một câu cho mỗi ý; chọn lời chào và động từ chia theo người nhận; cuối cùng mới đếm từ. Không sửa ngày/giờ để ép đủ số từ.

Đáp án bài kiểm:
1. Sai;16giờ mới là giờ câu lạc bộ,9giờ là văn phòng.
2. 60phút, từ16:00 đến17:00.
3. ThứHai12giờ: bis Montag, 12 Uhr.
4. Sai: brauchen Sie kein eigenes Buch, không cần sách riêng.
5. Chưa nêu; không có lý do hoặc lịch sử đổi phòng.
6. ThứSáu11giờ là lịch nhận được đề nghị; thứNăm15giờ là hạn trả lời.
7. Sai: noch nicht bestätigt, chưa được xác nhận.
8. Sai: kostet nichts, không mất phí.
9. Können Sie mir bitte antworten? (Bà có thể vui lòng trả lời tôi không?) Sie đi với können, không phải kannst.
10. Mit freundlichen Grüßen; tên người gửi ở dòng riêng bên dưới, lời kết không thêm dấu phẩy.

Nếu chưa đạt: câu1–6 ôn “Đọc hiểu văn bản ngắn” và bài đọc bằng bằng chứng; câu7–8 ôn phủ định/trạng thái ở bài đọc; câu9 ôn “Mẫu câu hẹn lịch, phàn nàn, mời” cùng modal; câu10 ôn “Viết email và tin nhắn A2”; lỗi dự án về chuyện cũ quay lại mốc bậc4. Kiểm lại đúng bài bằng tên trong path, không chỉ chép đáp án.
25phút mốc:15phút làm,5phút đối chiếu,5phút ghi lỗi. Mini-project60–90phút ở phiên thực hành riêng. Deck cụm A2 dùng ôn; domain reading toàn ngân hàng chưa lọc theo bậc và không tự chấm hai văn bản, nên không thay phiếu cố định hoặc rubric này.
'''
def clean(s):
    s=re.sub(r'(?<=[^\W\d_Bb])(?=\d)|(?<=\d)(?=[^\W\d_])',' ',s)
    s=re.sub(r'(thứ|Thứ)(Hai|Ba|Tư|Năm|Sáu|Bảy)',r'\1 \2',s)
    return re.sub(r'(?<=\w)\(',' (',s)
def main():
    target=E/'b5-path-review.json';assert not target.exists(),'Already applied'
    p=R/'path.yaml';text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);after=copy.deepcopy(before)
    previous=json.loads((E/'b4-path-review.json').read_text(encoding='utf-8'));assert before==previous['after']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==previous['after_sha256']
    ch=next(c for c in after['chapters'] if c['id']=='skills')
    for l in ch['lessons']:l['guide']=clean(GUIDES[l['id']])
    slug='reading-evidence-and-short-texts';article=R/'library'/(slug+'.md')
    resource=dict(title=yaml.safe_load(article.read_text(encoding='utf-8').split('---',2)[1])['title'],url='/library/de/'+slug)
    ch['lessons'][0].setdefault('resources',[]).insert(0,resource)
    writing=dict(title=yaml.safe_load((R/'library/a2-writing-and-messages.md').read_text(encoding='utf-8').split('---',2)[1])['title'],url='/library/de/a2-writing-and-messages')
    ch['lessons'].append(dict(id='skills-checkpoint',title='Mốc: Bậc 5 — Đọc và viết theo người nhận',minutes=25,guide=clean(CHECKPOINT),resources=[resource,writing],deck='de-phrases-a2',domain='reading'))
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest();p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    log=dict(status='applied-no-seed',before=before,after=after,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),existing_ids_preserved=35,new_ids=['skills-checkpoint'],changed_guide_ids=list(GUIDES),new_library=[dict(slug=slug,sha256=hashlib.sha256(article.read_bytes()).hexdigest())],seeded=False,deployed=False)
    target.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(lessons=36,minutes=900,sms_words=len(SMS.split()),email_words=len(EMAIL.split()))))
if __name__=='__main__':main()
