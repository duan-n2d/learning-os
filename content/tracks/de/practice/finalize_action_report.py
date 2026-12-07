"""Summarize verified verb-card changes and retain unfinished-track scope."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
log=read('action-card-review.json');check=read('action-cards-check.json');npm=read('action-cards-npm-checks.json')
assert check['passed'] and npm['validate']==npm['content_check']==0
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')
lines=['# Review thẻ động từ','',
'Đã đọc từng thẻ: de-verbs-50 55, de-modal-verbs 25, de-separable-verbs 29; tổng109. '
'Sửa/bổ sung28 thẻ/29field, trong đó18field là IPA còn thiếu. Sửa thêm một description của deck. '
'Giữ nguyên mọi front/deck/thứ tự/tags và ID. Bản trước/sau đầy đủ, ghi chú giữ/sửa cho109 thẻ: '
'[action-card-review.json](practice/runtime-evidence/action-card-review.json).','',
'| Thẻ | Field | Trước → sau | Ghi chú review |','|---|---|---|---|']
for row in log['rows']:
    if row['changed_fields']:
        changes='<br>'.join(f"{k}: {cell(row['before'].get(k,'(chưa có)'))} → {cell(row['after'][k])}" for k in row['changed_fields'])
        lines.append(f"| {row['front']} | {', '.join(row['changed_fields'])} | {changes} | {row['review_note']} |")
lines+=['','## Quy tắc đã làm rõ','',
'[vorbereiten](https://www.duden.de/rechtschreibung/vorbereiten) và '
'[anprobieren](https://www.duden.de/rechtschreibung/anprobieren) giữ Partizip II đúng '
'vorbereitet/anprobiert. Description cũ “có -ge- ở giữa” thiếu ngoại lệ, đã đổi thành '
'“vị trí ge- hoặc trường hợp không thêm ge-”. Đây là sửa quy tắc quá rộng; không phải '
'sửa hai phân từ cũ vì chúng vốn đúng.', '',
'[fahren](https://www.duden.de/rechtschreibung/fahren) được phân biệt theo cách dùng: '
'đi bằng phương tiện với sein, lái một phương tiện làm tân ngữ với haben. Ví dụ thẻ '
'giữ nghĩa đi tàu. [werden](https://www.duden.de/rechtschreibung/werden_Vollverb) '
'được làm rõ động từ chính/werden + nguyên mẫu; không coi mọi nghĩa “sẽ” có cùng phân từ geworden.', '',
'[möchten](https://www.duden.de/rechtschreibung/moegen) được chỉ rõ là KonjunktivII của mögen. '
'Không tạo động từ quá khứ möchtete. Sửa back của kennen/gefallen/abholen là mở rộng hoặc '
'làm rõ nghĩa; bản cũ không sai toàn bộ. Antworten được dịch “chậm nhất vào thứSáu”, '
'không loại trừ ngày thứSáu. Schwester có thể là chị hoặc em gái.', '',
'Hai thẻ nicht müssen được tách trọng tâm: Du musst nicht kommen đối chiếu không cần '
'với cấm; Ich muss das nicht machen có thêm đối chiếu phạm vi việc làm/hômnay. '
'Ví dụ cũ của thẻ sau chỉ nói không cần làm hômnay, không minh họa đúng đầy đủ nghĩa front. '
'Không coi các câu hiện tại/quákhứ như kann/konnte là trùng chỉ vì cùng hành động kommen; '
'mốc cần kiểm năng lực phân biệt thì.', '',
'## IPA và giới hạn','',
'18 câu mẫu trước đây chưa có reading, đã bổ sung bản chép IPA rộng để hỗ trợ đọc. '
'Đây là bản hướng dẫn do người biên soạn viết, không phải kết quả phân tích âm học 18 bản ghi. '
'Trọng âm từ trong IPA không cố định mọi ngữ điệu câu, cách nối âm, giảm âm hay biến thể vùng. '
'Từ wiederholen ở câu nhờ nhắc lại có trọng âm ở holen, không tách như nghĩa lấy lại.', '',
'Giữ hat gesessen/gestanden/gelegen là các dạng dùng được. '
'[Duden về trợ động từ](https://www.duden.de/sprachwissen/sprachratgeber/Perfektbildung-mit-haben-oder-sein) '
'còn ghi biến thể sein theo vùng; không chấm chúng sai chỉ vì thẻ đang đưa một mẫu. '
'Giữ ist umgezogen ở nghĩa chuyển nhà, không suy cho sich umziehen thay đồ.', '',
'## Kiểm chứng','',
'-15 trang nguồn Duden trả200. URL chung wollen ban đầu404; đã thay bằng mục từ '
'wollen_moechten_wuenschen đúng nghĩa và xác minh200. Giữ kết quả ban đầu tại '
'action-card-source-initial-check.json, bản hiện hành action-card-source-check.json.',
'-Audio vorbereiten/anprobieren chạy đến hết trong Chrome; không chấm phát âm người học.',
'-React Review thật:109 thẻ × desktop/mobile/dark =327 lượt/654 mặt; text/IPA/ví dụ '
'khớp nguồn, không tràn ngang hoặc lỗiJavaScript. Lưu84 ảnh của28 thẻ sửa; đã xem trực tiếp '
'mobile fahren và Ich muss das nicht machen. API/rating dùng fixture, không ghiD1. '
'Kiểm này không bao phủ giao diện trình bày description của deck.',
'-Script dựng lại681 thẻ từ snapshot +5ledger và một sửa metadata có bản trước/sau: '
'giữ681ID, đổi/thêm/xóa0. Mô tả deck không tham gia tính ID thẻ.',
'-npm run validate và npm run content:check đều exit0. Bằng chứng tại '
'[action-cards-check.json](practice/runtime-evidence/action-cards-check.json) và action-cards-npm-checks.json. '
'Không seed/deploy.','',
'## Còn lại','',
'Tổng508/681 thẻ đã review, còn173: adjectives53, connectors25, grammar-patterns29, '
'prepositions28, phrases-a2 38. Qua5lô đã sửa60thẻ/68field và một description; '
'1524lượt render/3048mặt. Một lỗi front Grad và10stem ngân hàng vẫn chưa áp dụng.', '',
'Chưa nghiệm thu toàn track hoặc kết luận hết trùng ý từ kiểm front chuẩn hóa. '
'Sau173thẻ còn lại cần đối chiếu path/chapter theo điều kiện vào: động từ tách và modal '
'trước các bài dùng chúng, Perfekt trước bài yêu cầu tự chia phân từ, rồi mốc bậc, '
'difficulty mục tiêu và month. Giờ path hiện tại không thay thế tổng giờ học cộng thực hành.', '']
(R/'action-cards-review.md').write_text('\n'.join(lines),encoding='utf-8')

p=R/'review-progress.md';s=p.read_text(encoding='utf-8')
s=s.replace('**399/681** đã review, còn **282**; 32 thẻ/39 field đã sửa','**508/681** đã review, còn **173**; 60 thẻ/68 field đã sửa')
marker='## Lô thẻ động từ'
if marker not in s:s+='\n'+marker+'\n\nĐã review109 thẻ, sửa/bổ sung28thẻ/29field (18IPA) và một description. Tổng508/681,còn173. Giữ681ID. Kiểm327lượt/654mặt đạt,15trang nguồn200,2audio chạy hết;validate/content:check trả0. Grad và10stem vẫn chưa áp dụng. Xem action-cards-review.md;không seed/deploy.\n'
p.write_text(s,encoding='utf-8')
p=R/'source-audit.md';s=p.read_text(encoding='utf-8');marker='# Đối chiếu thẻ động từ'
if marker not in s:
    s+='\n'+marker+'\n\n109thẻ đã review;28sửa/bổ sung và một description. '
    s+='Các điểm cần nguồn: ge- với vorbereiten/anprobieren, fahren theo cách dùng, möchten, '
    s+='werden động từ chính, và trợ động từ tư thế theo vùng. 15URL200; '
    s+='wollen404 ở URL chung đã thay bằng mục từ đúng nghĩa. IPA18câu là hướng dẫn tự biên soạn, '
    s+='không kết quả kiểm âm học. Chi tiết tại action-cards-review.md.\n\n'
    s+='\n'.join('- '+u for u in sorted({u for r in log['rows'] for u in r['targeted_sources']}))+'\n'
p.write_text(s,encoding='utf-8')
p=R/'lecture-review-validation.json';v=json.loads(p.read_text(encoding='utf-8-sig'))
v['status']='partial-track-508-cards-reviewed-one-front-error-pending'
v['action_cards_review']=check;v['life_cards_review']=read('life-cards-check.json')
v['protected_id_audit']=read('protected-id-check.json');v['bank_review']=read('bank-review-check.json');v['latest_npm']=npm
v['card_review_totals']=dict(reviewed=508,remaining=173,changed_cards=60,changed_fields=68,changed_deck_descriptions=1,unresolved_card_front_errors=1,render_presentations=1524,render_faces=3048)
v['next_work']=['Review remaining173 adjective/connector/grammar/preposition/A2-phrase cards and semantic overlap','Await explicit approval for Grad front migration and ten bank stems;leave pending changes unapplied','Complete stage prerequisites,coverage,checkpoints,difficulty targets and month mapping']
v['full_track_review_complete']=False
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded109-card batch;508 reviewed,173 remaining;course sources unchanged.')
