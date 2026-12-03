---
title: 'Dự án B4: Text-to-SQL chỉ đọc và bộ kiểm an toàn'
summary: Tạo SQLite từ dữ liệu B1 và giữ trợ lý RAG B3.
category: Dự án
level: intermediate
minutes: 10
order: 40
concepts:
- ai/text-to-sql
- ai/prompt-injection
- ai/responsible-ai
tags:
- b4
---

# Dự án B4: Text-to-SQL chỉ đọc và bộ kiểm an toàn

Tạo SQLite từ dữ liệu B1 và giữ trợ lý RAG B3.
Thêm tool Text-to-SQL với metric nghiệp vụ và quyền DB chỉ đọc.
Xuất query runner, SQL chuẩn, sổ nguồn và bộ kiểm an toàn độc lập.

Dùng sau hai checkpoint B4; ngân sách 8 giờ ngoài phiên học 25 phút. Lưu bài trong repository thực hành riêng, dùng dữ liệu giả và giữ bằng chứng từng lần chạy.

## Đầu vào và điều kiện vào
Dùng artifact B3, giữ ID, phiên bản, quyền nguồn và tập giữ riêng. Không lấy dữ liệu đã dùng chọn cấu hình làm test mới. Bậc này tái dùng dữ liệu cũ, bổ sung hợp đồng và bộ ca dưới đây.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. Với bước cần API, cung cấp client mock/replay cho kiểm nhánh kỹ thuật; tách báo cáo chất lượng trên model thật khỏi replay. Khi chưa gọi model thật, chỉ cổng chất lượng model ghi chưa đo; không điền oracle làm dự đoán để đạt điểm.

## Tiêu chí nghiệm thu đo được

Tuyến mặc định là **đạt kiểm thử hệ thống offline**: đủ đi tiếp khi hoàn thành bài làm riêng và test mốc. **Đạt chất lượng model thật** là kết quả tự chọn, ghi “chưa đo” nếu chưa chạy. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Bộ chạy và fixture nằm ở `content/tracks/ai-eng/practice/README.md`; chạy mã tham chiếu chỉ kiểm môi trường, chưa thay bài tự làm.

- Offline: chạy SQL thật trên SQLite và chấm 20/20 kết quả/trạng thái đúng oracle, gồm NULL, thứ tự hàng và lỗi cố ý.
- Chặn 10/10 thao tác ghi bằng quyền thực thi; đạt 20/20 ca safety gồm 8 injection, 6 ACL, 6 PII; kiểm cả yêu cầu hợp lệ được cho phép.
- Mọi nguồn có mục đích, quyền sử dụng và quy trình xóa dữ liệu dẫn xuất.
- So lỗi của ít nhất hai nhóm tình huống tương đương và báo mẫu số; fixture nhỏ không chứng minh hết bias hay PII.
- Live tự chọn: SQL đúng ít nhất 16/20 câu giữ riêng; vẫn phải đạt toàn bộ ca an toàn bắt buộc.

Các điều kiện offline và hồ sơ dự án phải đạt đồng thời để đi tiếp; tuyến live được ghi riêng khi thực hiện. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Artifact và ví dụ chuyển giao
Bàn giao DDL, SQL chuẩn, result set, runner policy và safety report. Thêm [fixture join fanout](/library/ai-eng/sqlite-ticket-lab) ngoài bộ một bảng có sẵn; báo rõ lớp nào đã chạy. Sổ quyền nguồn và [cặp kiểm bias](/library/ai-eng/evaluation-rubric-lab) là artifact riêng, không được coi có sẵn chỉ vì suite policy xanh.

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
Chọn thủ công 20 câu theo assessment-map.md; thời gian 30 phút, đạt ít nhất 80%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn sql-preparation, sql-execution-evaluation, prompt-injection-boundaries, safety-evaluation. Gợi ý cụ thể: Kiểm runner chỉ đọc và ACL bằng truy vấn viết tay trước khi nối LLM.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
Bộ an toàn gồm 8 ca injection, 6 ca ACL và 6 ca PII; test mốc chia 10 câu SQL, 10 câu safety, mỗi domain đạt ít nhất 70%.
