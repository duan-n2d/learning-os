---
title: Regression, serving local và báo cáo chi phí
summary: Dùng bài này để vận hành chính ứng dụng đã xây ở B5, thay vì bắt đầu một demo mới khi học ops. Serving
  local đủ để kiểm timeout, giới hạn đồng thời, lỗi dependency và khôi phục. Không cần thuê hạ tầng để học nguyên
  lý. Cổng chất lượng vẫn cần lời gọi model thật khi kết luận về chất lượng model; mock/replay chỉ chứng minh các
  nhánh kỹ thuật trong điều kiện đã định.
category: Chiến lược
level: advanced
minutes: 10
order: 60
concepts:
- ai/llmops
- ai/llm-observability
tags:
- b6
---

# Regression, serving local và báo cáo chi phí

Dùng bài này để vận hành chính ứng dụng đã xây ở B5, thay vì bắt đầu một demo mới khi học ops. Serving local đủ để kiểm timeout, giới hạn đồng thời, lỗi dependency và khôi phục. Không cần thuê hạ tầng để học nguyên lý. Cổng chất lượng vẫn cần lời gọi model thật khi kết luận về chất lượng model; mock/replay chỉ chứng minh các nhánh kỹ thuật trong điều kiện đã định.

## Một release là nhiều phiên bản
Ghi prompt, schema tool, model/config tại lúc đo, snapshot index, embedding config và phiên bản dữ liệu. Cache cũng cần gắn cấu hình/phạm vi quyền. Rollback chuỗi prompt mà vẫn dùng index không tương thích hoặc output cache của bản hỏng chưa phải rollback hoàn chỉnh. Chuẩn bị một release manifest và cách quay về gói phiên bản tương thích, rồi thử với regression cố ý.

## Suite trước tối ưu
Suite B6 có ít nhất 50 ca đa dạng và oracle rõ, không phải 40 bản sao cùng một câu. Bao phủ normal, thiếu dữ kiện, SQL fanout/NULL, no-answer, tool timeout, thu hồi quyền và PII trong exception. Tách cổng an toàn khỏi điểm chất lượng. Cố ý làm hỏng một điều kiện để thấy suite fail trước khi tin màu xanh. Lưu kết quả từng ca để so hai phiên bản và đọc error slice.

## Giới hạn tài nguyên
Một request chậm không được giữ mọi worker vô hạn. Dùng timeout/cancellation, giới hạn concurrent calls và backpressure rõ. Trả trạng thái quá tải thay vì mở hàng đợi không giới hạn. Retry có thể cải thiện tỷ lệ phản hồi nhưng làm p95 tăng; theo dõi cả phân bố latency và số attempt. Kiểm dependency hỏng bằng mock local rồi xác nhận tác vụ kết thúc trong deadline đã định.

## Ví dụ chi phí
Giả sử một lần chạy tiêu 12 đơn vị chi phí giả lập và có 8/10 tác vụ đạt. Chi phí trên tác vụ thành công là 12/8=1.5 đơn vị, không phải 12/10=1.2. “Count failed attempts too.” (Tính cả lần thử thất bại.) nhắc rằng retry có thể phát sinh usage. Với dịch vụ thật, lấy usage và đơn giá người học nhập có ngày/nguồn; không đóng cứng giá model trong bài.

## Phản hồi và drift
Theo dõi đổi phân bố loại câu hỏi, tỷ lệ lỗi, từ chối và nguồn dữ liệu mới. Khi chưa có nhãn ngay, các tín hiệu input chỉ gợi ý cần điều tra, chưa chứng minh accuracy giảm. Chọn mẫu gán nhãn theo rubric và kiểm quyền trước khi đưa feedback vào golden set. Chấm mù một phần để tránh người gán nhãn bị dự đoán model kéo theo.

## Hai thực hành riêng
Làm [cache/chi phí/phân vị](/library/ai-eng/cache-cost-worked-example) để tính 12/8=1.5 và kiểm key theo quyền/version. Sau đó làm [service local](/library/ai-eng/local-serving-lab) để thử success, dependency timeout và quá tải. Release manifest mẫu có prompt=v2, schema=ticket-v1, index=i2, embedding=e2, cache_namespace=c2; rollback phải chọn một gói c1/i1/e1 tương thích, không ghép prompt cũ với vector mới. Lưu kết quả regression trước và sau rollback cùng artifact, không chỉ ảnh báo “đã rollback”.

## Khi nào KHÔNG nên dùng
Không tối ưu token trước khi có baseline và phép đo chất lượng. Không phát hành vì metric trung bình tăng khi vẫn có lỗi phân quyền. Không gọi phép đo local nhỏ là chứng nhận production. Báo cỡ mẫu, điều kiện cache và rủi ro còn lại cùng hướng dẫn tái chạy trong portfolio.
