# B6: dạy bốn chủ đề còn lại của lô ops05

Sửa bốn bài hiện có: [ingestion/freshness](library/ingestion-acl-freshness.md), [tracing](library/tracing-redaction.md), [offline gates](library/offline-quality-gates.md), [PII/quyền](library/pii-rights-bias.md). Giữ ID bài. Bốn block mới chạy thật, sáu block Python cũ giữ nguyên; không chạy lại toàn bộ code cũ trong lô này.

[Native receipt](practice/runtime-evidence/cross-bank-ops-remaining-prerequisite-review-05/native.json) ghi **33 ca biên**, **4 lượt chuyển fixture đề sang hàm của bài** và SDK/Python/SQLite versions. Bốn chủ đề này cộng với bốn chủ đề core trước đó làm đủ phần chuẩn bị của cả tám nháp ops05; không nhận chỉ bốn block mới tự bao phủ toàn bộ tám đề.

| Chủ đề/target | Bổ sung | Ví dụ học khác fixture đề |
|---|---|---|
| Ops #15 | Complete-through theo manifest, kiểm coverage/NULL trước MIN | Shard-left120/shard-right95; đề A100/B80 |
| Ops #33 | ParentBased sampling, non-recording context và W3C carrier | ID giả a/b/c, root d; đề dùng1/2/3 |
| Ops #46 | Shared stream khác per-case RNG seed | Case C1/C2 vàdemo-generator-v1; đề A/B vàfixture-v1 |
| Ops #9 | Coupling route/payload/approval, gửi bytes đã kiểm | Case_update,T7/pending; đề refund_update,T1/open |

## Kiểm thực hành và ranh giới

SQLite thật kiểm MIN với B=NULL sẽ trả mốc của A nhưng guard trả unknown; thiếu B hoặc thay B bằng C để vẫn đủ count không được coi đủ coverage. Marker0 đã xác nhận khác NULL, negative/noninteger marker vàempty/duplicate manifest bị từ chối. Contract complete-through là giả định đầu vào mạnh của bài,không đo pipeline xử lý thay đổi thật. Link [Spark watermark của data-eng](/library/data-eng/b4-spark-watermark-lab) tái dùng bối cảnh streaming/late data;không chép lab hoặc coi mọi watermark có nghĩa completeness tuyệt đối. Hash bài DE tham chiếu ghi trong native,không sửa bài đó.

OpenTelemetry SDK1.45.3 thực với SimpleSpanProcessor/in-memory exporter kiểm unsampled parent tạo child context hợp lệ nhưng không recording/export. Carrier vẫn chứa traceparent flag00. Kiểm sampled parent,no parent,ALWAYS_ON override,invalid parent fallback vàcontext được khôi phục giữa các provider local. Generator ID cố định chỉ phục vụ fixture,single child/provider,không là generator production hoặc chứng minh uniqueness toàn hệ. Không HTTP/Collector/model/provider trace thật.

RNG dùng Random riêng cho mỗi case,seed derive từ version+ID bằng SHA-256. Native tái lập output theo shared stream đổi khi đổi thứ tự,còn per-case giữ kết quả theo ID;kiểm ID trùng/rỗng/sai type,case/version seed khác vàtập ca rỗng. Không nhận đã đo thread race,mọi Python/RNG version hay provider reproducibility. Bài vẫn yêu cầu manifest/output hash vàkhông cấp oracle cho generator.

Approval dùng policy/record tin cậy giả định vàspy không gửi email. Native kiểm principal/recipient/purpose sai,payload thêm field,sửa value dù field còn hợp lệ,digest khác vàshape body sai đều0 dispatch. Exact approved request với key order đảo gửi đúng bytes đã đóng băng;mutate dict caller sau đó không đổi bytes đã gửi. Payload NaN không serialize thành request hợp lệ. SHA binding không là chữ ký/credential;chưa auth/SMTP,expiry/revocation race hoặc policy API production.Nội dung không đưa ra kết luận pháp lý về consent.

Mỗi block chạy ở namespace riêng. Lượt transfer pagination hay sampler độc lập của các lô trước không được thay làm bằng chứng cho block mới:ở đây chính complete_through,sampling_demo,shared_stream/per_case_stream vàsend_if_approved của bài nhận fixture ops05. Bốn chủ đề core của lô05 được giữ hash/source từ transition trước,không viết lại receipt cũ.

## Render, map và ID

[Render receipt](practice/runtime-evidence/cross-bank-ops-remaining-prerequisite-review-05/render.json): **24 presentation Library**,bốn bài/ba viewport/hai theme. Heading/code khớp,không page error hoặc overflow ngang toàn trang;code/table cuộn tới cuối. Đã xem bốn ảnh mobile light. Viewport emulation với GET fixture,chưa kiểm mọi hit target,sticky-overlay,thiết bị thật hoặc AT.Không có sơ đồ mới.

[Map07](question-draft-assessment-map-07.md) có **60/60 proposal hiện có**,3 graph tùy chọn.Kiểm required lesson trước checkpoint,reading/section vàhash nguồn.Cụ thể:partition sau ingestion/freshness/SQL preparation;context sau tracing-and-redaction;RNG sau evaluation-protocol/ops-eval;outbound sau pii-and-data-rights/agent-tool-calling.Map này chưa ánh xạ toàn350 câu hiện hành vàapp vẫn chưa cưỡng chế chapter/prerequisite.

[Catalog11](question-cross-bank-draft-progress-11.json) giữ31/42 target thêm đã có đề,đồng thời ghi cả31 đã có chủ đề chuẩn bị được dạy.Không còn nháp ops05 thiếu prerequisite trong phạm vi chủ đề đã liệt kê;còn11 target safety chưa có đề đầy đủ.Tổng60 proposal chưa duyệt/áp dụng;card migration/factual stems/quota khó vàsemantic toàn bank vẫn chưa nghiệm thu.

350 ID câu,324 ID thẻ vàID bài giữ nguyên.Nguồn88 file chỉ đổi bốn bài trong lô này;grading/UI của tám đề ops05 tái dùng80 probe/48 presentation đã đóng băng sau kiểm draft/Worker/Exam UI SHA,không chạy lại hoặc nhận là Worker HTTP/auth/D1 thật.Validate/content:check vàNode350/60 đạt.

## Thời lượng và phát hành

Reading metadata20+25+10+30=85 lên40+50+25+50=165 phút,tăng80.Practice tách riêng15–25 phút ingestion,20–35 tracing,15–25 RNG và20–35 approval,tổng70–120 phút là ước lượng chưa đo người học.Các phần mới chỉ định B6/ops portfolio sau kiến thức nền,B3/B4 không phải dùng metric/context nâng cao trước khi được dạy.Khung66 lesson/tổng giờ vẫn cần hiệu chỉnh sau mọi bổ sung/đề/thẻ.

Bốn bản bài mới chưa commit/seed/deploy,không nằm trong release `644a097`.Finalizer v3 chỉ bổ sung cách đếm **cumulative** coverage của batch để ghi đúng tám chủ đề đã dạy qua hai transition;helper/receipt v1,v2 vàbefore copies giữ nguyên.Không nâng kết quả này thành nghiệm thu toàn track hoặc đã hết trùng.
