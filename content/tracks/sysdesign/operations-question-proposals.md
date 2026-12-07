# Đề sửa câu retry/observability/deployment — chưa áp dụng

Ngày 2026-12-04. Năm đề xuất giữ options/answer/type/difficulty. Hai stem
reliability Q8/Q13 cần duyệt ID; ba câu còn lại chỉ sửa explanation. Không seed.

## reliability Q8

- ID cũ: `s_8ce8fdf9c0e76b73`.
- Stem đề xuất: “Ba lớp gọi lồng nhau, mỗi lớp thực hiện tối đa 3 lần thử của lời gọi xuống dưới, kể cả lần đầu. Thao tác ở đáy lỗi trong mọi lần. Tối đa bao nhiêu lần thao tác đáy được gọi cho một yêu cầu ban đầu?”
- Ánh xạ đề xuất: `s_8ce8fdf9c0e76b73` → `s_88272b8fdc603dee`; chưa áp dụng.
- Explanation đề xuất: “Có ba ranh giới retry độc lập, mỗi ranh giới tối đa ba attempts gồm lần đầu, nên operation đáy nhận tối đa 3×3×3=27 call. Không suy số mũ chỉ từ số service: chuỗi ba service chỉ có hai cạnh gọi nếu không có thêm lớp retry ở client hoặc operation xuống dưới. Chỉ retry ở một nơi, có budget/deadline và backoff phù hợp để tránh khuếch đại tải.”
- Lý do: làm rõ cách đếm, không kết luận phép nhân 27 tự nó sai. Đổi stem cần duyệt old→new ở receipt.

## reliability Q11

- ID giữ: `s_e8ec4452ecb1c25d`.
- Explanation đề xuất: “Với giả định operation idempotent của đề, timeout kết nối, 503 tạm thời và 429 sau Retry-After là các ứng viên retry; 400 do dữ liệu sai thường cần sửa request. Vẫn phải giới hạn attempts/tổng deadline và retry budget, vì lỗi do quá tải có thể nặng hơn nếu mọi client thử lại. Timeout không chứng minh server chưa thực hiện tác dụng; idempotency phải bảo vệ đúng ranh giới và còn hiệu lực khi retry.”
- Lý do: giữ các đáp án và bổ sung điều kiện retry an toàn theo contract.

## reliability Q13

- ID cũ: `s_659f8098df3889fb`.
- Stem đề xuất: “Trong một cửa sổ 30 ngày, SLI là tỷ lệ thời gian dịch vụ sẵn sàng và SLO là 99,9%. Error budget theo thời gian xấp xỉ bao nhiêu phút?”
- Ánh xạ đề xuất: `s_659f8098df3889fb` → `s_012282e5208632b9`; chưa áp dụng.
- Explanation đề xuất: “Với SLI theo thời gian đã nêu, 30×24×60=43.200 phút và phần không đạt cho phép là 0,1%, tức 43,2 phút, xấp xỉ 43 phút. Vì đề hỏi xấp xỉ nên giữ các đáp án 43, 43.2 hoặc 43 phút. Với SLI tỷ lệ request, error budget có đơn vị request không đạt; không tự quy thành cùng số phút downtime khi lưu lượng thay đổi.”
- Lý do: xác định đúng đơn vị SLI/budget, đồng thời bỏ yêu cầu làm tròn đến phút gần nhất vốn không khớp đáp án nguồn chấp nhận 43.2. Đổi stem cần duyệt ID.

## architecture Q20

- ID giữ: `s_8b0d0b37ac0b44eb`.
- Explanation đề xuất: “Blue/green giữ môi trường cũ để có thể chuyển routing trở lại nhanh khi các điều kiện tương thích còn đúng. Đây không tự là rollback gần như tức thì của toàn hệ thống: DB/schema, dữ liệu đã ghi, external side effect, connection đang mở và background worker có thể cần phục hồi khác. Rolling thường cần thay phiên bản dần; chọn blue/green trong các phương án nhưng phải kiểm kế hoạch rollback dữ liệu.”
- Lý do: giữ chiến lược phù hợp trong đề, bỏ hứa chỉ cần chuyển load balancer là đủ cho mọi trạng thái.

## architecture Q21

- ID giữ: `s_f989535967051507`.
- Explanation đề xuất: “Expand/contract giữ schema có thể dùng bởi cả hai version trong giai đoạn coexist. Còn phải kiểm semantics của writer cũ, dual-write/backfill race, thời điểm chuyển read và thời hạn rollback. Nếu chỉ code mới ghi cả hai cột, writer cũ vẫn có thể làm cột mới stale sau backfill. Chỉ contract cột cũ khi không còn code/reader phụ thuộc và có kế hoạch phục hồi phù hợp; đổi tên hoặc xóa ngay sẽ làm bản cũ lỗi.”
- Lý do: bổ sung điều kiện data compatibility đã được minh họa bằng SQL; giữ stem/ID.

Receipt `practice/runtime-evidence/operations-question-proposals.json` lưu old/
proposed đầy đủ. Tổng hiện hành 28 đề xuất, bốn stem cần duyệt; chưa áp dụng hoặc
retire bất kỳ ID nguồn nào.
