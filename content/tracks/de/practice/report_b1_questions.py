"""Publish new IDs, prerequisite sources and novelty decisions for the foundation batch."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    d=json.loads((E/'b1-question-additions.json').read_text(encoding='utf-8'));c=json.loads((E/'b1-question-additions-check.json').read_text(encoding='utf-8'));assert c['passed']
    current=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))
    lines=['# Bổ sung13 câu bậc1 và kiểm giữ ID','',
    f"Báo cáo này mô tả pha bậc1 (125→138 câu). Toàn ngân hàng hiện có{current['current_rows']} câu; số138 và các lượt276/414 bên dưới là bằng chứng lịch sử đã giữ riêng. Xem [lô bậc2](b2-question-additions.md) cho phần tiếp theo.",'',
    'Đã thêm6 câu grammar và7 câu vocabulary;11 dễ,2 trung bình. Ngân hàng tăng125→138 câu, phân bố hiện65/72/1. Mỗi câu có bốn lựa chọn, đáp án và giải thích tiếng Việt nêu căn cứ cùng nhiễu dễ nhầm. Không thêm domain, thẻ, lesson hoặc trường schema mới.','',
    '## Phạm vi và tính khác biệt','',
    'Chỉ dùng bài nền: phát âm/chữ viết, danh từ, Präsens, khung câu và số/giờ. Các tác vụ mới bổ sung chỗ thiếu trong ngân hàng: chọn từ hỏi người; chọn thông tin nơi sống khác nguồn gốc; chuyển loại câu; giải quy chiếu Sie từ ngữ cảnh; giữ register trong cặp hỏi–đáp; đọc số/giờ/mã giả; nhãn tên/họ và quan hệ trực tiếp. Cùng kiến thức có thể được ôn trong bài học hoặc phiếu tích hợp cuối khóa; bảng dưới ghi rõ tác vụ mới khác câu ngân hàng gần nhất ở điểm nào.','',
    '## Từng câu mới','',
    '| Câu | ID mới | Khó | Mục tiêu và đáp án | Đã dạy ở đâu | Khác tác vụ cũ ở điểm nào |',
    '|---|---|---:|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for r in d['rows']:
        q=r['question'];answer=q['options'][q['answer']]
        lines.append(f"| {r['domain']} Q{r['row']} | `{r['id']}` | {q['difficulty']} | {clean(r['target'])}. Đáp án: {clean(answer)} | [`{r['source']}`]({r['source']}) / `{r['remediation_lesson']}` | {clean(r['novelty'])} |")
    lines+=['','## Tỷ lệ và câu còn chờ','',
    '| Bộ bậc1 | Trước lô dễ/TB/khó | Thêm | Hiện có | Không bị treo vì stem |',
    '|---|---:|---:|---:|---:|',
    '| Grammar |3/1/0 |4/2/0 |7/3/0 |7/3/0 |',
    '| Vocabulary |7/6/0 |7/0/0 |14/6/0 |13/6/0 |','',
    'Tổng sở hữu chính bậc1 có30 câu theo70/30/0, nhưng vocabulary Q28 vẫn chờ duyệt thay stem và đang trùng mục tiêu với Q11. Sau khi loại câu đó, chỉ29 câu không bị treo; không báo bộ tự động đủ30 câu hoặc đã lọc theo bậc. Phiếu cố định trong sound-checkpoint vẫn là cách tự kiểm đang có.','',
    'Bảng thiếu toàn track đã tính lại: kịch bản cộng thêm giảm205→192 câu để đạt các bộ mục tiêu, với10 câu dự phòng nếu các stem còn treo chưa được xử lý.192 câu đó chưa được tạo; không tính chúng vào ngân hàng hiện tại.','',
    '## Kiểm giữ nguyên và runtime','',
    'So sánh toàn bộ câu ngay trước/sau lô: **125/125 câu cũ giữ nguyên mọi trường**,125/125 ID cũ giữ nguyên;13 ID mới là phần thêm, không phải migration của câu cũ. So với baseline ban đầu vẫn giữ đủ123 ID gốc và có hai ID Q9/Q10 đã duyệt trước, ngoài13 ID mới này. Không đồng nhất hai mốc so sánh đó.','',
    'Trước nghiệm thu đã sửa riêng distractor của câu mới G50 để loại cách hỏi nhắc lại hoặc trật tự có thể cần ngữ điệu đánh dấu; thay bằng câu khẳng định và lỗi lặp động từ rõ ràng. Stem/ID của G50 giữ nguyên; receipt ghi hai bước sửa trường của bản nháp chưa seed. Không sửa câu gốc để né sự mơ hồ.','',
    'Actual worker grade/normalize:138 câu,276 lượt kiểm chính và5 biến thể text. Essay vẫn dùng stub ghi nhận rubric, không đánh giá chất lượng model. Giao diện138 câu ×desktop/mobile/dark =414 lượt, gồm39 lượt cho13 câu mới; không tràn ngang/JS lỗi. Đã xem ảnh mobile của G52. HTTP phản hồi bằng fixture, không ghi database hoặc gọi AI ngoài. Grader kiểm khớp đáp án đã biên soạn, không tự chứng minh mọi phán đoán ngôn ngữ.','',
    'Các lệnh `npm run validate` và `npm run content:check` sau nguồn cuối đều exit0. Không seed/deploy. Không sửa nguồn library/learn trong lô này; bằng chứng render sơ đồ trước vẫn được dùng theo nguồn không đổi.','',
    'Bằng chứng: [receipt thêm câu](practice/runtime-evidence/b1-question-additions.json), [so sánh125→138 và kiểm mốc](practice/runtime-evidence/b1-question-additions-check.json), [grader](practice/runtime-evidence/b1-bank-worker-grading-check.json), [render](practice/runtime-evidence/b1-bank-render-check.json), [npm](practice/runtime-evidence/b1-questions-npm-checks.json).','',
    'Chưa hoàn tất toàn track: còn các tác vụ bậc sau,10 stem/ba nhóm trùng ý, thẻ Grad và các giới hạn code đã ghi riêng.','']
    (R/'b1-question-additions.md').write_text('\n'.join(lines),encoding='utf-8');print('Wrote13 new-ID/prerequisite/novelty rows and125-row preservation scope.')
if __name__=='__main__':main()
