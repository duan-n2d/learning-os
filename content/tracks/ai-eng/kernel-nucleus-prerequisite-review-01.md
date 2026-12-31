# Bậc 2: top-p, ngưỡng và tie

Đã bổ sung mô-đun trong [bài Attention/context đang có](library/attention-and-context.md), giữ slug/ID và toàn bộ nội dung cũ. Bài phân biệt attention weights với phân phối token, dạy cộng dồn đến ngưỡng, dừng tại dấu bằng, chuẩn hóa và quy ước tie. Có bảng tính tay, code Python chuẩn, ví dụ chăm sóc khách hàng và năm việc tự kiểm. Không thêm framework hoặc gọi model.

Đọc 20→35 phút, thêm khoảng 15 phút; thực hành mới ước lượng 15–20 phút riêng. Bài chỉ rõ chia đọc thành hai phiên trước checkpoint. Tổng giờ formal path vẫn cần đối soát khi nghiệm thu; metadata bài đọc không tự điều chỉnh focus session 25 phút.

## Thực hành và nguồn

Chạy nguyên hai khối Python: khối attention/retriever cũ và nucleus mới. Kiểm toàn bộ 286 bảng xác suất bốn token theo đơn vị phần mười, mỗi bảng với mười ngưỡng: **2.860 trường hợp**, gồm tie, xác suất 0, dấu bằng và p=1. Kiểm tập giữ tối thiểu, tổng và chuẩn hóa chính xác; sáu input sai bị từ chối. Đây là tính toán phân số, không phải model inference.

Định nghĩa cơ bản tham khảo [Generation của Hugging Face](https://huggingface.co/docs/transformers/main_classes/text_generation). Tie và miền p của code do bài quy định, không áp cho mọi provider. Không suy top-p thấp bảo đảm sự thật, schema hoặc an toàn. Không cần cài Transformers.

## Nháp mới chưa áp dụng

[Kernel02](question-kernel-replacement-drafts-02.json) đề nghị thay llm-basics #14, giữ #3 về điều chỉnh temperature. Đề mới yêu cầu tính tập giữ tại p=0.60 từ P/Q/R/S/T, với Q/R bằng xác suất và tie theo thứ tự input: giữ P/Q, tổng 0.60, chuẩn hóa 7/12 và 5/12. Distractor phân biệt thiếu khối lượng, thêm thừa nhóm tie và đủ khối lượng nhưng không phải tiền tố.

| So với | Khác tác vụ |
|---|---|
| LLM #3 / #14 | Tính tập giữ, thay vì chọn sampling thấp/cao theo nhu cầu đa dạng |
| LLM #17 | Tiền tố tối thiểu theo ngưỡng, thay vì tổng value có trọng số cho trước |
| LLM #20 / #21 | Lọc một distribution cụ thể, thay vì gọi tên logit hoặc vai trò softmax |
| RAG retrieval | Không lấy top-k tài liệu; khối lượng token không là ngưỡng similarity |

Đối chiếu hồ sơ kernel 350 câu và các đề xuất trước giúp xác định tác vụ cần thay; bảng trên là các so sánh được đọc cụ thể. Exact ID/stem không tự chứng minh hết mọi trùng ý. Đề nghị difficulty 2 vì cần tính theo quy tắc; câu cũ difficulty 3 vẫn nguyên. Không đổi nhãn bank để cân tỷ lệ.

Old `s_2be4c54064e80021` → proposed `s_49611963da958ef3`; **chưa duyệt/chưa áp dụng**. Tổng nháp 74→75, target kernel chưa viết 35→34. [Map12](question-draft-assessment-map-12.json) chỉ ánh xạ nháp; ba hàng Graph vẫn tùy chọn, chưa có lọc chapter runtime.

## Bằng chứng

[Native](practice/runtime-evidence/kernel-nucleus-prerequisite-review-01/native.json), [render bài](practice/runtime-evidence/kernel-nucleus-prerequisite-review-01/render.json), [Worker grade](practice/runtime-evidence/kernel-nucleus-prerequisite-review-01/draft-worker-grading.json), [render nháp](practice/runtime-evidence/kernel-nucleus-prerequisite-review-01/draft-render.json).

Bài đọc và nháp mỗi loại sáu lượt, gồm mobile portrait/landscape/desktop và hai theme; không lỗi JS/tràn ngang toàn trang. Kiểm code/table scroll và chữ khớp fixture; Worker grade thật kiểm mười input. Chưa kiểm mọi hit target; launcher chat có giới hạn đã ghi ở lô trước, không coi render là nghiệm thu mọi thao tác mobile.

Lô chỉ sửa một trong 88 nguồn giảng dạy; 74 nháp trước giữ hash, 324 ID thẻ và 350 câu live không đổi. Không seed/deploy, chưa nghiệm thu toàn track.
