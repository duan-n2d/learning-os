---
title: Baseline, metric và mẫu số đánh giá
summary: Chọn mẫu số, đọc confusion matrix và kiểm hợp đồng nhãn trước khi dùng metric để so baseline với hệ mới.
category: Chiến lược
level: beginner
minutes: 55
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

## B1: liên kết trùng bắc cầu trước khi chia tập

Gom theo một `customer_id` chỉ đủ khi khóa đó biểu diễn đúng đơn vị phải giữ cùng nhau. Trong dữ liệu ticket, một khách có thể đổi tài khoản; các bản sao còn có thể mang ID khác nhau. Nếu audit xác nhận e1 trùng e2 và e2 trùng e3, ta phải giữ cả e1/e2/e3 trong cùng nhóm khi quy ước trùng có tính bắc cầu. Chỉ so ID trực tiếp hoặc chỉ nhìn cạnh e1–e3 sẽ bỏ sót rò rỉ qua e2.

Dành **20–30 phút thực hành thêm** cho phần này. **Thành phần liên thông** là tập bản ghi nối được với nhau bằng một chuỗi liên kết. Không cần graph database: một dictionary ánh xạ ID sang các ID kề nó là đủ cho ví dụ Python. Liên kết ở đây đã được xác nhận; điểm similarity cao hoặc tên giống nhau chưa tự cho phép coi hai hồ sơ là trùng.

Fixture có e1/e2/e3 thuộc ba customer ID khác nhau nhưng nối thành một component; e4 đứng riêng. Hàm dưới dùng hàng đợi: lấy một bản ghi, tìm các bản ghi kề chưa thăm, rồi lặp đến khi hết nhóm. `seen` ngăn duyệt vô hạn khi có cycle hoặc liên kết tự nối. Ta sắp xếp đầu ra để đối chiếu test, không dùng thứ tự này để quyết định nhãn hay quyền.

```python
from collections import deque

def duplicate_components(records, links):
    if any(type(r) is not str or not r for r in records):
        raise ValueError('string_record_ids_required')
    if len(records) != len(set(records)):
        raise ValueError('duplicate_record_id')
    adjacent = {r: set() for r in records}
    for pair in links:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError('two_endpoints_required')
        a, b = pair
        if any(type(x) is not str or x not in adjacent for x in (a, b)):
            raise ValueError('unknown_endpoint')
        adjacent[a].add(b)
        adjacent[b].add(a)
    remaining, groups = set(records), []
    while remaining:
        start = min(remaining)
        seen, queue = {start}, deque([start])
        while queue:
            for other in adjacent[queue.popleft()] - seen:
                seen.add(other)
                queue.append(other)
        remaining -= seen
        groups.append(sorted(seen))
    return sorted(groups)

def split_is_group_disjoint(records, links, train, validation):
    groups = duplicate_components(records, links)
    if any(type(r) is not str for r in [*train, *validation]):
        raise ValueError('string_split_ids_required')
    if len(train) != len(set(train)) or len(validation) != len(set(validation)):
        return False
    left, right = set(train), set(validation)
    return bool(left and right) and not left & right and left | right == set(records) and all(
        not (set(group) & left and set(group) & right) for group in groups
    )

records = ['e1', 'e2', 'e3', 'e4']
links = [('e1', 'e2'), ('e2', 'e3')]
assert duplicate_components(records, links) == [['e1', 'e2', 'e3'], ['e4']]
assert not split_is_group_disjoint(records, links, ['e1', 'e2'], ['e3', 'e4'])
assert split_is_group_disjoint(records, links, ['e1', 'e2', 'e3'], ['e4'])
print(duplicate_components(records, links))
```

Phép kiểm cuối cần cả ba điều kiện: hai tập không giao nhau, phủ đủ bản ghi và không cắt đôi component. Nếu chỉ kiểm điều kiện thứ nhất, chia e1/e2 sang train và e3 sang validation vẫn có vẻ hợp lệ vì record ID không trùng. Nếu bỏ kiểm phủ đủ, chương trình có thể làm mất e4 rồi báo không rò rỉ. Nhóm trùng có thể lớn hơn một khách theo ID gốc; ghi lại nguồn xác nhận liên kết để giải thích quyết định nhóm.

Tự thử liên kết đảo chiều, cạnh lặp và cạnh e4–e4: component không được đổi sai. Thử e1–unknown: phải báo lỗi input, không tự tạo bản ghi ngoài manifest. Thử thêm liên kết e3–e4: cả bốn bản ghi thành một nhóm; với yêu cầu hai tập không rỗng và không cắt nhóm, fixture lúc này không có split hợp lệ. Đừng xóa liên kết đã xác nhận chỉ để đủ số fold.

Đây mới là kiểm leakage theo các liên kết đã biết. Nó không chứng minh audit đã tìm hết bản sao, hai tập có đủ lớp, phân phối đại diện khách mới hay thứ tự thời gian đúng. Các mục tiêu đó phải được kiểm riêng trong [chia tập và leakage](/library/ai-eng/splits-and-leakage). Phần này chuẩn bị cho `ml-evaluation-checkpoint`, không đưa GraphRAG hoặc Cypher tùy chọn thành kiến thức bắt buộc.

## B1: số fold khả thi phụ thuộc nhãn theo nhóm

Ngay cả khi đã giữ đúng nhóm, số fold vẫn có thể không khả thi. Giả sử mỗi validation fold phải có ít nhất một bản ghi dương và một bản ghi âm. Có nhiều bản ghi dương không đồng nghĩa có nhiều nhóm chứa nhãn dương: nếu 40 bản ghi dương đều nằm trong một nhóm không được tách, chúng chỉ giúp một validation fold nhận được nhãn dương.

Dành **15–25 phút thực hành thêm**. Ta chỉ xét việc chia đủ các nhóm, không xét cân bằng kích thước, thời gian hoặc tối ưu thuật toán. Bảng số đếm là kết quả sau khi đã xác định đơn vị nhóm đúng; nếu liên kết trùng làm hợp nhiều group, phải tính lại bảng trước khi dùng cận số fold.

| Nhóm | Bản ghi dương | Bản ghi âm |
|---|---:|---:|
| G1 | 40 | 0 |
| G2 | 1 | 0 |
| G3 | 0 | 100 |
| G4 | 0 | 2 |
| G5 | 0 | 1 |

Chỉ G1/G2 có nhãn dương, nên nhiều nhất hai fold có thể cùng nhận ít nhất một nhãn dương khi không tách nhóm. Có ba nhóm chứa nhãn âm. Lấy số nhỏ hơn cho cận trên: k≤2. Để kết luận k=2 thực sự làm được, còn cần đưa cách chia làm chứng: fold1={G1,G3}, fold2={G2,G4,G5}. Cả hai có đủ hai lớp và dùng hết năm nhóm. Cận trên một mình chưa phải bằng chứng mọi bộ dữ liệu đều có cách chia đáp ứng mọi constraint khác.

```python
def checked_counts(counts):
    if not isinstance(counts, dict) or not counts:
        raise ValueError('nonempty_group_counts_required')
    for group, pair in counts.items():
        if type(group) is not str or not group:
            raise ValueError('string_group_ids_required')
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError('positive_negative_pair_required')
        if any(type(n) is not int or n < 0 for n in pair) or sum(pair) == 0:
            raise ValueError('nonnegative_counts_nonempty_group_required')
    return counts

def folds_have_both_classes(counts, folds):
    checked_counts(counts)
    if len(folds) < 2 or any(not fold for fold in folds):
        return False
    flat = [g for fold in folds for g in fold]
    if any(type(g) is not str for g in flat):
        raise ValueError('string_fold_group_ids_required')
    if len(flat) != len(set(flat)) or set(flat) != set(counts):
        return False
    return all(
        sum(counts[g][0] for g in fold) > 0
        and sum(counts[g][1] for g in fold) > 0
        for fold in folds
    )

counts = {'G1': (40, 0), 'G2': (1, 0), 'G3': (0, 100),
          'G4': (0, 2), 'G5': (0, 1)}
checked_counts(counts)
positive_groups = sum(p > 0 for p, n in counts.values())
negative_groups = sum(n > 0 for p, n in counts.values())
assert min(positive_groups, negative_groups) == 2
witness = [['G1', 'G3'], ['G2', 'G4', 'G5']]
assert folds_have_both_classes(counts, witness)
assert not folds_have_both_classes(counts, [['G1', 'G3'], ['G2'], ['G4', 'G5']])
print('max_k_in_this_fixture', 2)
```

Thử bỏ G5, ghi G1 ở hai folds hoặc thêm group chưa có trong bảng: phép kiểm phải thất bại, không tính tổng bằng cách bỏ qua group lạ. Thử số đếm âm, `True` hoặc nhóm rỗng: phải báo input không đúng quy ước. Thử hai nhóm đều có cả hai lớp: hai fold mỗi nhóm một fold có thể hợp lệ; không được giả định mọi nhóm luôn chỉ có một lớp.

Với k=2 trong fixture, train của mỗi vòng là fold còn lại và cũng có đủ hai lớp. Tuy vậy, không phải cứ có đủ lớp là dữ liệu cân bằng hoặc metric có độ chắc chắn cao. Nếu nghiệp vụ bắt buộc validation có đúng ba giai đoạn thời gian hoặc đủ kích thước tối thiểu, phải kiểm thêm; không tách một nhóm có liên kết trùng chỉ để làm thuật toán chạy được. Đây là kiểm tính khả thi trước khi chọn bộ chia, chưa phải huấn luyện hay so sánh model.

## Bài thực hành
Viết baseline theo vài từ khóa định trước; dùng validation chọn luật. Tạo báo cáo có số đúng, FP, FN, timeout và số từ chối. Tự tính metric bằng bảng mười dòng rồi so với code. Cố ý đổi một nhãn và một dự đoán để thấy metric thay đổi thế nào. Chỉ sau khi khóa cấu hình mới chạy test và lưu artifact gồm phiên bản, manifest và kết quả từng ca.

## Cross-validation vừa đủ

Cross-validation lặp việc chọn train/validation qua các fold để so cấu hình. Với cùng khách có nhiều ticket, giữ nhóm khách trong cùng fold; với dự đoán tương lai, giữ thứ tự thời gian. Các fold phát triển không thay test cuối giữ riêng. Không cần huấn luyện mô hình mới trong bài này: áp cùng quy tắc cho baseline và chọn prompt.

## Khi nào KHÔNG nên dùng
Không dùng một metric duy nhất cho cả chất lượng, chi phí và an toàn. F1 không bảo vệ phân quyền; metric cao không cho phép phát hành khi lộ dữ liệu. Không dùng một baseline yếu cố ý để làm hệ mới trông tốt. Ghi giới hạn của baseline và kiểm phương án đơn giản đủ mạnh trước khi tăng độ phức tạp.
