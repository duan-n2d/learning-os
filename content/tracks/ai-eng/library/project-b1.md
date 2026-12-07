---
title: 'Dự án B1: Chuẩn hóa dữ liệu và baseline'
summary: Nhận CSV/JSON yêu cầu hỗ trợ và tài liệu giả lập.
category: Dự án
level: beginner
minutes: 10
order: 10
concepts:
- ai/evaluation
- ai/data-leakage
tags:
- b1
---

# Dự án B1: Chuẩn hóa dữ liệu và baseline

Nhận CSV/JSON yêu cầu hỗ trợ và tài liệu giả lập.
Chuẩn hóa dữ liệu, chia tập theo khách hàng và lập baseline theo luật.
Xuất dữ liệu sạch, manifest chia tập, metric và danh sách lỗi.

Dùng dự án này sau hai checkpoint của bậc 1. Đây là bài thực hành nối tiếp, không phải đề thi thật hoặc cam kết năng lực production. Ngân sách thực hành là 4 giờ ngoài các phiên học 25 phút. Chia công việc thành các lần chạy nhỏ để lưu bằng chứng và tìm lỗi sớm. Giữ repository thực hành riêng; không ghi secret hay dữ liệu thật của khách hàng vào artifact chia sẻ.

## Đầu vào và điều kiện vào
Đầu vào chính là dữ liệu giả do bạn tự viết. Tạo fixture có ID ổn định, source/version và quyền sử dụng rõ ràng. Với bộ yêu cầu hỗ trợ, dùng khách hàng giả A–F, ticket có category, priority và ngày có thể thiếu; thêm trường hợp trùng bản sửa, chuỗi rỗng và kiểu sai. Những ca model phải hiểu cần nội dung nguyên gốc tự viết và nhãn theo rubric. B1 chưa gọi model; test chỉ mở sau khi khóa quy tắc chuẩn hóa và baseline.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. B1 chỉ dùng dữ liệu và baseline Python thuần; không có cổng chất lượng model thật. Dùng [CSV/JSON](/library/ai-eng/python-data-contracts) và [môi trường](/library/ai-eng/git-env-practice) để dựng bài.

## Tiêu chí nghiệm thu đo được
- Đúng ít nhất 27/30 ca chuẩn hóa dữ liệu có kết quả kỳ vọng.
- Không trùng customer_id giữa train, validation và test; test không được dùng chọn luật.
- Baseline chạy lại cho cùng dữ liệu và cấu hình cho cùng kết quả.
- Báo precision, recall, F1 và confusion matrix, có mẫu số.
- Không ghi secret hoặc email vào log.

Các điều kiện trên phải đạt đồng thời. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Bộ 30 ca và artifact
Bộ mẫu 30 ca tại `practice/b1-cleaning-cases.jsonl`; trước khi tự tạo tập mới, đọc expected nhưng không đưa nó vào hàm chuẩn hóa. Tự tạo thêm 30 ca: 10 hợp lệ, 5 thiếu khóa, 5 sai enum/kiểu, 5 ngày sai/rỗng theo hợp đồng và 5 bản sửa/trùng. Nhãn kỳ vọng phải ghi rõ chấp nhận, cách ly hay giữ phiên bản nào; không tính cách ly đúng là chuẩn hóa thất bại. Xuất `clean.json`, `rejected.json`, `split-manifest.json` và `metrics.json`. Giữ customer_id trong clean để chia nhóm; B2 chỉ trích bốn trường model cần và nối bằng ticket_id, không gửi toàn dữ liệu khách.

## Cách chia thời gian
Dành phần đầu xác nhận fixture và oracle bằng tay, sau đó xây đường đi thành công đơn giản. Phần tiếp theo thêm nhánh lỗi và giới hạn tài nguyên, cuối cùng chạy tập giữ riêng, đọc lỗi và viết báo cáo. Mỗi lần đổi cấu hình ghi mục đích thử, dữ liệu dùng chọn và kết quả. Dự án sau phải nhập được artifact của dự án này, nên giữ hợp đồng ID và phiên bản thay vì phụ thuộc thứ tự hàng tình cờ.

## Checklist tự chấm
- Tôi làm được việc tái chạy từ đầu vào và cấu hình đã ghi.
- Tôi làm được việc tạo đủ đầu ra để người khác kiểm.
- Tôi làm được các ngưỡng số trong mục nghiệm thu bằng kết quả từng ca.
- Tôi làm được việc kiểm nhánh lỗi, quyền và dữ liệu nhạy cảm.
- Tôi làm được việc giải thích một thất bại cùng bằng chứng sửa hoặc giới hạn còn lại.

## Test mốc và khi chưa đạt

Phiên lesson mốc 25 phút dành cho đọc hợp đồng và chuẩn bị bằng chứng. Thời gian làm test dưới đây nằm trong ngân sách thực hành của bậc, không cộng thêm vào giờ học.
Chọn thủ công 20 câu theo assessment-map.md; thời gian 25 phút, đạt ít nhất 70%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn python-data, error-handling, ml-workflow-splits, baseline-metrics, leakage-overfitting. Gợi ý cụ thể: Kiểm tra fixture ba dòng trước khi chạy cả tập.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
