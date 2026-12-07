# Đề sửa câu replication/sharding/hash — chưa áp dụng

Ngày 2026-12-04. Các đề xuất dưới đây chỉ thay options/explanation, giữ nguyên
stem, difficulty, type và chỉ số đáp án. Không tạo/xóa câu hoặc đổi ID. Blueprint
vẫn chờ duyệt; chưa coi review hoặc duyệt release hiển thị là duyệt các thay đổi này.

## Data Q10 — read-your-writes

- ID: `s_f229729720e5d751` → `s_f229729720e5d751`.
- Phương án đúng số 2 đề xuất: “Đọc dữ liệu vừa ghi từ primary còn giữ write đó; chỉ chuyển về follower sau khi xác nhận đã apply tới vị trí log tương ứng”.
- Explanation đề xuất: “Ưu tiên định tuyến đọc của người vừa ghi tới primary hợp lệ đang giữ thay đổi. Follower chỉ phục vụ read này khi đã apply tới write token trên cùng history. Ghim primary trong một khoảng thời gian cố định chỉ giảm rủi ro khi lag đủ nhỏ, không bảo đảm read-your-writes nếu lag vượt cửa sổ. Khi failover mất write, cần báo trạng thái phù hợp, không hứa mọi primary mới đều có bản ghi.”
- Lý do: sửa điều kiện bảo đảm; không phải chỉ chỉnh văn phong. Fixture SQL đã chứng minh timeout ghim có thể hết trước khi replica apply.

## Data Q14 — JOIN chéo shard

- ID: `s_9f1fcab8fd616481` → `s_9f1fcab8fd616481`.
- Giữ toàn bộ options và answer; chỉ đề sửa explanation.
- Explanation đề xuất: “Hai bảng không được co-locate theo cùng key nên có thể cần network lookup, trao đổi dữ liệu giữa shard hoặc thiết kế lại. Nếu đã biết customer_id từ đơn, có thể định tuyến tra customer tới shard cụ thể; không phải mọi JOIN đều broadcast toàn bộ shard. Cùng tên shard key chỉ giúp co-locate khi còn thống nhất cách partition/routing và hỗ trợ của hệ quản trị. Denormalize đổi chi phí đọc lấy duy trì dữ liệu lặp.”
- Lý do: sửa khẳng định scatter-gather tuyệt đối, giữ phương án đúng đã bao quát truy vấn chéo shard/thiết kế lại.

## Data Q15 — remapping và cache hit rate

- ID: `s_431ca0e76249ec3d` → `s_431ca0e76249ec3d`.
- Phương án đúng số 2 đề xuất: “Nhiều key đổi node; nếu chưa migrate hoặc prewarm cache đích thì tỷ lệ miss có thể tăng mạnh”.
- Explanation đề xuất: “Với hash phân bố đều, nhãn node 0…N−1 giữ nguyên, đổi mod 4 sang mod 5 làm 80% key đổi node đích. Nếu cache mới chưa có các value và vẫn chỉ tìm ở owner mới thì dễ phát sinh miss. Migrate, prewarm, fallback lookup hoặc trạng thái cache/request khác có thể thay đổi hit rate; remapping không tự chứng minh một mức miss cố định. Consistent hashing giữ locality nhưng tỷ lệ remap phụ thuộc vòng/token thực tế.”
- Lý do: tách thay đổi ánh xạ đã tính được khỏi hit rate chưa đo, thêm điều kiện để không ngầm giả định mọi triển khai đều cold.

## Data Q17 — thuộc tính consistent hashing

- ID: `s_c6f26caa177e2a12` → `s_c6f26caa177e2a12`.
- Option số 1 đề xuất: “Khi chỉ thêm token của node mới và giữ các token cũ, chỉ key chuyển quyền sở hữu sang node mới mới đổi node đích trong mô hình một bản sao”.
- Option số 4 đề xuất: “Các client muốn tính cùng owner cần thống nhất hash, encoding, token/vnode và membership/routing version”.
- Giữ option số 2 và số 3; giữ answer `[0, 2, 3]`.
- Explanation đề xuất: “Tính locality giới hạn tập key phải đổi chủ khi thêm node, không bảo đảm tỷ lệ đó luôn nhỏ trên mọi vòng lệch. Vnode có thể giảm biến thiên của phân bố nhưng không tự chia lưu lượng của một hot key. Client chỉ dùng cùng tên node/hàm hash vẫn có thể bất đồng nếu token, encoding hoặc phiên bản membership khác. Cần cùng quy tắc successor và cùng cấu hình để tính cùng owner.”
- Lý do: sửa một khẳng định quá mạnh và bổ sung điều kiện determinism; các stem/ID gốc được giữ.

Receipt `practice/runtime-evidence/replication-question-proposals.json` lưu đầy đủ
old/proposed row và so sánh ID. Chưa có proposal nào được áp dụng hoặc seed.
