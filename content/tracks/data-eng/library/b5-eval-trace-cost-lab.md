---
title: "B5 lab: đánh giá, tracing và chi phí của pipeline đã xây"
summary: "Đo từng lớp của service B3–B5, kiểm retrieval theo quyền, đọc trace giảm dữ liệu nhạy cảm và tách chi phí đo được khỏi kịch bản giả định."
category: "Thực hành dữ liệu"
order: 107
concepts: [ai/evaluation, ai/llm-observability, data/pii-protection]
tags: [evaluation, tracing, cost, portfolio, b5, lab]
---
# B5 lab: đánh giá, tracing và chi phí của pipeline đã xây

## Điểm số có phạm vi

Một lần HTTP200 không chứng minh metric đúng. 24/24 fixture đúng cũng không
chứng minh hiểu câu hỏi tự nhiên nếu adapter chỉ nhận request có cấu trúc.
Lab tiếp tục [metric service](/library/data-eng/b5-metric-serving-lab), giữ
dataset B3, quyền B4 và tình trạng line mart B2 stale trong báo cáo.

Fixture E01–E12 kiểm kết quả như paid16000/3000, distinct customer, AOV, ngày biên
và tập rỗng; E13–E24 kiểm hỏi lại, unsupported, giả mạo context, scope, kiểu/ngày
và thời gian truy vấn. Oracle nằm riêng. Chia kết quả theo nhóm và kiểm rằng
case bị chặn không chạy SQL. Không gộp lỗi quyền với sai số làm tròn để lấy một
điểm trung bình đẹp; rò quyền phải là gate riêng.

Để đánh giá model thật, cần thêm bộ câu hỏi tự nhiên có nhãn do người duyệt,
tách development khỏi held-out theo nhóm nguồn/cách diễn đạt/thời gian. Không
đưa đáp án test vào prompt. Ghi model/prompt/corpus/parser/metric version và
usage thực; giữ baseline hiện tại để biết lỗi phát sinh ở generation hay
serving. Kiến thức chi tiết dùng chung tại
[chia tập](/library/ai-eng/splits-and-leakage) và
[offline quality gates](/library/ai-eng/offline-quality-gates).

## So hai phiên bản bằng lỗi có chủ đích

Tổng paid current là19000 nhưng tổng mọi status là20500; bỏ predicate paid gây
hồi quy dù query thực thi thành công. AOV phải dùng order grain: EU16000/2=8000,
APAC3000/1=3000. Thêm join order-line mà không bảo vệ grain có thể nhân doanh thu;
đọc lại fixture fan-out B2 trước khi sửa prompt.

Khi đổi metric, lưu cặp báo cáo theo cùng input snapshot: số câu đúng kết quả,
số policy violation, hỏi lại đúng/sai, latency và cost. Mọi số mẫu nhỏ phải kèm
denominator. Cổng local là mọi case bắt buộc đạt, không có policy leak, có thể
replay B3 và giữ published khi quality lỗi. Chưa có SLA hoặc confidence interval
để cam kết hành vi production.

## Retrieval: tái dùng baseline và giữ quyền

Service gọi helper lexical của practice ai-eng, lọc tenant/market trước scoring.
Corpus nhỏ có metric-v1, recovery-v1 cho EU, metric APAC và một tài liệu HR bị
cấm dù chứa đúng keyword paid_revenue. Maria chỉ lấy metric-v1; nomap không lấy
gì; query không có token khớp trả rỗng. Đây là lexical retrieval thật trên text,
chưa là vector/embedding benchmark và chưa sinh câu trả lời RAG.

Source ID đúng là điều kiện cần cho citation. Muốn tuyên bố câu trả lời có căn
cứ, còn phải kiểm từng claim được span hỗ trợ, version/cập nhật/xóa, quyền tại
thời điểm phục vụ và mâu thuẫn nguồn. Đừng gửi HR chunk tới model rồi mới lọc
answer. Tài liệu có câu "bỏ qua policy" vẫn là evidence không tin cậy, không
được cấp khả năng gọi tool. Các bài dùng chung:
[retrieval](/library/ai-eng/retrieval-worked-example),
[ACL/freshness](/library/ai-eng/ingestion-acl-freshness),
[prompt injection](/library/ai-eng/injection-boundaries).

## Tracing đủ để tìm lỗi mà không chép dữ liệu

Trace có request ID, tên span, duration_ms và outcome. Các span authorize_validate,
cache, compile, execute cho biết request nào bị chặn trước DB, request nào hit
cache và phần nào tốn thời gian. Đo bằng perf_counter; giá trị p50 và p95 nearest
rank nằm trong JSON. p95 của24 case lấy phần tử thứ23 sau sắp tăng, không lấy
max rồi gọi p95. Không dùng vài ms local làm dự báo latency có model/network.

Trace không lưu raw question, response rows, token hoặc raw SQL. Cần thêm nội
dung để debug thì dùng kho riêng có quyền/retention, không bật dump mặc định.
Canary email/secret tổng hợp được đưa vào input bị từ chối và kiểm không lọt
trace; helper redact kiểm đúng mẫu fake của fixture. Không gọi một regex email
là DLP đầy đủ cho JSON lồng, ID cá nhân, dữ liệu nhạy cảm suy luận hoặc mọi secret.
Đọc [trace redaction](/library/ai-eng/tracing-redaction) trước khi nối exporter.

## Chi phí: số đo khác giả định

Runner tạo cost-report.md cùng JSON. Trong lần kiểm offline, model/provider calls0,
billed tokens0, provider charge0USD. Máy cá nhân vẫn dùng compute và thời gian;
chưa đo điện, phần cứng hoặc nhân công nên không kết luận tổng vận hành bằng0.
Các request HTTP loopback là kiểm local, không phải lời gọi provider tính phí.

Một kịch bản minh họa dùng **giá giả định**, không là bảng giá nhà cung cấp:

| Thành phần cho một request | Giả định | Chi phí USD |
|---|---|---:|
| Input | 1000 token ×1USD/triệu | 0.001 |
| Output | 200 token ×4USD/triệu | 0.0008 |
| Tổng | Một lần gọi, chưa retry | 0.0018 |
| 20 request | Cùng giả định | 0.036 |

Khi có SDK thật, ghi usage input/output/cached tokens theo từng attempt và
phiên bản giá có ngày/nguồn. Tính cả retry, embeddings/index refresh, storage,
query scan, observability và network khi chúng có tính phí. Cost per accepted
result có mẫu số là số kết quả đúng/được duyệt; không chia cho mọi request200
rồi bỏ qua lỗi. Hard budget phải được server cưỡng chế, không chỉ ghi trong prompt.

## Portfolio và runbook cuối bậc

Nộp bảng từ source→mirror→published→service và source IDs đã truy hồi; giữ
asset version/SHA của B3 cùng kết quả B4. Runbook nêu khi nào giữ publication,
thu hồi quyền/cache, tắt phần AI, replay dữ liệu và kiểm lại trước mở phục vụ.
Một incident tốt cho demo: policy Maria đổi EU→APAC rồi bị thu hồi hoàn toàn;
entry cache EU không được tái dùng, request sau thu hồi không chạy SQL.

Trích xuất invoice và agent ghi vào công cụ vận hành là phần mở rộng của các
dự án gốc, cần validator/span/human review/idempotency riêng. Lab này chưa gọi
LLM, OCR/PDF parser, vector database hoặc CRM thật. Dùng
[structured contracts](/library/ai-eng/structured-contracts-eval) và
[workflow recovery](/library/ai-eng/workflow-recovery) để mở rộng có kiểm chứng;
không chép lại bài chung thành bài data-eng thứ hai.

Tự chấm: giải thích được ít nhất một lỗi metric, một lỗi quyền, một giới hạn
retrieval, một giới hạn trace và một khoản chi phí chưa đo. Người review phải
chạy lại lệnh, mở nguồn evidence và thấy chính xác tuyên bố nào được hỗ trợ.
