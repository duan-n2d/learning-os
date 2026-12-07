"""Record verified daily-card results without changing course sources."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
review=read('daily-card-review.json');check=read('daily-cards-check.json');npm=read('daily-cards-npm-checks.json')
assert check['passed'] and npm['validate']==npm['content_check']==0
reasons={
'das Wasser':'Bổ sung dạng số nhiều thường gặp hơn; Wasser cũ vẫn được nguồn chấp nhận, không phải sửa một dạng sai.',
'die Schokolade':'Làm rõ quan hệ tặng/nhận; câu cũ với von không sai, bản dịch “của bà” dễ lệch sang sở hữu.',
'das Salz':'Khẳng định không số nhiều chỉ đúng ở nghĩa muối ăn; nghĩa hóa học có Salze.',
'der Euro':'Làm rõ đơn vị cent trong cách đọc giá; câu Đức không đổi.',
'der Pullover':'Làm rõ kiểu áo chui đầu, không đồng nhất mọi chất liệu với len tự nhiên.',
'der Rock':'Sửa giới hạn nghĩa sai: chân váy không nhất thiết ngắn.',
'die Ferien':'Mở rộng phạm vi nghĩa; nghỉ học là cách dùng thường gặp, không phải nghĩa duy nhất.',
'das Visum':'Đổi tình huống minh họa sang hiệu lực thị thực của một nhân vật. Câu cũ có thể đúng với nhân vật cụ thể; không đủ dữ kiện để kết luận yêu cầu nhập cảnh.',
'das WLAN':'Sửa lỗi sự thật về số nhiều: WLANs. Giữ IPA hiện có, vì nguyên âm dài được nguồn chấp nhận.',
}
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')
lines=['# Review thẻ ăn uống, mua sắm và du lịch','',
'Đã đọc từng thẻ trong de-food (42), de-shopping-clothes (32), de-travel-hotel (30): '
'104 thẻ. Sửa 9 thẻ/10 field; không đổi front, reading, tags, deck hoặc thứ tự. '
'Mỗi thẻ đều có ghi chú giữ/sửa riêng, bản trước/sau và ID ở '
'[daily-card-review.json](practice/runtime-evidence/daily-card-review.json).','',
'| Thẻ | Field | Trước → sau | Lý do và loại sửa |','|---|---|---|---|']
for row in review['rows']:
    if row['changed_fields']:
        changes='<br>'.join(f"{k}: {cell(row['before'][k])} → {cell(row['after'][k])}" for k in row['changed_fields'])
        lines.append(f"| {row['front']} | {', '.join(row['changed_fields'])} | {changes} | {reasons[row['front']]} |")
lines+=['','## Đối chiếu và quyết định giữ','',
'[Wasser](https://www.duden.de/rechtschreibung/Wasser), '
'[Salz](https://www.duden.de/rechtschreibung/Salz) và '
'[WLAN](https://www.duden.de/rechtschreibung/WLAN) được đối chiếu riêng về phạm vi số nhiều. '
'Không thêm số nhiều giả cho mọi danh từ chất hoặc bỏ dạng Wasser hợp lệ. '
'[Rock](https://www.duden.de/rechtschreibung/Rock_Kleidungsstueck), '
'[Pullover](https://www.duden.de/rechtschreibung/Pullover) và '
'[Ferien](https://www.duden.de/rechtschreibung/Ferien) là căn cứ cho các giới hạn nghĩa.', '',
'Giữ trọng âm đầu của Kaffee; nguồn còn ghi dạng trọng âm cuối. '
'Giữ nguyên âm dài trong WLAN và trọng âm nacht của Übernachtung. '
'Butter giữ không số nhiều ở nghĩa thực phẩm. Visum giữ số nhiều Visa hợp lệ, không bắt '
'bổ sung mọi biến thể chỉ vì nguồn còn ghi Visen. Bản sửa ví dụ visa không xác minh hoặc đưa ra tư vấn nhập cảnh.','',
'## Kiểm chứng hiện hành','',
'- 10 trang Duden GET 200; URL, IPA/trọng âm và hash tại daily-card-source-check.json. '
'Audio WLAN/Kaffee đã chạy đến hết trong Chrome; không phải chấm âm học hay phát âm người học.',
'- Review React thật: đủ 104 thẻ ở desktop/mobile/dark, 312 lượt/624 mặt. '
'Nghĩa/IPA/ví dụ khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 27 ảnh của 9 thẻ sửa; '
'đã xem trực tiếp ảnh mobile Wasser/WLAN. API và rating bị chặn bằng fixture, không ghi D1.',
'- Script dựng lại cả 681 thẻ từ snapshot và ba ledger: giữ 681 ID, thêm/xóa/đổi 0. '
'Ngân hàng vẫn chỉ có hai ngoại lệ stem Q9/Q10 đã duyệt; 10 đề xuất bổ sung chưa áp dụng.',
'- npm run validate và npm run content:check đều exit 0. Bằng chứng ở '
'[daily-cards-check.json](practice/runtime-evidence/daily-cards-check.json) và daily-cards-npm-checks.json. '
'Không seed/deploy.','',
'## Phạm vi còn lại','',
'Cộng ba lô: 278/681 thẻ đã review, còn 403; sửa 23 thẻ/29 field, '
'834 lượt render/1668 mặt. Chưa kết luận toàn bộ thẻ hoặc ngân hàng hết trùng ý. '
'Các thẻ Glas/Tasse và Kleid/Rock giữ mục tiêu khác nhau; Ticket/Fahrkarte, '
'Karte/Speisekarte cần giữ ngữ cảnh nghĩa khi ghép vào mốc bậc, không thêm front đồng nghĩa mới để tăng số lượng.', '',
'Độ phủ cần bổ sung sau khi rà các deck còn lại: bài xử lý yêu cầu món ăn/dị ứng, '
'hỏi giá–đổi cỡ–thanh toán và hội thoại đặt phòng có dữ kiện cụ thể. '
'Thẻ từ vựng không tự chứng minh kỹ năng xử lý hội thoại hoặc nghe/nói. '
'Mốc bậc, difficulty mục tiêu, lesson chuẩn bị và month vẫn đang làm; không nghiệm thu track ở lô này.','']
(R/'daily-cards-review.md').write_text('\n'.join(lines),encoding='utf-8')

progress=R/'review-progress.md';s=progress.read_text(encoding='utf-8')
s=s.replace('**174/681** đã review, còn **507**; 14 thẻ/19 field đã sửa','**278/681** đã review, còn **403**; 23 thẻ/29 field đã sửa')
marker='## Lô thẻ ăn uống, mua sắm và du lịch'
if marker not in s:
    s+='\n'+marker+'\n\nĐã review thêm104 thẻ,sửa9 thẻ/10field; tổng278/681,còn403. '
    s+='Giữ681ID,không thêm/xóa/đổi. Kiểm312 lượt/624mặt đạt;10trang nguồn200,2audio chạy hết. '
    s+='Validate/content:check trả0. Xem daily-cards-review.md. Mười stem vẫn chưa áp dụng;không seed/deploy.\n'
progress.write_text(s,encoding='utf-8')

audit=R/'source-audit.md';s=audit.read_text(encoding='utf-8')
marker='# Đối chiếu thẻ ăn uống, mua sắm và du lịch'
if marker not in s:
    s+='\n'+marker+'\n\nReview104 thẻ,sửa9. Không xem Wasser cũ là dạng sai; '
    s+='giới hạn Salz theo nghĩa,không phủ định WLANs. Giữ biến thể Kaffee/WLAN/Übernachtung theo nguồn. '
    s+='Mười trang GET200,metadata/hash tại daily-card-source-check.json;audio2mẫu chạy hết. '
    s+='Không chấm phát âm hoặc xác minh yêu cầu nhập cảnh từ ví dụ Visum. '
    s+='Bảng trước/sau ở daily-cards-review.md.\n\n'
    s+='\n'.join('- '+u for u in sorted({u for row in review['rows'] for u in row['targeted_sources']}))+'\n'
audit.write_text(s,encoding='utf-8')

path=R/'lecture-review-validation.json';v=json.loads(path.read_text(encoding='utf-8-sig'))
v['status']='partial-track-278-cards-reviewed-ten-bank-stems-pending'
v['daily_cards_review']=check
v['foundation_cards_review']=read('foundation-cards-check.json')
v['places_cards_review']=read('places-cards-check.json')
v['protected_id_audit']=read('protected-id-check.json')
v['bank_review']=read('bank-review-check.json')
v['latest_npm']=npm
v['card_review_totals']=dict(reviewed=278,remaining=403,changed_cards=23,changed_fields=29,render_presentations=834,render_faces=1668)
v['next_work']=[
    'Review remaining403 cards and resolve semantic overlap without duplicating learning targets',
    'Review coverage of29 path lessons and add missing instruction/practice by stage',
    'Await explicit approval for ten proposed bank stems;do not apply pending replacements',
    'Complete stage difficulty targets,checkpoints and month mapping after coverage review',
]
v['full_track_review_complete']=False
path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded104-card batch;278 reviewed,403 remaining;course sources unchanged.')
