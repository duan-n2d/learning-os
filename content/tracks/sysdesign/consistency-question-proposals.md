# Đề sửa câu consistency/isolation/failover — chờ duyệt

Ngày 2026-12-04. Đây là đề xuất cụ thể, không phải nội dung đã áp dụng.
Giữ toàn bộ options, answer, type, difficulty. Ba câu chỉ sửa explanation;
data Q20 cần đổi stem/ID để thu hẹp điều đang hỏi.

## data Q18

- ID cũ/đề xuất giữ: `s_ce9ad2dc90148ad1`.
- Explanation đề xuất: “Đề mô tả tiếp tục nhận ghi ở cả hai phía partition và chấp nhận phân kỳ để hòa giải sau, nên AP là phương án phù hợp trong mô hình được nêu. Với lựa chọn giữ linearizability, các thao tác không thể hoàn tất an toàn có thể phải chờ hoặc bị từ chối. Một implementation dùng majority có thể hạn chế phía thiếu quorum; đó không phải định nghĩa duy nhất của mọi hệ CP.”
- Lý do: phân biệt định nghĩa CAP với một cách hiện thực quorum; giữ stem/ID.

## data Q20

- ID cũ: `s_8d3a96ba37398b15`.
- Stem đề xuất: “Một register có N = 5 replica cố định. Chỉ xét ghi đã hoàn tất, không có ghi đồng thời; replica giữ đúng phiên bản và read chọn bản mới nhất trong tập phản hồi. Trong các cấu hình sau, cấu hình nào thỏa R + W > N và có R nhỏ nhất?”
- Ánh xạ đề xuất: `s_8d3a96ba37398b15` → `s_04f79d517402c044`; chưa áp dụng.
- Explanation đề xuất: “Trong các lựa chọn, chỉ W=5,R=1 có R+W=6>5; R=1 cũng là số replica đọc nhỏ nhất. Các cấu hình còn lại không thỏa giao tập bắt buộc. Đây là câu hỏi về điều kiện giao tập và số replica, không đo thời gian đọc thực tế. Linearizability khi có ghi đồng thời, partial write hoặc đổi membership còn phụ thuộc protocol chọn phiên bản/commit/repair; R+W>N riêng lẻ chưa chứng minh được.”
- Lý do: sửa phạm vi kỹ thuật của stem. Chưa đổi source hoặc tạo hàng mới. Old→new tính trong `consistency-question-proposals.json`; cần duyệt riêng trước bất kỳ migration nào.

## data Q24

- ID cũ/đề xuất giữ: `s_2727726b8345b518`.
- Explanation đề xuất: “Saga phối hợp các transaction cục bộ và hành động bù cho bước đã commit khi quy trình cần phục hồi. Compensation là thao tác nghiệp vụ mới, không phải rollback nguyên tử cả hai DB; nó có thể lỗi và cần retry/idempotency, theo dõi trạng thái hoặc xử lý thủ công. 2PC có thể giữ tài nguyên trong trạng thái chưa quyết định khi coordinator không sẵn sàng. Dùng chung DB là lựa chọn kiến trúc với trade-off riêng, không tự động sai trong mọi hệ thống.”
- Lý do: bỏ cam kết hoàn tác/nhất quán tự động và phán xét chung DB quá tuyệt đối. Không đổi stem/ID; chưa kiểm Saga runtime trong lô này.

## reliability Q3

- ID cũ/đề xuất giữ: `s_0e38ae2842506297`.
- Explanation đề xuất: “RPO là mục tiêu khoảng thời gian dữ liệu tối đa chấp nhận mất, tính từ thời điểm gián đoạn về recovery point cần đạt; đề cho RPO=5 phút. RTO là mục tiêu thời gian tối đa chấp nhận để khôi phục dịch vụ. Recovery time và recovery-point age đo được sau sự cố phải được so với các mục tiêu này, không đồng nhất số đo với mục tiêu.”
- Lý do: làm chính xác định nghĩa mục tiêu; stem và đáp án RPO hiện có đúng nên giữ ID.

Receipt lưu old/proposed đầy đủ, hash từng file và ID neo theo domain cấp file.
Tổng cùng lô trước là 11 đề xuất, trong đó Q4 và Q20 là hai stem cần duyệt;
không seed, không retire hoặc xóa ID cũ.
