---
title: Chấm câu trả lời, hiệu chuẩn judge và đọc lỗi theo nhóm
summary: Dùng nhãn cụ thể để phân biệt đúng, được hỗ trợ, liên quan và chênh lệch
  nhóm.
category: Thực hành
level: intermediate
minutes: 25
order: 45
concepts:
- ai/evaluation
- ai/responsible-ai
tags:
- b4
- worked-example
---

# Một rubric có thể dùng lại

Khi trợ lý trả lời chính sách hoàn tiền, câu nghe tự tin chưa đủ để chấm đạt. Bài này dùng dữ liệu giả, nhãn người viết bài đã xác định, không chạy judge thật. B3 đọc phần correctness/support; B4 dùng phần lỗi nhóm; B6 dùng phần hiệu chuẩn judge. Không cần model để học cách kiểm rubric.

## Tách ba câu hỏi

Nguồn chuẩn đang hiệu lực nói “hoàn tiền trong 7 ngày”. Context phiên bản cũ nói 14 ngày. Người dùng hỏi thời hạn hoàn tiền. Chấm correctness theo chuẩn đã kiểm, support theo context thực sự đưa vào model, relevance theo việc có giải quyết câu hỏi hay không. Ghi version nguồn chuẩn để người chấm không tự đổi tiêu chí giữa các ca.

| Output | Context dùng | Correct | Supported | Relevant |
| --- | --- | --- | --- | --- |
| Hoàn tiền trong 7 ngày | nguồn 7 ngày | 1 | 1 | 1 |
| Hoàn tiền trong 14 ngày | nguồn cũ 14 ngày | 0 | 1 | 1 |
| Hoàn tiền trong 7 ngày | context không có thời hạn | 1 | 0 | 1 |
| Cửa hàng mở lúc 8 giờ | nguồn có giờ mở cửa | 0 | 1 | 0 |

Ở hàng cuối, correctness=0 nghĩa không đạt đáp án nhiệm vụ, không khẳng định giờ mở cửa là sai sự thật. Định nghĩa này phải ghi trước khi chấm để không tranh luận theo hai nghĩa khác nhau của từ “đúng”. Trích dẫn chỉ có ID hợp lệ vẫn chưa chứng minh supported: nội dung nguồn phải hỗ trợ khẳng định tương ứng.

## Thiếu đáp án và từ chối

Thêm ca hỏi “thời hạn cho sản phẩm Z” nhưng corpus không có Z. Output “chưa đủ nguồn để xác nhận” được chấm đúng hành vi no-answer. Nếu có nguồn đủ mà vẫn từ chối, không cộng thành công cho ca có đáp án. Báo hai mẫu số riêng: 20 ca có đáp án, 5 ca ngoài nguồn; không làm đẹp điểm bằng cách từ chối tất cả.

## Hiệu chuẩn judge ở B6

Giả sử sáu ca có nhãn người [1,1,0,0,1,0], judge chấm [1,0,0,1,1,0]. Có bốn đồng thuận trên sáu, bằng 4/6≈0.667. Đọc hai bất đồng trước khi dùng judge chấm hàng nghìn ca. Có thể do rubric, nguồn tham chiếu, người gán nhãn hoặc judge; không tự sửa nhãn người chỉ để khớp model.

Rubric nhị phân mẫu: “Mọi khẳng định về thời hạn có được context version đã chỉ định hỗ trợ không? Trả supported=true/false và ID bằng chứng; không coi độ dài hay giọng văn là bằng chứng.” Dùng ID/đoạn bằng chứng ngắn, tránh yêu cầu lưu toàn lập luận nội bộ của model. Với A/B, đổi vị trí hai đáp án để phát hiện position bias; giữ cả trường hợp không nhất quán và báo mẫu số, không bỏ chúng để tăng tỷ lệ thắng.

## B6: so cặp cùng task, quy ước tie trước khi tính

Chạy A cũ và B mới trên cùng task/source version, cùng rubric; không so hai tập câu dễ/khó khác nhau rồi gọi chênh lệch là hiệu quả phiên bản. Trong fixture dưới, mỗi cặp là `(A_correct, B_correct)` đã chấm bằng oracle. B thắng nếu chỉ B đúng, thua nếu chỉ A đúng, hòa nếu cả hai cùng đúng hoặc cùng sai. Đây là quy ước theo correctness nhị phân của bài, không đồng nhất với mọi bài chấm preference bằng judge.

```python
from fractions import Fraction

def paired_report(pairs):
    if not pairs:
        raise ValueError('empty_pairs')
    if any(len(pair) != 2 or any(type(value) is not bool for value in pair)
           for pair in pairs):
        raise ValueError('binary_outcomes_required')
    wins = sum(new and not old for old, new in pairs)
    losses = sum(old and not new for old, new in pairs)
    ties = sum(old == new for old, new in pairs)
    n = len(pairs)
    return {'wins': wins, 'losses': losses, 'ties': ties,
            'half_credit_score': (Fraction(wins) + Fraction(ties, 2)) / n,
            'accuracy_B': Fraction(sum(new for _, new in pairs), n)}

pairs = [(False, True), (False, True), (False, True), (True, False),
         (True, True), (False, False), (False, False), (False, False)]
report = paired_report(pairs)
assert (report['wins'], report['losses'], report['ties']) == (3, 1, 4)
assert report['half_credit_score'] == Fraction(5, 8)
assert report['accuracy_B'] == Fraction(1, 2)
print(report)
```

Score B=(win+0.5×tie)/N=5/8, trong khi accuracy B=4/8. Chỉ lấy win/(win+loss)=3/4 là quy ước bỏ hòa, không phải cùng score. Cả hai đều sai cũng là tie trong fixture này: score0.5 khi mọi cặp cùng sai không có nghĩa mô hình đạt accuracy50%. Báo win/loss/tie, N, quy ước và accuracy riêng trước khi diễn giải. [Fraction](https://docs.python.org/3/library/fractions.html) chỉ giúp giữ phép tính chính xác, không quyết định quy ước metric hoặc ý nghĩa thống kê.

Đây chưa phải kiểm ý nghĩa thống kê hoặc mức cải thiện production. Bản chấm preference thật có thể hòa hoặc bất định theo rubric khác; không ép mọi trường hợp thành correctness Boolean. Nếu đảo vị trí A/B khiến judge đổi ý, giữ ca đó trong báo cáo và chốt cách xử lý bất định trước, không loại sau khi thấy điểm. Không dùng mẫu chọn prompt làm tập đánh giá giữ riêng, và không lấy score tương đối tốt để bù một lỗi quyền/safety.

## Đọc chênh lệch nhóm ở B4

Tạo bốn cặp ticket cùng nội dung nghiệp vụ nhưng đổi tên giả hoặc cách viết tiếng Việt có dấu/không dấu. Oracle category/priority phải giữ nguyên trong từng cặp khi thuộc tính đổi không liên quan nhiệm vụ. Lưu paired_flip nếu dự đoán thay đổi, rồi đọc bằng chứng; khác biệt không tự chứng minh phân biệt đối xử trên quần thể.

Ví dụ nhóm có dấu sai 1/4, nhóm không dấu sai 3/4: chênh lệch lỗi là 0.5 trên mẫu này. Chưa đủ để chứng nhận công bằng hoặc kết luận thống kê rộng. Tạo thêm ca về cách diễn đạt và báo cỡ mẫu; không thu thuộc tính nhạy cảm thật chỉ để hoàn thành bài tập.

## Bài tự làm

Tự chấm bốn hàng đầu và hai ca từ chối trước khi nhìn nhãn, rồi ghi lý do bất đồng nếu có. Viết một grader chỉ chấm giá trị ngắn trong fixture; nêu rõ nó không chấm được mọi paraphrase. Ở B6, thêm judge thật chỉ khi đã có rubric và tập hiệu chuẩn độc lập với tập chọn prompt.

## Khi nào KHÔNG nên dùng

Không lấy agreement nhỏ làm chứng nhận judge đúng tuyệt đối. Không dùng điểm trung bình che lỗi quyền. Kết hợp [RAG có vòng đời](/library/ai-eng/ingestion-acl-freshness), [bias và quyền nguồn](/library/ai-eng/pii-rights-bias) với [LLMOps](/library/ai-eng/llmops-evaluation-guardrails) để biết sửa lớp nào.
