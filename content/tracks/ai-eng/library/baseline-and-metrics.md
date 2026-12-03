---
title: Baseline, metric và mẫu số đánh giá
summary: Dùng baseline để trả lời câu hỏi ứng dụng AI có tạo thêm giá trị hay không. Một bộ luật đơn giản hoặc luôn
  chọn nhãn phổ biến là mốc hữu ích dù chất lượng thấp. Nó cho thấy dữ liệu có dễ hay bị lệch lớp, giúp tránh dành
  nhiều thời gian cho hệ phức tạp mà không vượt phương án rẻ. Chốt rubric và tập giữ riêng trước khi dùng điểm số
  để chọn giải pháp.
category: Chiến lược
level: beginner
minutes: 10
order: 10
concepts:
- ai/evaluation
- ai/data-leakage
tags:
- b1
---

# Baseline, metric và mẫu số đánh giá

Dùng baseline để trả lời câu hỏi ứng dụng AI có tạo thêm giá trị hay không. Một bộ luật đơn giản hoặc luôn chọn nhãn phổ biến là mốc hữu ích dù chất lượng thấp. Nó cho thấy dữ liệu có dễ hay bị lệch lớp, giúp tránh dành nhiều thời gian cho hệ phức tạp mà không vượt phương án rẻ. Chốt rubric và tập giữ riêng trước khi dùng điểm số để chọn giải pháp.

## Từ lỗi nghiệp vụ tới metric
Quy định lớp dương trong bài này là ticket urgent. TP là urgent được nhận đúng, FP là normal bị báo urgent, FN là urgent bị bỏ sót. Precision = TP/(TP+FP), recall = TP/(TP+FN). Nếu một mẫu số bằng không, ghi quy ước trước khi chấm và báo trường hợp đó, không âm thầm bỏ lớp khỏi báo cáo. F1 là trung bình điều hòa, không phải trung bình cộng tùy ý.

## Tính tay một ví dụ
Có TP=6, FP=2, FN=4. Precision là 6/8=0.75; recall là 6/10=0.6. F1 = 2×0.75×0.6/(0.75+0.6), xấp xỉ 0.667. “Report missed urgent tickets.” (Báo các yêu cầu khẩn bị bỏ sót.) khiến người đọc hiểu tác động của recall thấp. Nếu lớp normal chiếm 99%, dự đoán normal mọi ca cho accuracy 99% nhưng recall urgent bằng không.

## Giữ mẫu số trung thực
Một hệ thống trả đúng 18 ca, sai 2 ca và timeout 5 ca có thành công toàn tác vụ 18/25, không phải 18/20. Bạn có thể báo thêm accuracy của phần đã phản hồi nhưng phải nêu rõ mẫu số. Từ chối cũng cần rubric: với câu ngoài nguồn, từ chối có thể đúng; với tác vụ có đủ dữ liệu, từ chối không tạo kết quả nghiệp vụ mong muốn. Đừng tối ưu điểm bằng cách loại ca khó.

## So phương án và đọc lỗi
Chạy baseline và phương án mới trên cùng tập, cùng phép chuẩn hóa và cùng điều kiện dữ liệu. Lưu dự đoán từng ca để đọc confusion matrix và error slice. Một điểm tổng tăng có thể che giảm chất lượng ở nhóm ngắn, tiếng Việt có dấu hoặc ticket hiếm. Ghi ít nhất một nhóm lỗi cụ thể và thay đổi có thể kiểm bằng thử nghiệm tiếp theo. Không sửa nhãn chỉ để hợp đáp án model.

## Từ dự đoán tới confusion matrix

Trong bài này high được coi là lớp urgent, low/normal là không urgent. Xét mười ticket:

| ID | Nhãn thật | Dự đoán |
| --- | --- | --- |
| T001–T004 | urgent | urgent |
| T005 | normal | urgent |
| T006–T007 | urgent | normal |
| T008–T010 | normal | normal |

Có TP=4, FP=1, FN=2, TN=3. Tổng bốn ô bằng 10; accuracy=(4+3)/10=0.7, precision=4/5=0.8, recall=4/6≈0.667, F1=8/11≈0.727. Bảng này khác ví dụ 6/2/4 ở trên, nên không được copy các số sang nhau.

```python
truth = [1, 1, 1, 1, 0, 1, 1, 0, 0, 0]
pred =  [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
tp = sum(t == p == 1 for t, p in zip(truth, pred))
fp = sum(t == 0 and p == 1 for t, p in zip(truth, pred))
fn = sum(t == 1 and p == 0 for t, p in zip(truth, pred))
assert (tp, fp, fn) == (4, 1, 2)
```

Tự đổi T007 từ bỏ sót thành nhận đúng: TP=5, FN=1; precision=5/6 và recall=5/6. Nếu code báo recall giữ nguyên, cần xem lại nhãn dương hoặc mẫu số.

## Bài thực hành
Viết baseline theo vài từ khóa định trước; dùng validation chọn luật. Tạo báo cáo có số đúng, FP, FN, timeout và số từ chối. Tự tính metric bằng bảng mười dòng rồi so với code. Cố ý đổi một nhãn và một dự đoán để thấy metric thay đổi thế nào. Chỉ sau khi khóa cấu hình mới chạy test và lưu artifact gồm phiên bản, manifest và kết quả từng ca.

## Cross-validation vừa đủ

Cross-validation lặp việc chọn train/validation qua các fold để so cấu hình. Với cùng khách có nhiều ticket, giữ nhóm khách trong cùng fold; với dự đoán tương lai, giữ thứ tự thời gian. Các fold phát triển không thay test cuối giữ riêng. Không cần huấn luyện mô hình mới trong bài này: áp cùng quy tắc cho baseline và chọn prompt.

## Khi nào KHÔNG nên dùng
Không dùng một metric duy nhất cho cả chất lượng, chi phí và an toàn. F1 không bảo vệ phân quyền; metric cao không cho phép phát hành khi lộ dữ liệu. Không dùng một baseline yếu cố ý để làm hệ mới trông tốt. Ghi giới hạn của baseline và kiểm phương án đơn giản đủ mạnh trước khi tăng độ phức tạp.
