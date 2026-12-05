---
title: Tính vector, chia chunk và gộp hạng bằng ví dụ nhỏ
summary: Theo dõi một câu hỏi hoàn tiền từ vector đồ chơi tới top-k và citation.
category: Thực hành
level: intermediate
minutes: 65
order: 35
concepts:
- ai/embeddings
- ai/vector-search
- ai/rag
tags:
- b3
- worked-example
---

# Một lần retrieve có thể giải thích

Chia thành ba lượt đọc khoảng 20–25 phút: vector/encoder và chunk; gộp hạng và metric; chọn bằng chứng dưới budget. Sau mỗi lượt, chạy block độc lập rồi tự đổi một input để dự đoán kết quả trước khi chạy. Thời gian đọc không gồm 45–75 phút thực hành thay fixture và viết báo cáo; không cố hoàn thành cả bài trong một lesson 25 phút.

Người dùng hỏi “đơn ERR_4021 được hoàn tiền trong mấy ngày?”. Kho có D1: quy định hoàn tiền trong 7 ngày; D2: hướng dẫn đăng nhập; D3: ERR_4021 là lỗi thanh toán, áp quy định hoàn tiền; D4: chính sách của tenant khác. D4 phải bị loại theo quyền trước khi đưa vào prompt, dù score cao nhất. Metadata quyền do backend cung cấp, không lấy từ chữ public trong tài liệu.

## Vector đồ chơi để tính tay

Đặt query q=(1,0), D1=(0.8,0.6), D2=(0,1), D3=(0.6,0.8). Đây là số tự chọn để học phép tính, không phải embedding đã đo. Các vector đều có norm 1, nên dot product bằng cosine: D1 được 0.8, D2 được 0, D3 được 0.6. Hạng dense là D1, D3, D2. Không diễn giải 0.8 là xác suất D1 đúng 80%.

```python
from math import fsum, hypot, isfinite

def cosine(a, b):
    if len(a) != len(b):
        raise ValueError('dimension_mismatch')
    def unit(vector):
        if not vector:
            raise ValueError('empty_vector')
        if any(type(x) not in (int, float) for x in vector):
            raise ValueError('numeric_coordinates_required')
        try:
            values = [float(x) for x in vector]
        except OverflowError:
            raise ValueError('coordinate_out_of_float_range') from None
        if any(not isfinite(x) for x in values):
            raise ValueError('non_finite_vector')
        scale = max(abs(x) for x in values)
        if scale == 0:
            raise ValueError('zero_vector')
        scaled = [x / scale for x in values]
        norm = hypot(*scaled)
        return [x / norm for x in scaled]
    ua, ub = unit(a), unit(b)
    return fsum(x*y for x, y in zip(ua, ub))

assert abs(cosine([1, 0], [0.8, 0.6]) - 0.8) < 1e-9
assert cosine([1, 0], [0, 1]) == 0
assert cosine([1, 0], [-1, 0]) == -1
for bad, reason in [([float('nan'), 1], 'non_finite_vector'),
                    ([float('inf'), 0], 'non_finite_vector'),
                    ([0, 0], 'zero_vector')]:
    try:
        cosine([1, 0], bad)
    except ValueError as error:
        assert str(error) == reason
    else:
        raise AssertionError('invalid vector accepted')
```

Hàm kiểm độ dài trước khi zip để không cắt âm thầm. Vector vuông góc có score 0 hợp lệ, vector ngược hướng có score âm hợp lệ; khác với zero vector không có góc xác định và NaN/infinity không hữu hạn. [math.isfinite](https://docs.python.org/3/library/math.html#math.isfinite) phân biệt ca không hữu hạn, không phán relevance. Ghi lỗi input theo contract, không đổi NaN thành score 1 hoặc thêm epsilon để âm thầm nhận vector zero.

Chia tọa độ cho độ lớn lớn nhất trước khi tính norm giúp tránh bình phương số rất lớn thành infinity hoặc số rất nhỏ thành zero. Ví dụ này chuyển số sang Python float, từ chối bool/text và integer vượt miền chuyển đổi; vẫn không phải validator cho mọi dtype/shape của thư viện bên ngoài. Khi dùng vector thật, còn phải kiểm hợp đồng query/document trước phép so. Dữ liệu nhỏ có thể quét chính xác; chỉ thêm ANN sau khi có số đo recall và latency. Không từ phép tính này nhận model embedding hoặc ANN thật đạt quality nào.

## Encoder cần đúng vai trò, không chỉ đúng số chiều

Giả sử encoder E của bài có hợp đồng: văn bản tài liệu gửi với `input_type='document'`, câu hỏi gửi với `input_type='query'`. Tên role này thuộc hợp đồng giả định, không phải mọi encoder đều có tham số như vậy. Một SDK khác có thể dùng prefix hoặc hai nhánh được thiết kế đi cùng. Adapter phải giữ đúng cấu hình theo tài liệu model; không suy từ tên hàm hoặc số chiều.

Đoạn độc lập dưới là spy local: nó ghi request mà adapter gửi, không sinh embedding thật. Hai vector trả về chỉ giúp luồng kiểm chạy được; không đo relevance hay chứng minh role sai chắc chắn làm chất lượng giảm ở mọi model.

```python
class EncoderSpy:
    def __init__(self):
        self.calls = []

    def embed(self, texts, *, input_type):
        if input_type not in {'query', 'document'}:
            raise ValueError('unknown_encoder_role')
        self.calls.append({'texts': list(texts), 'input_type': input_type})
        return [[1.0, 0.0] for _ in texts]  # Vector gia, khong phai encoder.

def embed_documents(encoder, texts):
    return encoder.embed(texts, input_type='document')

def embed_question(encoder, question):
    return encoder.embed([question], input_type='query')[0]

encoder = EncoderSpy()
docs = embed_documents(encoder, ['Hoan tien trong 7 ngay.'])
query = embed_question(encoder, 'Don nay duoc hoan tien khi nao?')
assert len(docs[0]) == len(query) == 2
assert [call['input_type'] for call in encoder.calls] == ['document', 'query']
print([call['input_type'] for call in encoder.calls])
```

Nếu adapter query cũ gửi nhầm document, sửa request query rồi kiểm trace và eval. Khi index tài liệu vẫn đúng hợp đồng E và không có thay đổi model/config phía document, chưa có căn cứ bắt buộc re-embed toàn bộ chỉ vì sửa role query. Nếu đổi encoder, tiền xử lý, version hoặc hợp đồng document thì phải đánh giá lại index và kế hoạch chuyển phiên bản tương ứng. Ghi provenance gồm model/version, role, preprocessing, metric và dimension; không log nguyên tài liệu thật nhạy cảm như spy đang dùng dữ liệu giả.

## Tại sao chunk boundary quan trọng

D3 đầy đủ nói “ERR_4021 là lỗi thanh toán. Đơn lỗi này được hoàn tiền trong 7 ngày.” Cách A cắt giữa hai câu và bỏ tiêu đề khiến đoạn có mã không còn thời hạn. Cách B giữ cả mục với tiêu đề “Lỗi thanh toán” cho phép lấy một chunk đủ bằng chứng. Viết hai output chunk ra JSON, giữ doc_id, chunk_id, version và text để tự nhìn thấy khác biệt.

Không luôn giữ cả bảng/code vượt giới hạn model. Nếu khối lớn, chia theo hàng/nhóm logic và lặp header cần thiết. Overlap giúp biên câu nhưng không tự sửa mọi mất ngữ cảnh; đo trên câu hỏi chạm biên. Không lấy cùng nội dung lặp làm nhiều nguồn độc lập để tăng điểm.

## Gộp dense với keyword

Giả sử keyword xếp D3, D2, D1 vì mã lỗi khớp chính xác. Đây là bảng hạng giả lập, không phải đo BM25. RRF dùng hằng số c=60 và cộng 1/(c+rank) của hai danh sách:

| Doc | Hạng dense | Hạng keyword | Điểm RRF |
| --- | --- | --- | --- |
| D1 | 1 | 3 | 1/61 + 1/63 ≈0.03227 |
| D3 | 2 | 1 | 1/62 + 1/61 ≈0.03252 |
| D2 | 3 | 2 | 1/63 + 1/62 ≈0.03200 |

D3 lên đầu vì cả nghĩa và mã đều có ích. c không phải top-k; chốt trước khi thử. Reranker có thể chấm lại tập ứng viên nhưng không cứu được D3 nếu cả hai retrieval đều bỏ sót nó. Chỉ thêm bước này khi lợi ích đo được bù thời gian.

Có thể kiểm bảng bằng phân số chính xác thay vì tranh luận chênh lệch làm tròn. Ví dụ dùng [Fraction trong Python](https://docs.python.org/3/library/fractions.html), không cần NumPy hoặc dịch vụ ngoài. Mỗi danh sách phải có ID duy nhất; cùng một tài liệu có mặt ở hai retriever được cộng hai đóng góp, nhưng lặp cùng ID trong một danh sách không được coi là hai bằng chứng.

```python
from fractions import Fraction

def rrf(rankings, c):
    if c < 0:
        raise ValueError('negative_c')
    scores = {}
    for ranking in rankings:
        if len(ranking) != len(set(ranking)):
            raise ValueError('duplicate_rank_id')
        for rank, doc_id in enumerate(ranking, 1):
            scores[doc_id] = scores.get(doc_id, Fraction(0)) + Fraction(1, c + rank)
    return scores

scores = rrf([['D1', 'D3', 'D2'], ['D3', 'D2', 'D1']], c=60)
assert scores['D1'] == Fraction(1, 61) + Fraction(1, 63)
assert scores['D3'] == Fraction(1, 62) + Fraction(1, 61)
assert scores['D2'] == Fraction(1, 63) + Fraction(1, 62)
assert sorted(scores, key=scores.get, reverse=True) == ['D3', 'D1', 'D2']
print({key: round(float(value), 5) for key, value in scores.items()})
```

Tài liệu không có trong một danh sách nhận đóng góp 0 từ danh sách đó. Nếu hai tổng bằng nhau, phải có quy tắc xử lý tie ổn định khi cần thứ tự cố định; ví dụ trên không có tie nên chưa kiểm chính sách đó. Đổi c để luyện tính không thay nghĩa rank bắt đầu từ 1. Điểm RRF là điểm gộp hạng, không phải xác suất đúng hoặc ngưỡng cấp quyền.

## Từ top-k tới câu trả lời

Nếu câu cần cả mã lỗi và thời hạn, oracle relevant có thể gồm D1 và D3. Top hai có cả hai cho recall@2=2/2; nếu chỉ D1 thì hit vẫn bằng 1 nhưng recall đa nguồn chỉ 1/2. Mẫu số phải nói rõ theo chunk hay document. Sau generate, kiểm citation có thật, thuộc quyền và hỗ trợ từng khẳng định; có citation ID không đồng nghĩa bằng chứng đúng.

## Hai oracle: láng giềng exact và nguồn relevant

Khi kiểm ANN, exact search trên cùng snapshot, metric và tập ứng viên được phép đọc là oracle của bài toán láng giềng. Khi kiểm câu hỏi nghiệp vụ, nhãn relevant là oracle về nguồn cần để trả lời. Hai tập không bắt buộc trùng nhau: embedding/metric có thể xếp nguồn không relevant rất gần. ANN bám exact tốt cũng chưa chứng minh RAG trả lời đúng; ANN bám exact kém nhưng tình cờ lấy đủ nguồn relevant ở một ca cũng chưa chứng minh ANN tốt hơn nói chung.

Ví dụ đã cố định k=4, bốn kết quả unique mỗi danh sách, không có tie ở biên và đủ ứng viên. Exact top4 là D1–D4, ANN là D1,D3,D5,D6, nguồn relevant là D5,D6. Neighbor recall là số ID chung với exact chia 4; relevance recall là số nguồn relevant đã tìm thấy chia tổng số nguồn relevant. Đây là ID/nhãn giả lập, chưa chạy chỉ mục ANN thật.

```python
exact = {'D1', 'D2', 'D3', 'D4'}
ann = {'D1', 'D3', 'D5', 'D6'}
relevant = {'D5', 'D6'}
assert len(exact) == len(ann) == 4
neighbor_recall = len(exact & ann) / 4
relevance_recall = len(relevant & ann) / len(relevant)
assert neighbor_recall == 0.5
assert relevance_recall == 1.0
print(neighbor_recall, relevance_recall)
```

Nếu k vượt số ứng viên, có tie hoặc có lọc quyền khác nhau giữa hai lượt, phải chốt lại phép đo trước khi báo số; không âm thầm giữ mẫu số 4 như ví dụ. Với kho có nhiều chunk của một document, chọn đơn vị đánh giá rồi khử trùng theo đơn vị ấy để không tăng điểm bằng nội dung lặp. Các query không có nguồn relevant được chấm ở suite từ chối riêng, không tự chia cho 0 hoặc lẫn với tập câu có đáp án.

## MRR phải giữ ca không hit trong mẫu số

Reciprocal rank thưởng vị trí nguồn relevant đầu tiên: vị trí 1 được 1, vị trí 3 được 1/3. Trong bài này chỉ nhìn top-k; không hit trong cutoff thì nhận 0. MRR@k là trung bình reciprocal rank trên toàn bộ query có nguồn relevant đã chốt, gồm cả query mà hệ không tìm được hit. Bỏ các ca đó làm điểm thành một metric có điều kiện khác.

```python
from fractions import Fraction

def reciprocal_rank_at_k(ranking, relevant, k):
    if k <= 0 or not relevant:
        raise ValueError('invalid_metric_scope')
    if len(ranking) != len(set(ranking)):
        raise ValueError('duplicate_rank_id')
    for rank, doc_id in enumerate(ranking[:k], 1):
        if doc_id in relevant:
            return Fraction(1, rank)
    return Fraction(0)

cases = [(['R1', 'X'], {'R1'}),
         (['X', 'Y', 'R2'], {'R2'}),
         (['X', 'Y', 'Z'], {'R3'})]
rr = [reciprocal_rank_at_k(ranking, gold, 3) for ranking, gold in cases]
assert rr == [Fraction(1), Fraction(1, 3), Fraction(0)]
mrr = sum(rr, Fraction(0)) / len(cases)
assert mrr == Fraction(4, 9)
assert sum(score > 0 for score in rr) / len(cases) == 2 / 3
print(float(mrr))  # Khoang 0.444; hit rate la 2/3, khong phai MRR.
```

Tự kiểm: đổi cutoff thành 2 thì ca thứ hai không còn hit, MRR@2 thành 1/3; không giữ điểm 1/3 cho một nguồn nằm ngoài top2. Với tập query rỗng, dừng báo không có mẫu để đánh giá thay vì chia cho 0. MRR chỉ nhìn hit đầu, không phản ánh đã tìm đủ nhiều nguồn; vì vậy báo cùng relevance recall và lỗi citation/generation theo mục tiêu ứng dụng.

## nDCG giữ mức độ relevant và vị trí

MRR chỉ nhìn relevant đầu tiên. Nếu cả ba đoạn đều relevant nhưng một đoạn trực tiếp trả lời đầy đủ hơn, hoán vị chúng có thể giữ MRR=1 trong khi chất lượng thứ tự thay đổi. Chốt rubric grade trước khi chạy: H=3 hỗ trợ đầy đủ, M=2 hỗ trợ một phần quan trọng, L=1 liên quan nhưng thiếu chi tiết. Đây là nhãn giả định đã được người soạn xác minh, không phải score mà model tự cấp là ground truth.

Bài dùng gain bằng `2**grade-1`: H/M/L nhận 7/3/1. Ở vị trí i bắt đầu từ 1, chia gain cho `log2(i+1)`. DCG@k cộng các gain đã discount trong k vị trí; IDCG@k xếp toàn tập nhãn theo grade giảm dần rồi tính cùng cutoff. nDCG là DCG/IDCG. H ở vị trí đầu được 7, ở vị trí ba chỉ được 7/2; vì vậy mất nguồn quan trọng ở đầu danh sách bị phản ánh dù vẫn có first hit.

```python
from math import fsum, log2

def ndcg_at_k(grades, ranking, k):
    if type(k) is not int or k < 1:
        raise ValueError('positive_integer_cutoff_required')
    if any(type(g) is not int or g < 0 for g in grades.values()):
        raise ValueError('nonnegative_integer_grades_required')
    if len(ranking) != len(set(ranking)):
        raise ValueError('duplicate_rank_id')
    if any(doc not in grades for doc in ranking):
        raise ValueError('unknown_rank_id')
    def dcg(values):
        return fsum((2**g - 1) / log2(i + 2)
                    for i, g in enumerate(values[:k]))
    actual = dcg([grades[doc] for doc in ranking])
    ideal = dcg(sorted(grades.values(), reverse=True))
    return actual / ideal if ideal else None

grades = {'H': 3, 'M': 2, 'L': 1}
a = ndcg_at_k(grades, ['M', 'L', 'H'], 3)
b = ndcg_at_k(grades, ['H', 'M', 'L'], 3)
assert 0 < a < b == 1
assert ndcg_at_k({'Z': 0}, ['Z'], 1) is None
assert ndcg_at_k(grades, [], 3) == 0
print(round(a, 6), b)
```

Tính tay A: tử số là `3 + 1/log2(3) + 7/2`; ideal là `7 + 3/log2(3) + 1/2`. Cả A/B có first hit ở vị trí 1, nhưng chỉ B xếp đúng ideal. Đổi cutoff thành 1: A chỉ nhận gain 3 so với ideal 7, không được giữ đóng góp H ở vị trí ba. Không tự tính ideal từ riêng những nguồn retriever tình cờ trả về; như vậy có thể che nguồn tốt đã bị bỏ sót.

Policy ở đây trả None khi IDCG=0 và báo riêng số query không có relevant; không bỏ những query đó khỏi mẫu số mà không nói rõ. Danh sách input đã có thứ tự; nếu retrieval score tie, chốt cách sắp ổn định trước, chẳng hạn theo ID, và báo policy vì metric có thể đổi. Không mặc định thư viện nào cũng dùng gain này: [sklearn nDCG](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html) nhận true-score được cung cấp; muốn cùng contract phải chuẩn bị gain tương ứng. Bài dùng stdlib, không cần cài sklearn. Grade/metric không chứng minh câu trả lời cuối đúng hoặc judge không bias.

## Chọn bằng chứng theo coverage trong ngân sách

Sau retrieval và kiểm quyền, người dùng cần biết cả giá và hoàn tiền. Có ba chunk đã được oracle xác nhận đúng: A giá, cost 5; B hoàn tiền, cost 3; C giá, cost 3. A có score cao nhất, nhưng budget 6 dành riêng cho chunk. Greedy giữ A xong chỉ còn 1, không đủ B; B+C tốn 6 và phủ hai claim. Một chunk tốt nhất đơn lẻ chưa phải tập bằng chứng tốt nhất cho câu hỏi nhiều ý.

Trong fixture, mỗi cost là đơn vị token giả định **đã gồm** marker/separator. Budget đã trừ system prompt, câu hỏi, phần output dự phòng và overhead khác; không trừ lại hoặc quên phần đó khi chuyển sang tokenizer thật. Mục tiêu duy nhất là tối đa số claim khác nhau được hỗ trợ; chưa thêm mục tiêu cost nhỏ nhất hoặc score tổng lớn nhất.

```python
from itertools import combinations

def pack_by_coverage(chunks, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError('nonnegative_integer_budget_required')
    if len(chunks) > 12:
        raise ValueError('toy_example_too_large')
    if len({c['id'] for c in chunks}) != len(chunks):
        raise ValueError('duplicate_chunk_id')
    if any(type(c['cost']) is not int or c['cost'] <= 0 for c in chunks):
        raise ValueError('positive_integer_cost_required')
    candidates = []
    for size in range(len(chunks) + 1):
        for group in combinations(chunks, size):
            cost = sum(c['cost'] for c in group)
            if cost > budget:
                continue
            claims = sorted(set().union(*(set(c['claims']) for c in group)))
            candidates.append({'ids': [c['id'] for c in group],
                               'cost': cost, 'claims': claims})
    coverage = max(len(row['claims']) for row in candidates)
    return [row for row in candidates if len(row['claims']) == coverage]

chunks = [{'id': 'A', 'cost': 5, 'claims': ['price']},
          {'id': 'B', 'cost': 3, 'claims': ['refund']},
          {'id': 'C', 'cost': 3, 'claims': ['price']}]
best = pack_by_coverage(chunks, 6)
assert best == [{'ids': ['B', 'C'], 'cost': 6,
                 'claims': ['price', 'refund']}]
assert pack_by_coverage(chunks, 0) == [{'ids': [], 'cost': 0, 'claims': []}]
print(best)
```

Ba chunk có tám subset kể cả tập rỗng; liệt kê bằng tay để kiểm nghiệm duy nhất B+C tại budget 6. Đổi budget thành 8 thì A+B và B+C cùng phủ hai claim: hàm trả cả hai, không tự coi tập tốn ít hơn là yêu cầu đề. Chốt tie-break nếu ứng dụng cần đúng một output. Lặp claim price trong một chunk không tăng coverage; hai nguồn sao chép nhau cũng không thành bằng chứng độc lập.

Duyệt subset tăng theo `2**N`, chỉ dùng để học và làm oracle trên tập nhỏ, không mang thẳng lên corpus lớn. Trước packing, backend phải kiểm quyền và nguồn đúng; metadata claim trong fixture là nhãn đã kiểm, không phải quyền do LLM tự khai. Nếu không có tập nào đủ bằng chứng trong budget, báo thiếu hoặc tách tác vụ theo policy, không tự tạo claim mới cho đủ coverage. Khi dùng tokenizer thật, đo lại cost toàn prompt và kiểm truncation/citation sau generate. Xem [ingestion, ACL và freshness](/library/ai-eng/ingestion-acl-freshness); metric coverage không thay cổng an toàn.

## Tự kiểm và khi không nên dùng

Tính lại khi bỏ D3 khỏi corpus, rồi đổi tenant. Hệ phải báo thiếu bằng chứng thay vì ghép đáp án từ D4. Không dùng vector đồ chơi để benchmark embedding; không dùng RRF để bỏ qua ACL. Đọc [vòng đời tài liệu](/library/ai-eng/ingestion-acl-freshness) trước thử cập nhật và xóa.
