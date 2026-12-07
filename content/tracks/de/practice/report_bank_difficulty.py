"""Publish the per-row editorial label review, including unchanged and held items."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    d=json.loads((E/'bank-difficulty-review.json').read_text(encoding='utf-8'));check=json.loads((E/'bank-difficulty-check.json').read_text(encoding='utf-8'));assert check['passed']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    current=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))
    lines=['# Review difficulty của125 câu de','',
    f"Đây là lô review riêng125 câu trước các phần bổ sung. Toàn ngân hàng hiện có{current['current_rows']} câu, phân bố{'/'.join(map(str,current['current_difficulty']))}; xem [lô bậc1](b1-question-additions.md) và [lô bậc2](b2-question-additions.md). Các số54/70/1 bên dưới mô tả125 câu của lô nhãn; runtime hiện đã chạy lại trên ngân hàng mới, còn250/375 là phạm vi kiểm trước các lô bổ sung.",'',
    'Đã đối chiếu yêu cầu tác vụ của125 câu: giữ111 nhãn, sửa4 nhãn và treo đánh giá10 câu có stem/trùng ý đang chờ duyệt. Mọi thay đổi trong lô này chỉ ở difficulty; không sửa stem, đáp án, giải thích, loại câu hoặc ID.','',
    '## Tiêu chí dùng để review','',
    '-Mức1: nhận diện thông tin hoặc dạng quen thuộc trực tiếp; không cần phối hợp nhiều điều kiện để quyết định.',
    '-Mức2: vận dụng các ràng buộc đã học (dạng/nghĩa/cách/ngôi/khung câu) hoặc phân biệt bằng chứng với nhiễu; bài viết nhiều ý được tự kiểm theo rubric riêng.',
    '-Mức3: cần chuyển giao/tích hợp hoặc xử lý nhiều dữ kiện có khả năng gây lựa chọn sai thực chất; không gán khó chỉ vì là từ ít gặp, Partizip II hoặc câu có tính từ.',
    '','Đây là review biên tập theo tác vụ và bậc học, chưa có dữ liệu người học để ước lượng xác suất làm đúng hoặc độ phân biệt của từng câu. Vì vậy không tuyên bố đã hiệu chỉnh difficulty bằng mô hình thống kê, cũng không nâng nhãn cho đủ tỷ lệ.','',
    '## Bốn sửa đổi đã áp dụng','',
    '| Câu | Cũ → mới | Lý do | ID |',
    '|---|---:|---|---|']
    for r in d['rows']:
        if r['decision']=='change':lines.append(f"| {r['domain']} Q{r['row']} | {r['old_difficulty']} → {r['new_difficulty']} | {clean(r['rationale'])} | `{r['id']}` giữ nguyên |")
    lines+=['','Phân bố dễ/TB/khó: **53/67/5 →54/70/1**. Sau khi loại10 stem chờ duyệt khỏi đề xuất bộ qua mốc,115 câu còn lại là **50/65/0**. Câu mang nhãn3 duy nhất là grammar Q24 đang chờ làm rõ stem, chưa được chấp nhận là câu khó cho mốc. Không xem việc sửa nhãn là đã bổ sung tác vụ khó còn thiếu.','',
    'Bảng bậc/domain trong [bank-stage-review.md](bank-stage-review.md) đã tính lại từ nguồn cuối. Tổng kịch bản cộng thêm vẫn205 câu, không giảm: số câu dễ và mức sàn chi phối kích thước các bộ. Chưa sinh những câu này; cần câu mới khác mục tiêu hoặc khác tác vụ thực chất, không đổi tên người/số tiền để tạo bản sao.','',
    '## Đủ125 dòng quyết định','',
    '| Câu | ID | Cũ → mới | Quyết định | Mục tiêu đã review | Căn cứ nhãn và nội dung |',
    '|---|---|---:|---|---|---|']
    labels={'keep':'Giữ','change':'Đã sửa','held-pending-stem':'Tạm giữ; chờ stem'}
    for r in d['rows']:
        lines.append(f"| {r['domain']} Q{r['row']} | `{r['id']}` | {r['old_difficulty']} → {r['new_difficulty']} | {labels[r['decision']]} | {clean(r['reviewed_target'])} | {clean(r['rationale'])} Căn cứ nội dung: {clean(r['semantic_evidence'])} |")
    lines+=['','## Kiểm chứng và phần chưa xong','',
    'Script so sánh từng câu trước/sau lô nhãn:125/125 ID giữ nguyên, không đổi stem/answer/type hoặc trường khác ngoài bốn difficulty đã ghi. Chuỗi nguồn gốc →hai stem đã duyệt →40 câu sửa trường ngoài ID →bốn sửa difficulty được kiểm riêng; không ghi đè receipt review cũ để làm chúng trông như đã kiểm phiên bản mới.','',
    'Đã chạy lại actual worker grade/normalize:250 lượt kiểm chính và5 biến thể text; essay chỉ dùng stub ghi nhận rubric, không gọi AI hoặc chấm chất lượng viết thật. Đã chạy lại giao diện125 câu ×desktop/mobile/dark =375 lượt với phản hồi fixture, không tràn ngang/lỗi JavaScript, không ghi database. Difficulty không có nhãn hiển thị trong ExamScreen hiện tại; render không phải bằng chứng hiệu chỉnh độ khó bằng người học.','',
    'Bằng chứng: [receipt125 dòng](practice/runtime-evidence/bank-difficulty-review.json), [so sánh ID/phạm vi sửa](practice/runtime-evidence/bank-difficulty-check.json), [grader](practice/runtime-evidence/bank-worker-grading-check.json), [render](practice/runtime-evidence/bank-render-check.json), [kiểm ngân hàng](practice/runtime-evidence/bank-review-check.json), [npm](practice/runtime-evidence/difficulty-npm-checks.json).','',
    'Mười stem, ba cặp trùng ý và thẻ Grad vẫn chưa được áp dụng ngoại lệ ID. Ngân hàng chưa đủ tác vụ khó/độ phủ đích; app chưa lọc theo bậc và tháng còn giới hạn UI đã ghi. Không seed/deploy; chưa nghiệm thu toàn track.','']
    (R/'bank-difficulty-review.md').write_text('\n'.join(lines),encoding='utf-8');print('Wrote125-row label review;4 changes,111 kept,10 held;no empirical calibration claimed.')
if __name__=='__main__':main()
