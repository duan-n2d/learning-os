# Review nền tảng và ingestion DP-600 — chưa áp dụng sửa kiến thức

Ngày 2026-12-04. Phạm vi: ba learn/21 step/9 check, sáu library, hai deck/51 thẻ và hai bank prepare/36 câu. Đã đọc nội dung hiện tại, đối chiếu tài liệu Microsoft và chạy phần DataFrame bằng Spark cục bộ. Đây là phát hiện/đề sửa trước blueprint, không phải nghiệm thu bậc hoặc toàn track; không thay nội dung/ID, không seed/deploy lô này.

## fabric-architecture-onelake — 7 step/3 check

| Step | Review và đề sửa |
|---|---|
| 1. Tenant | Giữ một OneLake logic/tenant, phân biệt namespace logic với dữ liệu ở nhiều region/capacity. Không suy mọi nguồn ngoài tham chiếu qua shortcut nằm vật lý trong tenant hoặc mọi admin đều có quyền đọc. |
| 2. Capacity | Giữ CU và chia sẻ tài nguyên, tránh xem Trial/F/P có đầy đủ cùng khả năng pause/resume/tính năng. Tài liệu trial riêng hiện nêu F4 hoặc F64 và có tính năng không hỗ trợ; không hứa “trial đầy đủ bằng F64”. |
| 3. Workspace | Nêu workspace type/capacity và loại item; workspace Pro/PPU không tự có Fabric compute cho non-Power-BI item. Đổi capacity không tự đổi ACL nhưng có điều kiện quyền, region, item/migration và tác động vận hành; không hứa chỉ đổi compute không cần kiểm gì khác. |
| 4. Item | Giữ container/item; Lakehouse cũng có Files không phải bảng Delta, notebook/pipeline/report là artifact chứ không phải tất cả item đều ghi dữ liệu Delta. Spark/T-SQL là hướng chọn công cụ, không phải hai đường duy nhất nạp dữ liệu. |
| 5. OneLake | Sửa khẳng định mọi workload ghi cùng một bản Delta và không có hai bản sao. Lakehouse/Warehouse dùng Delta cho bảng phù hợp; Files giữ CSV/JSON/ảnh, Eventhouse có representation riêng, mirroring tạo replica và shortcut có cache. Dùng chung data format/namespace không tự bảo đảm không nhân bản. |
| 6. Direct Lake | Nạp cột vào bộ nhớ khác một Import refresh sao chép toàn volume; không diễn đạt “không có cache/bản dữ liệu trong RAM”. Phân biệt Direct Lake over OneLake/SQL, framing và quyền đọc; việc có capacity là điều kiện cần, không thay schema/region/security/guardrails. |
| 7. Tổng kết | Sửa câu mọi item lưu Delta theo giới hạn trên. License khác authorization: F64+ không tự cho một người chưa được cấp quyền xem report. Dùng tình huống/đường truy cập thay học từ khóa đơn lẻ. |

Ba check chọn đáp án phù hợp trong các options hiện có. Why về OneLake dùng chung format cần bỏ suy diễn “mọi workload chung đúng một bản”; check capacity không chứng minh mọi workspace/license đều đáp ứng đủ Direct Lake. Các nhánh Direct Lake/security sẽ review riêng khi đọc bài tương ứng.

## lakehouse-vs-warehouse — 7 step/3 check

| Step | Review và đề sửa |
|---|---|
| 1. Ba store | Giữ chọn theo workload, ngôn ngữ, owner và độ trễ; không đồng nhất Eventhouse native với Delta hoặc mọi dữ liệu có sẵn ở mọi engine. |
| 2. Lakehouse | Phân biệt file trong Files với managed/recognized Delta table. Notebook/Spark/Copy/Dataflow có thể ghi, không phải file JSON tự biến thành bảng Delta/SQL table. |
| 3. SQL endpoint | Read-only đối với dữ liệu bảng, vẫn có DDL cho view/function/procedure/security được hỗ trợ. Quyền T-SQL không tự bảo vệ đọc thẳng qua OneLake/Spark; cần chỉ rõ đường truy cập và identity. |
| 4. Warehouse | Thay “DDL/DML đầy đủ” bằng T-SQL surface được hỗ trợ. Microsoft liệt kê subset ALTER TABLE và unsupported commands; multi-table transaction đúng nhưng không suy Warehouse là lựa chọn OLTP cho ứng dụng kế toán vận hành. |
| 5. Cross-database | Ví dụ ba phần cùng workspace cần schema/tên DB/quyền đúng và bảng đã được expose qua SQL endpoint. Không nhân bản cho query này khác “toàn hệ không có bản sao”; diagram không phải luồng copy LH→WH. |
| 6. Eventhouse | OneLake availability cung cấp representation Delta có sync/retention/giới hạn. Không biến bật tùy chọn thành cam kết dữ liệu đến tức thì hay mọi thao tác/security vẫn giữ nguyên. |
| 7. BI/chọn store | Giữ chọn Spark/T-SQL/KQL trong các lựa chọn; bổ sung latency, quản trị, cost và tính năng cụ thể. Ghi rõ ví dụ analytics, không dùng từ khóa thay yêu cầu nghiệp vụ. |

Ba check có đáp án phù hợp: multi-table T-SQL chọn Warehouse, JSON/PySpark chọn Lakehouse, endpoint read-only với bảng nhưng có view/security. Why “đầy đủ DML” cần giới hạn surface; chưa gọi Fabric thật để kiểm transaction hoặc quyền.

## dataflow-pipeline-notebook — 7 step/3 check

| Step | Review và đề sửa |
|---|---|
| 1. Chọn công cụ | Không chỉ dựa dữ liệu lớn/nhỏ và kỹ năng: xét connector, folding, destination, state, runtime/budget, freshness và recovery. |
| 2. Dataflow | Power Query low-code phù hợp người dùng được nêu; không coi Dataflow chỉ nhỏ/vừa hoặc staging luôn nhanh. Destination/mode/CI-CD tùy item/version/config; số connector cần nguồn và thời điểm. |
| 3. Pipeline | Giữ orchestration + copy, có lightweight mapping/type conversion. Pipeline có thể gọi SQL/notebook/dataflow transform phức tạp; không nói mọi activity chỉ copy hoặc không có biến đổi. Cần retry/idempotency và điều kiện thành công/lỗi của activity. |
| 4. Notebook | Spark là một runtime; Python notebook không Spark cũng tồn tại. Dữ liệu lớn không tự bảo đảm code đúng/nhanh: schema, ANSI, dedup theo version, join cardinality và driver memory cần dạy trước. |
| 5. Gọi notebook | Chuẩn bị parameter cell/tên/kiểu/default, credential/identity của run, timeout/retry và log. Một nơi điều phối không tự là transaction qua nhiều item hoặc exactly-once. |
| 6. Warehouse đích | Copy/Dataflow/procedure là các đường nạp có điều kiện. Cần staging, khóa/grain, xử lý update/delete, reject và commit/publish; không hứa COPY hoặc MERGE tự chống trùng. |
| 7. Recap | Giữ lựa chọn trong tình huống cụ thể; thêm ví dụ input→output/reject và điều kiện đo. Không biến hướng dẫn chọn nhanh thành quy tắc bất biến cho mọi khối lượng. |

Ba check chọn đúng theo tình huống analyst low-code/orchestration/PySpark. Chưa kiểm UI Dataflow/Pipeline hoặc notebookutils; local Spark không xác minh các tính năng SaaS này.

## Sáu library và ví dụ đã đọc

| Bài | Phát hiện/đề sửa cụ thể |
|---|---|
| fabric-architecture-licensing | Sửa mọi workload→Delta, trial luôn F64/đầy đủ, billing theo giờ thành điều kiện theo tài liệu và ngày kiểm. F64+ viewing còn cần quyền phù hợp, phân biệt author với viewer/embedded và per-user license với capacity. Bảng SKU trong tài liệu licenses còn ghi Trial 64, trong khi trang trial riêng ghi F4 hoặc F64: không hard-code một cấu hình cho mọi người học, kiểm capacity thực cấp. |
| onelake-shortcuts | Không hứa luôn mới/không tốn storage: external shortcut có cache và phụ thuộc nguồn/metadata/đường đọc. Internal passthrough có ngoại lệ delegated identity; phân biệt delete link với delete dữ liệu bên trong nếu có quyền. Tables hỗ trợ format/discovery theo tính năng, Files không tự thành bảng. ABFS/schema-enabled naming/region cần kiểm theo item thực. Không suy SQL security tự áp mọi engine. |
| lakehouse-warehouse-eventhouse | “T-SQL đầy đủ” sai phạm vi; bảng so sánh batch/real-time là xu hướng, không hard limit. Cross-DB SQL có prerequisites; Eventhouse availability không luôn native Delta. Kịch bản cập nhật số dư chỉ trả lời trong ba lựa chọn, cần tách analytics Warehouse khỏi OLTP SQL database. |
| dataflows-pipelines-notebooks | Bảng khối lượng/connector và notebook “không giới hạn” cần sửa. Cast rồi filter null có thể fail ở ANSI; dropDuplicates(OrderId) không giữ latest. Overwrite cả bảng không tự là incremental load an toàn. Copy/trigger/mirroring cần source/destination/feature prerequisites và metric đối soát. |
| pyspark-essentials | Lab dưới đây kiểm CSV/dedup/cast/join, chưa chạy Delta MERGE/OPTIMIZE/VORDER/VACUUM hay notebookutils. `header` quyết định tên cột/dòng đầu, `inferSchema` mới suy kiểu. MERGE phải xử lý nhiều source row/version/delete/concurrency; không nói cứ append sai, overwrite mất mọi dữ liệu hay MERGE luôn đúng. Broadcast cần kích thước thực tế; left join dimension trùng khóa tăng doanh thu. `toPandas` vẫn cần kiểm kích thước kết quả, không chỉ đã aggregate là an toàn. |
| tsql-warehouse | Danh mục surface/types/retention phải có ngày đối chiếu, không gọi local Spark là kiểm T-SQL. Các ví dụ COPY/CTAS/time-travel/CLONE/security chưa được thực thi trong Fabric. ROW_NUMBER UpdatedAt cần tie-break hợp lệ. PK/UK/FK NOT ENFORCED cần gate kiểm khóa trước join; RLS block predicate không được hỗ trợ trên Fabric theo tài liệu RLS, nên cụm “filter/block predicate” cần sửa. |

Các đoạn dài về schema/version/dedup/join/CDC dùng lại concept và lab data-eng; không viết lại bài nền tảng chỉ để đổi tên Fabric. Trước bài cần SQL JOIN/window, Python DataFrame, dữ liệu kiểu decimal/date/null, grain/business key/source version và retry/atomic publish. Code Fabric-only phải được gắn prerequisite rõ trước khi dùng.

## Thẻ và câu hỏi

[51 nhận xét theo từng thẻ](foundation-ingestion-card-review.md). Đã đọc đủ prepare-1 Q1–Q12 và prepare-2 Q1–Q24; [13 đề sửa cụ thể](foundation-ingestion-question-proposals.md), trong đó hai stem cần duyệt. Ngoài các đề đó:

- prepare-1 Q5/Q6 chọn công cụ đúng theo kỹ năng/logic, Q7 metadata-driven đúng pattern nhưng cần Lookup array/ForEach/concurrency, Q8 event trigger cần cấu hình nguồn/quyền, Q10 culture/type phù hợp, Q11 left anti đúng chiều khách hàng→đơn hàng.
- prepare-2 Q2 endpoint read-only, Q3 COPY INTO, Q4 NOT ENFORCED và Q5 unsupported trigger phù hợp tài liệu. Q10 Eventhouse là ứng viên cho telemetry; Q11–Q14 grain/SCD2/star/cardinality sẽ được đối chiếu sâu với bài semantic model, chưa nghiệm thu riêng từ lô này.
- prepare-2 Q15/Q16/Q23 về OPTIMIZE/VACUUM chưa được lab Delta xác minh; chỉ đọc/đối chiếu khái niệm, không nhận đã chạy. Q17 Delta/endpoint trong các options hợp mô hình học; Q18 complex types cần xem Direct Lake mode/column support khi review bài Direct Lake. Q20 mergeSchema, Q21 driver memory và Q22 parameter cell đúng hướng với các điều kiện đã nêu.
- prepare-2 Q24 gần trùng Q4 về metadata constraint NOT ENFORCED. Đề thay Q24 bằng bài tính fan-out join đã có lab (19→31), giữ số câu/difficulty nhưng cần duyệt stem/answer mới. Chưa kết luận toàn bộ 148 câu không trùng ý.

## Thực hành Spark đã chạy

Spark **4.3.0**, JRE **21.0.13.1**, local[2], ANSI bật, dữ liệu giả trong thư mục tạm. Đây không phải phiên bản/runtime Fabric được chứng nhận tương thích.

| Kiểm | Kết quả thực tế |
|---|---|
| cast decimal rồi filter not-null | `bad` gây CAST_INVALID_INPUT khi action chạy; filter không biến lỗi cast ANSI thành null. |
| dropDuplicates(OrderId) với hai thứ tự input | Cùng hai version O1 cho kết quả lần lượt 10,00 và 12,00; không có contract giữ latest theo UpdatedAt. |
| try_cast + validation + window version | Cách ly O2/O4/O6/O7 vì amount/date/null/âm; giữ O1=12, O3=5, O5=2, tổng 19. Tie-break IngestSeq là contract riêng của fixture, không áp tùy tiện cho dữ liệu thật. |
| dimension có C1 hai dòng | LEFT JOIN nhân đôi doanh thu O1, tổng tăng thành 31; gate phát hiện key C1 không unique. |
| dimension unique nhưng thiếu một key | O5 chưa có dimension; output VN=17, Unknown=2, tổng vẫn 19. Không bỏ nhóm null làm mất tiền. |
| header và inferSchema | Header true nhưng không infer: cột string. Header true + infer trên CSV số sạch: int/double. Header false: tên _c0/_c1. Schema inference không tự là schema tiền tệ đúng. |

[Receipt](practice/runtime-evidence/pyspark-ingestion-check.json) và [lệnh/exit code/log hash](practice/runtime-evidence/pyspark-ingestion-invocation.json). Mã runner chỉ thực thi phần CSV/DataFrame; **không chạy** saveAsTable(format delta), MERGE, T-SQL Warehouse, OneLake, Direct Lake hoặc pipeline SaaS. Spark đã stop, fixture dọn, không ghi DB dự án/production.

## Tài liệu và việc còn lại

14 URL Microsoft được GET trực tiếp, đều HTTP 200; receipt [thời điểm/status/page hash](practice/runtime-evidence/foundation-ingestion-official-sources.json). HTTP 200 không chứng minh mọi câu trong bài đúng. Nguồn chính cho các kết luận: [SQL endpoint](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint), [T-SQL surface](https://learn.microsoft.com/en-us/fabric/data-warehouse/tsql-surface-area), [shortcuts/identity/cache](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts), [license](https://learn.microsoft.com/en-us/fabric/enterprise/licenses), [trial](https://learn.microsoft.com/en-us/fabric/fundamentals/fabric-trial), [Direct Lake](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview), [Fabric RLS](https://learn.microsoft.com/en-us/sql/relational-databases/security/row-level-security?view=sql-server-ver17).

Còn năm learn/36 step và 16 library chưa qua lô review kỹ thuật này; 240 thẻ và 112 câu ngoài phạm vi hai deck/hai bank hiện tại. Đây là số phần chưa có receipt review của lô này, không phải số nội dung cần viết mới. Blueprint/track point chưa được duyệt; mọi đề sửa còn pending. Đề xuất code riêng: không thêm field/schema trong lô này; runtime local là lab reviewer, không thêm vào luồng người học trước khi duyệt thiết kế.
