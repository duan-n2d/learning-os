---
title: Đánh giá RAG theo nguồn và điều kiện của claim
summary: Khử trùng chunk theo nguồn đúng phiên bản, rồi tìm phản ví dụ khi câu trả lời bỏ điều kiện của trích dẫn.
category: Thực hành
level: intermediate
minutes: 35
order: 36
concepts:
- ai/rag
- ai/evaluation
tags:
- b3
- worked-example
---

# Đừng đổi đơn vị đo giữa chừng

Đọc phần độ phủ trong một phiên, phần điều kiện claim trong phiên tiếp theo. Tổng đọc ước lượng 35 phút; hai lesson dẫn học dành mỗi phiên 25 phút, phần còn lại để tự giải thích kết quả. Chạy/sửa code và ghi phản ví dụ cần riêng khoảng 35–50 phút thực hành. Không cần API key, framework hoặc model.

Đầu vào là corpus giả đã kiểm quyền/version cho fixture. Việc này **không chứng minh** backend thật có ACL đúng. Trước bài này, đọc [retrieval mẫu](/library/ai-eng/retrieval-worked-example) về top-k và [rubric](/library/ai-eng/evaluation-rubric-lab) về supported/correct/relevant. Không đọc lại phần judge B6 để làm hai phép kiểm B3 này.

## Một nguồn nhiều chunk không thành nhiều nguồn độc lập

Người dùng cần tổng hợp bốn nguồn chuẩn A/B/C/D. Hợp đồng bài dùng ID gồm version, ví dụ `A@v1`; mỗi nguồn gold chỉ được tính một lần. Retriever trả top 5 theo thứ tự sau:

| Rank | Chunk | Nguồn |
|---|---|---|
| 1 | a1 | A@v1 |
| 2 | a2 | A@v1 |
| 3 | x1 | X@v1 |
| 4 | a3 | A@v1 |
| 5 | b1 | B@v1 |

Tập nguồn tìm được là A/X/B, không phải năm nguồn. Gold là A/B/C/D. Có hai nguồn gold tìm được nên **source recall@5 = 2/4 = 1/2**; thiếu C và D. Hit@5 vẫn bằng 1 vì có ít nhất một nguồn gold. Source precision của ba nguồn tìm được là 2/3, một phép đo khác.

Bốn trong năm chunk đến từ nguồn gold, cho tỷ lệ 4/5 **theo lượt chunk thuộc nguồn gold**. Không lấy 4/5 báo source recall. Cũng chưa được gọi nó là chunk precision: một tài liệu relevant có thể có chunk lạc câu hỏi; muốn chấm relevance từng chunk phải có nhãn ở đơn vị chunk. Trong bài, gold-source membership chỉ nói về nguồn, không chứng minh mỗi câu trong chunk đều hỗ trợ đáp án.

Trong Python, list giữ lượt/vị trí lặp; set giữ phần tử phân biệt; phép `&` lấy giao hai tập. `Fraction` giữ kết quả phân số chính xác. Đây là các kiểu chuẩn, xem [set trong Python](https://docs.python.org/3/library/stdtypes.html#set-types-set-frozenset). Code dưới không truy hồi vector hoặc gán nhãn relevance tự động.

```python
from fractions import Fraction

def evaluate_sources(ranking, chunk_to_source, gold_sources, k):
    if type(k) is not int or k < 0:
        raise ValueError('invalid_k')
    gold = set(gold_sources)
    if not gold or any(type(s) is not str or not s for s in gold):
        raise ValueError('nonempty_gold_source_ids_required')
    used = ranking[:k]
    sources = []
    for chunk in used:
        if chunk not in chunk_to_source:
            raise ValueError('unknown_chunk')
        source = chunk_to_source[chunk]
        if type(source) is not str or not source:
            raise ValueError('invalid_source_id')
        sources.append(source)
    found = set(sources)
    hits = found & gold
    occurrences = sum(source in gold for source in sources)
    return {
        'hit': int(bool(hits)),
        'source_recall': Fraction(len(hits), len(gold)),
        'source_precision': Fraction(len(hits), len(found)) if found else None,
        'gold_source_occurrence_fraction': (
            Fraction(occurrences, len(used)) if used else None
        ),
        'missing_sources': sorted(gold - found),
    }

mapping = {'a1': 'A@v1', 'a2': 'A@v1', 'a3': 'A@v1',
           'b1': 'B@v1', 'c1': 'C@v1', 'd1': 'D@v1', 'x1': 'X@v1'}
gold = {'A@v1', 'B@v1', 'C@v1', 'D@v1'}
ranking = ['a1', 'a2', 'x1', 'a3', 'b1']
score = evaluate_sources(ranking, mapping, gold, 5)
assert score['source_recall'] == Fraction(1, 2)
assert score['source_precision'] == Fraction(2, 3)
assert score['gold_source_occurrence_fraction'] == Fraction(4, 5)
assert score['missing_sources'] == ['C@v1', 'D@v1']
assert score['hit'] == 1
print(score['source_recall'], score['missing_sources'])
```

Tự thử thêm `a1` lần nữa ở cuối và tăng k lên 6: source recall không tăng. Thay chunk thêm bằng `c1`: recall tăng thành 3/4, vẫn thiếu D. Nếu k lớn hơn số kết quả, hàm chỉ đo prefix thực có; không tạo thêm nguồn để đủ k. Với k=0: recall=0, hit=0, precision=None vì không có nguồn trả về. Gold rỗng bị từ chối: câu không có nguồn trả lời thuộc suite abstention riêng, không tự cho recall bằng 1.

`A@v1` khác `A@v2` theo contract này. Không bỏ version khỏi ID để tăng giao tập. Cũng không tự hợp nhất hai URL hoặc hai bản sao nếu chưa có mapping nguồn canonical đã kiểm. Các phép tính chỉ đúng theo gold/mapping được cho; gold sai, thiếu quyền hoặc sai version làm metric không còn phản ánh nhiệm vụ mong muốn.

## Citation đúng vị trí vẫn có thể không hỗ trợ claim

Nguồn giả S-17 revision 2 có toàn bộ quy tắc sau:

> A request qualifies for a shipping-fee refund if and only if the order is standard, its delivery is more than five business days late, and the customer has requested the refund. Custom orders are ineligible.

Dịch: Một yêu cầu đủ điều kiện hoàn **phí giao hàng khi và chỉ khi** đơn là loại tiêu chuẩn, giao trễ hơn năm ngày làm việc và khách đã yêu cầu hoàn. Đơn tùy chỉnh không đủ điều kiện. Đây là chính sách tác giả tạo cho bài tập, không phải thông tin của một doanh nghiệp thật. Đủ điều kiện chưa đồng nghĩa tiền đã được chi hoặc được xử lý trong một thời hạn cụ thể.

Giả sử citation ID/version/span đều đã khớp chính xác đoạn trên. Vẫn cần đọc nội dung, vì ba cách bỏ điều kiện dưới đây tạo claim rộng hơn nguồn:

| Claim về việc đủ điều kiện | Được hỗ trợ trong fixture? | Căn cứ/phản ví dụ |
|---|---|---|
| Đơn tiêu chuẩn trễ hơn 5 ngày làm việc **và đã yêu cầu** | Có | Giữ đủ cả ba điều kiện. |
| Mọi đơn tiêu chuẩn trễ hơn 5 ngày làm việc, không cần biết đã yêu cầu chưa | Không | Đơn tiêu chuẩn trễ 6 ngày nhưng chưa yêu cầu. |
| Mọi loại đơn trễ hơn 5 ngày làm việc và đã yêu cầu | Không | Đơn tùy chỉnh trễ 6 ngày và đã yêu cầu. |
| Đơn tiêu chuẩn trễ **từ 5 ngày** làm việc và đã yêu cầu | Không | Đúng 5 ngày chưa thỏa “hơn 5”. |

Không đổi “ngày làm việc” thành “ngày lịch”. Nguồn không nói thời gian xử lý 48 giờ hoặc hoàn giá hàng: không được thêm các kết luận đó chỉ vì citation mở được. Đối với việc không được nguồn đề cập, ghi thiếu bằng chứng; không tự kết luận thông tin đó chắc chắn sai ngoài đời.

Để kiểm bảng trong một mô hình hữu hạn, xét hai loại đơn, số ngày trễ nguyên 0–10, trạng thái đã yêu cầu có/không: 44 trường hợp. `product` tạo các tổ hợp, tương đương các vòng lặp lồng nhau ([tài liệu Python](https://docs.python.org/3/library/itertools.html#itertools.product)). Người viết bài chuyển bốn claim thành predicate thủ công; **code không đọc hiểu tiếng Anh/Việt** và không phải NLI hoặc judge tổng quát.

```python
from itertools import product

worlds = list(product(('standard', 'custom'), range(11), (False, True)))

def eligible(case):
    kind, late, requested = case
    return kind == 'standard' and late > 5 and requested

def check_eligibility_claim(guard):
    scope = [case for case in worlds if guard(case)]
    if not scope:
        raise ValueError('claim_has_no_cases_in_fixture')
    failures = [case for case in scope if not eligible(case)]
    return not failures, failures

claims = {
    'A': lambda c: c[0] == 'standard' and c[1] > 5 and c[2],
    'B': lambda c: c[0] == 'standard' and c[1] > 5,
    'C': lambda c: c[1] > 5 and c[2],
    'D': lambda c: c[0] == 'standard' and c[1] >= 5 and c[2],
}
results = {name: check_eligibility_claim(guard) for name, guard in claims.items()}
assert len(worlds) == 44
assert [results[name][0] for name in 'ABCD'] == [True, False, False, False]
assert ('standard', 6, False) in results['B'][1]
assert ('custom', 6, True) in results['C'][1]
assert ('standard', 5, True) in results['D'][1]
print({name: ok for name, (ok, _) in results.items()})
```

Đổi một điều kiện rồi nêu phản ví dụ **trước** khi chạy. Miền kiểm chỉ có các trường/giá trị đã quy định; kết quả không chứng minh mọi cách diễn đạt, mọi hợp đồng hoặc mọi số ngày ngoài fixture. Nếu dịch sai nguồn thành predicate thì code vẫn có thể chạy xanh nhưng không còn kiểm đúng claim. Bởi vậy phải giữ nguồn, bản dịch, phép ánh xạ điều kiện và người review; không chỉ lưu score.

## Phiếu tự kiểm và giới hạn

Nộp: (1) bảng chunk→nguồn có version; (2) ba mẫu số đã đặt tên và điều kiện hit của một query; (3) một lần thêm chunk lặp và một lần thêm nguồn còn thiếu; (4) ba phản ví dụ khi bỏ/đổi điều kiện; (5) một claim chưa đủ nguồn để quyết; (6) ghi rõ phép kiểm nào chưa chạy trên hệ thống thật. Dự kiến 35–50 phút, có thể chia hai lượt thực hành.

Nếu tính recall sai, viết tập nguồn phân biệt ra trước khi dùng công thức. Nếu claim quá rộng, tìm một trường hợp nguồn loại trừ thay vì chỉ kiểm câu trả lời có từ khóa giống quote. Không lấy hai chương trình đồ chơi này làm bằng chứng model trả lời đúng, ACL an toàn hay corpus phản ánh sự thật. Kiểm quyền, source freshness, quality generation và abstention là các cổng riêng ở những bài đã liên kết.
