"""Publish verified review scope,including the unapplied Grad correction."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
log=read('life-card-review.json');check=read('life-cards-check.json');npm=read('life-cards-npm-checks.json')
assert check['passed'] and not check['batch_accepted'] and npm['validate']==npm['content_check']==0
reasons={
'der Finger':'Làm rõ bản dịch: cắt vào ngón tay không đồng nghĩa ngón tay đứt rời.',
'die Krankheit':'Dùng “cúm” cho Grippe, phân biệt từ đang học Erkältung (cảm lạnh).',
'das Fieber':'Sửa khẳng định tuyệt đối về số nhiều. Duden có Fieber số nhiều nhưng hiếm; ví dụ thông thường vẫn số ít.',
'der Husten':'Làm rõ nghĩa ho/tình trạng ho; “cơn ho” không làm Husten thành danh từ đếm cơn.',
'der Ausflug':'Làm rõ chuyến đi chơi ngắn, thường trong ngày; bỏ giới hạn cứng trong ngày.',
'schwimmen':'Giữ cả hai trợ động từ hợp lệ và thêm điều kiện chỉ đích chuyển chỗ dùng sein. Không biến mọi hoạt động bơi thành cùng một mẫu.',
'gern':'Sửa quy tắc vị trí quá cứng; gern là trạng từ và không bắt buộc luôn sau động từ. Ví dụ hiện có vẫn hợp lệ.',
'der Lebenslauf':'Làm rõ tương đương CV trong xin việc, không áp yêu cầu biểu mẫu sơ yếu của Việt Nam; không phải sửa lỗi ngữ pháp câu Đức.',
'die Schule':'Làm rõ nghĩa buổi học bắt đầu; câu Đức giữ nguyên.',
}
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')
lines=['# Review thẻ thời tiết, sức khỏe, sở thích và công việc','',
'Đã đọc từng thẻ: de-weather-seasons 29, de-health-body 31, de-hobbies 27, de-work-school 34; '
'tổng 121. Áp dụng 9 sửa/10 field back hoặc example, không đổi front/reading/tags. '
'Có một lỗi front chưa áp dụng: **das Grad**. Vì vậy “đã review” không đồng nghĩa lô này đã nghiệm thu. '
'Bản trước/sau và ghi chú riêng cho 121 thẻ: '
'[life-card-review.json](practice/runtime-evidence/life-card-review.json).','',
'| Thẻ | Field | Trước → sau | Lý do |','|---|---|---|---|']
for row in log['rows']:
    if row['changed_fields']:
        changes='<br>'.join(f"{k}: {cell(row['before'][k])} → {cell(row['after'][k])}" for k in row['changed_fields'])
        lines.append(f"| {row['front']} | {', '.join(row['changed_fields'])} | {changes} | {reasons[row['front']]} |")
lines+=['','## Lỗi front chờ duyệt','',
'[Duden: Grad](https://www.duden.de/rechtschreibung/Grad) ghi giống đực, số nhiều Grade, '
'nhưng dùng Grad sau số đo. Đề xuất sửa das Grad → der Grad và làm rõ back. '
'ID s_36f5545d069eb6fe → s_bf4955d88196699a. Đề xuất B vì giữ thẻ sai rồi thêm thẻ mới '
'sẽ tiếp tục dạy sai và tạo hai thẻ cùng mục tiêu. Bảng duyệt tại '
'[card-review-decisions.md](card-review-decisions.md); chưa áp dụng, chưa seed.', '',
'## Đối chiếu và giới hạn','',
'[Fieber](https://www.duden.de/rechtschreibung/Fieber) và '
'[Husten](https://www.duden.de/rechtschreibung/Husten) được xét ở phạm vi nghĩa của thẻ. '
'Các câu khám bệnh, thuốc và viên thuốc là ví dụ ngôn ngữ của nhân vật giả; '
'không kiểm chứng phác đồ, liều dùng hay chẩn đoán người học.', '',
'[gern](https://www.duden.de/rechtschreibung/gern) là trạng từ. '
'Ví dụ đối chiếu vị trí có thể tự tạo từ kiến thức đã học: Ich lese gern. / '
'Ich sage, dass ich gern lese. (Tôi thích đọc. / Tôi nói rằng tôi thích đọc.) '
'Câu sau cần học Nebensatz trước khi đưa vào mốc làm bài, không dùng làm đầu vào cho bậc chưa học.', '',
'[IDS: schwimmen](https://grammis.ids-mannheim.de/fragen/86) và '
'[Duden: schwimmen](https://www.duden.de/rechtschreibung/schwimmen) giải thích khác biệt sein/haben '
'theo cách dùng. Không chấm mọi hat geschwommen là sai. Những ghi chú trợ động từ trên thẻ '
'cần gắn bài chuẩn bị Perfekt trong path; lô này chưa hoàn tất việc chia bậc.', '',
'Giữ IPA hiện có cho Fitnessstudio vì chưa có bản IPA đầy đủ từ trang nguồn để loại trừ biến thể. '
'Việc mở được trang từ điển không chứng minh độc lập từng âm của 121 thẻ.', '',
'## Kiểm chứng','',
'- 11 trang nguồn trả 200: 10 Duden và một IDS. Python gặp lỗi kho chứng chỉ cục bộ với IDS; '
'đã mở lại bằng Chrome, dùng xác minh chứng chỉ mặc định, không tắt TLS. Giữ lỗi ban đầu tại '
'life-card-source-initial-check.json; kết quả hiện hành tại life-card-source-check.json.',
'- Audio Grad/Fieber chạy đến hết; không chấm phát âm người học hoặc giới tính ngữ pháp từ audio.',
'- React Review thật: 121 thẻ × desktop/mobile/dark = 363 lượt, 726 mặt; '
'text khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 27 ảnh của 9 thẻ sửa; '
'đã xem trực tiếp ảnh mobile gern/Lebenslauf. API và rating dùng fixture, không ghi D1.',
'- Script dựng lại toàn bộ thẻ từ snapshot + bốn ledger: giữ 681 ID, đổi/thêm/xóa 0. '
'Đề xuất Grad vẫn đúng trạng thái pending và khớp SHA nguồn hiện tại.',
'- npm run validate và npm run content:check đều exit 0. Bằng chứng: '
'[life-cards-check.json](practice/runtime-evidence/life-cards-check.json), life-cards-npm-checks.json. '
'Đạt kiểm kỹ thuật không xóa lỗi front đang chờ duyệt. Không seed/deploy.', '',
'## Tiến độ còn lại','',
'399/681 thẻ đã review, còn 282; tổng 32 thẻ/39 field đã sửa, giữ ID. '
'Một lỗi front chưa sửa; 10 stem ngân hàng cũng chưa áp dụng. Tổng kiểm thẻ qua bốn lô: '
'1197 lượt/2394 mặt. Chưa kết luận toàn track hết trùng ý hoặc đủ độ phủ bậc.', '',
'Cần hoàn tất các deck ngữ pháp/động từ/tính từ còn lại, rồi ánh xạ điều kiện vào '
'cho từng lesson, checkpoint, difficulty mục tiêu và month. Các cặp danh từ/cụm câu như '
'Regen/es regnet, Sonne/die Sonne scheint giữ mục tiêu khác nhau; mốc cần kiểm cả từ và '
'cấu trúc, không thêm thẻ trùng chỉ để tăng số lượng.', '']
(R/'life-cards-review.md').write_text('\n'.join(lines),encoding='utf-8')

p=R/'review-progress.md';s=p.read_text(encoding='utf-8')
s=s.replace('**278/681** đã review, còn **403**; 23 thẻ/29 field đã sửa','**399/681** đã review, còn **282**; 32 thẻ/39 field đã sửa')
marker='## Lô thời tiết, sức khỏe, sở thích và công việc'
if marker not in s:s+='\n'+marker+'\n\nReview121 thẻ,sửa9 thẻ/10field; tổng399/681,còn282. Giữ681ID. Một lỗi front das Grad chờ duyệt riêng: lô chưa nghiệm thu. Kiểm363 lượt/726mặt đạt,11 trang nguồn200,2audio chạy hết. Validate/content:check trả0. Xem life-cards-review.md; không seed/deploy.\n'
p.write_text(s,encoding='utf-8')
p=R/'source-audit.md';s=p.read_text(encoding='utf-8')
marker='# Đối chiếu thời tiết, sức khỏe, sở thích và công việc'
if marker not in s:
    s+='\n'+marker+'\n\n121 thẻ đã review;9 sửa giữ ID,một lỗi front Grad chưa áp dụng. '
    s+='Nguồn về giống/số Grad, số nhiều hiếm Fieber và trợ động từ schwimmen ghi tại life-cards-review.md. '
    s+='11 URL200;IDS dùng Chrome với TLS mặc định sau lỗi kho chứng chỉ Python. '
    s+='Không coi trang từ điển là kiểm âm học mọi IPA hoặc các ví dụ thuốc là hướng dẫn điều trị.\n\n'
    s+='\n'.join('- '+u for u in sorted({u for row in log['rows'] for u in row['targeted_sources']}))+'\n'
p.write_text(s,encoding='utf-8')
p=R/'lecture-review-validation.json';v=json.loads(p.read_text(encoding='utf-8-sig'))
v['status']='partial-track-399-cards-reviewed-one-front-error-pending'
v['life_cards_review']=check
v['foundation_cards_review']=read('foundation-cards-check.json')
v['daily_cards_review']=read('daily-cards-check.json')
v['protected_id_audit']=read('protected-id-check.json');v['bank_review']=read('bank-review-check.json');v['latest_npm']=npm
v['card_review_totals']=dict(reviewed=399,remaining=282,changed_cards=32,changed_fields=39,unresolved_card_front_errors=1,render_presentations=1197,render_faces=2394)
v['pending_card_front_replacements']=1
v['next_work']=['Review remaining282 grammar/verb/adjective cards and semantic overlap','Await explicit approval for Grad front migration and ten bank stems;leave pending changes unapplied','Complete stage prerequisites,coverage,checkpoints,difficulty targets and month mapping']
v['full_track_review_complete']=False
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded121-card review;399 reviewed,282 remaining;Grad unresolved.')
