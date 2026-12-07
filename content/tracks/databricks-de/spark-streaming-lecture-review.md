# Spark SQL/Structured Streaming — review và thực nghiệm cục bộ

Phạm vi đọc thêm: hai library Spark SQL/Structured Streaming, 31 thẻ
`dbx-spark-processing` và processing Q15–27 (13 câu). Không đổi target, domain,
blueprint, teaching source hoặc ID; chưa nghiệm thu track.

## Spark SQL cheat sheet: từng nhóm ví dụ

| Nhóm | Kết luận và phần cần bổ sung |
|---|---|
| Join | Giữ inner/left/semi/anti. Fixture có duplicate trái và dimension duplicate: inner4/left6/semi2/anti2. Semi không nhân theo số matches bên phải, không có nghĩa tự dedup trái. Equality với key NULL khác null-safe equality. |
| Broadcast | Nhỏ không tự bảo đảm broadcast; statistics, threshold, hint/join support và memory có ảnh hưởng. Không mô tả mọi join là wide shuffle hoặc hint luôn thắng. Chưa test Photon/AQE/production perf. |
| Window | order_date trùng làm ROWS running-total/lag/row_number thiếu tie-breaker; giữ chi tiết không đồng nghĩa chọn đúng grain. LAG là row trước theo order, không luôn tháng trước trên calendar thiếu kỳ. |
| Latest dedup | Cần source sequence/tie policy khi updated_at trùng. Native QUALIFY đã chạy trên Spark4.3 đang cài, không khẳng định chỉ Databricks mới hỗ trợ hoặc mọi OSS version đều hỗ trợ. Kết quả một row tại timestamp mới nhất chưa đủ chọn event nghiệp vụ thắng. |
| Complex types | Cần fixture struct/array/map schema, empty/NULL/malformed. Array[0] đúng zero-based nhưng có thể lỗi khi empty + ANSI; get có thể là safe alternative theo engine. explode thay grain; outer giữ placeholder row, không thêm item thật. |
| JSON | schema_of_json lấy từ sample, không đầy đủ cho mọi input. from_json/malformed/types cần parser mode, corrupt column và business validation; lô này chưa chạy mọi JSON SQL snippet. |
| Higher order | Native test xác nhận NULL propagation ở aggregate và exists unknown. Thêm expected output cho empty/null arrays, price type và rounding/currency; không tùy tiện đổi unknown thành zero. |
| Pivot/CASE | PIVOT SUM mất chi tiết nên UNPIVOT không thực sự đảo lại dữ liệu gốc. CASE NULL rơi ELSE low ở ví dụ, cần unknown policy rõ và boundary tests100/1000. Chưa chạy nguyên PIVOT example. |
| View/CTE | Session/application/catalog scope tùy môi trường. CTE không mặc định materialize/cache hoặc tính một lần. global_temp không thay UC governed cross-workspace object và không được hỗ trợ giống nhau mọi compute mode. |
| Writes | Các dấu ... là trích đoạn, chưa có schema/catalog/privileges/compute. INSERT OVERWRITE/REPLACE có overwrite/schema/history semantics theo provider/version; không học như thao tác thay nhau an toàn. |
| MERGE | Giữ pure-upsert skeleton trong scope fixture đúng key/version. Native Delta lô trước đã cho thấy unmatched delete/stale update/resurrection; không gắn dedup ngẫu nhiên rồi gọi CDC đúng. |
| Null | Giữ IS NULL/<=>/coalesce; có fixture NULL equality và CASE. Thêm NaN, NOT IN với NULL, SUM/COUNT khác nhau khi triển khai bài đầy đủ; chưa chạy hết các biến thể này trong lô. |

Tái dùng các bài grain/join/cardinality/contracts của data-eng; library này
giữ vai trò tra SQL kèm fixture, không chép lại giáo trình nền.

## Structured Streaming: từng mục cần sửa

Mô hình micro-batch hữu ích nhưng exactly-once cần replayable source, checkpoint
bền, deterministic transformation và supported sink semantics. Checkpoint không
backup source/sink, không tự dedup business events trong file mới và không tạo
transaction chung với email/HTTP. Đổi checkpoint/query state cần recovery plan.

Trigger AvailableNow có ranh giới backlog; processingTime không guarantee hoàn
tất mỗi interval nếu batch chậm. Continuous Processing, real-time mode và các
API/runtime support khác nhau; không gộp mọi cơ chế latency thấp thành cùng
tính năng. Output modes là result-table semantics, còn sink/operator phải hỗ
trợ tương ứng; direct Delta update mode không mặc định dùng được.

Watermark theo event time đã quan sát, không theo đồng hồ tường hoặc TTL cứng.
Bảo đảm một chiều không có nghĩa mọi event quá threshold đều bị bỏ. Cleanup
cần đúng event-time expression, operator, output mode và watermark tiến triển;
complete mode giữ aggregate state. Stream-stream inner join có thể không đặt
watermark nhưng state có thể tăng mãi, khác nói mọi join bắt buộc có watermark
để được phép chạy. [Spark guide4.3](https://spark.apache.org/docs/4.3.0/streaming/apis-on-dataframes-and-datasets.html).

Đoạn foreachBatch nói MERGE theo khóa + dedup batch là đủ phải sửa. Còn late
events, tie/order, partial commit, non-deterministic calculations, side effects,
empty batches và checkpoint-generation identity. Với stateful input còn phải
consume batch đủ theo runtime. [Databricks foreachBatch](https://docs.databricks.com/aws/en/structured-streaming/foreach).

SkipChangeCommits bỏ cả modifying commit; có thể mất inserts trong cùng commit
và không phản ánh updates/deletes. CDF cần được bật, còn history và phải xử lý
change types; không gọi skip là cách CDC tương đương CDF.
[Delta streaming](https://docs.databricks.com/aws/en/structured-streaming/delta-lake).

Stream-static Delta trên Databricks có latest-version behavior theo docs, nhưng
không mở rộng thành mọi cached/materialized/OSS static relation đều refresh.
Nếu dimension đổi giữa các attempts thì replay có thể đổi output; cần snapshot
version policy hoặc reload cố ý theo SLA.
[Join behavior](https://docs.databricks.com/aws/en/transform/join).

## Thực nghiệm native Spark đã chạy

[Runner](practice/check_spark_processing.py), Spark4.3.0/Java21 trong WSL,
local[2], SQL/JVM native và file-source streaming; dữ liệu tự sinh trong thư
mục tạm. Không dùng Delta Spark plugin, Databricks credentials, Auto Loader
hoặc UC. Các API riêng của Databricks chưa được chạy bởi lab này.

1. Chạy bốn câu join nguyên từ SQL block bài viết trên fixture có duplicate
   trái và phải: row counts inner4/left6/semi2/anti2.
2. NULL=NULL cho unknown, NULL<=>NULL cho true; CASE NULL cho low như code.
   Rank/dense_rank DESC trả 1,1,3 và 1,1,2.
3. QUALIFY gốc chọn amount100 giữa hai rows cùng updated_at; policy thêm
   source_seq DESC chọn amount200. Đây là một quan sát tie, không phải chứng
   minh đã benchmark mọi cách partition hoặc lần chạy đều nondeterministic.
4. Array hai items + empty + NULL: explode2/outer4. tags[0] lỗi ANSI cho
   empty array, get(tags,0) trả ['a',NULL,NULL]. Higher-order aggregate có NULL
   trả NULL, exists trên array chỉ NULL trả unknown.
5. Stream file có A100/B200, callback ghi SQLite rồi chủ động fail trước
   stream checkpoint commit. Restart cùng checkpoint thực sự gọi batch0 lần
   nữa: append sink4rows/sum600; guarded sink2rows/sum300.

Guarded sink dùng khóa (stream identity,batch,event ID) chỉ là reference cho
fixture này. Không coi INSERT OR IGNORE là CDC đầy đủ: payload conflict cùng
identity, checkpoint reset/generation, transaction coupling và business ordering
vẫn cần policy. Không chứng minh native Delta streaming sink hoặc HTTP exactly-once.

Lượt đầu tất cả runtime assertions đi qua nhưng ghi JSON bị lỗi datetime.
Đã sửa serializer cho datetime, giữ log thất bại và chạy lại thành công.
Lỗi SQL mảng rỗng và callback failure là ca chủ động, không bị che thành query
không có lỗi. Fixture đã dọn.
[Kết quả](practice/runtime-evidence/spark-processing-reference.json),
[log đầu](practice/runtime-evidence/spark-processing-initial-serialization-failed.log).

Watermark đã có fixture native trong data-eng B4, không chạy lại rồi gọi là
test mới. Lô này đối chiếu docs để sửa guarantee/mode scope, chưa chạy fixture
watermark mới, stream-stream join, Delta CDF, Photon hoặc toàn bộ SQL snippets.

## Processing Q15–27

| Câu | Kết luận |
|---|---|
| 15 | Session temp view đúng scope notebook/classic; tránh hứa mọi compute mode chia sẻ global_temp. |
| 16 | ANTI đúng, thêm NULL equality và duplicate-left semantics; đã native test. |
| 17 | Latest ROW_NUMBER đúng cho một latest timestamp; cần tie policy để deterministic business winner. |
| 18 | DENSE_RANK đúng khi DESC; native đã kiểm. |
| 19 | Transform đúng, giữ; NULL policy bổ sung trong library/card. |
| 20 | Watermark đúng lựa chọn cấu hình nhưng sửa giải thích cutoff/drop/state guarantee quá cứng. |
| 21 | Idempotency cần thiết; native replay batch0 chứng minh callback có thể chạy lại sau sink commit. |
| 22 | Broadcast đúng lựa chọn theo assumptions; physical strategy phải kiểm chứ hint không luôn được dùng. |
| 23 | Usually wide đúng trong stem; explanation cần bỏ luôn-cần-shuffle. |
| 24 | Silver đúng, giữ; design pattern không tự làm quality tăng. |
| 25 | Skip nếu chấp nhận bỏ cả commit, CDF nếu cần changes; không gộp hai cách như cùng business result. |
| 26 | withColumn đúng, giữ; thêm trường hợp thay tên cột hiện có trong bài đầy đủ. |
| 27 | Explode đúng nhưng trùng quyết định với processing Q8; đề giữ Q8, thay Q27 bằng tình huống khác sau duyệt. |

Có 10 đề explanation giữ ID. Tổng duplicate pairs đang chờ tăng từ11 lên12;
chưa có đề thay cụ thể cho Q27 và chưa sửa/xóa câu nguồn. Chưa nghiệm thu track.
