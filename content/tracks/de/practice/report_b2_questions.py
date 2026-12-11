"""Publish the B2 additions and boundaries of the verification evidence."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    d=json.loads((E/'b2-question-additions.json').read_text(encoding='utf-8'));c=json.loads((E/'b2-question-additions-check.json').read_text(encoding='utf-8'));assert c['passed']
    current=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))
    lines=['# Bổ sung17 câu bậc2 và giữ nguyên138 câu trước đó','',
    f"Báo cáo này mô tả pha bậc2 (138→155 câu). Toàn ngân hàng hiện có{current['current_rows']} câu; số155 và runtime310/465 bên dưới là bằng chứng lịch sử đã giữ riêng. Xem [lô bậc3](b3-core-question-additions.md) cho phần tiếp theo.",'',
    'Đã thêm8 grammar và9 vocabulary, gồm10 dễ/4 trung bình/3 khó. Ngân hàng tăng138→155 câu, phân bố hiện75/76/4. Tất cả138 câu trước lô này giữ nguyên mọi trường và ID.17 ID mới là phần thêm, không migration. Không sửa thẻ/library/learn, không thêm domain hoặc field schema mới.','',
    '## Điều kiện vào và phạm vi','',
    'Bậc2 nội bộ gồm cả chapter cases và verbs; các câu mới dùng sau khi đã học cách, đại từ, modal, tiền tố và phủ định liên quan. Một câu có modal không được tự đưa vào mốc cases trước khi học modal chỉ vì cùng bậc sở hữu. App chưa có bộ lọc theo bậc/lesson, nên các phiếu cố định trong guide vẫn là mốc đang dùng. Bậc2 không phải CEFR B2.','',
    'Không dùng Perfekt hoặc mệnh đề phụ chưa dạy để tạo độ khó. G56 chỉ rõ nguồn learn đã dạy-n Dativ số nhiều và ngoại lệ. Với thứ tự đại từ, đề G58 giới hạn mẫu trung tính/không nhấn; không biến mọi thứ tự khác thành lỗi tuyệt đối. Các quy định/lịch hiện diện đều giả, không được coi là thông tin về cơ sở thật.','',
    '## Từng câu và lý do thêm','',
    '| Câu | ID mới | Khó | Mục tiêu và đáp án | Nguồn đã học / bài ôn | Khác tác vụ gần nhất |',
    '|---|---|---:|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for r in d['rows']:
        q=r['question'];answer=q['options'][q['answer']]
        lines.append(f"| {r['domain']} Q{r['row']} | `{r['id']}` | {q['difficulty']} | {clean(r['target'])}. Đáp án: {clean(answer)} | [`{r['source']}`]({r['source']}) / `{r['remediation_lesson']}` | {clean(r['novelty'])} |")
    lines+=['','## Vì sao ba câu khó không chỉ dài hơn','',
    '-G59 cần giữ hai hướng hành động, hai vai người nói/người nhận và dạng Dativ. Một cặp câu có thể đúng ngữ pháp nhưng đổi ai giúp ai hoặc ai đưa sách cho ai, nên chưa đủ khi chỉ nhận ra một lời nhờ lịch sự.',
    '-G60 cần đồng thời giữ quyền chọn của Lan, sự bắt buộc của Nam và lệnh cấm chung. Nhầm müssen nicht với nicht dürfen làm thay đổi một điều kiện dù hai điều còn lại đúng.',
    '-V54 ghép ba phạm vi thời gian với ba người. Chưa không đảm bảo sẽ đến; không còn khác chưa bao giờ; không bao giờ không được rút thành chỉ vắng hôm nay. Các câu đơn và từ phủ định đều đã dạy; việc phối hợp chúng là phần chuyển giao.',
    '','Nhãn difficulty là review biên tập theo tác vụ trong bậc, chưa có dữ liệu người học để chứng minh độ khó thực nghiệm hoặc độ phân biệt. Ba tác vụ này không chứng minh ngân hàng đã đủ toàn bộ câu khó còn thiếu.','',
    '## Tỷ lệ và câu còn treo','',
    '| Bậc2/domain | Trước dễ/TB/khó | Thêm | Hiện có | Không bị treo vì stem |',
    '|---|---:|---:|---:|---:|',
    '| Grammar |10/11/1 |5/1/2 |15/12/3 |15/10/2 |',
    '| Vocabulary |0/1/0 |5/3/1 |5/4/1 |5/4/1 |','',
    '40 câu sở hữu chính theo50/40/10, nhưng G22/G24/G45 còn chờ làm rõ stem: chỉ37 câu không bị treo. Không báo đã có mốc tự động40 câu hợp lệ. Trong toàn ngân hàng, bốn câu mang nhãn khó gồm ba tác vụ mới và G24 đang chờ; không tính G24 vào bộ mới được đề xuất qua mốc.','',
    'Kịch bản thiếu toàn track giảm192→175 câu sau lô này, chưa kể10 dự phòng nếu stem tiếp tục treo.175 câu đó chưa được tạo. Ba nhóm trùng ý cũ chưa xử lý vì cần quyết định stem; không dùng kết quả kiểm trùng nguyên văn để gọi là không trùng ý toàn track.','',
    '## Kiểm chứng nguồn và thực hành','',
    '-So sánh trước/sau toàn bộ138 câu: không đổi bất cứ trường nào của câu cũ,138/138 ID cũ còn đủ;17 ID thêm không giao với ID cũ. Chuỗi receipt gốc/đã duyệt/sửa trường/difficulty/bậc1/bậc2 được kiểm theo đúng thứ tự.',
    '-Đã giữ nguyên báo cáo runtime bậc1 ở pha138 câu và ảnh cũ. Renderer hiện dùng thư mục b2-bank-render riêng, tránh ghi đè bằng chứng ảnh trước đó. Checker lịch sử bậc1 kiểm toàn chuỗi hiện tại trước khi đọc snapshot pha bậc1.',
    '-Actual worker grade/normalize:155 câu,310 lượt chính và5 biến thể text, không gọi model ngoài hoặc ghi DB. Essay dùng stub ghi nhận rubric; không chấm chất lượng viết thật.',
    '-Giao diện155 câu ×desktop/mobile/dark =465 lượt, gồm51 lượt cho17 câu mới. Không tràn ngang/JS lỗi; đã xem mobile V54. Phản hồi HTTP dùng fixture từ worker-core probe, chưa phải tích hợp Worker/D1/provider sống.',
    '-npm run validate và npm run content:check sau nguồn cuối đều exit0. Kiểm logic/nguồn/runtime không thay đánh giá ngôn ngữ độc lập hoặc dữ liệu người học.',
    '','Bằng chứng: [receipt và ID mới](practice/runtime-evidence/b2-question-additions.json), [kiểm138→155](practice/runtime-evidence/b2-question-additions-check.json), [grader](practice/runtime-evidence/b2-bank-worker-grading-check.json), [render](practice/runtime-evidence/b2-bank-render-check.json), [npm](practice/runtime-evidence/b2-questions-npm-checks.json).','',
    'Không seed/deploy. Toàn track chưa hoàn tất: còn các bậc sau, các stem/Grad chờ duyệt, trùng ý và giới hạn code đã ghi.','']
    (R/'b2-question-additions.md').write_text('\n'.join(lines),encoding='utf-8');print('Wrote17 B2 rows,hard-task rationale and honest37/40 gate scope.')
if __name__=='__main__':main()
