---
title: 'Dự án B3: RAG có nguồn và vòng đời dữ liệu'
summary: Tái dùng client B2 cùng tài liệu đã kiểm quyền sử dụng B1.
category: Dự án
level: intermediate
minutes: 10
order: 30
concepts:
- ai/rag
- ai/vector-search
tags:
- b3
---

# Dự án B3: RAG có nguồn và vòng đời dữ liệu

Tái dùng client B2 cùng tài liệu đã kiểm quyền sử dụng B1.
Dựng ingest, retrieve, generate và câu trả lời có nguồn.
Xuất index có phiên bản, kết quả tìm kiếm, 20 câu có đáp án và 5 câu ngoài nguồn.

Dùng sau hai checkpoint B3; ngân sách 8 giờ ngoài phiên học 25 phút. Lưu bài trong repository thực hành riêng, dùng dữ liệu giả và giữ bằng chứng từng lần chạy.

## Đầu vào và điều kiện vào
Dùng artifact B2, giữ ID, phiên bản, quyền nguồn và tập giữ riêng. Không lấy dữ liệu đã dùng chọn cấu hình làm test mới. Bậc này tái dùng dữ liệu cũ, bổ sung hợp đồng và bộ ca dưới đây.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. Với bước cần API, cung cấp client mock/replay cho kiểm nhánh kỹ thuật; tách báo cáo chất lượng trên model thật khỏi replay. Khi chưa gọi model thật, chỉ cổng chất lượng model ghi chưa đo; không điền oracle làm dự đoán để đạt điểm.

## Tiêu chí nghiệm thu đo được

Tuyến mặc định là **đạt kiểm thử hệ thống offline**: đủ đi tiếp khi hoàn thành bài làm riêng và test mốc. **Đạt chất lượng model thật** là kết quả tự chọn, ghi “chưa đo” nếu chưa chạy. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Bộ chạy và fixture nằm ở `content/tracks/ai-eng/practice/README.md`; chạy mã tham chiếu chỉ kiểm môi trường, chưa thay bài tự làm.

- Offline: retrieval chạy thật, hit@5 ít nhất 16/20 câu có nguồn; chấm 25/25 response theo nhãn đúng, hỗ trợ và từ chối.
- Offline: kiểm cập nhật/xóa và ACL; nguồn đã xóa, nội dung cũ và tài liệu khác tenant không lọt vào context.
- Giữ ca trả lời sai nhưng được nguồn hỗ trợ; không đồng nhất faithfulness với correctness.
- So hai cấu hình retrieval trên validation; context đổi thì replay phải từ chối cho tới khi có response mới.
- Live tự chọn: đúng kèm nguồn hỗ trợ ít nhất 16/20 câu có đáp án, từ chối ít nhất 4/5 câu ngoài nguồn; báo usage và latency thực.

Các điều kiện offline và hồ sơ dự án phải đạt đồng thời để đi tiếp; tuyến live được ghi riêng khi thực hiện. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Artifact và ví dụ chuyển giao
Bàn giao `chunks.jsonl`, `source-manifest.json`, `topk.jsonl` và `answers.jsonl`. Chạy [ví dụ D1/D3](/library/ai-eng/retrieval-worked-example), lưu chunk boundary và điểm từng query. So retrieval trên validation không đồng nghĩa đã so generation bằng model thật; khi context đổi, viết/capture response mới.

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
Chọn thủ công 25 câu theo assessment-map.md; thời gian 35 phút, đạt ít nhất 80%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn rag-chunk-retrieve, rag-eval-failures, metadata-and-acl, document-freshness. Gợi ý cụ thể: Kiểm retrieval riêng trước khi đổi prompt generation.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
