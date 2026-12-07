"""Publish each B3 task,prerequisite and verification limit."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    d=json.loads((E/'b3-core-question-additions.json').read_text(encoding='utf-8'));c=json.loads((E/'b3-core-question-additions-check.json').read_text(encoding='utf-8'));assert c['passed']
    lines=['# Bậc3: thêm10 grammar và10 reading theo tình huống','',
    'Báo cáo lịch sử cho pha155→175, không phải số liệu hiện tại. Các lô tiếp theo xem [vocabulary lô A](b3-vocab-a-question-additions.md) và [lô B](b3-vocab-b-question-additions.md). Runtime bên dưới được giữ riêng đúng pha175.','',
    'Lô này tăng155→175 câu, phân bố79/88/8.20 câu mới gồm4 dễ/12 trung bình/4 khó; từng domain grammar/reading thêm2/6/2. Giữ nguyên toàn bộ155 câu và155 ID ngay trước lô. Không thêm domain, thẻ, library hoặc learn; không dùng Perfekt/Nebensatz/đuôi tính từ bậc4 để làm điều kiện bài đọc mới. Bậc3 là chặng nội bộ, không phải nhãn CEFR.','',
    '## Ba đoạn đọc độc lập','',
    '-A: thông báo sửa chữa, hai cách sắp xếp vào nhà và điều không được làm với chìa khóa. Bốn câu kiểm người thực hiện, quan hệ lựa chọn, chi phí chưa nêu và phương án đáp ứng đủ hướng dẫn.',
    '-B: bảng ba áo khoác khác màu/cỡ/giá và lời cho phép thử hàng. Ba câu kiểm cỡ, lựa chọn đồng thời ba điều kiện và việc được thử chưa chứng minh đã mua.',
    '-C: lịch ba hoạt động, hai khoảng rảnh và yêu cầu ghi-ta. Ba câu kiểm bao phủ toàn buổi, chọn đúng hoạt động và cập nhật lịch mà không giữ lại dữ kiện đã bị thay.',
    '','Chỉ dùng dữ kiện của văn bản gắn với câu; không chuyển giá hoặc lịch giữa A/B/C. Ba đoạn là nội dung nguyên gốc giả định; các câu của cùng đoạn dùng lại đoạn nguồn với mục tiêu khác nhau. Đây không phải khẳng định một đoạn đọc bằng ba đoạn khác nhau hay giả làm nhiều văn bản để tăng số lượng.','',
    '## Từng câu, ID mới và kiến thức cần có','',
    '| Câu | ID mới | Khó | Mục tiêu | Nguồn/bài ôn | Lý do thêm so với tác vụ gần nhất |',
    '|---|---|---:|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for r in d['rows']:
        q=r['question']
        lines.append(f"| {r['domain']} Q{r['row']} | `{r['id']}` | {q['difficulty']} | {clean(r['target'])} | [`{r['source']}`]({r['source']}) / `{r['remediation_lesson']}` | {clean(r['novelty'])} |")
    lines+=['','## Thực hành và đối chiếu','',
    'Các phép kiểm tham chiếu độc lập với đáp án lựa chọn: từ bảng áo, chỉ A đồng thời xanh/M/giá≤20; nghe nhạc17–18 giao với giờ rảnh18–20 là0 phút; lịch ghi-ta gốc10–11 nằm trong9–12, còn lịch mới19:15–20:15 vượt giờ rảnh đến20:00 đúng15 phút. Các phép tính này kiểm dữ kiện giả và lời giải, không tự đánh giá toàn bộ phán đoán ngôn ngữ.', '',
    'G69 phân biệt nơi có chuyển động với đích đi vào và giới từ zu cố định; ba tình huống độc lập, không ghép thành một hành trình mâu thuẫn. G70 phối hợp hai cách xưng hô, số của sách và động từ tách; euer/eure được học trước trong bài sở hữu. Các nguồn liên quan được đối chiếu trực tiếp, không xem việc file tồn tại là đủ bằng chứng đã dạy khái niệm.','',
    'Trước render đã chuẩn hóa khoảng trắng của bảy lựa chọn mới; stem/ID giữ nguyên và155 câu trước không bị sửa. Không đổi nhãn để làm đẹp tỷ lệ hoặc tạo câu khó bằng kiến thức chưa học. Difficulty là review tác vụ, chưa đo bằng dữ liệu người học.','',
    '## Phạm vi nghiệm thu','',
    '-155/155 câu cũ giữ nguyên mọi trường và ID;20 ID mới không giao với ID cũ. Chuỗi receipt kiểm nguyên bản →sửa đã duyệt →sửa trường →difficulty →bậc1 →bậc2 →bậc3-core.',
    '-Ngân hàng175 câu có175 ID duy nhất và không trùng stem sau chuẩn hóa. Các mục tiêu câu mới được review ở bảng trên; chưa kết luận không trùng ý toàn track vì ba nhóm cũ còn chờ quyết định stem.',
    '-Actual worker grade/normalize:350 lượt chính và5 biến thể text. Essay là stub ghi nhận rubric, không gọi AI thật hoặc chấm chất lượng viết. Grader kiểm khớp đáp án đã biên soạn, không thay đánh giá ngôn ngữ độc lập.',
    '-Giao diện175 câu ×desktop/mobile/dark =525 lượt, gồm60 lượt cho20 câu mới; không tràn ngang/JS lỗi. Đã xem mobile reading Q48. HTTP phản hồi dùng fixture; không ghi D1 hoặc kiểm tích hợp Worker/provider sống.',
    '-Giữ riêng evidence pha138 và155 câu cùng ảnh cũ; ảnh hiện tại nằm trong b3-core-bank-render. Checker các pha cũ kiểm toàn chuỗi nguồn hiện tại rồi đối chiếu snapshot đúng pha.',
    '-npm run validate và npm run content:check sau nguồn cuối đều exit0. Không seed/deploy.',
    '','Bậc3 đã đạt số câu mục tiêu grammar10 và reading10 theo2/6/2. Vocabulary bậc3 vẫn còn47 câu theo kịch bản đã tính, cùng ba stem đang chờ; **chưa nghiệm thu toàn bậc3 hoặc toàn track**. App chưa tự lọc theo bậc, phiếu cố định trong guide vẫn là mốc đang dùng. Kịch bản còn thiếu toàn track175→155 câu sau lô này, thêm10 dự phòng nếu stem chưa được xử lý; những câu còn thiếu chưa được tạo.','',
    'Bằng chứng: [receipt và20 ID mới](practice/runtime-evidence/b3-core-question-additions.json), [kiểm155→175](practice/runtime-evidence/b3-core-question-additions-check.json), [grader](practice/runtime-evidence/b3-core-bank-worker-grading-check.json), [render](practice/runtime-evidence/b3-core-bank-render-check.json), [npm](practice/runtime-evidence/b3-core-questions-npm-checks.json).','']
    (R/'b3-core-question-additions.md').write_text('\n'.join(lines),encoding='utf-8');print('Wrote20 B3 task/ID/prerequisite rows and bounded reference checks.')
if __name__=='__main__':main()
