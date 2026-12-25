# B2: hai ranh giới cần hiểu trước checkpoint

Cập nhật sau B3: receipt B2 dưới đây giữ nguyên. [B3 bổ sung hai bài RAG](b3-prerequisite-review.md)
và nối tiếp `teaching-review-chain.json`; dùng checker chain để kiểm source cuối. Các số4/84
bên dưới mô tả riêng phiên bản sau B2, không phải tổng source đổi hiện hành sau B3.

Đã sửa hai bài giảng trong phạm vi LLM ứng dụng đã duyệt. Không thay stem/front, bank/deck, path, sơ đồ hay ID. Hai đề nháp llm-basics Q35/Q32 vẫn chưa được duyệt hoặc áp dụng; lượt này hoàn thiện bài chuẩn bị, không tự nhận đề mới đã qua nghiệm thu xuyên bank.

| Bài | Khoảng trống | Phần đã bổ sung |
|---|---|---|
| [Attention và context](library/attention-and-context.md) | Chưa đối chiếu query nội bộ với query tìm chunk | Bảng vai trò/input/output/giới hạn; ví dụ một query attention gộp value và một query retriever chọn ID; bài đổi từng query riêng; bỏ summary đang lặp đoạn mở đầu |
| [Schema ticket](library/ticket-schema-worked-example.md) | Strict chưa có cặp string/int cụ thể | Hợp đồng qty riêng; Python/JSON số 3 khác chuỗi "3", bool bị từ chối; strict/lax; cảnh báo `int(True)` và phân biệt kiểm kiểu với số lượng dương |

Không thêm qty vào hợp đồng Ticket bốn trường. Không đưa vector query nội bộ vào index ngoài chỉ vì cùng chiều. Không dạy training từ đầu hoặc chứng minh toán; code attention chỉ minh họa dot product/chuẩn hóa trọng số một query và value vô hướng, chưa scale, không mask hay multi-head.

## Bằng chứng chạy và render

Đã chạy nguyên ba block Python lấy từ Markdown: một block attention, schema Ticket gốc và block strict qty mới. Môi trường thực tế Pydantic **2.14.4**. Các assertion trong bài đạt, gồm Python và JSON strict, string/bool bị từ chối, lax chuyển chuỗi số. Oracle bổ sung xác nhận:

- Đổi query retriever chọn refund-v1; đổi query attention cho tổng xấp xỉ 4.924; input lệch chiều bị từ chối.
- Schema qty tối thiểu vẫn nhận 0 và -1: điều kiện kiểu không thay kiểm số lượng dương.
- `isinstance(True, int)` và `int(True)` đúng theo Python nhưng không thay kết quả kiểm strict.

[Receipt native](practice/runtime-evidence/b2-prerequisite-review/native.json) tách rõ phép tính đồ chơi với model/embedding encoder thật; không có lời gọi provider, không dùng oracle để giả đầu ra model.

[Receipt render](practice/runtime-evidence/b2-prerequisite-review/render.json): hai bài × ba viewport (390×844, 844×390, 1440×1000) × light/dark = **12 presentation**. Đối chiếu nguyên văn mọi Python block, đủ heading và không trùng heading, không overflow toàn trang; các khung code dài cuộn ngang tới cuối được. Đã xem hai ảnh mobile lưu cùng thư mục. Đây là Library React thật với API fixture chỉ cho GET, không D1/AI write; chưa phải kiểm thiết bị thật, công nghệ hỗ trợ hay hit-test mọi overlay/control.

`npm run validate`, `npm run content:check` đạt. Node kiểm độc lập đủ 350 object câu và 29 ID đề xuất: 0 ID hiện hành thay đổi. Không chạy lại build/typecheck vì không sửa code app; các helper Python chạy thực tế theo phạm vi trên.

Các bài đã liên kết trước `llm-foundations-checkpoint` và checkpoint dự án B2 trong path. Giờ đọc dự kiến: attention 10→20 phút, schema 15→20 phút; hai bài hiện 40 phút, tăng 15 phút. Dành thêm khoảng 15 phút thực hành mỗi bài. Không tự cộng hai ước lượng đọc/thực hành này vào giờ lesson/blueprint vì các hoạt động có thể chồng nhau.

## Chuỗi phiên bản hiện hành

[Transition B2](practice/runtime-evidence/b2-prerequisite-review/transition.json) nối từ receipt B1. [Teaching review chain](practice/runtime-evidence/teaching-review-chain.json) giữ hai transition nối tiếp: B1 sửa hai bài, B2 sửa hai bài khác. Tổng 4/88 source đổi từ bản card first-pass; 84 source còn lại giữ nguyên byte. 324 ID thẻ, 350 ID câu và đường dẫn/ID bài không đổi. Các receipt cũ và nháp giữ nguyên hash.

Lệnh chỉ đọc cho source hiện hành:

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

`check_b1_prerequisite_transition.py` kiểm đúng phiên bản sau B1; từ B2 trở đi không còn dùng riêng nó làm guard toàn source hiện hành. Không sửa checker/receipt B1 cho khớp dữ liệu mới. Checker chain mới kiểm parent/before/after, hash native/render/helper, cả hai tập source theo đúng phiên bản rồi mới so leaf với 88 file hiện hành. Không dùng số presentation cộng dồn để nhận đã render lại toàn bộ track trên leaf mới.

Các prerequisite RAG/SQL còn thiếu, audit semantic xuyên bank, 23 migration thẻ và đề thay câu vẫn chưa hoàn tất. Chưa seed, commit hoặc deploy lô B2. Nguồn đã đối chiếu: [Attention Is All You Need, §3.2](https://arxiv.org/html/1706.03762v7), [Pydantic strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/).
