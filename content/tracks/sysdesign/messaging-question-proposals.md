# Đề sửa explanation queue/pubsub/stream — chưa áp dụng

Ngày 2026-12-04. Năm câu đều thuộc file `questions/communication.yaml`.
Giữ nguyên stem, options, answer, difficulty và type; ID cũ = ID đề xuất.
Không coi các đề xuất này là đã duyệt hoặc đã seed.

## communication Q7

- ID: `s_9a01a4173c004cd6`.
- Explanation đề xuất: “Mất ACK có thể làm message được giao lại sau khi tác dụng đã xảy ra. Consumer cần idempotent trong đúng ranh giới tác dụng: nếu dùng DB, marker dedup và cập nhật nghiệp vụ phải cùng transaction, với key/payload ổn định. Upsert một bảng không tự bảo vệ notification, số dư cộng dồn hoặc HTTP ngoài DB; sink ngoài cần cơ chế idempotency/phối hợp riêng. Queue không tự biết toàn bộ side effect đã thành công.”
- Lý do: sửa điều kiện correctness còn thiếu; đã kiểm khoảng lỗi bằng SQL và HTTP loopback.

## communication Q8

- ID: `s_75504d2494190023`.
- Explanation đề xuất: “Giới hạn retry và đưa poison message sang DLQ giúp cô lập lỗi để điều tra và replay có kiểm soát. Chính sách chuyển DLQ phải được cấu hình theo broker; cần theo dõi retention và giữ ID để tránh tác dụng trùng khi replay. Thêm consumer không sửa payload/bug gây lỗi. Poison message có thể chặn một group/partition hoặc gây tải retry, nhưng không phải mọi queue đều dừng toàn bộ message khác.”
- Lý do: bỏ khẳng định mọi consumer/queue đều kẹt giống nhau; giữ lựa chọn DLQ đúng hướng.

## communication Q10

- ID: `s_09479f315df726b2`.
- Explanation đề xuất: “Dùng order_id làm key giúp các event cùng đơn được định tuyến về cùng partition khi partitioner và mapping còn ổn định. Để tác dụng xử lý đúng thứ tự còn cần producer có cấu hình retry/idempotence phù hợp và consumer giữ thứ tự theo partition/key, không để task song song hoàn tất đảo thứ tự. Log partition có thứ tự không tự tạo thứ tự nghiệp vụ giữa nhiều producer hoặc qua thay đổi mapping. Trong các lựa chọn, key nghiệp vụ là nền tảng phù hợp để vẫn phân tán nhiều đơn.”
- Lý do: tách log order khỏi business effect order; không đổi stem/options/ID và không tuyên bố fixture HTTP là Kafka thật.

## communication Q11

- ID: `s_07792c388396a63d`.
- Explanation đề xuất: “Outbox ghi thay đổi nghiệp vụ và event intent trong cùng transaction DB, để không có trạng thái chỉ business commit mà mất intent phát sự kiện. Relay phải tiếp tục publish/retry các intent còn chưa hoàn tất. Nếu broker đã nhận nhưng relay chưa ghi trạng thái thành công, retry có thể phát trùng; consumer/sink vẫn cần idempotent. Outbox không tự cung cấp exactly-once cho mọi tác dụng ngoài DB.”
- Lý do: giữ mẫu thiết kế đúng, bổ sung điều kiện relay và cửa sổ phát trùng đã kiểm bằng HTTP.

## communication Q13

- ID: `s_04b625cb8aef84af`.
- Explanation đề xuất: “Watermark biểu thị tiến độ event time theo giả định/cấu hình của engine, không xác nhận đã nhận mọi event trước mốc đó. Việc một event còn được nhận vào window phụ thuộc window boundary, trigger, state retention, allowed lateness và output mode; có thể bỏ, đưa sang nhánh xử lý riêng hoặc cập nhật/phát lại kết quả. Ví dụ Spark trong lab bỏ một dòng late với cấu hình đã nêu; không suy mọi engine đều có mặc định giống nhau.”
- Lý do: bỏ quy tắc mặc định phổ quát từ một khái niệm chung; giữ đáp án đã dùng “có thể”.

Receipt `practice/runtime-evidence/messaging-question-proposals.json` lưu
old/proposed row, ID và hash nguồn. Cộng các lô trước có 16 đề xuất, vẫn chỉ hai
stem Q4/Q20 cần quyết định ID. Chưa áp dụng sửa câu nào.
