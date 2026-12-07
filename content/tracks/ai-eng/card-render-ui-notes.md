# Ghi chú UI khi review thẻ AI

Hiện hành2026-12-05: đã sửa entry chat của Review vào luồng phía trên, kèm sửa phím tắt khi chat mở.
[Báo cáo sửa và phạm vi kiểm](review-chat-layout-fix.md),
[receipt tổng hợp](practice/runtime-evidence/review-chat-layout/final-check.json).
30 ca layout,1.668 hit-test điểm rating,3 trạng thái không có thẻ và2 ca keyboard cuối đạt;
đã xem ảnh trước/sau. Chưa seed/deploy. Các ghi chú dưới đây là bằng chứng lỗi trước sửa.

## Lịch sử: nút chat nổi che một phần lịch ôn trên mobile

Đã tái hiện trên Review thật với thẻ Metadata filter trong RAG, viewport390×844,
light theme, fixture không ghi SRS/D1. Source và back/example đều hiển thị đúng;
không có overflow ngang hoặc lỗi JS.

Tại scrollY0, dòng preview của nút Thuộc rồi nằm ở y802–822.
Hit-test ba điểm trên dòng cho thấy điểm bên phải nhận `.chat__fab`, không phải preview.
Nút chat fixed54×54, z-index90 che một phần chữ trong ảnh đã kiểm.
Khi cuộn hết xuống scrollY114, preview lên y688–708 và không điểm nào bị che.
Vì vậy đây là che nội dung ở một vị trí cuộn, **không phải** mất nút hoặc không thể hoàn tất ôn.

Kết quả đo và hash probe tại
[mobile-control-overlap.json](practice/runtime-evidence/b3-card-review/mobile-control-overlap.json).
Probe bổ sung kiểm hit-test cho ca này; bộ render chính chỉ kiểm text/overflow ngang,
không được dùng để kết luận mọi control không bao giờ bị overlay.

## Đề xuất tại thời điểm trước sửa

Trên màn hình Review mobile, cân nhắc đặt entry chat trong toolbar/luồng nội dung thay vì
nút fixed ở góc dưới; giữ nút “Hỏi AI về thẻ này” và các rating luôn có vùng đọc/bấm rõ.
Phương án khác là cơ chế tránh các control quan trọng theo viewport, nhưng cần kiểm thêm
scroll/keyboard/safe-area. Chỉ thêm bottom padding không ngăn mọi va chạm ở vị trí cuộn trung gian.

Các vị trí code liên quan: `src/components/LazyChatBubble.tsx`, `src/components/ChatBubble.tsx`
và phần `.chat__fab` trong `src/styles/screens.css`. Ở lượt B3 khi đó chưa sửa các file này;
lượt sửa mới và hai guard bàn phím được mô tả riêng tại báo cáo phía trên, không gọi AI/D1 để kiểm.
