---
title: "Cheatsheet vector search và RAG"
summary: "Tóm tắt embedding, độ đo, ANN index, chunking, hybrid search, reranking, đánh giá và các lỗi RAG thường gặp."
category: "Cheatsheet"
level: "intermediate"
minutes: 20
order: 4
concepts: [ai/embeddings, ai/vector-search, ai/rag]
tags: ["RAG", "embedding", "vector search", "cheatsheet"]
---

# Cheatsheet vector search và RAG

## RAG là gì

RAG tìm tài liệu phù hợp rồi đưa vào context để model trả lời, không bảo đảm retrieval luôn đúng. Xem [bài báo gốc](https://arxiv.org/abs/2005.11401). Dùng khi cần tri thức ngoài model và nguồn dẫn; tính toán bảng dùng SQL/tool.

```
câu hỏi → embed → retrieve → rerank → context → generate → kiểm bằng chứng
```

## Embedding

Embedding biểu diễn văn bản bằng vector. Query/document cần **không gian tương thích theo hợp đồng model**; có thể dùng encoder/nhánh khác nhau được thiết kế đi cùng. Cùng số chiều chưa đủ. Nếu đổi không gian làm index cũ mất tương thích, re-embed tài liệu và đánh giá trước chuyển. Tuân thủ input type, tiền tố, phép đo và giới hạn của model; thử trên dữ liệu tiếng Việt thực tế.

## Độ đo khoảng cách

| Độ đo | Ý nghĩa | Ghi chú |
|---|---|---|
| Cosine similarity | Cos của góc giữa hai vector khác zero | Phổ biến nhất cho văn bản |
| Dot product | Tích vô hướng | Với vector đã chuẩn hoá cho thứ hạng giống cosine |
| Euclidean (L2) | Khoảng cách thẳng | Ít dùng hơn cho văn bản |

Dùng đúng độ đo mà mô hình embedding được huấn luyện cho.

## ANN index

Tìm chính xác (brute force) quét mọi vector, chậm khi dữ liệu lớn. **ANN** (approximate nearest neighbor) đánh đổi một chút độ chính xác lấy tốc độ.

- **HNSW**: đồ thị nhiều tầng, recall cao, nhanh, tốn RAM. Tham số điển hình: `M`, `ef_construction`, `ef_search`.
- **IVF** (inverted file): chia vector thành các cụm, chỉ quét vài cụm gần nhất (`nprobe`); tiết kiệm hơn, cần bước huấn luyện cụm.
- **Quantization** (PQ, scalar, binary): nén vector để giảm bộ nhớ, đổi lại độ chính xác.
- Với vài chục nghìn đến vài trăm nghìn vector, thường brute force hoặc HNSW đơn giản là đủ. Đo recall của ANN so với brute force trên dữ liệu của bạn.

## Chọn vector store

- **pgvector** ([github.com/pgvector/pgvector](https://github.com/pgvector/pgvector)): extension cho Postgres; tiện khi đã có Postgres, lọc bằng SQL, giao dịch. Hợp với quy mô vừa.
- **Vector DB chuyên dụng** (Qdrant, Weaviate, Milvus, Pinecone...): lọc metadata, mở rộng và vận hành chuyên biệt; thêm một hệ thống để quản lý.
- **Search engine có vector** (Elasticsearch/OpenSearch): hợp khi đã có sẵn và cần hybrid.
- Cân nhắc: quy mô, lọc theo metadata/quyền, hybrid, chi phí vận hành, managed hay tự host. Đừng chọn theo quảng cáo; benchmark trên dữ liệu của bạn.

## Chunking

Chia theo cấu trúc, giữ nguồn và version. So cấu hình bằng eval trước khi chọn kích thước; xem [ingest và freshness](/library/ai-eng/ingestion-acl-freshness).

## Hybrid search và reranking

- **Dense** (vector) tốt cho nghĩa, kém với mã, tên riêng, số hiệu. **Sparse/BM25** (từ khoá) tốt với từ chính xác. **Hybrid** kết hợp cả hai, thường qua RRF (reciprocal rank fusion) hoặc cộng điểm có trọng số.
- **Reranker** (cross-encoder hoặc LLM): lấy top 20 đến 100 từ bước đầu rồi chấm lại, giữ top 3 đến 10. Cải thiện độ chính xác, thêm độ trễ và chi phí.
- **Lọc metadata** (ngôn ngữ, loại tài liệu, quyền) trước hoặc trong truy vấn vector.
- **Query rewriting**: viết lại câu hỏi mơ hồ, tách câu hỏi phức hợp, thêm ngữ cảnh hội thoại.

## Ghép prompt cho phần sinh

- Đặt chỉ dẫn rõ: chỉ trả lời dựa trên context; nếu không đủ thông tin thì nói không biết.
- Gắn nhãn từng đoạn với ID để mô hình trích dẫn; sau đó **kiểm tra citation** có thật trong context.
- Chú ý thứ tự và độ dài: nội dung quan trọng ở giữa một context rất dài có thể bị bỏ sót.
- Tài liệu lấy về là **dữ liệu không đáng tin**: có thể chứa chỉ dẫn độc hại (prompt injection gián tiếp).

## Đánh giá

| Tầng | Metric |
|---|---|
| Retrieval | recall@k, MRR, nDCG, hit rate |
| Generation | faithfulness (bám context), answer relevance, correctness so với đáp án chuẩn |
| End to end | độ đúng trên golden set, tỷ lệ từ chối đúng, độ trễ, chi phí |

Công cụ tham khảo: [Ragas](https://docs.ragas.io/en/stable/). Chi tiết quy trình xem [LLMOps](/library/ai-eng/llmops-evaluation-guardrails). Công thức và ví dụ graded nDCG nằm ở [bài retrieval](/library/ai-eng/retrieval-worked-example); bảng tên metric không thay phần chuẩn bị đó.

## P95 gộp phải giữ population request

Benchmark thường chia batch có số request khác nhau. Không lấy trung bình p95 từng batch để nhận p95 toàn lượt. Chốt phương pháp trước: trong ví dụ **nearest-rank**, sort N latency tăng dần, lấy vị trí `ceil(p*N/100)` với p từ 1 tới 100, vị trí bắt đầu từ 1. Đây là quy ước của bài; [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html) có nhiều phương pháp và mặc định linear, không mặc định nearest-rank.

Fixture nhỏ: batch chậm có 2 request 80 ms, batch nhanh có 18 request 2 ms. Gộp N=20, p90 có rank18 nên bằng2 ms; p95 rank19 bằng80 ms. Trung bình hai p90 batch là41 ms, trung bình có trọng số là9.8 ms; cả hai không phải p90 gộp. Dùng p90 để nhìn ranh giới rồi tự tính p95, tránh chỉ học thuộc một đáp án của một percentile.

```python
from math import isfinite

def nearest_rank_latency(values, percentile):
    if not values or type(percentile) is not int or not 1 <= percentile <= 100:
        raise ValueError('nonempty_values_and_integer_percentile_required')
    if any(type(v) not in (int, float) or not isfinite(v) or v < 0
           for v in values):
        raise ValueError('finite_nonnegative_latency_required')
    rank = (percentile * len(values) + 99) // 100
    return {'rank': rank, 'latency_ms': sorted(values)[rank - 1]}

slow, fast = [80] * 2, [2] * 18
pooled = slow + fast
assert nearest_rank_latency(pooled, 90) == {'rank': 18, 'latency_ms': 2}
assert nearest_rank_latency(pooled, 95) == {'rank': 19, 'latency_ms': 80}
assert nearest_rank_latency(list(reversed(pooled)), 95)['latency_ms'] == 80
print(nearest_rank_latency(pooled, 95))
```

Mẫu số ở đây là từng request, không phải từng batch. Nếu chỉ còn p95 và count mỗi batch, nói chung không đủ để khôi phục phân phối và p95 gộp chính xác; cần raw observation hoặc cấu trúc phân phối có quy ước/độ sai số được kiểm. Ví dụ còn giữ toàn observation nên tính exact được, chưa triển khai histogram hay quantile sketch.

Không xóa timeout/error trước khi tính rồi nhận báo cáo toàn request: ghi policy cho observation bị censored, error rate, count và khoảng thời gian đo riêng. Các số này giả lập hoàn toàn, không benchmark vector store. P95 thấp trên mẫu nhỏ không đảm bảo tail/SLO production; báo max và slice chậm, workload, concurrency, warm/cold cache cùng cỡ mẫu. Đọc phần này trước mốc dữ liệu/benchmark RAG ở B3, không chờ B6 mới học cách gộp.

Tự kiểm: thêm một request 80 ms, đổi percentile thành100, dùng input rỗng/âm/NaN. Dự đoán rank và kết quả trước khi chạy; input lỗi phải bị từ chối theo contract. Dành thêm15–25 phút chạy và giải thích các ca đổi input, ngoài20 phút đọc bài.

## Lỗi thường gặp và cách xử lý

Tách lỗi parser, retrieval và generation; kiểm ACL và dữ liệu cũ trước thay model. Xem [bài thực hành RAG](/library/ai-eng/project-b3) và các bài learn rag-evaluation, rag-failure-modes.

## Khi nào cần hơn RAG cơ bản

[Graph/Cypher](/library/ai-eng/graph-decision) là tùy chọn; Text-to-SQL có kiểm soát là phần bắt buộc B4.

## Thực hành có lời giải

Đọc [vector, chunk và RRF có số cụ thể](/library/ai-eng/retrieval-worked-example) rồi lưu đầu vào, kết quả và giới hạn của bài làm riêng.

## Khi nào KHÔNG nên dùng

Không chọn vector DB chuyên dụng chỉ vì tên công nghệ. Đo baseline local trước; tham số và giới hạn sản phẩm phải được kiểm theo phiên bản đang dùng, không coi số liệu trong ví dụ là hằng số.
