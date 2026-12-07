# Writing Task 1: đã áp dụng đề bảng được duyệt

Ngày 2026-12-05, người dùng duyệt thay đề Internet thiếu hình/dữ liệu giao cắt bằng bảng tái chế tự biên soạn đã đề xuất. Chỉ sửa câu thứ tư trong bank Writing: stem, phần Task Achievement trong rubric và explanation; giữ `essay`, difficulty 2, ba tiêu chí còn lại, thang nội bộ 0–8 và quy đổi sang 10. Không gọi điểm nội bộ là band IELTS.

| ID cũ | ID mới thực tế | Phạm vi |
|---|---|---|
| `s_f842602ff68d6580` | `s_b83d033683a3e736` | Chỉ nguồn local và manifest; chưa migration database |

Đề có đủ chín ô: A 20/35/50, B 60/40/20, C 30/30/30 theo 2010/2015/2020. Lời giải dạng dàn ý nêu tăng/giảm/đi ngang, đổi thứ hạng và điểm phần trăm; không đoán năm giao cắt hoặc nguyên nhân ngoài dữ liệu. Khác bài line B4 có ba chuỗi cùng tăng, và khác bài bảng giao thông so hai năm/bốn phương tiện. Không cần một biểu đồ bên ngoài để trả lời đề bảng này.

## Kiểm chứng

- Toàn track vẫn 295 câu. So đầu lô: 294 ID câu giữ nguyên; đúng một ID cũ mất và một ID mới thêm theo duyệt. Cả 562 thẻ, 54 lesson path, 29 library và 12 learn giữ ID, các file nguồn khác giữ hash. So mốc gốc trước toàn bộ review: hai ngoại lệ được duyệt là Reading cũ và Writing lần này; không có mất ID ngoài manifest.
- Worker chạy thân hàm `grade` thật: chuyển đúng stem/rubric/bài viết 161 từ tới grader stub; bài rỗng bị chặn, grader lỗi trả chưa chấm thay vì giả điểm. Điểm 8/10 là fixture cố định, không chứng minh chất lượng bài mẫu hoặc chất lượng chấm AI thật.
- React nhập bài qua textarea và hiển thị lời giải/feedback ở sáu chế độ: portrait 390×844, landscape 844×390, desktop 1440×1000, mỗi cỡ light/dark. Không dùng chọn đáp án thay bài viết. Không lỗi JS/tràn ngang toàn trang; đã xem ảnh mobile. Không kiểm mọi hit target, bàn phím điện thoại thật hoặc accessibility.
- `npm run validate` và `npm run content:check` đều exit 0 cho workspace sau sửa.

Bằng chứng trong [thư mục lô](practice/runtime-evidence/2026-12-05-approved-writing-table/): bản trước, receipt áp dụng, audit ID toàn track, Worker và sáu ảnh/render. [Manifest](practice/runtime-evidence/approved-question-migrations.json) ghi cả hai ngoại lệ. `audit_track_v2.py` chỉ cho phép mapping Writing cụ thể khi không có kept-partner; các cặp trùng vẫn phải giữ partner như trước. Helper cũ giữ nguyên theo phạm vi lịch sử.

Không seed/deploy hoặc sửa code app. Khi phát hành sau này cần giữ hàng cũ cho lịch sử và retire khỏi pool mới theo cơ chế đã duyệt; manifest nguồn không tự chạy việc đó. Không khẳng định toàn track hết trùng ý hoặc đã nghiệm thu: 15/30 URL nguồn vẫn chưa xác minh trực tiếp vì challenge/timeout, và năng lực người học chưa được đánh giá qua lô này.
