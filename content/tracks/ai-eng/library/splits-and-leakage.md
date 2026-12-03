---
title: Chia tập và tránh rò rỉ dữ liệu
summary: Dùng quy trình chia tập ngay cả khi không huấn luyện mô hình. Chọn prompt, chunk size hay quy tắc phân
  loại cũng là điều chỉnh phương án dựa vào dữ liệu. Nếu bạn nhìn câu sai trong test rồi sửa prompt để xử lý nó,
  test đã ảnh hưởng lựa chọn. Điểm lần sau có thể tăng nhưng không còn là bằng chứng độc lập về dữ liệu mới.
category: Khái niệm
level: beginner
minutes: 10
order: 10
concepts:
- ai/evaluation
- ai/data-leakage
tags:
- b1
---

# Chia tập và tránh rò rỉ dữ liệu

Dùng quy trình chia tập ngay cả khi không huấn luyện mô hình. Chọn prompt, chunk size hay quy tắc phân loại cũng là điều chỉnh phương án dựa vào dữ liệu. Nếu bạn nhìn câu sai trong test rồi sửa prompt để xử lý nó, test đã ảnh hưởng lựa chọn. Điểm lần sau có thể tăng nhưng không còn là bằng chứng độc lập về dữ liệu mới.

## Chia theo điều kiện triển khai
Train dùng xây luật hoặc học tham số; validation dùng chọn cấu hình; test giữ riêng để báo cáo phiên bản đã chốt. Với yêu cầu hỗ trợ, nhiều ticket của cùng khách có thông tin gần nhau. Với một ticket có nhiều bản sửa, các bản thuộc cùng nhóm. Chia hàng ngẫu nhiên trước khi gom nhóm dễ đưa cùng nội dung sang cả hai phía. Nếu triển khai trên tương lai, cân nhắc split theo thời gian thay vì giả định dữ liệu luôn đồng nhất.

## Ví dụ kiểm được
Có sáu khách hàng A đến F, mỗi người hai ticket. Một cách chia minh họa là train A–C, validation D, test E–F. Mười hai hàng không có nghĩa mười hai quan sát độc lập về khách mới. Kiểm giao các tập customer_id phải rỗng; ghi manifest gồm ID, vai trò tập và phiên bản dữ liệu. “Keep revisions together.” (Giữ các bản sửa cùng nhau.) là quy tắc có thể kiểm tự động, không chỉ lời nhắc.

## Leakage không chỉ là trùng hàng
Trường resolution được biết sau khi xử lý không được làm feature cho dự đoán lúc mở ticket. Một scaler hoặc bộ chọn ngưỡng fit trên toàn bộ dữ liệu cũng đưa thông tin tập giữ riêng vào quá trình chọn. Fit biến đổi trên train, dùng validation chọn phương án và chỉ áp biến đổi đã khóa lên test. Với LLM, ví dụ few-shot có thể làm lộ nội dung test dù bạn không gọi quá trình đó là training.

## Overfitting khi thử nhiều lần
Thử hàng chục prompt trên cùng validation khiến lựa chọn ngày càng khớp bộ đó. Ghi số lần thử và lý do thay đổi. Khi cần kiểm cuối, khóa prompt, schema, model/config và snapshot dữ liệu trước khi mở test. Nếu đã dùng test để debug, chuyển nó thành bộ phát triển và tạo tập giữ riêng mới có nhóm không trùng. Đổi tên tệp không xóa thông tin bạn đã thấy.

## Manifest nhỏ có thể kiểm

```python
manifest = {
    'train': {'A', 'B', 'C'},
    'validation': {'D'},
    'test': {'E', 'F'},
}
assert not manifest['train'] & manifest['validation']
assert not manifest['train'] & manifest['test']
assert not manifest['validation'] & manifest['test']
```

Mỗi khách có hai ticket nên số hàng là 6/2/4. Đó là chia theo khách, không phải mỗi tập sáu khách. Thêm A vào test phải làm assertion thứ hai fail. Với file thật, tạo các set từ customer_id của các hàng đã xuất, không kiểm một dict đẹp viết tay rồi bỏ qua dữ liệu chạy thực tế.

Manifest từng hàng nên có ticket_id, customer_id, source_version, split và lý do nhóm. `resolution` chỉ xuất hiện sau khi đóng ticket phải bị loại khỏi input dự đoán lúc mở. Nếu E và F đã được dùng sửa prompt, ghi nhận tập đó thành development và thu tập mới; không “khóa lại” để giả là chưa từng xem.

## Bài thực hành
Tạo manifest cho dữ liệu B1 và viết ba kiểm: không trùng nhóm, không có feature tương lai, không có source trùng nội dung giữa các tập không được phép. Thêm một bản sửa ticket vào test để xác nhận kiểm phát hiện được. Ghi ngoại lệ nếu bài toán thực tế dự đoán trên khách đã biết; điều kiện chia phải khớp mục tiêu đó, không dùng một quy tắc cho mọi dự án.

## Khi nào KHÔNG nên dùng
Không diễn giải group split như bảo đảm không có mọi dạng leakage. Nó chỉ chặn nhóm được xác định. Không dùng test nhỏ để kết luận model tốt ở mọi ngôn ngữ, tenant hay thời điểm. Báo cỡ mẫu, phạm vi và những nguồn thông tin chưa kiểm. [Baseline và metric](/library/ai-eng/baseline-and-metrics) giúp chọn phép đo sau khi chia tập đúng.
