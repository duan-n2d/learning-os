# Review bảy bài library gốc còn lại

Đã đọc đủ bảy bài và sửa trực tiếp, giữ slug gốc. Mỗi bài dài được chia
thành hai phần nối nhau; 14 bài kết quả dài 500–895 nhóm từ, có ví dụ,
pinyin, nghĩa Việt và tự kiểm. Cùng với các đợt trước, đủ 16 bài gốc đã
được đọc rà và chỉnh nội dung, hiện thành 30 bài. Việc này chưa chứng minh
toàn track đã phân bậc đúng hoặc các learn đều nhất quán với bản library mới.

| Bài gốc | Sửa chính | Phần nối tiếp |
|---|---|---|
| ba-sentences | Dạy nhận cụm kết quả/vị trí trước bài 把; phân biệt 给 chỉ người nhận, đối tượng trừu tượng và phạm vi phủ định. Không cấm mọi tân ngữ có 一. | ba-negation-and-practice |
| bi-comparisons | Không coi 不比 và 没有 đồng nghĩa hay tự gán tần suất; giới hạn quy tắc 很/最 theo mẫu. Thay khái quát khí hậu hai thành phố bằng dữ liệu giá giả định. | comparisons-equality-and-practice |
| numbers-and-money | Phân biệt số lượng, mã số, giá; không chấm sai mọi yī trong số điện thoại; tiền ít vẫn hỏi 多少钱 và có thể nói 几块钱 theo ngữ cảnh. 斤 được giới hạn theo đơn vị đại lục. | money-shopping-and-practice |
| time-and-dates | Không coi 零 là bắt buộc trong mọi cách nói phút; ưu tiên 两点 mà không suy đổi mọi 二. Phân biệt lịch ngày, giờ và thời lượng, thêm pinyin cho hội thoại. | dates-schedules-and-practice |
| pinyin-initials-finals | Có âm tiết không thanh mẫu; y/w là cách viết, không tự thêm vào bảng 21. Bật hơi khác hữu thanh; âm xát không ép kín lưỡi; không kéo dài phụ âm để thay toàn bộ vần i đặc biệt. | pinyin-finals-and-spelling |
| stroke-order-rules | Bổ sung nét móc xiên thứ năm của 我; sửa 小 có sổ móc, giải thích phạm vi khẩu quyết và cách đếm nét gấp. | stroke-exceptions-and-practice |
| hsk-exam-and-study-plan | Bỏ khẳng định đã chọn HSK2.0 cho track và bảng thi cũ áp dụng chung; ghi snapshot hai trang chính thức theo ngày. Lịch tám tuần là ví dụ điều chỉnh được, không lời hứa đạt cấp. | study-plan-and-evidence |

## Kiểm chứng thực hành

Dữ liệu mua sắm là giả định: hai quyển vở × 12,50 tệ = 25 tệ; 1 kg táo
theo 2 đơn vị 市斤 × 5 tệ = 10 tệ; tổng 35 tệ, đưa 100, nhận lại 65.
Cùng loại vở ở cửa hàng kia giá 15 tệ, chênh 2,50. Script chạy Decimal,
không lấy giá thị trường hoặc gửi giao dịch.

Lịch giả định 07/12/2026 được kiểm bằng thư viện lịch: thứ Hai, đến 14:55
trước buổi 15:00 năm phút; kết thúc 16:30 nghĩa là 90 phút. Hai lịch học
56 và 32 buổi × 25 phút lần lượt là 23 giờ 20 và 13 giờ 20. Không dùng phép
trừ số thập phân để tính giờ, không coi những tổng này là số giờ bảo đảm
đạt HSK. Kết quả ở `practice/runtime-evidence/final-practice-check.json`.

Đã tải dữ liệu Hanzi Writer tại commit cố định
`68d10a4b21150cae5e1ebbd223eed289cf32d90c`, kiểm số nét của 我/十/小/国/学/女/水
lần lượt 7/2/3/8/8/3/4. Giữ giấy phép Arphic cùng dữ liệu chưa sửa. Dựng
chuỗi hình từ các đường nét nguồn và render 35 bước ở desktop/mobile,
tổng 70 trạng thái. Đã xem riêng ảnh bước năm của 我: nét mới là móc xiên
bị thiếu trong danh sách cũ. Đây là kiểm mẫu tham chiếu, không quan sát
đường bút hoặc chấm chữ viết của người học; không suy hướng nét từ một
ảnh tĩnh. Dữ liệu, HTML, ảnh và hash ở `practice/runtime-evidence/stroke-reference/`.

## Thông tin kỳ thi có phạm vi

Snapshot ngày 03/12/2026 dẫn hai trang cấp thi chính thức; trang cấp 2 có
phần Viết và thang điểm khác bảng cũ. Ba URL được GET trực tiếp đạt 200;
hash phản hồi chỉ chứng minh lần truy cập, không tự xác minh các ô bảng.
Các ô đã được đọc thủ công từ nội dung trang qua công cụ web.

Không suy ngày triển khai từ route thông báo rỗng, không chuyển toàn bộ
track sang HSK3.0 và không lấy bài thi trong ứng dụng làm bản sao đề thật.
Khung HSK, phân bậc, tag, trọng số mock và các mốc còn chờ quyết định/đối
chiếu. Bốn đề thay stem cũng chưa áp dụng. Không seed/deploy hoặc ghi D1.

## Kiểm hiển thị và phần tiếp theo

14 bài kết quả đã render đúng nguồn ở desktop/mobile/dark: 42 trạng thái,
không tràn trang hoặc lỗi JavaScript. Hash loại các báo cáo cũ của bài đã
đổi nội dung; toàn bộ 30 library hiện hành có 90 trạng thái được kiểm.
Nguồn 12 learn vẫn khớp bộ render 206 trạng thái, nhưng còn lỗi nội dung
cần sửa, ví dụ lượng từ luôn bắt buộc trong zh-numbers-measure và diễn
giải bộ thủ quá tuyệt đối trong zh-strokes-radicals. Lượt tiếp theo phải
rà/sửa learn rồi render lại nguồn thay đổi; không lấy việc hiển thị đạt
làm bằng chứng ngữ pháp đã đúng.

Lượt đối chiếu learn đã được thực hiện sau báo cáo đợt library này; xem
learn-lecture-review.md. Bộ render nguồn mới vẫn đủ 12 bài/206 trạng thái,
nhưng có hash và bản ghi sửa riêng; không tái dùng hash learn cũ sau sửa.
