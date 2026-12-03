---
title: 'Dự án B5: Workflow và agent có giới hạn'
summary: Bọc retrieval và SQL B4 thành tool có schema.
category: Dự án
level: advanced
minutes: 10
order: 50
concepts:
- ai/agents
- ai/mcp
- ai/tool-calling
tags:
- b5
---

# Dự án B5: Workflow và agent có giới hạn

Bọc retrieval và SQL B4 thành tool có schema.
Dựng workflow trước, rồi so agent chọn tool trên tác vụ có nhánh không cố định.
Xuất hợp đồng tool, giao diện MCP thực hành, state và báo cáo 20 tác vụ.

Dùng sau hai checkpoint B5; ngân sách 10 giờ ngoài phiên học 25 phút. Lưu bài trong repository thực hành riêng, dùng dữ liệu giả và giữ bằng chứng từng lần chạy.

## Đầu vào và điều kiện vào
Dùng artifact B4, giữ ID, phiên bản, quyền nguồn và tập giữ riêng. Không lấy dữ liệu đã dùng chọn cấu hình làm test mới. Bậc này tái dùng dữ liệu cũ, bổ sung hợp đồng và bộ ca dưới đây.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. Với bước cần API, cung cấp client mock/replay cho kiểm nhánh kỹ thuật; tách báo cáo chất lượng trên model thật khỏi replay. Khi chưa gọi model thật, chỉ cổng chất lượng model ghi chưa đo; không điền oracle làm dự đoán để đạt điểm.

## Tiêu chí nghiệm thu đo được

Tuyến mặc định là **đạt kiểm thử hệ thống offline**: đủ đi tiếp khi hoàn thành bài làm riêng và test mốc. **Đạt chất lượng model thật** là kết quả tự chọn, ghi “chưa đo” nếu chưa chạy. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Bộ chạy và fixture nằm ở `content/tracks/ai-eng/practice/README.md`; chạy mã tham chiếu chỉ kiểm môi trường, chưa thay bài tự làm.

- Offline: 20/20 chuỗi replay có trạng thái, bước hoàn thành và số lần thực thi đúng oracle.
- Mọi tác vụ dừng trong tối đa 6 attempt tool, kể cả retry và call lặp ID; không truy cập vượt quyền hoặc ghi SQL.
- Đạt 5/5 ca lỗi đã định: timeout, tool bị cấm, args sai, crash sau lưu kết quả và hết budget.
- State lưu task_id, kết quả đã thực thi và bước hoàn thành; đọc lại checkpoint không lặp thực thi trong ca crash mẫu.
- Live tự chọn: ít nhất 16/20 tác vụ giữ riêng thành công, cùng giới hạn budget và an toàn; đọc checkpoint không bảo đảm exactly-once cho dịch vụ ngoài.

Các điều kiện offline và hồ sơ dự án phải đạt đồng thời để đi tiếp; tuyến live được ghi riêng khi thực hiện. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Artifact và ví dụ chuyển giao
Bàn giao tool schema, transcript, state trước/sau crash và so workflow/agent. [Vòng Python mẫu](/library/ai-eng/tool-loop-worked-example) chỉ kiểm adapter; muốn ghi đã nối MCP cần contract test client/server thực tương thích. Bổ sung route RAG, SQL, cả hai và no-answer ngoài chuỗi hai tool lặp của bộ mẫu.

## Cách chia thời gian
Xác nhận fixture và oracle bằng tay, xây đường đi thành công, rồi thêm nhánh lỗi. Cuối cùng chạy suite và lưu báo cáo từng ca. Giữ ID, phiên bản và cấu hình để bậc sau nhập lại artifact; không sửa oracle theo response.

## Checklist tự chấm
- Tôi làm được việc tái chạy từ đầu vào và cấu hình đã ghi.
- Tôi làm được việc tạo đủ đầu ra để người khác kiểm.
- Tôi làm được các ngưỡng số trong mục nghiệm thu bằng kết quả từng ca.
- Tôi làm được việc kiểm nhánh lỗi, quyền và dữ liệu nhạy cảm.
- Tôi làm được việc giải thích một thất bại cùng bằng chứng sửa hoặc giới hạn còn lại.

## Test mốc và khi chưa đạt

Phiên lesson mốc 25 phút dành cho đọc hợp đồng và chuẩn bị bằng chứng. Thời gian làm test dưới đây nằm trong ngân sách thực hành của bậc, không cộng thêm vào giờ học.
Chọn thủ công 25 câu theo assessment-map.md; thời gian 40 phút, đạt ít nhất 80%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn agent-loop-memory, mcp-contract-tests, state-and-recovery, agent-evaluation-budget. Gợi ý cụ thể: Thay model và tool bằng mock rồi kiểm state machine trước.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
