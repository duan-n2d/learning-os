# Đưa ba câu legacy AI về cùng nguồn quản lý

Đối chiếu D1 production với bank YAML cho thấy ba câu cũ không có trong source hiện hành.

| ID đã publish | Xử lý hiện hành | Lý do |
|---|---|---|
| `s_c1b705873e287cc0` | Ngừng active; canonical là `s_f7f40f53f9d3d3af` | Cùng mục tiêu nhận diện memory poisoning từ email độc và state bền qua phiên. |
| `s_88393603a7914a11` | Ngừng active; canonical là `s_3307b3f9cf01b9c5` | Cùng mục tiêu tương thích vòng đời/version MCP; câu hiện hành giữ lại hành vi version theo revision và cách xử lý client/server lệch hợp đồng. |
| `s_be07254ebceba6d4` | Khôi phục vào `questions/graph.yaml` với chính ID này; thêm vào scope Graph tùy chọn | Câu kiểm tra chi phí indexing GraphRAG là mục tiêu riêng, được bài GraphRAG dạy và không trùng câu LLMOps về đối soát invoice. |

Migration `0020_reconcile_legacy_ai_eng_questions.sql` chỉ đặt hai ID gần trùng thành `active=0`. Nó giữ nguyên hàng câu hỏi, bài thi và câu trả lời cũ. Câu GraphRAG dùng lại payload đang có ở D1 để giữ nguyên ID, lựa chọn, đáp án và lời giải; nó nằm trong scope Graph tùy chọn, không vào các mốc bắt buộc.

Kiểm thử SQLite xác nhận migration chạy lặp an toàn, lịch sử bài thi không đổi, hai ID canonical vẫn active, và câu GraphRAG có mặt đúng trong source/scope tùy chọn. Đây là đồng bộ ba câu legacy; chưa phải nghiệm thu toàn track hay kết luận toàn bộ bank đã hết trùng ý.
