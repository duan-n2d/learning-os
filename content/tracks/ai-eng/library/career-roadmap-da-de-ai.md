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

Thực hiện chuỗi [B1](/library/ai-eng/project-b1) đến [B6](/library/ai-eng/project-b6). Dự án sau tái dùng dữ liệu và artifact dự án trước.

## Mốc thời gian thực tế

Thời lượng track này là 27,5 giờ học và khoảng 45 giờ thực hành, không phải lời hứa thời gian chuyển nghề.

## Ghi chú về thị trường việc làm

Chọn mục tiêu nghề theo vị trí cụ thể và dự án có bằng chứng; không coi tên công nghệ hoặc số năm kinh nghiệm là bảo đảm tuyển dụng.

## Cách dùng app này

1. Mỗi ngày một bài trong lộ trình (Path) và vài thẻ flashcard.
2. Làm câu hỏi theo domain để tìm lỗ hổng.
3. Ghi lại một trang "đã học và đã làm" mỗi tuần; đó là nguyên liệu cho CV và phỏng vấn ([câu hỏi phỏng vấn AI engineer](/library/ai-eng/ai-engineer-interview-questions)).


## Một bằng chứng portfolio vừa đủ
Người đã biết Python có thể bắt đầu B1–B2 mà không học toàn bộ stack DE ở bảng trên. Ví dụ README dự án ghi “324 thẻ ôn” không chứng minh năng lực ứng dụng; cần clean data, schema, query runner, kết quả từng ca, trace và lỗi đã sửa. Nếu mọi response là synthetic, ghi “kiểm logic offline; model quality chưa đo”. Dùng [mẫu trình bày bằng chứng](/library/ai-eng/portfolio-answer-lab) để kể một quyết định cùng số đo và giới hạn thật.

## Khi nào KHÔNG nên dùng

Không dùng lộ trình nghề như danh sách bắt buộc mọi công nghệ. Người học theo track này lấy ứng dụng LLM làm trục; graph là tùy chọn và framework chỉ tham khảo.
