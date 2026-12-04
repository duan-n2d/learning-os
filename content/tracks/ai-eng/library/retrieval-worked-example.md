---
title: Tính vector, chia chunk và gộp hạng bằng ví dụ nhỏ
summary: Theo dõi một câu hỏi hoàn tiền từ vector đồ chơi tới top-k và citation.
category: Thực hành
level: intermediate
minutes: 30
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

Người dùng hỏi “đơn ERR_4021 được hoàn tiền trong mấy ngày?”. Kho có D1: quy định hoàn tiền trong 7 ngày; D2: hướng dẫn đăng nhập; D3: ERR_4021 là lỗi thanh toán, áp quy định hoàn tiền; D4: chính sách của tenant khác. D4 phải bị loại theo quyền trước khi đưa vào prompt, dù score cao nhất. Metadata quyền do backend cung cấp, không lấy từ chữ public trong tài liệu.

## Vector đồ chơi để tính tay

Đặt query q=(1,0), D1=(0.8,0.6), D2=(0,1), D3=(0.6,0.8). Đây là số tự chọn để học phép tính, không phải embedding đã đo. Các vector đều có norm 1, nên dot product bằng cosine: D1 được 0.8, D2 được 0, D3 được 0.6. Hạng dense là D1, D3, D2. Không diễn giải 0.8 là xác suất D1 đúng 80%.

```python
from math import sqrt

def cosine(a, b):
    if len(a) != len(b):
        raise ValueError('dimension_mismatch')
    na = sqrt(sum(x*x for x in a))
    nb = sqrt(sum(x*x for x in b))
    if not na or not nb:
        raise ValueError('zero_vector')
    return sum(x*y for x, y in zip(a, b)) / (na*nb)

assert abs(cosine([1, 0], [0.8, 0.6]) - 0.8) < 1e-9
```

Hàm kiểm độ dài trước khi zip để không cắt âm thầm; đây vẫn là ví dụ tối thiểu, chưa kiểm mọi input/vector không hữu hạn. Khi dùng vector thật, còn phải kiểm hợp đồng query/document trước phép so. Dữ liệu nhỏ có thể quét chính xác; chỉ thêm ANN sau khi có số đo recall và latency.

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

## Tự kiểm và khi không nên dùng

Tính lại khi bỏ D3 khỏi corpus, rồi đổi tenant. Hệ phải báo thiếu bằng chứng thay vì ghép đáp án từ D4. Không dùng vector đồ chơi để benchmark embedding; không dùng RRF để bỏ qua ACL. Đọc [vòng đời tài liệu](/library/ai-eng/ingestion-acl-freshness) trước thử cập nhật và xóa.
