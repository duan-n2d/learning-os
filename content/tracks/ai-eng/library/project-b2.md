---
title: 'Dự án B2: Trích xuất có hợp đồng và đánh giá'
summary: Tái dùng dữ liệu sạch và phép đo B1.
category: Dự án
level: beginner
minutes: 10
order: 20
concepts:
- ai/structured-output
- ai/embeddings
- ai/evaluation
tags:
- b2
---

# Dự án B2: Trích xuất có hợp đồng và đánh giá

Tái dùng dữ liệu sạch và phép đo B1.
Xây client SDK mỏng trích bốn trường bằng LLM, có mock offline.
Xuất schema, hai cấu hình prompt, kết quả test và phân tích lỗi.

Dùng sau hai checkpoint B2; ngân sách 5 giờ ngoài phiên học 25 phút. Lưu bài trong repository thực hành riêng, dùng dữ liệu giả và giữ bằng chứng từng lần chạy.

## Đầu vào và điều kiện vào
Dùng artifact B1, giữ ID, phiên bản, quyền nguồn và tập giữ riêng. Không lấy dữ liệu đã dùng chọn cấu hình làm test mới. Bậc này tái dùng dữ liệu cũ, bổ sung hợp đồng và bộ ca dưới đây.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. Với bước cần API, cung cấp client mock/replay cho kiểm nhánh kỹ thuật; tách báo cáo chất lượng trên model thật khỏi replay. Khi chưa gọi model thật, chỉ cổng chất lượng model ghi chưa đo; không điền oracle làm dự đoán để đạt điểm.

## Tiêu chí nghiệm thu đo được

Tuyến mặc định là **đạt kiểm thử hệ thống offline**: đủ đi tiếp khi hoàn thành bài làm riêng và test mốc. **Đạt chất lượng model thật** là kết quả tự chọn, ghi “chưa đo” nếu chưa chạy. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Bộ chạy và fixture nằm ở `content/tracks/ai-eng/practice/README.md`; chạy mã tham chiếu chỉ kiểm môi trường, chưa thay bài tự làm.

- Offline: xử lý và chấm đúng 20/20 fixture, gồm JSON sai, refusal, timeout và 429; phân biệt schema hợp lệ với giá trị đúng.
- Validate mọi response; tối đa ba attempt (hai retry), lỗi cuối có trạng thái và nằm trong mẫu số.
- Giữ hai cấu hình prompt và baseline; đổi prompt phải tạo response mới, không tái dùng replay lệch request.
- Tự bổ sung ca vào bài làm riêng; không dùng fixture công khai làm test giữ riêng.
- Live tự chọn: đúng ít nhất 16/20 ca giữ riêng theo rubric bốn trường; báo latency và usage thực.

Các điều kiện offline và hồ sơ dự án phải đạt đồng thời để đi tiếp; tuyến live được ghi riêng khi thực hiện. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Artifact và ví dụ chuyển giao
Bàn giao `ticket-schema.json`, `prompt-a.txt`, `prompt-b.txt`, `responses.jsonl` và `eval.jsonl`. Với T001 billing/high/null, prompt B thêm rubric nhãn so với A; giữ oracle riêng. B1 giữ customer_id để chia nhóm; inference chỉ nhận trường cần. Xem [schema chạy được](/library/ai-eng/ticket-schema-worked-example).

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
Chọn thủ công 20 câu theo assessment-map.md; thời gian 30 phút, đạt ít nhất 75%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn pydantic-preparation, sdk-client, llm-prompt-structured, llm-eval-baseline. Gợi ý cụ thể: Tách lỗi schema khỏi lỗi hiểu nội dung; dùng mock để kiểm nhánh lỗi.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
