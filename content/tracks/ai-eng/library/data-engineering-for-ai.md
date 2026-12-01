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

Embedding tốn tiền và thời gian; đừng embed lại toàn bộ mỗi đêm.

- So `content_hash` của chunk mới với bản đã lưu; chỉ embed chunk mới hoặc đổi. Upsert theo `chunk_id` ổn định (ví dụ hash của `doc_id` + vị trí hoặc nội dung).
- Khi tài liệu bị sửa, chunk cũ của tài liệu đó phải bị xoá hoặc đánh dấu hết hiệu lực, nếu không sẽ còn "bóng ma" của nội dung cũ trong kết quả.
- **Đổi mô hình embedding thì phải embed lại toàn bộ**: vector của hai mô hình khác nhau không so sánh được với nhau, kể cả khi số chiều giống nhau. Cách làm an toàn: tạo index mới song song (blue/green), embed lại, đánh giá trên golden set rồi mới chuyển truy vấn sang.
- Ghi `embedding_model` cùng từng vector để không trộn lẫn.
- Rate limit và retry khi gọi API embedding; xử lý theo lô (batch) để rẻ hơn và nhanh hơn.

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

Vector không phải là "đã ẩn danh": từ embedding vẫn có thể suy ra hoặc truy ngược nội dung, và chunk gốc thường được lưu cùng. Hãy coi vector store là kho dữ liệu nhạy cảm như nguồn.

- Quyết định **trước khi embed** những gì được vào: loại bỏ hoặc che (mask) PII, hoặc không index nguồn đó ([Privacy và bảo vệ PII](/library/data-eng/privacy-and-pii-protection)).
- Chú ý khi gửi văn bản tới API embedding/LLM của bên thứ ba: điều khoản dữ liệu, vùng lưu trữ, yêu cầu pháp lý.
- Quyền xoá: khi một người yêu cầu xoá dữ liệu, bạn phải xoá được chunk và vector liên quan; thiết kế `doc_id`/`subject_id` để làm được việc này.
- Mã hoá khi lưu và khi truyền, quản lý khoá ([Encryption và key management](/library/data-eng/encryption-and-key-management)).

## 8. Kiểm soát truy cập

Lỗi nghiêm trọng nhất của RAG nội bộ là **lộ tài liệu cho người không có quyền**. Quy tắc:

- Quyền phải được áp ở **bước retrieval**, bằng bộ lọc metadata (ACL) trong truy vấn vector, không phải nhờ prompt dặn "đừng tiết lộ". Mô hình không phải là cơ chế phân quyền.
- Đồng bộ ACL từ nguồn; khi quyền ở nguồn đổi, metadata trong index phải đổi theo trong thời gian ngắn, và đây cũng cần SLA.
- Với tool/agent truy cập database, dùng tài khoản chỉ đọc theo quyền người dùng, hoặc row-level security ([Access control](/library/data-eng/access-control-rbac-rls-cls)).
- Kiểm thử bằng ca "người dùng A hỏi về tài liệu chỉ B được xem" và đưa vào golden set.

## Checklist ngắn

- Có tín hiệu xoá và cập nhật từ nguồn.
- Chunk có ID ổn định, hash, version, ACL.
- Embed tăng dần; đổi mô hình = index mới.
- Có SLA freshness và cảnh báo.
- Trace nối câu trả lời với chunk và tài liệu.
- PII được xử lý trước khi embed; có đường xoá.
- Quyền được lọc ở retrieval và có test.
