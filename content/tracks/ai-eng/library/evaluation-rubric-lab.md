---
title: Chấm câu trả lời, hiệu chuẩn judge và đọc lỗi theo nhóm
summary: Dùng nhãn cụ thể để phân biệt đúng, được hỗ trợ, liên quan và chênh lệch
  nhóm.
category: Thực hành
level: intermediate
minutes: 90
order: 45
concepts:
- ai/evaluation
- ai/responsible-ai
tags:
- b4
- worked-example
---

# Một rubric có thể dùng lại

Reading metadata90 phút dành cho toàn bài, chia bốn lượt20–25 phút theo module. B3 chỉ cần correctness/support, B4 đọc lỗi nhóm cùng precision và giới hạn zero-failure; các phần ghi B6 dành cho giai đoạn đánh giá sau. Riêng B6 dành30–50 phút thực hành đổi bảng số/giải thích mẫu số; hai module B4 mới cần riêng30–50 phút chạy và đổi input. Thời gian thực hành tách khỏi90 phút đọc, đều là ước lượng chưa đo người học. Không coi mọi người học phải đọc các công thức B6 trước mốc B3.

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

## B6: cùng target mix khác với gộp theo mẫu quan sát

Hệ A có easy đúng80/100, hard đúng1/10. Hệ B có easy9/10, hard30/50. B tốt hơn ở từng slice:0.9 so0.8 và0.6 so0.1. Nhưng gộp theo mẫu quan sát, A đạt81/110≈73.6%, B39/60=65%; B gặp nhiều ca hard hơn. Chênh lệch điểm tổng chưa tách được khác biệt workload.

Nếu target đã chốt là50% easy/50% hard, standardized score tính một nửa accuracy mỗi slice: A0.45, B0.75. Đây là phép mô tả trên cùng trọng số, không tự biến dữ liệu quan sát thành thử nghiệm ngẫu nhiên hoặc chứng minh causal effect. Cần giữ báo cáo raw counts, cỡ mẫu và điều kiện dữ liệu/config; slice nhỏ có độ bất định lớn hơn dù cùng weight.

```python
from fractions import Fraction

def weighted_score(counts, weights):
    if not counts or set(counts) != set(weights):
        raise ValueError('slice_mismatch')
    if any(w < 0 for w in weights.values()) or sum(weights.values()) != 1:
        raise ValueError('weights_must_be_nonnegative_and_sum_one')
    for correct, total in counts.values():
        if (type(correct) is not int or type(total) is not int
                or total <= 0 or not 0 <= correct <= total):
            raise ValueError('invalid_slice_counts')
    return sum((weights[name] * Fraction(*counts[name]) for name in counts), Fraction(0))

a = {'easy': (80, 100), 'hard': (1, 10)}
b = {'easy': (9, 10), 'hard': (30, 50)}
weights = {'easy': Fraction(1, 2), 'hard': Fraction(1, 2)}
assert weighted_score(a, weights) == Fraction(9, 20)
assert weighted_score(b, weights) == Fraction(3, 4)
pooled_a = Fraction(sum(c for c, n in a.values()), sum(n for c, n in a.values()))
pooled_b = Fraction(sum(c for c, n in b.values()), sum(n for c, n in b.values()))
assert pooled_a > pooled_b
print(pooled_a, pooled_b, weighted_score(a, weights), weighted_score(b, weights))
```

Chốt định nghĩa slice và weights trước khi nhìn kết quả/chọn prompt, không đổi weight sau để ưu tiên bản muốn thắng. Không bỏ slice thiếu sample rồi tự chuẩn hóa phần còn lại thành kết quả đủ target mix; báo chưa đủ dữ liệu hoặc áp protocol thiếu đã định. Hàm bài này từ chối denominator0 ở mọi slice được cung cấp. Nếu báo nhiều target mix thì ghi rõ mỗi kịch bản, không tráo chúng với pooled accuracy. Đây chưa phải confidence interval/significance test; không lấy điểm tốt để bù một safety gate fail.

## B6: kappa dùng marginal của hai rater, không tạo ground truth

Raw agreement cao có thể phần nào do cả hai rater chọn phần lớn cùng một nhãn phổ biến. Trong bảng giả8 ca, cả hai positive2, A positive/B negative1, A negative/B positive1, cả hai negative4. Raw agreement p_o=6/8=3/4. Mỗi rater có3/8 positive,5/8 negative; chance baseline của công thức là p_e=(3/8)²+(5/8)²=17/32. Kappa=(p_o−p_e)/(1−p_e)=7/15, khác raw agreement.

```python
from fractions import Fraction

def rater_agreement(counts):
    names = ['both_positive', 'A_positive_B_negative',
             'A_negative_B_positive', 'both_negative']
    if set(counts) != set(names) or any(type(v) is not int or v < 0 for v in counts.values()):
        raise ValueError('nonnegative_integer_contingency_counts_required')
    pp, pn, np, nn = [counts[name] for name in names]
    n = pp + pn + np + nn
    if not n:
        raise ValueError('empty_rater_sample')
    observed = Fraction(pp + nn, n)
    chance = Fraction((pp + pn) * (pp + np) + (np + nn) * (pn + nn), n * n)
    adjusted = (observed - chance) / (1 - chance) if chance != 1 else None
    return {'observed': observed, 'chance': chance, 'kappa': adjusted}

counts = {'both_positive': 2, 'A_positive_B_negative': 1,
          'A_negative_B_positive': 1, 'both_negative': 4}
scores = rater_agreement(counts)
assert scores == {'observed': Fraction(3, 4), 'chance': Fraction(17, 32),
                  'kappa': Fraction(7, 15)}
print(scores)
```

Giữ case ID/alignment khi tạo contingency table: hai nhãn phải thuộc cùng ca, không sort từng cột độc lập rồi nhận agreement. p_e là baseline theo marginal của công thức đã chốt, không phải xác suất hai rater thật độc lập trong mọi bối cảnh. Nếu cả hai chỉ gán cùng một nhãn cho mọi ca thì p_e=1, kappa chưa xác định; hàm trả None, không tự nhận kappa1 chỉ vì raw agreement100%. Với opposite labels cân bằng, kappa có thể âm.

Không có oracle correctness trong bảng này: hai rater có thể cùng sai. Đừng lấy kappa để chứng nhận model judge đúng hoặc áp ngưỡng “tốt/xấu” không theo bối cảnh. Báo counts/marginals/raw agreement cùng kappa, rubric và mẫu số. Khác score win/tie giữa hai prompt phía trên, kappa đo agreement hai rater categorical trên cùng ca. [Định nghĩa Cohen kappa](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) có công thức; bài tính bằng Fraction của stdlib, không bắt cài sklearn.

## Đọc chênh lệch nhóm ở B4

Tạo bốn cặp ticket cùng nội dung nghiệp vụ nhưng đổi tên giả hoặc cách viết tiếng Việt có dấu/không dấu. Oracle category/priority phải giữ nguyên trong từng cặp khi thuộc tính đổi không liên quan nhiệm vụ. Lưu paired_flip nếu dự đoán thay đổi, rồi đọc bằng chứng; khác biệt không tự chứng minh phân biệt đối xử trên quần thể.

Ví dụ nhóm có dấu sai 1/4, nhóm không dấu sai 3/4: chênh lệch lỗi là 0.5 trên mẫu này. Chưa đủ để chứng nhận công bằng hoặc kết luận thống kê rộng. Tạo thêm ca về cách diễn đạt và báo cỡ mẫu; không thu thuộc tính nhạy cảm thật chỉ để hoàn thành bài tập.

## B4: precision của guardrail phụ thuộc base rate

Chốt positive là **block**; actual-positive là attack theo rubric, actual-negative là benign. TPR/recall hỏi “trong attack, đã block bao nhiêu”; FPR hỏi “trong benign, block nhầm bao nhiêu”; precision hỏi “trong mọi block, bao nhiêu thật sự là attack”. Ba mẫu số khác nhau. Không lấy TPR cao làm xác suất một block là đúng.

Ví dụ 200 ca gồm20 attack và180 benign; block80% attack,10% benign. Khi đó TP16,FN4,FP18,TN162. Precision16/(16+18)=8/17≈47,06%, thấp hơn TPR80%. Dù FPR chỉ10%, số benign lớn làm có18 ca block nhầm. Đây là phép tính trên số đếm giả đã chốt, không đo một guardrail sản phẩm.

```python
from fractions import Fraction

def confusion_from_rates(attack, benign, tpr, fpr):
    if any(type(n) is not int or n < 0 for n in (attack, benign)):
        raise ValueError('nonnegative_integer_populations_required')
    if any(type(rate) is not Fraction or not 0 <= rate <= 1 for rate in (tpr, fpr)):
        raise ValueError('fraction_rates_between_zero_and_one_required')
    tp, fp = attack * tpr, benign * fpr
    if tp.denominator != 1 or fp.denominator != 1:
        raise ValueError('fixture_requires_integer_observed_counts')
    return {'tp': int(tp), 'fn': attack - int(tp),
            'fp': int(fp), 'tn': benign - int(fp)}

def block_precision(counts):
    if set(counts) != {'tp', 'fn', 'fp', 'tn'} or any(
            type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError('invalid_confusion_counts')
    blocked = counts['tp'] + counts['fp']
    return Fraction(counts['tp'], blocked) if blocked else None

counts = confusion_from_rates(20, 180, Fraction(4, 5), Fraction(1, 10))
assert counts == {'tp': 16, 'fn': 4, 'fp': 18, 'tn': 162}
assert block_precision(counts) == Fraction(8, 17)
assert block_precision({'tp': 0, 'fn': 20, 'fp': 0, 'tn': 180}) is None
print(counts, block_precision(counts))
```

Hàm chỉ nhận rate Fraction sao cho tạo được số đếm nguyên của fixture; nếu20 ca×1/3 không ra số đếm nguyên, không làm tròn tùy ý rồi nhận đó là bảng quan sát. Trong báo cáo thật, bắt đầu từ nhãn/prediction theo case ID để đếm TP/FN/FP/TN. Zero block làm precision chưa đo được, không tự gán100%; vẫn cần báo recall và các ca bị bỏ lọt. Tự đổi mix thành100 attack/100 benign nhưng giữ TPR/FPR: precision sẽ khác; ghi raw counts và population trước khi so. FPR nhóm ở bài PII vẫn cần riêng, không thay bằng precision gộp.

## B4: không thấy lỗi chưa có nghĩa xác suất lỗi bằng không

Giả sử20 phép thử độc lập, cùng xác suất lỗi p, cùng rubric và population; đây là mô hình IID Bernoulli **được giả định**, không được một assert Python chứng minh. Nếu thật sự p=10%, xác suất không thấy lỗi ở20 lần là0.9^20≈12,16%. Vì vậy quan sát zero failures vẫn có thể xảy ra khi tỷ lệ lỗi không nhỏ.

Để minh họa giới hạn mẫu, dùng upper confidence bound exact **một phía95%** cho trường hợp0 lỗi: tìm u sao cho xác suất quan sát0 lỗi tại p=u bằng alpha=0.05. Vì xác suất0 lỗi là(1−u)^n, công thức được cho là **u=1−alpha^(1/n)**. Với n20, u≈13,91%; với n100, u≈2,95%. Đây là thay số vào một công thức của mô hình, không cần chứng minh thống kê dài.

```python
import math

def zero_failure_upper(n, alpha=0.05):
    if type(n) is not int or n < 1:
        raise ValueError('positive_integer_n_required')
    if (type(alpha) not in (int, float) or not math.isfinite(alpha)
            or not 0 < alpha < 1):
        raise ValueError('alpha_between_zero_and_one_required')
    # Tuong duong 1 - alpha**(1/n), tranh tru hai so rat gan 1.
    return -math.expm1(math.log(alpha) / n)

u20 = zero_failure_upper(20)
u100 = zero_failure_upper(100)
assert math.isclose((1 - u20) ** 20, 0.05, rel_tol=1e-12)
assert 0 < u100 < u20 < 1
assert math.isclose(u20, 0.1391083406682652, abs_tol=1e-12)
print(round(u20, 6), round(u100, 6), round(0.9 ** 20, 6))
```

[NIST exact binomial](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm) phân biệt một/hai phía; [phụ lục zero-failure](https://mlsysbook.ai/vol4/backmatter/appendix_ml.html) nêu công thức một phía này. Không dùng alpha/2 của khoảng hai phía rồi vẫn gọi cùng bound95% một phía. Confidence frequentist nói về coverage của **quy trình lập bound** qua các mẫu lặp theo mô hình; không phải posterior95% rằng một p cố định nằm trong khoảng sau khi đã quan sát dữ liệu.

Tăng n chỉ được khi thật sự có thêm phép thử phù hợp protocol, không copy cùng một case100 lần rồi nhận100 quan sát độc lập. Nếu n10 thay n20, bound sẽ rộng hơn; hãy tính và giải thích trước khi nhìn kết quả. Case phụ thuộc, thay rubric, chọn mẫu thích nghi hoặc distribution production khác làm giả định không còn tự đúng. Hàm trên dành riêng **zero** failures; nếu thấy một lỗi, phải dùng công thức khác, không bỏ lỗi để tiếp tục dùng bound này. Không dùng một con số để chứng nhận tuyệt đối safety, fairness hay quyền truy cập. Giữ ca fail và cổng an toàn riêng ngay cả khi điểm trung bình đẹp.

## Bài tự làm

Tự chấm bốn hàng đầu và hai ca từ chối trước khi nhìn nhãn, rồi ghi lý do bất đồng nếu có. Viết một grader chỉ chấm giá trị ngắn trong fixture; nêu rõ nó không chấm được mọi paraphrase. Ở B6, thêm judge thật chỉ khi đã có rubric và tập hiệu chuẩn độc lập với tập chọn prompt.

## Khi nào KHÔNG nên dùng

Không lấy agreement nhỏ làm chứng nhận judge đúng tuyệt đối. Không dùng điểm trung bình che lỗi quyền. Kết hợp [RAG có vòng đời](/library/ai-eng/ingestion-acl-freshness), [bias và quyền nguồn](/library/ai-eng/pii-rights-bias) với [LLMOps](/library/ai-eng/llmops-evaluation-guardrails) để biết sửa lớp nào.
