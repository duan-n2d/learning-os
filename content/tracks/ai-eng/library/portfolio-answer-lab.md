---
title: Trả lời phỏng vấn bằng bằng chứng dự án
summary: Bốn mẫu trả lời có kết luận, lý do, đánh đổi, số đo và giới hạn trung thực.
category: Thực hành
level: intermediate
minutes: 15
order: 65
concepts:
- ai/evaluation
- ai/llmops
tags:
- b6
- worked-example
---

# Từ thuật ngữ đến câu trả lời có bằng chứng

Dùng bài này sau khi đã làm các dự án; trước đó chỉ xem như mẫu cấu trúc. Các con số bên dưới được giả định để minh họa cách trình bày, không phải kết quả của bạn hay benchmark. Khi phỏng vấn, thay bằng artifact thực sự đã tạo và nói rõ phần nào là synthetic, phần nào là model thật. Không dùng câu trả lời mẫu để nhận kinh nghiệm chưa có.

## 1. Bạn cải thiện RAG thế nào?

Kết luận mẫu: “Tôi giữ retrieval đơn giản và sửa chunk boundary trước khi thêm reranker.” Lý do: trong bộ development giả định có 20 câu có nguồn, 5 câu cần nội dung bị cắt giữa hai chunk. Sau khi giữ tiêu đề và đoạn liên quan cùng nhau, hit@5 tăng từ 12/20 lên 17/20 trên bộ này. Đây là số minh họa, cần bảng query/source/top-k của dự án thật để chứng minh.

Đánh đổi: chunk dài hơn tăng context và có thể lấy nhiễu. Vì vậy đo correctness/support và latency riêng, không chỉ hit. Bằng chứng cần đưa ra là diff chunker, manifest corpus, kết quả từng ca và tập giữ riêng chưa dùng chọn chunk. Nếu chỉ có response replay, nói rõ chưa đo chất lượng generate của model thật.

## 2. SQL chạy được tại sao vẫn sai?

Kết luận mẫu: “Tôi kiểm grain và result set, không chấm bằng cú pháp.” T001 có ba event và amount 100; T002 có một event và amount 200. Join thẳng rồi SUM tạo 500 thay vì tổng ticket 300. Sửa bằng tập ticket riêng hoặc aggregate đúng grain, không dùng SUM(DISTINCT amount) như mẹo chung.

Đánh đổi: thêm semantic contract và fixture mất công đầu nhưng giúp phát hiện số sai âm thầm. Bằng chứng là DDL, dữ liệu nhỏ, query lỗi, query đúng và expected results. Nêu runner chỉ đọc, tenant filtering và timeout; một kết quả đúng không chứng minh an toàn truy cập hoặc tương đương trên mọi database.

## 3. Agent phục hồi sau crash thế nào?

Kết luận mẫu: “Tôi lưu task state ngoài context và thử khoảng crash cụ thể.” Vẽ timeline tool hoàn thành → lưu result → đánh dấu completed. Crash sau lưu result có thể đọc lại cache để không chạy lại. Crash trước lưu result còn khoảng không chắc; với tool ghi phải dựa idempotency hoặc đối soát ở đích.

Đánh đổi: state bền và reconciliation tăng độ phức tạp. Không hứa exactly-once chỉ vì có checkpoint. Bằng chứng là test lỗi, executions trước/sau resume, call_id và version state. Nếu dự án chỉ dùng tool đọc cùng dữ liệu giả, nêu giới hạn đó; đừng đổi thành câu chuyện đã xử lý thanh toán production.

## 4. Bạn tối ưu chi phí ra sao?

Kết luận mẫu: “Tôi đo chi phí trên tác vụ thành công và giữ safety gate.” Với số giả định tổng 12 đơn vị, 8 thành công thì 1.5 đơn vị/thành công. Retry và thất bại vẫn nằm trong tử số. So hai cấu hình trên cùng workload, tách cache nóng/lạnh, ghi p50/p95 và cỡ mẫu.

Đánh đổi: cache có thể rẻ hơn nhưng stale hoặc sai quyền, routing model nhỏ có thể giảm correctness. Bằng chứng là report usage thực hoặc N/A nếu offline, phiên bản cấu hình và ca thu hồi quyền. Không lấy thời gian replay làm inference latency hoặc tự gắn giá vào fixture synthetic.

## Portfolio nên mở được

README cần lệnh dựng môi trường, input giả, output kỳ vọng, câu hỏi nghiệp vụ và giới hạn. Chọn một lỗi đã tìm, cách phát hiện, diff sửa và kết quả chạy lại để kể. Đưa link vào file/commit thật trong bài riêng; không viết “đã giảm 80%” nếu chưa có mẫu số và phép đo trước/sau.

## Khi nào KHÔNG nên dùng

Không học thuộc bài này để thay suy nghĩ về dự án. Không coi DA→DE→AI là thứ tự bắt buộc: người đã biết Python có thể vào trục LLM và bổ sung SQL/dữ liệu tại chỗ cần. Dùng [20 câu hỏi](/library/ai-eng/ai-engineer-interview-questions) để chọn chủ đề, rồi trả lời bằng bằng chứng riêng.
