# Review viết và render zh — phạm vi chưa phân bậc

Báo cáo này ghi đợt đầu. Bằng chứng hiện hành và phần sửa đủ 12 learn nằm
ở learn-lecture-review.md, review-progress.md và lecture-review-validation.json;
không dùng các số đếm snapshot bên dưới làm số đếm mới nhất.

Khung HSK đang chờ người dùng chốt. Đợt này sửa lỗi ngôn ngữ/chấm/render độc
lập với lựa chọn ấy,không coi nhãn cấp hiện có là kết quả đã xác minh đúng cấp.

## Năm câu viết đã rà

| Câu | Lỗi/giới hạn trước | Sửa và kiểm |
|---|---|---|
| Tự giới thiệu | Rubric tiếng Anh,mẫu không có 的 dù đề yêu cầu,chấm nét viết từ input gõ. | Rubric Việt3/4/3điểm,nhiệm vụ sáu ý,không chấm nét viết;model giả định6câu/62chữ có 的/很 và bản dịch. |
| Cuối tuần | Lời giải giản lược quá khứ→了,phủ định quá khứ→没;model chưa đủ khoảng chữ. | Giải thích thể theo nghĩa,không buộc 了 mọi động từ;model6câu/86chữ,giữ 了 và 因为…所以…,có nơi/việc/người/cảm nhận. |
| Sắp xếp bốn câu | Dễ chấm một trật tự duy nhất,dù đề 比 không cho hướng so sánh;trừ dấu câu chưa rõ mức. | Chấp nhận cả 我比他高/他比我高 và biến thể chủ đề đúng;4×2.5điểm,dấu câu thiếu không làm cả câu0.Kiểm7 phương án dùng đủ mảnh từ. |
| Mời ăn tối | Công thức phương tiện sai 坐/走+địa điểm;thưởng 吧 dù đề không buộc. | Phân biệt 坐+phương tiện với đi bộ;giữ ràng buộc 吗/呢 và 在/离.Model6câu/80chữ có thứ sáu,giờ,nơi,phương tiện và hỏi lịch. |
| So sánh hai nơi | Model gán giá/phương tiện/thời tiết chung cho hai thành phố thật không có nguồn;rubric tự nhận cấp HSK. | Model hai nơi A/B giả định,7câu/109chữ,đủ ba trục và 比/没有/虽然…但是…;không dùng số liệu mẫu như dữ kiện thật. Chưa gán cấp. |

Các số chữ đếm ký tự Hán,không tính dấu câu;số câu đếm 。！？ trong mẫu hiện tại.
Mẫu có bản dịch Việt nhưng không được coi là bài làm của người học. Không có
lượt AI grading. Mỗi stem/type/difficulty/ID giữ nguyên. Dữ liệu trước/sau và
bốn mẫu ở practice/runtime-evidence/writing-review.json.

## Phát âm và cách chấm pinyin

Câu 女 còn nhận nü/nv thiếu thanh. Đã giữ nǚ/nü3,có giải thích chữ v chỉ là
cách gõ IME,không coi nó là pinyin đủ dấu. Dùng actual normalize trong worker
và accepted answers đọc từ YAML,kiểm caron ghép/tách,breve,ü,số thanh và dạng
thiếu dấu.Không gọi AI fallback nên không kết luận mọi lượt AI sẽ chấm đúng.

Bài tones-and-tone-change đã sửa mô hình cao độ tương đối,không đồng nhất
thanh4 với thanh nặng Việt,không đổi mọi chuỗi ba thanh3 thành2+2+3. Tách
chính tả giữ nguyên điệu 一/不 với ký hiệu đọc biến điệu để luyện. Bài hiện854
nhóm từ,giữ slug/ID;chưa phân lại cấp HSK. Những bài phát âm khác vẫn cần rà kỹ.

## Năm learn sửa trong đợt này

| Learn | Sửa ngữ nghĩa/bố cục |
|---|---|
| zh-pinyin-basics | Bỏ mệnh đề mỗi chữ luôn đúng một âm tiết,nêu ví dụ儿化;giải thích ü và IME,mẫu y/w;nhãn cạnh đứng đầu chuyển vào note. |
| zh-strokes-radicals | Nhãn cạnh đè node chuyển vào note,giữ vai trò gợi nghĩa và tránh đoán chắc nghĩa mọi chữ. |
| zh-zai-qu-lai | Nhãn sau danh từ nơi chuyển vào note với 桌子上,chưa coi toàn bài đã xong review ngữ pháp. |
| zh-write-message | Sửa quy tắc tuyệt đối thời gian/nơi,因为/所以,很 và了;đổi distractor vốn là câu địa điểm đưa đầu có thể đúng. |
| zh-tones-sandhi | Bỏ lời hứa biết sáu thanh Việt là học dễ;giới hạn đường thanh3 cuối câu;thêm số thứ tự và phân biệt ghi âm/ghi chính tả. |

Snapshot render đầu có42 lỗi hình học ở33 trạng thái,thuộc ba bài có nhãn
cạnh đè node. Sau sửa,rerender đủ12learn/206trạng thái (desktop/mobile mọi
bước,dark bước cuối),motion12bài đạt,không lỗi JavaScript hoặc page overflow.
Đã xem ảnh desktop pinyin để kiểm chữ Hán hiển thị được,không chỉ dựa vào DOM.

Library:16bài/48trạng thái desktop/mobile/dark đạt.Bài tone sửa có report mới
riêng;checker loại hash cũ của nó khi hợp nguồn hiện hành. Đây là kiểm render,
không thay cho review ngữ nghĩa/cấp của cả16bài.

## Phần còn lại

446thẻ chưa review chi tiết từng trường,115thẻ chưa có han_viet cần đối chiếu
chứ không tự bổ sung.Tiếp tục các library/learn còn lại,hai bài quá dài cần
tách,sơ đồ cần kiểm lại nếu nguồn đổi. Phân bậc/mock/project chờ khung HSK;
bốn stem đề thay chờ duyệt riêng trong question-review-decisions.md.
Không seed/deploy,D1 writes,đặt dịch vụ hoặc đánh giá nghe/nói người học.
