---
title: "Lộ trình Kỹ sư Dữ liệu Tăng cường AI"
summary: "Lộ trình học 24 tuần về kỹ nghệ dữ liệu, phân tích và quy trình AI được đánh giá cẩn thận."
category: "Tổng quan"
order: 1
tags: ["kỹ nghệ dữ liệu", "AI", "lộ trình"]
source_repo: "https://github.com/duan-n2d/learning-data-platform/blob/main/content/vi/index.md"
# synced: learning-data-platform
---
# Lộ trình Kỹ sư Dữ liệu Tăng cường AI

> Không bỏ qua kiến thức nền tảng. Hãy củng cố kiến thức đó trước, rồi mới đặt AI vào đúng chỗ để hỗ trợ thay vì thay thế tư duy kỹ sư.

Đây là chương trình học 24 tuần, lấy dự án làm trọng tâm, nhằm xây dựng hệ thống phân tích đáng tin cậy và bổ sung AI ở những nơi có thể đo lường, giới hạn và kiểm soát. Mỗi giai đoạn kế thừa kết quả của giai đoạn trước; đầu ra của mỗi dự án trở thành đầu vào cho dự án tiếp theo.


## Lộ trình học

Có thể dùng công cụ khác với ví dụ trong tài liệu; điều cần giữ là hợp đồng dữ liệu, kiểm thử và hành vi vận hành mà các công cụ đó nhằm bảo đảm.

1. **Xây nền tảng dữ liệu.** Học [kiến trúc platform](/library/data-eng/platform-architecture-and-lifecycle), [lưu trữ và table format](/library/data-eng/storage-warehousing-and-formats), [ingestion, CDC và streaming](/library/data-eng/ingestion-cdc-and-streaming), [window function trong SQL](/library/data-eng/window-functions), [pipeline Python](/library/data-eng/data-pipelines) và [mô hình hóa dữ liệu phân tích](/library/data-eng/data-modeling).
2. **Làm dữ liệu đáng tin cậy.** Xây [hợp đồng chất lượng](/library/data-eng/data-quality-contracts), thực hành [điều phối pipeline](/library/data-eng/orchestration), tìm hiểu [governance và data product](/library/data-eng/governance-and-data-products), cùng [lưu trữ cloud và kiểm soát truy cập](/library/data-eng/cloud-storage-and-access).
3. **Công bố dữ liệu phân tích đáng tin cậy.** Hoàn thành [Dự án 1](/library/data-eng/project-1-analytics-warehouse) với hợp đồng nguồn, mart được kiểm thử, kỳ vọng về độ mới và phương án khôi phục.
4. **Làm rõ ý nghĩa nghiệp vụ.** Định nghĩa [lớp ngữ nghĩa](/library/data-eng/semantic-layer), phục vụ qua [BI và analytics interface](/library/data-eng/analytics-serving-and-bi), hiểu [query engine và hiệu năng](/library/data-eng/query-engines-and-performance), rồi xây [Dự án 2](/library/data-eng/project-2-text2sql-chatbot) với quyền truy vấn chỉ đọc và bộ đánh giá.
5. **Bổ sung quy trình AI có căn cứ.** Học [RAG](/library/data-eng/rag-pipeline) và [mẫu Text2SQL](/library/data-eng/text-to-sql), rồi hoàn thành [Dự án 3: RAG](/library/data-eng/project-3-rag-internal-docs) và [Dự án 4: trích xuất](/library/data-eng/project-4-llm-extraction-pipeline) với trích dẫn, nguồn gốc dữ liệu, kiểm định và người duyệt.
6. **Vận hành và trình bày hệ thống.** Áp dụng [đánh giá và khả năng quan sát AI](/library/data-eng/evaluation-and-observability), cân nhắc [AI agent trong công việc dữ liệu](/library/data-eng/ai-agents-for-data-work), theo [vòng đời Data Engineering](/library/data-eng/lifecycle-and-practice), tích hợp [đồ án cuối khóa](/library/data-eng/project-5-ai-data-platform), và trình bày hạn chế rõ ràng như những điểm mạnh.
7. **Học qua cẩm nang chuyên đề.** Đọc sáu chương gốc về [nền tảng](/library/data-eng/foundations), [hạ tầng](/library/data-eng/infrastructure), [biến đổi và xử lý](/library/data-eng/transformation-and-processing), [cách tiếp cận phân tích](/library/data-eng/analytics-approaches), [công nghệ chuyên biệt](/library/data-eng/specialized-technologies) và [phát triển nghề nghiệp](/library/data-eng/professional-development).
8. **Đọc thêm nguồn bên ngoài.** Dùng [bản đồ đọc Data Engineering](/library/data-eng/data-engineering-reading-map) để duyệt nguồn và chủ đề bổ sung.

## Tiêu chí hoàn thành

- Có thể dựng lại dự án từ bản checkout sạch theo hướng dẫn.
- Mô hình dữ liệu nêu rõ grain, khóa, chủ sở hữu và kỳ vọng về độ mới.
- Kiểm thử bao phủ schema, quan hệ và quy tắc nghiệp vụ; lỗi được hiển thị với thông tin có thể hành động.
- Đầu ra AI có căn cứ từ dữ liệu được phép dùng, bị giới hạn trước khi thực thi và được đánh giá bằng ví dụ có phiên bản.
- Yêu cầu không rõ, ngoài phạm vi hoặc có tác động cao có cơ chế hỏi lại, từ chối hoặc chuyển người duyệt.
- Hệ thống có tín hiệu vận hành cơ bản, runbook và cách tắt AI mà không mất quyền truy cập dữ liệu chuẩn.

## Cách sử dụng

1. Bắt đầu từ Giai đoạn 1 rồi học tuần tự, trừ khi đã có bằng chứng chứng minh thành thạo một kỹ năng.
2. Dùng các trang kỹ năng làm tài liệu tham khảo khi triển khai dự án.
3. Ghi lại giả định, quyết định, kiểm thử thất bại và thay đổi trong nhật ký học tập.
4. Xem đầu ra của mô hình là đề xuất; kiểm tra mã và dữ kiện bằng test, tài liệu nguồn hoặc chuyên gia nghiệp vụ.
5. Thêm ghi chú, sơ đồ và ví dụ dự án dưới dạng Markdown theo frontmatter trong README.

## Phạm vi lộ trình trong ứng dụng

24 tuần là cách tổ chức của repository nguồn, không phải thời lượng đã đo của người học trong app. Track hiện dùng curriculum năm bậc với giờ học và giờ thực hành tách riêng. Bài Markdown đồng bộ không mô tả kiến trúc runtime của learning-os; đọc tài liệu app khi cần biết cách render/lưu tiến độ.
