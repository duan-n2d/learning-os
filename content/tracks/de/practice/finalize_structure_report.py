"""Record all-original-card reading coverage without claiming track acceptance."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8-sig'))
log=read('structure-card-review.json');check=read('structure-cards-check.json');npm=read('structure-cards-npm-checks.json')
assert check['passed'] and not check['full_track_accepted'] and npm['validate']==npm['content_check']==0
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')
lines=['# Review thẻ tính từ, từ nối, giới từ, ngữ pháp và giao tiếp A2','',
'Đã đọc từng thẻ: adjectives53, connectors25, prepositions28, grammar-patterns29, phrases-a2 38; '
'tổng173. Sau batch review, 99thẻ/104field khác snapshot gốc, '
'trong đó38field IPA cho câu giao tiếp; có sửa loại tag và sắc thái một câu. '
'Giữ nguyên front/deck/thứ tự và toàn bộ ID. Mỗi thẻ có ghi chú giữ/sửa riêng trong '
'[structure-card-review.json](practice/runtime-evidence/structure-card-review.json).','',
'| Thẻ | Field | Trước → sau | Lý do |','|---|---|---|---|']
for row in log['rows']:
    if row['changed_fields']:
        changes='<br>'.join(f"{k}: {cell(row['before'].get(k,'(chưa có)'))} → {cell(row['after'][k])}" for k in row['changed_fields'])
        lines.append(f"| {row['front']} | {', '.join(row['changed_fields'])} | {changes} | {row['review_note']} |")
lines+=['','## Các sửa về quy tắc','',
'Các nhắc vị trí2 được giới hạn cho câu chính trần thuật và động từ chia; không tính vị trí '
'bằng số từ. Câu hỏi W-Frage có từ hỏi làm chủ ngữ như Wer kommt? không cần thêm một chủ ngữ. '
'Nebensatz được dạy theo mẫu cơ bản, không dùng quy tắc “cuối toàn câu” khi có nhiều mệnh đề.', '',
'[deshalb](https://www.duden.de/rechtschreibung/deshalb) có thể ở đầu hoặc trong câu. '
'Trật tự Deshalb + động từ chia + chủ ngữ là khi nó chiếm thành phần đầu của câu chính. '
'[Duden về từ loại](https://www.duden.de/sprachwissen/fuer-lernende/wortarten-tipps-und-tricks) '
'giúp phân biệt trạng từ nối và liên từ. Als được mở rộng từ một khoảnh khắc thành sự kiện/giai đoạn '
'quá khứ đã khép, phù hợp ví dụ thời thơ ấu.', '',
'[Giới từ hai chiều](https://grammis.ids-mannheim.de/progr%40mm/6858) được giới hạn ở nghĩa '
'không gian: nơi diễn ra Dativ/đích Akkusativ. Chuyển động trong một nơi vẫn có thể Dativ. '
'Sprechen über + Akkusativ là nghĩa chủ đề; vor + Dativ chỉ thời gian không được giải bằng wo/wohin. '
'Seit nhận cả mốc và khoảng thời gian. Zwischen không chỉ giới hạn hai đối tượng. '
'Bis phối hợp với giới từ khác cần xét cách theo giới từ đó.', '',
'Mẫu Dativ số nhiều thêm ngoại lệ đã có-n hoặc nhóm-s. Quy tắc PartizipII được tách '
'động từ mạnh/hỗn hợp và có/không ge-. Bảng đuôi tính từ Akkusativ tách mạo từ xác định '
'với ein, tránh biến ein neues Handy thành mẫu sai. Mệnh lệnh không được tạo tất cả bằng '
'xóa-st; có Sei/Nimm/Lies/Fahr. Đây là sửa những quy tắc quá rộng hoặc thiếu điều kiện, '
'không có nghĩa mọi ví dụ cũ đều sai.', '',
'Theo [GfdS](https://gfds.de/anreden-grussformeln-schlusssaetze-in-briefen-und-e-mails/), '
'lời chào kết đứng riêng không có dấu phẩy cuối; hai thẻ Viele Grüße/Mit freundlichen Grüßen '
'đã sửa ví dụ và nhắc tên người gửi đặt ở dòng dưới. Tên người gửi cụ thể không phải yêu cầu '
'cứng trong bài viết. Ví dụ đặt lịch cũng được đổi để không trùng nguyên văn ví dụ modal.', '',
'## IPA và giao diện','',
'38 bản IPA mới là hướng dẫn đọc rộng do người biên soạn viết; không phải kết quả phân tích '
'38 bản ghi hoặc bao trùm mọi ngữ điệu/giảm âm/vùng. Tên Anna/Tom/Müller theo cách đọc tiếng Đức '
'trong tình huống mẫu. 29 front hỏi ngữ pháp bằng tiếng Việt được giữ không IPA tiếng Đức. '
'Bộ kiểm xác nhận nhánh giao diện không có reading, thay vì điền một phiên âm giả.', '',
'## Kiểm chứng hiện hành','',
'-12 nguồn trả200. Bốn nguồn IDS bị lỗi kho chứng chỉ của Python đã mở lại bằng Chrome với '
'TLS mặc định, không tắt xác minh. URL Duden chung trotzdem404 được thay bằng bài từ loại '
'đúng nội dung. Giữ kết quả ban đầu và hiện hành ở structure-card-source-initial-check.json '
'và structure-card-source-check.json.',
'-Lần lấy audio theo URL trotzdem404 thất bại trước khi có báo cáo phát thành công. '
'Đã dùng hai mục từ truy cập được: deshalb và zwischen; cả hai audio chạy đến hết. '
'Không dùng kết quả đó để khẳng định kiểm âm học toàn bộ IPA mới hoặc chấm người học.',
'-React Review thật:173thẻ × desktop/mobile/dark =519lượt/1038mặt; text/ví dụ/IPA hoặc '
'sự vắng mặt IPA khớp nguồn, không tràn ngang. Bằng chứng mới nhất ở '
'[card-batch-render-check.json](practice/runtime-evidence/card-batch-render-check.json); 12ảnh front/back '
'cho thẻ sắc thái đã sửa và prompt dài, đã xem trực tiếp7ảnh mẫu. API/rating dùng mock trong bộ nhớ, không ghiD1.',
'-Kiểm liên kết cả6lô:20deck/681ID, mỗi thẻ đủ3chế độ, tổng2043lượt/4086mặt. '
'Mọi SHA nguồn render khớp file hiện hành. So snapshot: đổi/thêm/xóaID đều0.',
'-Phép so text ví dụ đầy đủ gồm bản dịch, chuẩn hóa NFKC/hoa-thường/khoảng trắng: '
'0nhóm trùng. Bằng chứng ở all-card-example-candidates.json. Đây không phải kết luận '
'hết trùng ý giữa thẻ, ngân hàng hoặc bài giảng.',
'-npm run validate và npm run content:check đều exit0. Xem '
'[structure-cards-check.json](practice/runtime-evidence/structure-cards-check.json) và '
'structure-cards-npm-checks.json. Không seed/deploy.','',
'## Chưa nghiệm thu toàn track','',
'Đã đọc681/681thẻ gốc; qua6lô sửa/bổ sung159thẻ/172field và một description. '
'Đủ phạm vi đọc không có nghĩa mọi thẻ đã nghiệm thu: Grad vẫn sai front và đang chờ duyệt '
'ngoại lệ ID. Mười stem ngân hàng chưa áp dụng, còn ba nhóm trùng mục tiêu trong ngân hàng.', '',
'Cần tiếp tục ánh xạ năng lực theo bậc: chỉ ra nơi dạy/ôn/kiểm từng mục tiêu, '
'điều kiện trước bài dùng Perfekt/modal/Nebensatz, checkpoint chapter và bậc, '
'difficulty mục tiêu và month. Các trường hợp gần nhau (từ đơn và câu ứng dụng, '
'những từ đồng nghĩa khác hình thức, câu hiện tại và quá khứ) cần đối chiếu mục tiêu '
'cụ thể, không tự xóa chỉ vì bản dịch tiếng Việt giống nhau.', '']
(R/'structure-cards-review.md').write_text('\n'.join(lines),encoding='utf-8')

p=R/'review-progress.md';s=p.read_text(encoding='utf-8')
s=s.replace('**508/681** đã review, còn **173**; 60 thẻ/68 field đã sửa','**681/681** thẻ gốc đã đọc; 159 thẻ/172 field đã sửa hoặc bổ sung')
s=s.replace('144 thẻ/155 field','159 thẻ/172 field')
marker='## Lô cuối thẻ gốc: cấu trúc và giao tiếp'
if marker not in s:s+='\n'+marker+'\n\nĐã review173thẻ,sửa/bổ sung99thẻ/104field (38IPA). Tổng681/681thẻ gốc đã đọc;chưa nghiệm thu toàn track. Giữ681ID. Kiểm519lượt/1038mặt đạt;liên kết6lô đủ2043lượt/4086mặt và20deck đúngSHA. Không ví dụ trùng nguyên văn theo phép so đã ghi, chưa chứng minh hết trùng ý. Validate/content:check trả0. Grad/10stem chưa áp dụng;path/mốc/difficulty/month còn việc. Xem structure-cards-review.md;không seed/deploy.\n'
p.write_text(s,encoding='utf-8')
p=R/'source-audit.md';s=p.read_text(encoding='utf-8');marker='# Đối chiếu cấu trúc và giao tiếp A2'
if marker not in s:
    s+='\n'+marker+'\n\n173thẻ đã review;99sửa/bổ sung. 12nguồn200;4IDS dùng Chrome với TLS mặc định '
    s+='sau lỗi kho chứng chỉ Python. URLtrotzdem404 được thay bằng bài Duden về từ loại. '
    s+='Audio deshalb/zwischen chạy hết;38IPA mới vẫn là hướng dẫn tự biên soạn. '
    s+='Các phạm vi câu chính/Nebensatz, cách sau giới từ, PartizipII và kết thư được nêu rõ '
    s+='ở structure-cards-review.md. Không tuyên bố kiểm âm học hoặc nghiệm thu cảtrack.\n\n'
    s+='\n'.join('- '+u for u in sorted({u for r in log['rows'] for u in r['targeted_sources']}))+'\n'
p.write_text(s,encoding='utf-8')
p=R/'lecture-review-validation.json';v=json.loads(p.read_text(encoding='utf-8-sig'))
v['status']='all-original-cards-read-stage-and-pending-corrections-incomplete'
v['structure_cards_review']=check;v['life_cards_review']=read('life-cards-check.json')
v['protected_id_audit']=read('protected-id-check.json');v['bank_review']=read('bank-review-check.json');v['latest_npm']=npm
v['card_review_totals']=dict(reviewed=681,remaining_original_cards_to_read=0,changed_cards=159,changed_fields=172,changed_deck_descriptions=1,unresolved_card_front_errors=1,render_presentations=2043,render_faces=4086,exact_complete_example_duplicate_groups=0,semantic_uniqueness_proven=False)
v['next_work']=['Map reviewed content to stage competencies,prerequisites and coverage;resolve semantic overlaps','Await explicit approval for Grad front migration and ten bank stems;leave pending changes unapplied','Complete chapter/stage checkpoints,difficulty targets,practice hours and month mapping']
v['full_track_review_complete']=False
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded173-card batch;all681 originals read;stage and pending corrections remain incomplete.')
