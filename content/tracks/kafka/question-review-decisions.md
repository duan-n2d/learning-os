# Tám sửa explanation Kafka — đã áp dụng source-only ngày 2026-12-07

Review ngày 2026-12-04; đã áp dụng 2026-12-07 theo chỉ thị đang có về review rồi sửa. Giữ stem/ID/type/difficulty/options/answer của cả tám câu; chỉ thay explanation. Old/new, ID và hash nằm trong `practice/runtime-evidence/2026-12-07-question-explanation-amendment.json`. Không seed; taxonomy/blueprint còn được review riêng.

## Q1

- Explanation đề xuất: “Dùng order_id làm key là lựa chọn phù hợp khi producer dùng partitioner và số partition ổn định, cùng cách serialize key và không override partition. Log order chỉ trong từng partition; thay mapping hoặc producer retry/in-flight không phù hợp có thể ảnh hưởng thứ tự entity. Compaction không tạo thứ tự toàn topic, còn consumer async phải tự giữ thứ tự tác dụng/commit theo yêu cầu.”
- Lý do: không biến cùng key thành bảo đảm vô điều kiện qua mọi cấu hình.

## Q2

- Explanation đề xuất: “Với consumer group subscribe thông thường của đề, hai partition chỉ có tối đa hai consumer được assign partition để đọc; consumer thứ ba không có partition. Tăng consumer từ một lên hai vẫn có thể chia lại hai partition vốn đều do consumer đầu giữ, dù trước đó không có partition chưa phân công. Không suy số worker xử lý async bên trong ứng dụng luôn bằng số partition.”
- Lý do: nêu đúng assignment limit, đồng thời sửa cách hiểu từ example thẻ consumer group.

## Q4

- Explanation đề xuất: “Compaction nhằm giữ trạng thái mới nhất theo key và dọn các phiên bản cũ theo tiến trình nền; không lập tức biến topic thành đúng một record mỗi key. Tombstone/delete retention và cấu hình compact,delete có thể loại cả dữ liệu theo chính sách. Offset gốc vẫn là vị trí record, có thể có khoảng trống; không dùng compaction như bảo đảm còn đủ lịch sử để replay mọi thay đổi.”
- Lý do: thêm tính bất đồng bộ, tombstone/retention và giới hạn replay.

## Q5

- Explanation đề xuất: “Với connector PostgreSQL log-based, Debezium đọc WAL để theo dõi INSERT/UPDATE/DELETE và tránh polling toàn bảng lặp lại. Vẫn cần logical replication, slot/publication/quyền phù hợp, snapshot ban đầu theo mode và quản lý WAL retention/schema. Snapshot có thể đọc bảng; hiệu quả/độ trễ phải đo theo workload và cấu hình, không phải cam kết luôn nhẹ hoặc tự sửa mọi schema.”
- Lý do: phân biệt snapshot và log streaming, bổ sung điều kiện vận hành.

## Q6

- Explanation đề xuất: “Backward compatibility xét schema reader mới đọc dữ liệu writer cũ; với field Avro mới có default hợp lệ, reader có thể điền default khi dữ liệu cũ thiếu field đó. Default không làm writer được bỏ field khi encode theo schema mới. Registry còn xét subject, mode và transitive policy được cấu hình; schema compatibility không tự kiểm ý nghĩa nghiệp vụ như đơn vị tiền.”
- Lý do: giữ hướng compatibility, phân biệt reader default với writer validation.

## Q7

- Explanation đề xuất: “Event time chọn cửa sổ theo thời điểm nghiệp vụ, watermark biểu diễn tiến độ/giả định để quản lý state và late data. Nó không xác nhận mọi event quá khứ đã đến; khi đóng/phát/cập nhật cửa sổ hoặc loại sự kiện trễ còn tùy engine, operator và lateness policy. Cần test late-event schedule thay vì chỉ cấu hình một khoảng chờ rồi coi kết quả đầy đủ.”
- Lý do: tránh hiểu watermark là chứng nhận đầy đủ hoặc luôn phát sau một thời gian cố định.

## Q8

- Explanation đề xuất: “Đo processing time, retry/error, throughput và skew giúp xác định bottleneck trước. Trong group subscribe thông thường, consumer vượt số partition không thêm assignment, nhưng không nên suy mọi xử lý nội bộ đều bị giới hạn đúng bằng số partition. Nếu dùng worker async phải giữ ordering và chỉ commit tiến độ hoàn tất an toàn từng partition; tăng partition còn có chi phí và có thể đổi mapping key.”
- Lý do: tách consumer assignment limit khỏi mọi khả năng song song xử lý, nêu commit gap.

## Q9

- Explanation đề xuất: “Topic/partition/offset và nguyên nhân lỗi giúp truy vết và replay có phạm vi. Cần thêm schema/source identity nếu phù hợp, kiểm secret/PII, quyền đọc và retention của DLQ; không đưa mật khẩu hoặc toàn bộ topic vào message lỗi. DLQ publication và commit tiến độ cũng có khoảng lỗi/trùng cần xử lý, còn replay phải theo dõi đã sửa nguyên nhân và tác động ở sink.”
- Lý do: bổ sung bảo vệ payload và boundary vận hành, không chỉ lưu metadata rồi bỏ quên DLQ.
