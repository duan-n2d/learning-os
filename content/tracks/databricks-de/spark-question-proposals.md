# 10 đề explanation processing Q15–27 — chưa áp dụng

Giữ stem/ID/options/answer/type/difficulty. Q19, Q24, Q26 giữ source hiện tại.
Q27 còn cần đề thay riêng do trùng quyết định với Q8; chưa tự đổi ID.

## processing Q15

- Explanation đề xuất: “Temporary view thuộc SparkSession đã tạo nó trong môi trường notebook/classic được nêu, không được đăng ký thành UC table/view cho mọi notebook. Không suy mọi compute mode hỗ trợ global_temp hoặc chia sẻ session giống nhau. Khi cần consumer khác session/workspace, dùng persistent object với catalog/schema và quyền phù hợp; cùng cluster không tự cấp data visibility của session.”

## processing Q16

- Explanation đề xuất: “LEFT ANTI JOIN giữ các rows trái không có equality match bên phải, chỉ trả columns trái. Với key NULL và điều kiện =, không có match NULL=NULL nên row thường được giữ; null-safe equality cho semantics khác. SEMI giữ rows có match và không nhân do duplicate bên phải, nhưng vẫn giữ duplicate rows đã có bên trái. Native fixture đã kiểm các khác biệt cardinality này.”

## processing Q17

- Explanation đề xuất: “ROW_NUMBER theo id và updated_at DESC rồi lọc rn=1 chọn một row có timestamp mới nhất cho mỗi key trong supported QUALIFY environment. Nếu timestamp trùng, cần source sequence/tie-breaker đáng tin để chọn deterministic đúng policy; chỉ order theo timestamp không tự quyết event nghiệp vụ thắng. DISTINCT loại trùng toàn row, không thực hiện latest-version policy.”

## processing Q18

- Explanation đề xuất: “Khi ORDER BY score DESC cho 100,100,90, DENSE_RANK cho 1,1,2; RANK cho 1,1,3; ROW_NUMBER cho các số riêng 1,2,3 nhưng không xác định row nào thắng tie nếu order thiếu phân biệt. Native Spark fixture đã kiểm thứ tự DESC này. Đổi hướng ordering hoặc partition sẽ đổi kết quả, không học dãy rank tách khỏi window definition.”

## processing Q20

- Explanation đề xuất: “Đặt watermark trên event_time trước event-time window aggregation là cấu hình phù hợp để giới hạn state khi operator/output mode hỗ trợ. Delay so với observed maximum event time, không đồng hồ hệ thống; dữ liệu trong ngưỡng có one-sided guarantee, ngoài ngưỡng có thể hoặc không được xử lý, không cutoff drop cứng. Append/update có cleanup theo điều kiện, complete giữ aggregate state nên không tự dọn như vậy. AvailableNow/broadcast không thay event-time state policy.”

## processing Q21

- Explanation đề xuất: “foreachBatch có thể chạy lại cùng batch ID sau khi sink đã commit nhưng stream chưa commit progress. Native Spark test đã tái hiện replay batch0: append đơn giản tạo 4 rows/tổng600 thay vì 2/tổng300; sink dedup theo stable stream/batch/event identity giữ 2/tổng300. MERGE theo key không tự bảo đảm mọi ordering/side effects idempotent; cần deterministic transformations, source ordering và transaction design. Đây không là kiểm Delta native streaming sink.”

## processing Q22

- Explanation đề xuất: “Broadcast dimension có thể tránh shuffle fact trong supported join strategy khi dimension đủ nhỏ và memory/statistics/config phù hợp. Hint là lựa chọn phù hợp trong các options nhưng không bảo đảm mọi join type/plan đều dùng broadcast hoặc không OOM. Repartition/coalesce/cache không tự thay broadcast join; kiểm executed plan và representative workload trước kết luận hiệu năng.”

## processing Q23

- Explanation đề xuất: “groupBy/aggregation và join hai large DataFrames thường cần redistribution nên là lựa chọn wide trong các options; filter/select thường narrow. Tuy nhiên physical shuffle không bắt buộc giống nhau ở mọi plan: partitioning, broadcast strategy, AQE và single-partition input có thể đổi exchanges. Kiểm executed plan, không dùng tên operation như chứng minh luôn có network shuffle.”

## processing Q25

- Explanation đề xuất: “Delta source streaming thông thường yêu cầu append-only. skipChangeCommits phù hợp nếu business chấp nhận bỏ cả modifying commits; không apply update/delete và có thể bỏ cả inserts đi cùng commit đó. Nếu cần phản ánh thay đổi phải dùng CDF/CDC với schema, retention và xử lý các change types đúng. Xóa checkpoint hoặc đổi CSV không sửa data semantics; native OSS Spark fixture hiện chưa kiểm Delta source option này.”

## processing Q27

- Explanation đề xuất: “explode trả một output row cho mỗi array element trong ví dụ. Empty hoặc NULL array không tạo row; explode_outer giữ một row placeholder NULL cho các trường hợp đó nên phải định nghĩa grain trước đếm. collect_list gom rows, không thực sự inverse vì có null/order/aggregation semantics; flatten chỉ làm phẳng array lồng. Native fixture kiểm explode2 so với explode_outer4 rows.”
