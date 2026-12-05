---
title: Baseline, metric và mẫu số đánh giá
summary: Chọn mẫu số, đọc confusion matrix và kiểm hợp đồng nhãn trước khi dùng metric để so baseline với hệ mới.
category: Chiến lược
level: beginner
minutes: 25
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

## Hợp đồng nhãn trước khi kết luận về gap

Train cao và validation thấp là tín hiệu cần điều tra, chưa chỉ ra duy nhất overfitting. Kiểm xem hai tập có dùng cùng nghĩa nhãn, cùng đơn vị dự đoán và cùng evaluator không. Ví dụ một hệ xuất urgent=1/normal=0, nhưng nguồn validation xuất urgent=0/normal=1. So trực tiếp hai cột số sẽ chấm hai cách mã hóa như cùng nghĩa. Đổi model size không sửa được phép so sai đó.

Manifest nhãn cần nêu nguồn/version, lớp dương và mapping từ mã về nghĩa. Chỉ chuẩn hóa theo hợp đồng đã xác minh, không thử đảo nhãn để chọn cách cho điểm cao nhất. Giữ output model cố định, chấm trước/sau sửa evaluator và lưu lý do sửa để người khác đối chiếu. Ví dụ dưới dùng dictionary Python làm manifest tối thiểu, không phải file JSON; nếu lưu JSON, cần quy định rõ cách đọc key dạng chuỗi và version của loader.

`Fraction(a, b)` trong thư viện chuẩn giữ tỉ số a/b chính xác để đối chiếu số nhỏ; không cần học thêm đại số. Xem [Fraction trong Python](https://docs.python.org/3.14/library/fractions.html) khi cần đối chiếu API. Hàm F1 bên dưới kiểm shape và mã nhãn, trả None khi công thức có mẫu số bằng không; báo riêng trường hợp này thay vì tự coi là 0 hoặc 1. Fixture có cả hai lớp nên không rơi vào nhánh đó.

```python
from fractions import Fraction

def binary_f1(predicted, labels):
    if len(predicted) != len(labels) or not predicted:
        raise ValueError('paired_nonempty_inputs_required')
    if any(type(value) is not int or value not in (0, 1)
           for value in predicted + labels):
        raise ValueError('binary_integer_codes_required')
    tp = sum(p == y == 1 for p, y in zip(predicted, labels))
    fp = sum(p == 1 and y == 0 for p, y in zip(predicted, labels))
    fn = sum(p == 0 and y == 1 for p, y in zip(predicted, labels))
    denominator = 2 * tp + fp + fn
    return Fraction(2 * tp, denominator) if denominator else None

prediction_encoding = {'urgent': 1, 'normal': 0}
validation_manifest = {
    'version': 'labels-v2',
    'meaning_by_code': {0: 'urgent', 1: 'normal'},
}
predicted = [1, 0, 1, 0]            # output da khoa, khong train lai
train_labels = [1, 0, 1, 0]
validation_raw = [0, 1, 0, 1]
if any(type(code) is not int
       or code not in validation_manifest['meaning_by_code'] for code in validation_raw):
    raise ValueError('validation_label_code_not_in_contract')
validation_normalized = [
    prediction_encoding[validation_manifest['meaning_by_code'][code]]
    for code in validation_raw
]
assert binary_f1(predicted, train_labels) == 1
assert binary_f1(predicted, validation_raw) == 0
assert binary_f1(predicted, validation_normalized) == 1
assert predicted == [1, 0, 1, 0]
print(validation_manifest['version'], 'same_outputs_label_contract_fixed')
```

Trong fixture, gap mất sau sửa phép chấm dù output không đổi. Điều đó chứng minh một lỗi contract có thể gây gap, không chứng minh model thật khái quát tốt. Thử đổi dự đoán urgent đầu tiên thành normal: F1 sau normalize còn 2/3, vì sửa mapping không sửa lỗi dự đoán thật. Thử thiếu một nhãn hoặc gặp mã 2: phải báo lỗi dữ liệu, không dùng zip cắt ngắn rồi nhận điểm. Mã ngoài manifest ở bước normalize cũng cần bị chặn trước chấm.

Khi hợp đồng đã khớp mà gap vẫn còn, mới tiếp tục so các giả thuyết bằng evidence: train và validation có cùng khách/ticket gần trùng không, feature có lấy từ tương lai không, nhãn có cùng rubric không, tập validation có đại diện nơi triển khai không, và giảm độ phức tạp có cải thiện validation trong cùng điều kiện không. Đọc [chia tập và leakage](/library/ai-eng/splits-and-leakage) cho các phép kiểm dữ liệu đó. Một gap đơn lẻ không xác nhận hoặc loại trừ toàn bộ overfitting, shift và leakage.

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
