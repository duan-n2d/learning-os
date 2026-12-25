# Code cần cân nhắc trước archive thẻ trùng — chỉ review

Không sửa app, schema, migration hoặc seed. Chưa duyệt archive11 thẻ trong [duplicate review](semantic-duplicate-review.md).

## Bằng chứng từ code hiện tại

1. `migrations/0001_init.sql` định nghĩa `card_state.card_id` và `review_log.card_id` tham chiếu cards với `ON DELETE CASCADE`. Route DELETE trong `worker/index.ts` xóa card row; không dùng route này để loại thẻ trùng nếu yêu cầu giữ lịch sử.
2. Route GET `/decks/:id` trong `worker/index.ts` lấy mọi card của deck, không lọc `suspended`. `src/screens/Deck.tsx` chỉ lọc theo chuỗi tìm kiếm, vẫn render card suspended với nhãn tạm ẩn. Counts ở track/deck có chỗ lọc suspended, nên set suspended chỉ dừng/ẩn ở một số ngữ cảnh, chưa là retirement thống nhất.
3. `scripts/seed.mjs` upsert cards theo ID, cập nhật back/reading/example/tags/position, không có bước prune card tương đương bài library. Chỉ bỏ card khỏi YAML không chứng minh card cũ sẽ biến mất khỏi database/màn hình sau seed.

Đây là static source review, chưa chạy browser hoặc database migration cho archive. Hash các file trên được lưu trong receipt, không dùng code release cũ thay trạng thái hiện tại.

## Đề xuất trước khi triển khai được duyệt

Phân biệt retirement của nguồn seed với suspension do người học chọn. Có thể dùng retirement registry/flag được migration quản lý; **chưa chọn schema mới hoặc thêm field vào YAML**. API danh sách/học/tìm kiếm/counts phải cùng định nghĩa card đang hoạt động, trong khi history vẫn truy cập được row/ID gốc. User suspension không bị seed tự gỡ hoặc đổi thành retirement.

Giữ nguyên IDs keeper và retired card trong database; không cộng/trộn FSRS state của hai thẻ như thể hai lần ôn cùng item. Nếu cần mapping retired→keeper để giải thích cho người học thì mapping riêng, không tự chuyển state. Source đã bỏ duplicate phải khớp registry, seed lặp không hồi sinh retired item và không chạm card user/AI không thuộc phạm vi.

Trước seed thật: chạy migration/seed trên database fixture riêng có một card active, một duplicate, state và review_log; chứng minh history không mất, card retired vắng ở active lists/scheduler, user-suspended vẫn có semantics riêng, keeper không đổi ID, seed lần hai không thay kết quả. Hiện chưa có bằng chứng các điều kiện này đã đạt; không viết migration hoặc chạy seed chỉ để đánh dấu archive xong.
