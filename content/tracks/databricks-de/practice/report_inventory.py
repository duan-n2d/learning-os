"""Render the exact census and explicitly separate observations from review acceptance."""
from pathlib import Path
import json

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
PAGE='https://www.databricks.com/learn/certification/data-engineer-associate'
GUIDE='https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Associate-Exam-Guide-August-2026.pdf'

def main():
    x=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    links=json.loads((E/'source-links.json').read_text(encoding='utf-8'))
    lines=['# Databricks — Bước 0: kiểm kê trước review','',
           'Đây là mốc kiểm kê ban đầu. Các lượt kiểm/sửa trình bày về sau được ghi riêng tại [render-review.md](render-review.md); xem `review-progress.md` để biết trạng thái hiện hành.','',
           'Ngày đối chiếu: 2026-12-04. Track hiện mang tên **Databricks Data Engineer Associate**; đã hỏi người dùng xác nhận giữ Associate hay chuyển Professional. Chưa sửa blueprint hoặc sinh bài/câu hỏi khi chưa chốt mục tiêu.','',
           'Đây là kiểm kê nguồn và phát hiện ban đầu, chưa phải review chi tiết toàn bộ nội dung hoặc nghiệm thu. Không sửa file bài học/deck/câu hỏi, không seed/deploy.','',
           '## Phạm vi và ID được bảo vệ','',
           '**7 deck / 211 thẻ; 131 câu; 5 chapter / 19 lesson / 475 phút học; 12 library; 5 learn / 38 step.** Path đang ghi 7 giờ 55 phút học, chưa có giờ thực hành tách riêng. Không cộng thời lượng library/learn vào path vì có thể đó là tài liệu được dùng trong cùng buổi.','',
           'Script `practice/inventory.py` lưu SHA-256 của từng file nội dung và toàn bộ ID thẻ/câu trong `practice/runtime-evidence/initial-inventory.json`. Thẻ có 211 ID duy nhất; câu có 131 ID duy nhất. Có một nhóm front trùng, không có stem trùng sau chuẩn hóa hoa/thường và khoảng trắng. Kiểm chính xác không tự chứng minh hết trùng ý.','',
           'ID câu dùng domain cấp file làm neo, còn domain từng câu quyết định phân loại trong app. Vì vậy năm file câu hỏi vẫn chứa đủ bảy domain thực tế; không được đổi tên/domain cấp file theo suy đoán rồi làm đổi ID. Đây là hành vi đã đọc tại `scripts/seed.mjs`, không phải lỗi thiếu hai file.','',
           '## Deck và cặp trùng','',
           '| Deck | Thẻ |','|---|---:|']
    lines+=['| `'+d['id']+'` | '+str(d['cards'])+' |' for d in x['decks']]
    lines+=['','Mọi deck đang trong khoảng 25–60 thẻ. Front **Repair run** trùng giữa:','']
    for group in x['duplicate_front_groups']:
        lines+=['- `'+r['path']+'`, thẻ '+str(r['row'])+', ID `'+r['id']+'`.' for r in group]
    lines+=['','Đề xuất giữ thẻ chi tiết trong `dbx-jobs-production` và xử lý bản ôn tổng hợp ở `dbx-key-facts`. Chưa xóa/đổi front: cần review cả back/example và chốt cách giữ lịch sử ID trước khi áp dụng. Không biến một cặp trùng thành hai front chỉ khác vài chữ nhưng vẫn hỏi cùng một ý.','',
            '## Ngân hàng theo domain thực tế','',
            '| Domain | Trọng số app | Dễ/TB/khó | Tổng | Multi | Thiếu tối thiểu để đạt 40 |',
            '|---|---:|---:|---:|---:|---:|']
    lines+=['| `'+d['id']+'` | '+str(d['weight'])+'% | '+'/'.join(map(str,d['difficulty']))+' | '+str(d['questions'])+' | '+str(d['types'].get('multi',0))+' | '+str(d['minimum_additions_to_40'])+' |' for d in x['domains']]
    lines+=['','Tổng difficulty **33/86/12**; thiếu **ít nhất 149 câu** để mỗi domain đạt 40, tức mức sàn 280 câu. Đây là số thiếu theo số lượng, chưa phải kế hoạch difficulty theo bậc; chưa cộng thay thế câu trùng ý hoặc phủ mục tiêu chưa có. CI/CD chưa có câu khó. Mỗi domain đã có multi. Một câu text thuộc ingestion là bài luyện của app, không gọi đó là định dạng chính thức của kỳ thi.','',
            '## Path hiện có','',
            '| Chapter | Lesson | Phút học | Checkpoint cuối chapter |','|---|---|---:|---|']
    lines+=['| `'+c['id']+'` | '+', '.join('`'+i+'`' for i in c['lessons'])+' | '+str(c['minutes'])+' | '+(', '.join(c['checkpoints']) or 'Chưa có')+' |' for c in x['chapters']]
    lines+=['','Cả năm chapter chưa có lesson `<chapter>-checkpoint`. Chưa có chapter riêng cho troubleshooting, trong khi track có domain đó. CI/CD đang gộp với productionizing. Chưa có mốc bậc/mini-project nối tiếp với nghiệm thu đo được, đầu vào/ra, điểm đạt, thời gian và bài cần ôn nếu chưa đạt. Không coi 19 guide hiện tại là các bài giảng chi tiết đã review.','',
            '## Library hiện có','',
            '| Bài | Phút khai báo | Concept đã gắn |','|---|---:|---|']
    lines+=['| `'+a['id']+'` | '+str(a['minutes'])+' | '+(', '.join('`'+c+'`' for c in a['concepts']) or 'Chưa gắn')+' |' for a in x['library']]
    lines+=['','## Learn hiện có','',
            '| Bài | Phút khai báo | Step | Câu check | Node/edge |','|---|---:|---:|---:|---:|']
    lines+=['| `'+a['id']+'` | '+str(a['minutes'])+' | '+str(a['steps'])+' | '+str(a['checks'])+' | '+str(a['nodes'])+'/'+str(a['edges'])+' |' for a in x['learn']]
    lines+=['','Các sơ đồ chưa được render/kiểm hình học trong đợt này. Chưa chạy bài thực hành trên workspace Databricks hoặc chấm ngân hàng trên UI. Không tái sử dụng bằng chứng DE để khẳng định sơ đồ Databricks đã đạt.','',
            '## Nguồn chính thức và điều chưa được chứng minh','',
            '[Trang chứng chỉ]('+PAGE+') hiện liên kết [exam guide cập nhật 6/8/2026]('+GUIDE+'). Guide này xác nhận 45 câu tính điểm, có thể thêm tối đa 10 câu không tính điểm, 90 phút và bảy domain cùng trọng số đang khai báo. Trang chứng chỉ nói không công bố điểm đậu; `pass_pct: 70` là ngưỡng luyện của app.','',
            'Không dùng bản PDF cũ tìm qua search làm chuẩn chỉ vì tên file ghi May 2026; liên kết hiện hành từ trang chứng chỉ dẫn tới guide August 2026. Chưa sao chép/tái tạo các câu mẫu chính thức.','',
            'Direct GET kiểm **41 URL trả 200**, không có URL tài liệu thất bại trong lần chạy này; hai host workspace `example` là chỗ giữ chỗ nên không truy cập. Kết quả có thời điểm, URL đích và content type ở `practice/runtime-evidence/source-links.json`. HTTP 200 không tự chứng minh nội dung đúng hoặc các lệnh chạy được.','',
            '## Phần thiếu cần đưa vào blueprint sau khi chốt chứng chỉ','',
            '- Kiến thức vào: SQL/Python, DataFrame, HTTP/JSON, cloud storage và quyền, checkpoint và idempotency. Dẫn lại bài data-eng khi cùng khái niệm; không chép nguyên bài sang cert.','',
            '- Đối chiếu độ phủ Lakeflow Connect, nguồn API/JDBC, ABAC, trigger theo dữ liệu, metrics/Spark UI và cấu hình theo môi trường. Chưa suy từ tên domain rằng mọi mục tiêu đã được dạy.','',
            '- Gắn lại các concept dùng chung đã tồn tại: `data/idempotency`, `data/exactly-once`, `data/streaming`, `data/orchestration`, `data/data-quality`, `data/cdc`, `data/scd-type-2`, `data/pii-protection`; Delta/lakehouse đã có ở một bài. Không đăng ký concept mới chỉ để thay tên sản phẩm.','',
            '- Bài thực hành cần ghi rõ phần chạy được cục bộ, phần cần workspace/Free Edition, quyền và giới hạn tính năng; SQL/PySpark cục bộ không chứng minh Auto Loader, Unity Catalog, Jobs hoặc bundle deploy thật.','',
            '- Các phát hiện đã đọc được ghi tại `initial-review-findings.md`. Chỉ các bài được nêu rõ mới có nhận xét ban đầu; chưa gán trạng thái reviewed cho toàn bộ 12 bài.','',
            '## Quyết định còn chờ','',
            'Giữ **Data Engineer Associate** hay đổi **Professional**? Sau khi chốt sẽ lập blueprint và track point đúng mục tiêu, trình duyệt theo quy trình của goal trước khi sửa nội dung theo từng bậc. Mốc này không thay thế những quyết định ID đang chờ ở các track khác.','']
    (R/'inventory-review.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Inventory report:all decks,domains,chapters,library and learn listed;no lesson edits.')

if __name__=='__main__':main()
