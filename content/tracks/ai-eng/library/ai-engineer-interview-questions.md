---
title: "20 câu hỏi phỏng vấn AI Engineer và cách trả lời"
summary: "Hai mươi câu hỏi thường gặp về LLM, RAG, agent, MCP, đánh giá và vận hành, kèm câu trả lời ngắn gọn, có chiều sâu."
category: "Phỏng vấn"
level: "intermediate"
minutes: 10
order: 7
tags: ["interview", "LLM", "RAG", "agents", "LLMOps"]
---

# 20 câu hỏi phỏng vấn AI Engineer

Cách trả lời tốt: **một câu kết luận, một lý do, một đánh đổi, một ví dụ thật từ dự án của bạn**. Dưới đây là khung trả lời ngắn; hãy thay ví dụ bằng kinh nghiệm của chính mình.

## Nền tảng LLM

**1. Token là gì và vì sao quan trọng?**
Token là đơn vị văn bản mà mô hình xử lý (một từ, một phần từ hoặc ký tự). Giá, độ trễ và giới hạn context đều tính theo token. Cùng một nội dung, tiếng Việt thường tốn nhiều token hơn tiếng Anh tuỳ tokenizer, nên cần đo thực tế.

**2. Context window là gì, nhét càng nhiều càng tốt?**
Là lượng token tối đa (vào + ra) mô hình xử lý trong một lần. Nhiều hơn không đồng nghĩa tốt hơn: tốn tiền, chậm, và thông tin liên quan có thể bị pha loãng hoặc bị bỏ sót khi context rất dài. Nên chọn lọc nội dung (retrieval) thay vì đổ hết.

**3. Temperature làm gì?**
Điều chỉnh độ ngẫu nhiên khi chọn token tiếp theo. Thấp cho tác vụ cần ổn định (trích xuất, SQL), cao cho sáng tạo. Temperature thấp không đảm bảo đầu ra xác định hoàn toàn và không ngăn được bịa.

**4. Hallucination là gì, giảm bằng cách nào?**
Mô hình sinh nội dung nghe hợp lý nhưng sai hoặc không có căn cứ. Giảm bằng: cung cấp nguồn (RAG) và yêu cầu bám nguồn, cho phép trả lời "không biết", kiểm tra citation, dùng tool cho dữ liệu chính xác, validate đầu ra, đánh giá định kỳ. Không loại bỏ hoàn toàn được.

**5. Prompting, RAG hay fine-tuning?**
Bắt đầu bằng prompt (rẻ nhất, nhanh nhất). Cần tri thức riêng hoặc thay đổi thường xuyên thì RAG. Fine-tuning hợp khi cần phong cách/định dạng ổn định, chuyên biệt hoá tác vụ hẹp, giảm độ dài prompt hoặc dùng mô hình nhỏ hơn; nó không phải cách chính để "dạy" sự kiện mới. Các cách này kết hợp được.

**6. Làm sao ép đầu ra có cấu trúc?**
Dùng tính năng structured output/JSON schema hoặc tool calling của nhà cung cấp, validate bằng pydantic, retry kèm thông báo lỗi khi sai. Đừng chỉ dựa vào câu "hãy trả về JSON".

## RAG và tìm kiếm

**7. Mô tả một pipeline RAG và các điểm có thể hỏng.**
Ingestion → parse → chunk → embed → index → retrieve (± rerank) → prompt → sinh. Hỏng ở: parse sai, chunk cắt ý, embedding không hợp ngôn ngữ, k không phù hợp, thiếu lọc quyền, prompt không ràng buộc, dữ liệu lỗi thời. Debug bằng cách đánh giá từng tầng.

**8. Chunking thế nào?**
Theo cấu trúc tài liệu, kích thước vừa phải, có overlap nhẹ, giữ tiêu đề/ngữ cảnh trong chunk. Không có con số đúng chung; thử vài cấu hình và đo recall trên golden set.

**9. Dense, sparse và hybrid khác nhau thế nào?**
Dense (embedding) bắt nghĩa, sparse (BM25) bắt từ khoá chính xác như mã sản phẩm, tên riêng. Hybrid kết hợp cả hai, thường qua RRF, hay tốt hơn từng loại riêng lẻ.

**10. Reranking để làm gì?**
Bước đầu lấy rộng (top 50), reranker chấm lại cặp (câu hỏi, đoạn) chính xác hơn rồi giữ top ít hơn. Tăng độ chính xác, đổi lấy độ trễ và chi phí.

**11. Làm sao đánh giá một hệ thống RAG?**
Golden set; đo retrieval (recall@k, MRR) và generation (faithfulness, relevance, correctness) riêng; thêm ca ngoài phạm vi. Dùng LLM-as-judge đã hiệu chuẩn với nhãn người. Theo dõi trên production bằng trace và feedback.

**12. Khi nào dùng GraphRAG hoặc knowledge graph?**
Khi câu hỏi cần quan hệ giữa thực thể hoặc tổng hợp toàn kho (ví dụ chủ đề chính, chuỗi quan hệ nhiều bước), nơi top-k đoạn rời rạc không đủ. Đổi lại tốn công xây và duy trì đồ thị. Với tra cứu thông thường, RAG vector là đủ.

## Agent và MCP

**13. Agent khác workflow ở đâu? Khi nào cần agent?**
Workflow có đường đi do code định sẵn; agent để mô hình tự chọn bước và tool trong vòng lặp. Chỉ dùng agent khi các bước không đoán trước được và chấp nhận đổi độ trễ/chi phí/độ khó kiểm soát lấy tính linh hoạt. Mặc định chọn giải pháp đơn giản.

**14. Tool calling hoạt động thế nào?**
Bạn khai báo tool (tên, mô tả, JSON schema). Mô hình trả về yêu cầu gọi tool kèm tham số; code của bạn thực thi và trả kết quả lại cho mô hình. Mô hình không tự chạy gì; vì thế validate tham số và kiểm soát quyền ở phía bạn.

**15. MCP là gì và giải quyết vấn đề gì?**
Chuẩn mở để ứng dụng AI kết nối với tool và dữ liệu bên ngoài qua một giao thức chung (JSON-RPC; transport stdio hoặc Streamable HTTP). Server cung cấp tools, resources, prompts. Giảm việc viết tích hợp riêng cho từng cặp ứng dụng–hệ thống. Rủi ro: server không đáng tin, tool poisoning, quyền quá rộng.

**16. Làm sao agent an toàn?**
Quyền tối thiểu, tách tool đọc/ghi, người xác nhận hành động không đảo ngược, sandbox, giới hạn vòng lặp và ngân sách, coi nội dung lấy về là không đáng tin (prompt injection), log đầy đủ. Dữ liệu nhạy cảm không nên đi cùng đường có thể gửi ra ngoài.

## Đánh giá và vận hành

**17. LLM-as-judge có đáng tin không?**
Dùng được để mở rộng quy mô, nhưng có thiên lệch (vị trí, độ dài, ưu ái chính mình) và rubric mơ hồ cho điểm nhiễu. Cần rubric rõ, hiệu chuẩn với nhãn người, đổi thứ tự khi so sánh, và ưu tiên so sánh tương đối giữa hai phiên bản.

**18. Làm sao kiểm soát chi phí và độ trễ?**
Đo chi phí trên mỗi tác vụ thành công; rút ngắn prompt, giới hạn số đoạn, prompt caching, routing sang mô hình nhỏ cho việc dễ, cache, batch cho việc không gấp, giới hạn vòng lặp agent, streaming cho cảm nhận độ trễ. Sau mỗi thay đổi phải đo lại chất lượng.

**19. Bạn giám sát ứng dụng LLM trên production thế nào?**
Trace từng request (các bước, prompt, token, độ trễ, chi phí, phiên bản), cảnh báo theo lỗi/độ trễ/chi phí/tỷ lệ từ chối, chấm mẫu tự động, thu feedback, đưa ca lỗi vào golden set, canary khi đổi prompt hoặc mô hình.

## Dữ liệu cho AI

**20. Thiết kế pipeline embedding cho tài liệu thay đổi liên tục.**
Lấy thay đổi (updated_at hoặc CDC) gồm cả xoá; chunk có ID ổn định và content hash; chỉ embed lại chunk đổi; xoá chunk cũ của tài liệu đã sửa; đổi mô hình embedding thì dựng index mới rồi chuyển; SLA freshness; PII xử lý trước khi embed; ACL trong metadata để lọc ở retrieval; trace nối câu trả lời với chunk nguồn. Xem [Data engineering cho AI](/library/ai-eng/data-engineering-for-ai).

## Câu hỏi hành vi nên chuẩn bị

- Một lần hệ thống của bạn trả lời sai: bạn phát hiện và sửa thế nào?
- Một quyết định đánh đổi giữa chất lượng, chi phí, độ trễ: bạn chọn gì và vì sao?
- Bạn chứng minh một thay đổi prompt là cải thiện bằng cách nào?
- Chuyển từ DA/DE sang AI: bạn mang lợi thế gì? (SQL, mô hình dữ liệu, chất lượng dữ liệu, hiểu nghiệp vụ.)

## Gợi ý chuẩn bị

- Có sẵn một dự án với **số đo** (golden set, trước/sau).
- Học thuộc tên đánh đổi, không phải thuộc định nghĩa.
- Đọc thêm [LLMOps](/library/ai-eng/llmops-evaluation-guardrails), [Vector search và RAG](/library/ai-eng/vector-search-and-rag-cheatsheet), [MCP và agents](/library/ai-eng/mcp-and-agents-cheatsheet).
