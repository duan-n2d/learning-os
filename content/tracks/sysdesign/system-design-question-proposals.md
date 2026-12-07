# Đề sửa câu thiết kế hệ thống — chưa áp dụng

Ngày 2026-12-04. Tám đề xuất giữ options/answer/type/difficulty. Chỉ architecture Q6 đề nghị đổi stem/ID; bảy câu khác sửa explanation. Không sửa nguồn hoặc seed. Receipt kèm old/proposed đầy đủ được sinh từ tài liệu này.

## architecture Q5

- ID giữ: `s_2aa077e2cf81e644`.
- Explanation đề xuất: “Trong các lựa chọn, cache trước DB là biện pháp phù hợp cho lookup theo khóa nếu có truy cập lặp và chính sách cache hợp lệ. Tỷ lệ đọc:ghi 100:1 tự nó chưa chứng minh có ít link nóng hoặc hit ratio cao; phải đo phân bố truy cập và hit ratio, chọn TTL/eviction và kiểm link hết hạn/thu hồi. Full-text index hoặc join thêm không giúp lookup khóa trong tình huống này.”
- Lý do: bỏ suy luận hot set không có trong dữ kiện; giữ lựa chọn tốt nhất tương đối trong các phương án.

## architecture Q6

- ID cũ: `s_2f02322aae099f25`.
- Ánh xạ đề xuất: `s_2f02322aae099f25` → `s_a2360fdab4797dab`; chưa áp dụng.
- Stem đề xuất: “Dịch vụ rút gọn link muốn dùng redirect tạm thời và kết hợp chính sách không lưu response redirect vào cache cùng log request tại server để hỗ trợ analytics. Mã trạng thái nào trong các lựa chọn phù hợp?”
- Explanation đề xuất: “302 là redirect tạm thời phù hợp với mục tiêu đã nêu; 301 là vĩnh viễn, 204 và 410 không phải redirect này. 302 vẫn có thể được cache khi có chính sách freshness phù hợp; cần thiết kế Cache-Control và quan sát request. Log request không tự đếm chính xác mọi click của con người do bot, prefetch, retry hoặc nhiều lần truy cập; phải định nghĩa metric và phạm vi đo.”
- Lý do: câu cũ sai về bảo đảm cache/analytics, không chỉ chỉnh câu chữ. Ánh xạ old→new nằm trong receipt, cần duyệt trước áp dụng.

## architecture Q12

- ID giữ: `s_9d150f6367900c2d`.
- Explanation đề xuất: “Retry khi thiếu ACK có thể giao trùng, kể cả khi client đã nhận nhưng ACK không tới server. message_id ổn định cho phép client bỏ bản trùng trong phạm vi dedup state được giữ. Không suy ra exactly-once xuyên crash, nhiều thiết bị hoặc notification bên ngoài; nếu cần, phải thiết kế lưu state và commit phù hợp. Tắt retry chỉ né trùng bằng cách từ bỏ cơ hội giao lại, không bảo đảm giao đủ.”
- Lý do: giới hạn dedup và phân biệt thiếu ACK với chắc chắn chưa nhận.

## architecture Q13

- ID giữ: `s_272025dbcec9480b`.
- Explanation đề xuất: “Chat service cần định tuyến tới session/gateway đang giữ kết nối của Bob. Ánh xạ user_id sang gateway là mô hình đơn giản cho một phiên; multi-device cần theo dõi nhiều session và quyền nhận tin. Khi disconnect phải kiểm session hoặc generation để phiên cũ không xóa nhầm phiên mới; presence quá hạn không thay thế durable message store và replay. Thông tin về Alice không xác định gateway của Bob.”
- Lý do: tránh biến một gateway/user thành thiết kế đúng cho mọi phiên reconnect hoặc thiết bị.

## architecture Q14

- ID giữ: `s_c3f2f6e905ede09a`.
- Explanation đề xuất: “Trong các phương án, log-based CDC phù hợp để theo dõi insert/update/delete mà tránh quét toàn bảng lặp lại. Cần quyền truy cập log, snapshot ban đầu, schema evolution, checkpoint và retention đủ để khôi phục; CDC không luôn nhẹ hơn mọi phương án trong mọi tải. Consumer vẫn phải xử lý replay, thứ tự/version và delete đúng, còn INSERT-only sẽ bỏ sót update/delete.”
- Lý do: giữ lựa chọn phù hợp, thêm điều kiện vận hành thay cho khẳng định CDC luôn nhẹ.

## architecture Q15

- ID giữ: `s_2006fa8d732e682f`.
- Explanation đề xuất: “Với nhu cầu cập nhật mỗi sáng, batch hằng ngày là ứng viên hợp lý trong các lựa chọn và tránh vận hành stream 24/7 chỉ để đạt cùng freshness. Cần chốt thời điểm dữ liệu hoàn tất, SLA xuất báo cáo và kiểm chi phí thực tế; batch không tự luôn rẻ hơn nếu quét dư hoặc backfill lớn. Không cần đồng bộ từng giây khi yêu cầu chưa đòi hỏi.”
- Lý do: giữ đáp án, bỏ lời hứa chi phí vô điều kiện.

## architecture Q16

- ID giữ: `s_7dcb7bf060abd176`.
- Explanation đề xuất: “Bronze thường lưu dữ liệu thô để có thể kiểm tra và tái xử lý thành silver/gold. Khả năng dựng lại phụ thuộc dữ liệu còn trong retention, schema/code/reference inputs được quản lý và chính sách xóa dữ liệu cá nhân; không phải cam kết giữ mọi dữ liệu bất biến mãi mãi. Medallion là cách tổ chức các lớp, không tự tạo một transaction ACID xuyên toàn pipeline.”
- Lý do: giới hạn tái dựng, retention/xóa và phạm vi transaction.

## architecture Q17

- ID giữ: `s_bf2d2b49100760f0`.
- Explanation đề xuất: “Cần job idempotent đối với cùng input và phiên bản logic trong phạm vi ngày đã chọn. Overwrite partition hoặc MERGE có thể thực hiện điều đó khi grain/khóa đúng, nguồn được dedup, update/delete/version được xử lý và publication/offset có ranh giới commit phù hợp. Tên lệnh MERGE hoặc overwrite tự nó chưa bảo đảm an toàn khi hai job chạy đồng thời, nguồn là delta cộng dồn hoặc publish lỗi giữa chừng. Tăng bộ nhớ không sửa logic append mù.”
- Lý do: bổ sung điều kiện thực hiện, không đồng nhất một cú pháp với tính idempotent.
