# Sửa nút chat che lịch ôn và xung đột phím tắt

Cập nhật phát hành: UI này đã commit/push/deploy ở `6a3a700`, [workflow thành công](https://github.com/duan-n2d/learning-os/actions/runs/47384066911).
Production đạt30 ca giao diện/1.668 điểm rating và2 ca keyboard; HTML/ba bundle JS khớp bản kiểm,
health OK, ID D1 trước/sau không đổi. Báo cáo bên dưới giữ phạm vi bằng chứng lúc review trước release;
“chưa deploy” ở cuối là trạng thái lịch sử. Hai bài B1 bổ sung sau đó chưa được phát hành.

Đã sửa trong worktree ngày2026-12-05. Ở màn hình Ôn tập, entry **Hỏi AI** nằm trong thanh phía trên thay vì nút nổi che góc phải dưới. Các trạng thái đang tải, lỗi và hết thẻ vẫn có entry mở chat. Chat được tải khi người dùng mở; đóng rồi mở lại hoặc đi từ trang Ghi chú về Ôn tập đều hoạt động trong ca kiểm.

Các file sửa: [Review](../../../src/screens/Review.tsx), [launcher tải chậm](../../../src/components/LazyChatBubble.tsx), [khung chat](../../../src/components/ChatBubble.tsx). Dùng cùng cơ chế sự kiện mở UI như palette hiện có; không thêm field nội dung/schema hoặc gắn AI vào thao tác chấm thẻ.

## Bằng chứng trước/sau

Đã tái hiện bằng Review React thật trên Vite4182 với thẻ Metadata filter trong RAG tại390×844. Có hai điểm lấy mẫu bị nút chat che ở các vị trí cuộn đã thử. [Ảnh trước](practice/runtime-evidence/review-chat-layout/before-mobile.png) cho thấy phần lịch ôn dưới Thuộc rồi bị phủ; [ảnh sau](practice/runtime-evidence/review-chat-layout/after-mobile.png) cho thấy entry chat nằm phía trên. Nội dung thấp hơn viewport vẫn được cuộn để đọc, không được coi là overlay.

| Kiểm | Phạm vi | Kết quả |
|---|---|---|
| Layout |3 thẻ thật: Metadata filter, Function calling, một thẻ tiếng Pháp;5 viewport ×2 theme|30 ca đạt|
| Hit-test mức nhớ |Nhãn và dòng lịch ôn của4 rating ở các vị trí cuộn lấy mẫu|1.668 điểm không bị che|
| Viewport |320×640,390×844,768×1024,844×390,1440×1000|Không overflow ngang trong ca kiểm|
| Chat lifecycle |Mở, đóng, mở lại; mở chat ở Ghi chú rồi quay lại Ôn tập bằng SPA|Entry và panel hoạt động, rating không bị FAB che|
| Review chưa có thẻ |Loading, error, empty ở390×844 light|Mở chat được ở cả3 trạng thái|

Khung chat mở là panel phủ nội dung theo thiết kế. Hit-test rating thực hiện khi chat đóng. Không suy từ các ca này rằng mọi control trên mọi trang/mọi vị trí cuộn đều đã được kiểm.

## Hai lỗi bàn phím đã tái hiện và sửa

1. Khi chưa lật thẻ, focus nút chat rồi Space bị phím tắt toàn trang bắt và lật thẻ thay vì mở chat. Handler nay nhường Space/Enter cho button/link có focus; Space trên nút Lật thẻ vẫn lật theo hành vi native.
2. Khi đã lật và chat đang mở, focus nút Đóng rồi nhấn4 vẫn gọi rating phía sau. Handler nay tạm bỏ phím tắt ôn khi có khung chat mở. Nhập1234 trong textarea không chấm thẻ; sau đóng chat, phím4 trên vùng học vẫn chấm đúng.

Hai lỗi đều được tái hiện trước sửa bằng API fixture. Hai viewport390×844 và1440×1000 kiểm lại sau sửa đạt; toàn bộ POST rating được chặn tại fixture, không ghi lịch ôn thật. Không gọi AI thật. Các kiểm xác nhận thuật toán rate vẫn được gọi ở đúng thao tác sau đóng chat, không chỉ nhận không có request nào.

## Checks và giới hạn

`npm run validate`, `npm run content:check`, `npm run typecheck`, `npm run build` đều exit0. [Receipt tổng hợp](practice/runtime-evidence/review-chat-layout/final-check.json) giữ hash source/check/log và snapshot trước/sau. Checker chỉ đọc: `python content/tracks/ai-eng/practice/check_review_chat_fix.py --check`.

Ba mươi ca layout chạy trước chỉnh hai dòng guard bàn phím cuối. [Review source trước chỉnh guard](practice/runtime-evidence/review-chat-layout/Review-before-keyboard-fix.tsx) được lưu nguyên; checker xác minh source cuối chỉ khác đúng hai guard, không đổi markup/style giữa hai lượt. Hai ca keyboard/control cuối chạy trên source hiện hành. Không ghi lại receipt layout cũ để nhận đã chạy cả30 ca ở phiên bản cuối.

Đã xem ảnh mobile trước/sau. Trình duyệt là Chrome desktop với viewport emulation, chưa kiểm bàn phím ảo, safe-area hay công nghệ hỗ trợ trên thiết bị thật. Bằng chứng first-pass của324 thẻ/350 câu giữ phiên bản lịch sử; lượt này không tự nhận đã render lại toàn bộ972 presentation.

88 nguồn học AI và các ID hiện hành không đổi. Các proposal trùng ý/migration vẫn chưa áp dụng. Chưa seed, commit hoặc deploy lượt sửa UI này.
