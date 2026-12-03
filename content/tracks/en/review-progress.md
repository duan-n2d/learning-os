# Tiến độ review

Data-eng đã sửa nội dung chính bậc 1–5, review 53 bài đồng bộ và ghi upstream-fixes.
Ba cặp câu hỏi gốc trùng ý đã thay một câu mỗi cặp theo duyệt, có bảng old→new.
Được phép sửa trực tiếp bài đồng bộ;
không push sang repo gốc, không seed/deploy.

English đã triển khai phần cốt lõi năm bậc: **562 thẻ, 295 câu hỏi, 54 lesson path,
29 library, 12 learn**. Giữ ID gốc: 537 thẻ, 83/84 câu, 28 lesson, 12 library và
12 learn; một ID câu được thay theo duyệt, không có thay đổi ngoài danh sách. Thêm 25 thẻ, 200 quiz, 11 essay chuyên dạng, 26 lesson và 17 library.
Đã rà 84 câu gốc; sửa distractor/rubric/explanation, thay một stem Reading theo
duyệt để loại câu trùng ý. Manifest và script kiểm old→new đã có; chưa seed.

Kiểm hiện hành: 12 sơ đồ/180 trạng thái, 29 bài/87 trạng thái UI, sáu SVG tải đúng
hash; audio sample chính thức phát hết 64.13 giây ở tốc độ 1. Script kiểm 15 form,
200 ID, tám checkpoint, 98 link library và reading của toàn bộ thẻ lexical đều đạt.
`npm run validate` và `npm run content:check` đều exit 0. Chưa seed/deploy.

Nguồn HTTP còn 15/30 URL chưa xác nhận trực tiếp do 403/timeout; ghi riêng trong
source-audit.md. Writing cũ index 3 bị loại khỏi nghiệm thu vì thiếu hình/mốc chưa rõ.
Tiếp theo review rồi sửa fr theo A1 → A2 → B1 → B2, sau đó zh → de và track chuyên môn.
Đây là tiến độ từng track, chưa hoàn tất goal toàn bộ repository.
