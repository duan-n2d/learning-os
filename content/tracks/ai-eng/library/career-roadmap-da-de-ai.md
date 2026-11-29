---
title: "Lộ trình nghề nghiệp DA → DE → AI Engineer"
summary: "Bản đồ kỹ năng từng chặng, dự án portfolio và mốc thời gian thực tế khi chuyển từ Data Analyst sang Data Engineer rồi AI Engineer."
category: "Lộ trình"
level: "beginner"
minutes: 9
order: 1
tags: ["roadmap", "career", "portfolio"]
---

# Lộ trình DA → DE → AI Engineer

Ba vai trò này chồng lấn nhiều hơn người ta nghĩ. Điểm chung là **dữ liệu**; khác nhau ở chỗ bạn chịu trách nhiệm cho phần nào của vòng đời dữ liệu: trả lời câu hỏi (DA), vận chuyển và đảm bảo dữ liệu đáng tin (DE), hay biến dữ liệu và mô hình thành sản phẩm có hành vi thông minh (AI engineer). Bài này giúp bạn biết mình đang ở đâu, cần thêm gì, và làm dự án gì để chứng minh.

## Chặng 0: Data Analyst, bạn đã có gì

Nhiều DA đánh giá thấp vốn liếng của mình. Những thứ sau là nền rất giá trị cho hai chặng tiếp theo:

- **SQL tốt**: join, window function, CTE. Text-to-SQL, kiểm tra chất lượng dữ liệu, truy vấn metadata đều dựa vào đây (xem [Window functions](/library/data-eng/window-functions)).
- **Hiểu nghiệp vụ và metric**: biết "doanh thu" được tính thế nào, vì sao hai dashboard lệch số. Đây chính là thứ làm một hệ thống AI trả lời đúng, thứ mà kỹ sư thuần kỹ thuật hay thiếu.
- **Trực giác về dữ liệu bẩn**: null, trùng, lệch múi giờ, định nghĩa thay đổi theo thời gian.
- **Kể chuyện bằng số liệu** và giao tiếp với stakeholder.
- Ít nhiều **Python (pandas)** và một công cụ BI.

## Chặng 1: thêm gì để thành Data Engineer

| Nhóm | Cần thêm |
|---|---|
| Python | Viết code có cấu trúc: module, test, logging, xử lý lỗi, không chỉ notebook |
| Hạ tầng | Git, Docker, command line, CI/CD cơ bản, một cloud (bucket, IAM, compute) |
| Lưu trữ | Parquet, partition, lakehouse (Delta/Iceberg), warehouse; hiểu vì sao query chậm |
| Mô hình hoá | Dimensional modeling, SCD, grain ([Data modeling](/library/data-eng/data-modeling)) |
| Ingestion | Batch, API, CDC, streaming cơ bản ([CDC với Debezium](/library/data-eng/cdc-with-debezium)) |
| Transform | dbt hoặc tương đương, Spark khi dữ liệu đủ lớn |
| Orchestration | Airflow/Dagster, idempotency, backfill, retry ([Orchestration](/library/data-eng/orchestration)) |
| Chất lượng và quản trị | Test dữ liệu, data contract, lineage, PII, phân quyền ([Data quality và contracts](/library/data-eng/data-quality-contracts)) |

Tư duy đổi từ "ra con số đúng một lần" sang "pipeline chạy đúng mỗi ngày, có người được báo khi nó hỏng, chạy lại không làm sai dữ liệu".

## Chặng 2: thêm gì để thành AI Engineer

AI engineer (ở đây hiểu là người xây ứng dụng trên nền LLM, không phải người huấn luyện mô hình từ đầu) cần:

- **Nền LLM**: token, context window, sampling, prompt, structured output, giới hạn và lỗi điển hình (hallucination).
- **Embedding và tìm kiếm vector**, RAG, chunking, hybrid search, reranking, đánh giá retrieval. Xem [Vector search và RAG cheatsheet](/library/ai-eng/vector-search-and-rag-cheatsheet).
- **Agent và tool calling**, MCP, quản lý state, giới hạn quyền ([MCP và agents cheatsheet](/library/ai-eng/mcp-and-agents-cheatsheet)).
- **Đánh giá và vận hành**: golden set, LLM-as-judge, tracing, chi phí, guardrails ([LLMOps](/library/ai-eng/llmops-evaluation-guardrails)).
- **Python vững hơn**: async, pydantic, typing, test ([Python cho AI engineer](/library/ai-eng/python-for-ai-engineers)).
- **Dữ liệu cho AI**: pipeline embedding, freshness, PII, phân quyền ([Data engineering cho AI](/library/ai-eng/data-engineering-for-ai)).
- Tuỳ chọn: knowledge graph/GraphRAG, fine-tuning, tự host mô hình.

Lợi thế của người đi từ DA → DE: phần "dữ liệu" của hệ thống AI thường là chỗ dự án thật sự thành hay bại, và bạn đã quen với nó.

## Portfolio theo từng chặng

Một dự án tốt trong portfolio có: vấn đề rõ, dữ liệu thật hoặc công khai, README giải thích quyết định thiết kế, số đo trước/sau, và đoạn "đã sai ở đâu".

**Chặng DA**
- Dashboard + phân tích có kết luận hành động (không chỉ biểu đồ đẹp), kèm định nghĩa metric.

**Chặng DE**
- Warehouse phân tích end to end: nguồn → ingestion → staging → mô hình star schema → test chất lượng → orchestration → dashboard. Có backfill và có test.
- Pipeline CDC hoặc streaming nhỏ với xử lý trùng và dữ liệu đến muộn.

**Chặng AI engineer**
- Chatbot hỏi đáp trên tài liệu (RAG) có **bộ đánh giá**: golden set 50 đến 100 câu, đo recall của retrieval và độ đúng của câu trả lời, so sánh ít nhất hai cấu hình chunking.
- Text-to-SQL trên warehouse của chính bạn, có semantic layer và kiểm tra an toàn (chỉ đọc, giới hạn bảng).
- Agent với 3 đến 5 tool (hoặc một MCP server) có guardrail, log trace và ngân sách chi phí.
- Dự án tổng hợp: nền tảng dữ liệu cho AI, gồm pipeline re-embedding tăng dần, kiểm soát PII và dashboard giám sát chi phí/chất lượng.

Mẹo: một dự án có đánh giá nghiêm túc đáng giá hơn năm demo "chat với PDF".

## Mốc thời gian thực tế

Không có con số chung cho mọi người, vì nó phụ thuộc nền tảng, thời gian rảnh và nơi làm việc. Một cách nghĩ hợp lý:

- Đang đi làm DA và học cuối ngày, khoảng 1 đến 2 giờ mỗi ngày: chặng DE thường cần **vài tháng đến khoảng một năm** để có nền vững và một dự án end to end.
- Chặng AI engineer cho người đã có nền DE: **vài tháng** để làm được RAG/agent có đánh giá; để thành thạo vận hành thì cần làm trên hệ thống thật.
- Cách nhanh nhất để rút ngắn: **chuyển dần trong công việc hiện tại**. Tự động hoá một báo cáo bằng pipeline có test, rồi đề xuất một use case LLM nhỏ cho team.

Đừng đợi "học xong" mới ứng tuyển. Học theo dự án, ứng tuyển khi có 2 dự án đủ sâu.

## Ghi chú về thị trường việc làm

- Tên chức danh rất không thống nhất: "AI Engineer", "ML Engineer", "LLM Engineer", "Data Engineer (AI)" có thể là cùng một việc hoặc khác hẳn. Đọc kỹ phần mô tả công việc thay vì tên.
- Nhiều tin tuyển AI engineer thực chất yêu cầu kỹ năng DE (pipeline, cloud, dữ liệu) cộng với kỹ năng làm ứng dụng LLM. Vì vậy lộ trình đi qua DE không phải đường vòng.
- Công cụ thay đổi nhanh (framework, mô hình), còn nền tảng (SQL, mô hình dữ liệu, đánh giá, an toàn, chi phí) thì bền. Đầu tư vào phần bền trước.
- Mức lương và nhu cầu khác nhau theo công ty, thành phố và thời điểm; hãy xem tin tuyển dụng hiện tại và hỏi người trong ngành thay vì tin số liệu chung chung.

## Cách dùng app này

1. Mỗi ngày một bài trong lộ trình (Path) và vài thẻ flashcard.
2. Làm câu hỏi theo domain để tìm lỗ hổng.
3. Ghi lại một trang "đã học và đã làm" mỗi tuần; đó là nguyên liệu cho CV và phỏng vấn ([câu hỏi phỏng vấn AI engineer](/library/ai-eng/ai-engineer-interview-questions)).
