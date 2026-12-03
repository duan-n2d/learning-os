---
title: Tính vector, chia chunk và gộp hạng bằng ví dụ nhỏ
summary: Theo dõi một câu hỏi hoàn tiền từ vector đồ chơi tới top-k và citation.
category: Thực hành
level: intermediate
minutes: 15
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
    na = sqrt(sum(x*x for x in a))
    nb = sqrt(sum(x*x for x in b))
    if not na or not nb:
        raise ValueError('zero_vector')
    return sum(x*y for x, y in zip(a, b)) / (na*nb)

assert abs(cosine([1, 0], [0.8, 0.6]) - 0.8) < 1e-9
```

Khi dùng vector thật, kiểm cùng số chiều và hợp đồng query/document trước phép so. Hàm minh họa chưa kiểm độ dài hai list; tự thêm kiểm này thay vì để zip cắt âm thầm. Dữ liệu nhỏ có thể quét chính xác; chỉ thêm ANN sau khi có số đo recall và latency.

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

## Từ top-k tới câu trả lời

Nếu câu cần cả mã lỗi và thời hạn, oracle relevant có thể gồm D1 và D3. Top hai có cả hai cho recall@2=2/2; nếu chỉ D1 thì hit vẫn bằng 1 nhưng recall đa nguồn chỉ 1/2. Mẫu số phải nói rõ theo chunk hay document. Sau generate, kiểm citation có thật, thuộc quyền và hỗ trợ từng khẳng định; có citation ID không đồng nghĩa bằng chứng đúng.

## Tự kiểm và khi không nên dùng

Tính lại khi bỏ D3 khỏi corpus, rồi đổi tenant. Hệ phải báo thiếu bằng chứng thay vì ghép đáp án từ D4. Không dùng vector đồ chơi để benchmark embedding; không dùng RRF để bỏ qua ACL. Đọc [vòng đời tài liệu](/library/ai-eng/ingestion-acl-freshness) trước thử cập nhật và xóa.
