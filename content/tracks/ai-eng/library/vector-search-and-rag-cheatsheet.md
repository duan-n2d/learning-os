---
title: "Cheatsheet vector search và RAG"
summary: "Tóm tắt embedding, độ đo, ANN index, chunking, hybrid search, reranking, đánh giá và các lỗi RAG thường gặp."
category: "Cheatsheet"
level: "intermediate"
minutes: 8
order: 4
concepts: [ai/embeddings, ai/vector-search, ai/rag]
tags: ["RAG", "embedding", "vector search", "cheatsheet"]
---

# Cheatsheet vector search và RAG

## RAG là gì

**Retrieval-Augmented Generation**: tìm tài liệu liên quan tới câu hỏi, đưa vào prompt, để mô hình trả lời dựa trên đó. Thuật ngữ đến từ bài báo của Lewis và cộng sự ([arXiv 2005.11401](https://arxiv.org/abs/2005.11401)). Dùng khi cần tri thức riêng/mới, cần trích dẫn nguồn, và dữ liệu thay đổi thường xuyên. Không thay thế cho: tính toán chính xác trên dữ liệu có cấu trúc (dùng SQL/tool), hay dạy mô hình một phong cách (prompt hoặc fine-tuning).

```
câu hỏi → (viết lại) → embed → tìm top-k → (rerank) → ghép prompt → LLM → câu trả lời + nguồn
```

## Embedding

- Embedding biến văn bản thành vector số; văn bản gần nghĩa có vector gần nhau.
- Truy vấn và tài liệu phải dùng **cùng một mô hình embedding**. Đổi mô hình = embed lại tất cả.
- Số chiều, độ dài đầu vào tối đa và ngôn ngữ hỗ trợ khác nhau theo mô hình; kiểm tra tài liệu của mô hình và thử trên **dữ liệu tiếng Việt của bạn** nếu nội dung là tiếng Việt.
- Một số mô hình yêu cầu tiền tố khác nhau cho truy vấn và tài liệu; đọc hướng dẫn của mô hình.

## Độ đo khoảng cách

| Độ đo | Ý nghĩa | Ghi chú |
|---|---|---|
| Cosine similarity | Góc giữa hai vector | Phổ biến nhất cho văn bản |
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

| Cách | Ưu | Nhược |
|---|---|---|
| Kích thước cố định + overlap | Đơn giản | Cắt ngang ý |
| Theo cấu trúc (heading, đoạn, bảng) | Giữ ngữ cảnh | Cần parse tốt |
| Theo ngữ nghĩa | Ranh giới tự nhiên | Tốn thêm tính toán |
| Parent-child (tìm chunk nhỏ, đưa đoạn cha) | Tìm chính xác, ngữ cảnh rộng | Phức tạp hơn |

Chunk quá nhỏ mất ngữ cảnh; quá lớn pha loãng tín hiệu và tốn token. Thử vài cấu hình và đo trên golden set; không có kích thước "đúng" chung. Gắn tiêu đề tài liệu/mục vào chunk giúp rất nhiều. Anthropic mô tả **contextual retrieval**: thêm ngữ cảnh ngắn của tài liệu vào mỗi chunk trước khi embed và lập chỉ mục ([bài viết](https://www.anthropic.com/news/contextual-retrieval)).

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

Công cụ tham khảo: [Ragas](https://docs.ragas.io/en/stable/). Chi tiết quy trình xem [LLMOps](/library/ai-eng/llmops-evaluation-guardrails).

## Lỗi thường gặp và cách xử lý

| Triệu chứng | Nguyên nhân hay gặp | Hướng xử lý |
|---|---|---|
| Không tìm thấy dù tài liệu có | Parse/chunk kém, mô hình embedding yếu với tiếng Việt, câu hỏi mơ hồ | Kiểm tra chunk bằng mắt, hybrid, query rewriting, thử mô hình khác |
| Tìm đúng nhưng trả lời sai | Prompt, context nhiễu, mô hình nhỏ | Rerank, giảm k, chỉ dẫn rõ hơn |
| Bịa thông tin | Không có đoạn liên quan nhưng vẫn ép trả lời | Cho phép "không biết", kiểm tra citation |
| Trả lời lỗi thời | Index cũ, không xử lý cập nhật/xoá | Pipeline tăng dần, SLA freshness |
| Lộ dữ liệu | Không lọc quyền ở retrieval | ACL trong metadata ([Data engineering cho AI](/library/ai-eng/data-engineering-for-ai)) |
| Câu hỏi tổng hợp/đa bước kém | Top-k rời rạc không đủ | Agent nhiều bước, GraphRAG, hoặc truy vấn có cấu trúc |

## Khi nào cần hơn RAG cơ bản

- Câu hỏi cần **tổng hợp toàn bộ kho** (ví dụ "các chủ đề chính là gì"): GraphRAG được thiết kế cho dạng này ([From Local to Global, arXiv 2404.16130](https://arxiv.org/abs/2404.16130)), đổi lại tốn chi phí xây chỉ mục.
- Câu hỏi về số liệu: dùng [text-to-SQL](/library/data-eng/text-to-sql) và semantic layer thay vì RAG trên bảng.
- Nhiều bước hoặc nhiều nguồn: agent ([MCP và agents cheatsheet](/library/ai-eng/mcp-and-agents-cheatsheet)).
