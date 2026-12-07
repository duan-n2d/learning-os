---
title: "Data engineering cho AI: pipeline embedding và RAG"
summary: "Ingestion, freshness, lineage, chất lượng, PII, phân quyền và re-embedding tăng dần cho hệ thống RAG chạy thật."
category: "Dữ liệu cho AI"
level: "intermediate"
minutes: 9
order: 3
concepts: [ai/rag, ai/embeddings, security/access-control]
tags: ["data engineering", "embedding", "RAG", "PII", "lineage"]
---

# Data engineering cho AI

Trong RAG, chất lượng câu trả lời bị chặn trên bởi chất lượng của **kho tri thức**. Một mô hình mạnh cũng không cứu được tài liệu lỗi thời, đoạn bị cắt dở hay dữ liệu người dùng không được phép thấy. Đây là địa hạt của data engineer: xây pipeline đáng tin cho việc biến tài liệu thành các đoạn có thể tìm kiếm. Phần kiến trúc RAG xem [Pipeline RAG](/library/data-eng/rag-pipeline) và [Vector search và RAG cheatsheet](/library/ai-eng/vector-search-and-rag-cheatsheet).

## Hình dạng pipeline

```
nguồn (wiki, PDF, ticket, DB)
  → ingestion (kéo thay đổi)
  → parse / làm sạch
  → chunk + gắn metadata
  → embed
  → upsert vào vector index (+ index từ khoá)
  → serving (retrieval kèm lọc quyền)
```

Mỗi bước nên là một task riêng trong orchestrator ([Orchestration](/library/data-eng/orchestration)), có input/output rõ và chạy lại được (idempotent). Lưu lại **sản phẩm trung gian** (văn bản đã parse, chunk) để debug không phải chạy lại từ đầu.

## 1. Ingestion

- **Nguồn đa dạng**: Confluence/Notion, Google Drive, SharePoint, PDF, email, ticket, bảng SQL. Mỗi nguồn có API và giới hạn riêng; dùng connector có sẵn khi hợp lý.
- **Lấy phần thay đổi** thay vì kéo toàn bộ: cột `updated_at`, webhook, hoặc CDC cho nguồn là database ([CDC với Debezium](/library/data-eng/cdc-with-debezium)). Cần cả tín hiệu **xoá**: tài liệu bị xoá ở nguồn phải biến mất khỏi index.
- **Parse**: PDF có bảng, scan cần OCR, slide có chữ trong ảnh. Parse kém là nguyên nhân lỗi retrieval rất phổ biến; kiểm tra bằng mắt trên mẫu thật.
- **Khử trùng lặp**: cùng một tài liệu ở nhiều nơi, nhiều phiên bản. Dùng hash nội dung.

## 2. Chunking và metadata

Chunking ảnh hưởng trực tiếp retrieval. Chia theo cấu trúc (tiêu đề, đoạn, bảng) thường tốt hơn chia theo số ký tự cố định, có thể cho chồng lấn nhẹ. Mỗi chunk nên mang metadata:

| Metadata | Dùng để |
|---|---|
| `doc_id`, `chunk_id`, `source_url` | Trích dẫn, xoá/cập nhật theo tài liệu |
| `content_hash` | Biết chunk có thay đổi không |
| `updated_at`, `version` | Freshness, ưu tiên bản mới |
| `owner`, `acl` / nhóm được xem | Lọc quyền khi truy vấn |
| `doc_type`, `language`, `product` | Lọc metadata, giảm nhiễu |
| `embedding_model`, `pipeline_version` | Truy vết và migration |

## 3. Re-embedding tăng dần

Xem [ingest và freshness](/library/ai-eng/ingestion-acl-freshness): content hash, version, xóa chunk cũ và index tương thích khi đổi embedding.

## 4. Freshness

- Định nghĩa **SLA độ tươi** theo nguồn: chính sách nhân sự có thể trễ một ngày, tình trạng tồn kho thì không.
- Đo độ trễ từ lúc nguồn đổi đến lúc xuất hiện trong index; cảnh báo khi vượt SLA ([Data quality tooling và observability](/library/data-eng/data-quality-tooling-and-observability)).
- Với dữ liệu thay đổi nhanh hoặc có cấu trúc, đừng nhét vào vector index: dùng tool gọi trực tiếp API/SQL để lấy giá trị hiện tại.
- Cân nhắc hiển thị ngày cập nhật của nguồn trong câu trả lời để người dùng tự đánh giá.

## 5. Lineage và khả năng truy vết

Khi người dùng nói "bot trả lời sai", bạn cần lần ngược: câu trả lời → các chunk được dùng → tài liệu gốc → phiên bản pipeline đã tạo chunk đó. Điều này đòi hỏi:

- Lưu `chunk_id`, `doc_id`, phiên bản tài liệu và phiên bản pipeline trong trace của mỗi request.
- Lineage ở mức dataset trong catalog ([Metadata, catalog và lineage](/library/data-eng/metadata-catalogs-and-lineage)).
- Có thể trả lời câu hỏi kiểm toán: "tài liệu X đã được dùng cho những câu trả lời nào?" và ngược lại.

## 6. Chất lượng dữ liệu

Kiểm tra tự động trong pipeline, giống kiểm tra bảng ([Data quality và contracts](/library/data-eng/data-quality-contracts)):

- Văn bản rỗng hoặc quá ngắn sau parse; chunk quá dài/ngắn bất thường.
- Tỷ lệ ký tự rác (lỗi encoding, OCR hỏng).
- Số chunk trên tài liệu thay đổi đột ngột giữa hai lần chạy.
- Thiếu metadata bắt buộc (acl, owner).
- Trùng lặp quá cao.
- Một bộ câu hỏi "smoke test" chạy sau mỗi lần index lại, so recall với mốc trước.

## 7. PII và dữ liệu nhạy cảm

Xem [PII và quyền nguồn](/library/ai-eng/pii-rights-bias): giảm thu thập, che trước ghi, retention và xóa dữ liệu dẫn xuất.

## 8. Kiểm soát truy cập

Tái dùng [phân quyền](/library/data-eng/access-control-rbac-rls-cls). Áp quyền ở retrieval, tool và cache; kiểm thu hồi quyền, không dựa prompt.

## Checklist ngắn

- Có tín hiệu xoá và cập nhật từ nguồn.
- Chunk có ID ổn định, hash, version, ACL.
- Embed tăng dần; đổi mô hình = index mới.
- Có SLA freshness và cảnh báo.
- Trace nối câu trả lời với chunk và tài liệu.
- PII được xử lý trước khi embed; có đường xoá.
- Quyền được lọc ở retrieval và có test.


## Thực hành có lời giải

Đọc [manifest cập nhật có ví dụ](/library/ai-eng/ingestion-acl-freshness) rồi lưu đầu vào, kết quả và giới hạn của bài làm riêng.

## Khi nào KHÔNG nên dùng

Không thêm pipeline phân tán cho một bộ tài liệu local nhỏ khi manifest và quy trình cập nhật đơn giản đã đủ. Phân quyền và xóa dữ liệu dẫn xuất vẫn cần kiểm dù quy mô nhỏ.
