"""Summarize the recorded places-card review; does not mutate course sources."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
evidence = root / 'practice/runtime-evidence'
def load(name):
    return json.loads((evidence / name).read_text(encoding='utf-8-sig'))

review = load('places-card-review.json')
check = load('places-cards-check.json')
npm = load('places-cards-npm-checks.json')
assert check['passed'] and npm['validate'] == npm['content_check'] == 0
classification = {
    'eins': 'Đổi ví dụ minh họa; câu cũ không sai ngữ pháp.',
    'zehn': 'Làm rõ bản dịch khoảng thời gian; câu Đức giữ nguyên.',
    'tausend': 'Sửa ký hiệu IPA: thêm dấu âm tiết ở n theo nguồn.',
    'der Erste': 'Làm rõ danh từ hóa viết hoa và dạng trước tên tháng viết thường.',
    'Viertel nach': 'Bổ sung quan hệ với mốc giờ; nghĩa cũ thiếu chi tiết.',
    'die Miete': 'Đổi cách diễn đạt cho trực tiếp, không kết luận câu cũ bất khả dụng.',
    'der Vermieter': 'Sửa nghĩa quá hẹp: bên cho thuê không nhất thiết là chủ sở hữu.',
    'die Kreuzung': 'Sửa nghĩa quá hẹp: không chỉ giao lộ bốn nhánh.',
    'das Gleis': 'Phân biệt đường tàu và sân đón khách Bahnsteig; đổi ví dụ khởi hành.',
    'die Polizei': 'Sửa khẳng định tuyệt đối sai về số nhiều: có Polizeien ở nghĩa cơ quan.',
}
def cell(value):
    return str(value).replace('|', '\\|').replace('\n', '<br>')

lines = ['# Review thẻ số đếm, thời gian, nhà ở và thành phố', '',
    'Đã đọc từng thẻ: de-numbers-time 41, de-home 32, de-city 36; tổng 109. '
    'Sửa 10 thẻ/14 field back, reading hoặc example; giữ nguyên front, deck, thứ tự và tags. '
    'Bản trước/sau cùng ghi chú cho cả 109 thẻ nằm trong '
    '[places-card-review.json](practice/runtime-evidence/places-card-review.json).', '',
    '| Thẻ | Field | Trước → sau | Phân loại và lý do |',
    '|---|---|---|---|']
for row in review['rows']:
    if not row['changed_fields']:
        continue
    changes = '<br>'.join(f"{field}: {cell(row['before'][field])} → {cell(row['after'][field])}"
                          for field in row['changed_fields'])
    lines.append(f"| {row['front']} | {', '.join(row['changed_fields'])} | {changes} | {classification[row['front']]} |")
lines += ['', '## Những dạng được giữ', '',
    'Dusche giữ /ˈduːʃə/: Duden ghi cả dạng dài này và /ˈdʊʃə/. Không sửa một biến thể hợp lệ '
    'chỉ vì quen biến thể khác. Balkon giữ dạng phát âm và số nhiều hiện có. '
    'Post giữ nghĩa bưu điện/doanh nghiệp bưu chính không có số nhiều; nguồn đúng là '
    'Post_Unternehmen, không phải mục đồng hình der Post (bài đăng). '
    'Viertel có biến thể phát âm/cách nói giờ theo vùng; bản sửa không áp một dạng cho mọi vùng.', '',
    '## Kiểm chứng', '',
    '- 13 trang nguồn Duden GET 200; URL, metadata và hash ở '
    '[places-card-source-check.json](practice/runtime-evidence/places-card-source-check.json).',
    '- Audio nguồn tausend và Dusche chạy đến hết; không phải kiểm âm học độc lập hay chấm phát âm người học.',
    '- Giao diện Review thật: 109 thẻ × desktop/mobile/dark = 327 lượt, 654 mặt; '
    'IPA/nghĩa/ví dụ khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 30 ảnh của 10 thẻ sửa; '
    'đã xem trực tiếp thêm ảnh mobile der Erste và das Gleis. API và rating dùng fixture, không ghi D1.',
    '- Script so toàn bộ 681 ID với snapshot: giữ 681, thêm 0, xóa 0, đổi 0. '
    'Lịch sử hai lô được dựng lại bằng card_review_state.py thay vì bỏ qua thay đổi ở deck ngoài lô đầu.',
    '- npm run validate và npm run content:check đều exit 0; log ở places-cards-npm-checks.json. Không seed/deploy.', '',
    '## Phạm vi còn lại', '',
    'Cộng hai lô: 174/681 thẻ đã review, 14 thẻ/19 field đã sửa, 522 lượt render/1044 mặt. '
    'Còn 507 thẻ; chưa kết luận toàn track hết trùng ý. Mười đề xuất stem ngân hàng vẫn chưa áp dụng, '
    'không thuộc quyền duyệt hai câu Q9/Q10 trước đó.', '',
    'Cần review độ phủ theo bậc: chưa có thẻ elf riêng; dạng bất quy tắc 16/17/60/70, '
    'ngày trong tuần và 12 tháng cần bài truy hồi phù hợp. Một thẻ tổng quan tháng không tương đương '
    '12 mục đã kiểm riêng. Stockwerk cần ngữ cảnh quy ước đếm tầng trước khi đối chiếu với Việt Nam. '
    'Chưa thêm thẻ hay đổi mốc bậc trong lô này.', '']
(root / 'places-cards-review.md').write_text('\n'.join(lines), encoding='utf-8')

progress = root / 'review-progress.md'
text = progress.read_text(encoding='utf-8')
marker = '## Lô thẻ số đếm, thời gian, nhà ở và thành phố'
if marker not in text:
    text += '\n' + marker + '\n\n' + (
        'Đã review thêm 109 thẻ, sửa 10 thẻ/14 field; tổng hiện tại 174/681 thẻ đã review, '
        'còn 507. Giữ nguyên toàn bộ 681 ID. Giao diện 327 lượt/654 mặt đạt; '
        '13 trang nguồn trả 200, hai audio chạy hết. Validate/content:check trả 0. '
        'Xem places-cards-review.md và places-cards-check.json. Mười stem đề xuất vẫn chưa áp dụng; '
        'không seed/deploy. Các thống kê ở lô trước là phạm vi lịch sử của riêng lô đó.\n')
    text = text.replace('Trạng thái: đã review',
        'Tiến độ thẻ hiện tại: **174/681** đã review, còn **507**; 14 thẻ/19 field đã sửa, không đổi ID.\n\nTrạng thái: đã review', 1)
    progress.write_text(text, encoding='utf-8')

audit = root / 'source-audit.md'
text = audit.read_text(encoding='utf-8')
if '# Đối chiếu thẻ số đếm, nhà ở và thành phố' not in text:
    urls = sorted({url for row in review['rows'] for url in row['targeted_sources']})
    text += ('\n# Đối chiếu thẻ số đếm, nhà ở và thành phố\n\n'
             'Review 109 thẻ, sửa 10. Mười ba URL dưới đây GET 200; metadata/hash ở '
             'places-card-source-check.json. Giữ cả biến thể Dusche dài được Duden ghi nhận; '
             'phân biệt Post_Unternehmen với der Post (bài đăng), Gleis với Bahnsteig. '
             'Audio tausend/Dusche chạy hết nhưng không thay thế kiểm âm học. '
             'Bảng trước/sau và phân loại sửa sự thật/làm rõ nằm ở places-cards-review.md.\n\n')
    text += '\n'.join('- ' + url for url in urls) + '\n'
    audit.write_text(text, encoding='utf-8')

path = root / 'lecture-review-validation.json'
validation = json.loads(path.read_text(encoding='utf-8-sig'))
validation['places_cards_review'] = check
validation['foundation_cards_review'] = load('foundation-cards-check.json')
validation['protected_id_audit'] = load('protected-id-check.json')
validation['bank_review'] = load('bank-review-check.json')
validation['latest_npm'] = npm
validation['card_review_totals'] = dict(reviewed=174, remaining=507, changed_cards=14,
                                      changed_fields=19, render_presentations=522, render_faces=1044)
validation['next_work'] = [
    'Review coverage of29 path lessons and add missing instruction/practice by stage',
    'Review remaining507 cards;174 reviewed with14 stable-ID corrections and targeted dictionary checks',
    'Await explicit approval for ten proposed bank stems;do not apply pending replacements',
    'Complete stage difficulty targets, checkpoints and month mapping after coverage review',
]
validation['full_track_review_complete'] = False
path.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Recorded109-card batch;174 reviewed,507 remaining;course sources unchanged.')
