# Review phần nguồn còn lại DP-600 — 2026-12-04

Lô này đọc ba library cuối, 81 thẻ (DAX 28, RTI/KQL 27, Warehouse/T-SQL 26), 23 câu (prepare-3 còn 12, prepare-4 có 11). Chỉ báo cáo/proposal/helper reviewer, không áp dụng sửa nguồn. Sau lô, coverage lần đọc nguồn đạt 8 learn/57 step/24 check, 22 library, 291 thẻ, 148 câu. **Đây không phải nghiệm thu toàn track**, vì còn sửa được duyệt, kiểm Fabric, rà trùng ý toàn diện, review guide path và blueprint/track point.

## Library monitoring-capacity

Giữ bảng phân biệt Monitoring hub, Capacity Metrics, Query Insights, performance tools và audit. Bổ sung scope quyền, loại operation được log, độ trễ, retention, telemetry setup và ví dụ truy ngược run ID → item → operation → thời điểm tải. Không chọn công cụ từ một keyword rồi nhận đã xác định root cause.

Sai/thiếu đáng chú ý: không phải mọi operation đều tính CU giống nhau (ví dụ replication mirroring); không phân loại interactive/background chỉ bằng việc người dùng bấm hay scheduler chạy. Warehouse có nhiều operation báo background theo service, trong khi bảng bài hiện gom SQL user query vào interactive. Smoothing là phân bổ accounting, không làm execution tự hết tranh tài nguyên hoặc bảo đảm job đêm không bị throttle. Max Memory của Direct Lake không phải guardrail fallback; tham chiếu review storage thay vì lặp lỗi. [Throttling](https://learn.microsoft.com/en-us/fabric/enterprise/throttling), [Warehouse smoothing](https://learn.microsoft.com/en-us/fabric/data-warehouse/compute-capacity-smoothing-throttling).

Phản ứng sự cố cần tách latency/queue/resource limit/throttling. Đo baseline, query/refresh costs, carryforward và ảnh hưởng quyền trước scale. Pause/resume không xóa hóa đơn smoothed usage đã tích lũy; ghi rõ ảnh hưởng service availability và billing khi đề xuất scale/pause cho lab. Không chạy thay capacity hay gọi alert gửi tin thật. [Paused capacity](https://learn.microsoft.com/en-us/fabric/enterprise/monitor-paused-capacity).

Ví dụ đề xuất khi được duyệt: cùng thời điểm report chậm có hai giả thuyết — query FE nặng hoặc capacity interactive rejection. Thu thập visual timing và capacity timepoint tương ứng, không kết luận từ duration một mình. Khi metrics không có permission/operation coverage, ghi thiếu bằng chứng thay vì ghi không có lỗi.

## Library kql-real-time-intelligence

Giữ giới thiệu pipeline query, component roles và ngôn ngữ. Sửa mô hình Eventhouse=stream/Lakehouse=batch tuyệt đối; Lakehouse cũng hỗ trợ streaming. Eventstream có aggregate/join/window, không chỉ routing. Tài liệu hiện hành có no-code stream join và reference-data join; vì vậy distractor Eventstream không làm join trong prepare-4 Q9 đã lỗi thời. Cần giới hạn câu vào hai bảng batch không có event stream. [Eventstreams](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/overview), [reference join](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/enrich-events-with-reference-data).

OneLake availability tạo Delta representation được service quản lý, không đồng nghĩa không có bản biểu diễn khác hoặc mọi engine nhìn cùng commit tức thời. Trang tiếng Anh cập nhật 03/12/2026 mô tả near-real-time, schema synchronization cho SQL endpoint và legacy delayed batching; không chép thông số latency cũ từ bản localized rồi áp cho mọi tenant. Cần kiểm source/KQL count so Delta count, schema/type mapping, effective identity và framing trước nhận freshness. [OneLake availability](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-house-onelake-availability).

Đã dùng **Microsoft.Azure.Kusto.Language 12.4.1** để parse và semantic-bind 20 ca với table symbols khai báo, không cluster. Trong 13 snippet/đáp án source được kiểm, 12 không có error; **code block thứ hai library có hai lỗi** vì hai query Devices/Telemetry nằm chung không phân cách. Hai query tách riêng và đề query 90 ngày có upper bound bind thành công. Đề sửa khi được duyệt: tách thành hai code fence có đầu ra riêng hoặc dùng statement separator đúng, rồi chạy từng query trên fixture Kusto/Fabric.

Các ca control phát hiện missing column, sai hoa-thường tên table và thiếu expression. Đặc biệt parser chấp nhận `OrderDate == 90d`; điều đó không làm nó thành bộ lọc rolling 90 ngày. Lần đầu reviewer mong parser bắt type comparison này nên test harness fail; raw output giữ riêng, đã sửa kỳ vọng theo quan sát, không sửa source. Không dùng parser pass làm bằng chứng kết quả dữ liệu đúng. [Kusto.Language API](https://github.com/microsoft/Kusto-Query-Language/blob/master/src/Kusto.Language/readme.md).

Cần thêm ví dụ kiểm được thay mẹo: default join `innerunique` dedup trái khác `inner`, `leftouter` không được đổi hai phía chỉ để tối ưu; `has` token khác `contains` substring; `between` đóng cả hai biên; `arg_max` cần tie policy; `let` bind expression không tự materialize. `bin` không điền bucket thiếu, dcount có tính ước lượng và render còn phụ thuộc client. [Join](https://learn.microsoft.com/en-us/kusto/query/join-operator), [let](https://learn.microsoft.com/en-us/kusto/query/let-statement). Chưa chạy data engine, materialized view, update policy, Activator hoặc render timechart Fabric.

## Library exam-strategy-4-week-plan

Đã đối chiếu lại study guide 19/10/2026: ba khoảng trọng số 25–30/45–50/25–30; app 27/47/26 là lựa chọn nội bộ trong khoảng, không là tỷ lệ cố định Microsoft. Trang chứng chỉ hiện ghi 100 phút và bảy ngôn ngữ phù hợp bài. 700 là scaled score, không thay bằng 70% raw; 40 câu/100 phút của app là bài luyện. [Study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-600), [chứng chỉ](https://learn.microsoft.com/en-us/credentials/certifications/fabric-analytics-engineer-associate/).

Bài hứa 28 buổi nhưng path nguồn có 29 lesson, 725 phút. Không xóa lesson để khớp tiêu đề; blueprint sau duyệt phải tách giờ đọc/học và thực hành, có prerequisite/mốc/mini-project. Ngày thi 26/12/2026 trong summary không có bằng chứng là lịch cá nhân người học; đề bỏ hard-coded date hoặc ghi ví dụ có giả định khi được duyệt. Hai mock 100 phút không thể tính như hai session 25 phút mà vẫn nói đủ thực hành.

Các mẹo phải kế thừa caveat các lô trước: Viewer role tự nó không có ReadAll nhưng còn grants khác; classic/calendar date rules khác nhau; endpoint chỉ read data nhưng có supported DDL; Warehouse không là toàn bộ SQL Server surface; existing paired deployment có thể giữ data. Tự đọc docs/Practice Assessment không cấp chứng nhận, và khuyến nghị least-copy/least-privilege phải vẫn thỏa freshness/security/reliability, không là cách đoán đáp án chắc chắn.

Kế hoạch thực hành cần matrix free/local/trial/purchased-feature. Ví dụ TWA không trial theo docs đã kiểm; không hứa mọi bài chạy trên free tier. Tái dùng data-eng labs cho grain/SCD2/quality; chỉ thêm phần Fabric riêng và ghi phần cần tenant. Chưa lập blueprint thay người dùng trước khi duyệt Bước 0.

## 23 câu còn lại

| Câu | Nhận xét |
|---|---|
| prepare-3 Q1 | arg_max đúng, cần giải thích max ties nếu muốn latest deterministic. |
| prepare-3 Q3 | OneLake availability đúng chức năng, thêm lag/schema/security, không coi no manual copy là không có Delta representation khác. |
| prepare-3 Q4 | Eventstream đúng; bổ sung transforms/connector support, không phủ nhận join capability. |
| prepare-3 Q5 | Catalog phù hợp discovery, nhưng quyền/discoverability giới hạn kết quả, không mọi item tenant. |
| prepare-3 Q6 | Real-Time hub đúng; giữ, phạm vi nguồn có quyền/connector hỗ trợ. |
| prepare-3 Q7 | Visual query editor phù hợp mục tiêu SQL UI; giữ, không nhận đã click UI. |
| prepare-3 Q13 | ABFS/shortcut đúng path không copy thủ công; không tự cấp source/target rights. |
| prepare-3 Q14 | Gateway phù hợp private Oracle, cần network routing/connector/client support, không mặc định mọi VNet route đủ. |
| prepare-3 Q19 | Pipeline Copy hợp mục tiêu; giữ, chưa benchmark file 10 GB thật hoặc source auth/schema. |
| prepare-3 Q20 | Materialized view không hỗ trợ Warehouse theo surface hiện hành; giữ. Khác materialized lake view và KQL materialized view. |
| prepare-3 Q21 | from_json đúng; malformed payload/schema mismatch cần quarantine, khác explode mảng. |
| prepare-3 Q23 | summarize đúng text answer; giữ. |
| prepare-4 Q1 | Import OneLake integration đúng; thêm capacity/settings/export freshness và security ở file path. |
| prepare-4 Q2 | CTAS đúng; kiểm dimension unique/grain vì JOIN có thể fan-out. |
| prepare-4 Q3 | Left outer giữ Orders, không bảo đảm mỗi order chỉ một row nếu dimension duplicate. |
| prepare-4 Q4 | isNotNull đúng NULL; Spark lab giữ NaN, cần phân biệt invalid/missing semantics. |
| prepare-4 Q5 | Đọc directory hợp lý nhưng header không tự bảo đảm schema/types; đề option ghi Delta format rõ. |
| prepare-4 Q6 | Đề hỏi tỷ lệ nhưng code đếm NULL; lab bốn dòng cho count 1, rate 0.25. Đề thay option bằng avg(isNull cast double), empty trả null. |
| prepare-4 Q7 | Unknown key giữ fact nhưng cần reconciliation; không âm thầm làm mất identity/SCD2 history. |
| prepare-4 Q8 | Aggregate trước Import giảm rows nếu grain phù hợp; cần giữ count/sum cho measure không additive và yêu cầu drill detail. |
| prepare-4 Q9 | Explanation Eventstream chỉ routing đã sai; đề làm rõ batch/static input, giữ hai đáp án SQL/Dataflow. |
| prepare-4 Q10 | ago hợp ý; nếu tương lai có thể xuất hiện, thêm upper bound now() trong option để đúng khoảng gần nhất. Parser không chứng minh filter logic. |
| prepare-4 Q11 | Endpoint/cross-database đúng hướng supported; kiểm quyền/DDL surface và không cho mọi Spark write ngược mirrored/managed source. |

## Thực nghiệm mới và điểm trùng

Native Spark 4.3.0/JRE21: bốn giá trị NULL/1/NaN/2 cho source expression count=1, null-rate average=0.25, isNotNull giữ 3 và NaN count=1. Empty rate trả null. Đây là DataFrame thật, không Delta table/Fabric notebook. Spark stop, fixture dọn; [runner](practice/check_prepare_nulls.py). KQL: [C# harness](practice/KqlReview.cs), [runner](practice/check_kql_language.py), chỉ parse/bind như nêu trên. Project npm/dependency manifest không thay đổi; NuGet cache riêng ngoài repo.

Phát hiện trùng cụ thể: `dp600-warehouse-tsql` #22 và `dp600-performance-monitoring` #16 đều hỏi Query Insights views cùng chức năng. Đề giữ #22, archive #16 sau duyệt, kèm ID nguồn trong receipt. Không tự xóa thẻ hay đổi front để giấu trùng. Các cặp definition/comparison khác chỉ được giữ nếu có nhiệm vụ nhận thức/ví dụ khác; vẫn cần đối chiếu semantic toàn track, chưa ghi duplicate-free.

Kiểm toàn bộ 291 thẻ còn thấy **237 thẻ chưa có example**. Schema cho phép bỏ field này nên validate xanh không chứng minh đã đạt yêu cầu ví dụ thực tế. Danh sách deck/row/front/ID nằm tại `practice/runtime-evidence/missing-example-inventory.json`; cần bổ sung theo nội dung được duyệt, có dữ liệu/đầu ra khi thích hợp, không thêm ví dụ filler hoặc tự đổi front/ID.

[81 nhận xét từng thẻ](remaining-card-review.md); [18 đề sửa câu](remaining-question-proposals.md), một stem mới cần duyệt. Tất cả source và ID còn nguyên; chưa seed/deploy.
