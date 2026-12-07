# Review bài giảng nền tảng — lô đầu của de

Đã review bốn learn đầu trong chapter `A1 · Nền tảng` và bốn bài library gốc
liên quan. Đây là lô đầu, chưa phải nghiệm thu toàn bậc A1 hoặc toàn track.
Giữ ID learn, node, cạnh, câu tự kiểm và chỉ mục đáp án; giữ bốn slug library
gốc. Tách nội dung dài thành bốn phần nối tiếp, có liên kết hai chiều và
thêm tài nguyên vào đúng lesson path đang liên kết phần gốc.

## Từng bài

| Learn / library gốc | Phát hiện và sửa | Thực hành riêng |
|---|---|---|
| aussprache-alphabet / pronunciation-spelling | Bỏ hứa hẹn một nhóm quy tắc đủ cho mọi từ; giới hạn ch/sp/st/s; phân biệt tên chữ và âm trong từ; r rung đầu lưỡi không tự là sai, nguyên âm dài/ngắn không chỉ dựa số chữ phụ âm. | Learn: đánh vần tên giả và ba từ có âm khó. Library: đọc phiếu chỉ dẫn lớp học; có bản thu/mẫu so và tiêu chí tự kiểm. |
| artikel-genus / gender-plural | die số nhiều có phạm vi Nominativ/Akkusativ; phân biệt hậu tố thật với chữ cuối giống nhau; -um/-ment có ngoại lệ; không coi mọi từ thời tiết hay bia rượu đều giống đực; số nhiều tùy nghĩa, đuôi -s không chỉ từ mượn. | Learn: phân loại Apfel/Fenster/Tasche. Library: danh mục mua bàn/ghế/sách/đèn; nhận giống gốc và dạng số nhiều. |
| sein-haben-praesens / present-sein-haben | Không coi wir/sie luôn trùng nguyên mẫu: sein là ngoại lệ; laufen đổi au→äu; nghề có bổ nghĩa có thể có mạo từ; xưng Sie không chỉ dựa tuổi; chữ hoa đầu câu không đủ phân biệt sie/Sie. | Learn: Nam 30 tuổi/giáo viên/khát và đổi ngôi. Library: hồ sơ Mai ở Bonn và bảy câu ngôi sie/ich. |
| satzstellung / verb-position | V2 đếm thành phần, không đếm chữ; bỏ “luôn luôn” ngoài loại câu đang xét; thứ tự trạng ngữ là gợi ý; khung phải không luôn là chữ cuối; lời yêu cầu không chỉ xóa -st. Bỏ các cách hỏi ngữ điệu tự nhiên khỏi vai trò phương án sai tuyệt đối. | Learn: đổi câu, hỏi xác nhận/hỏi giờ. Library: thông báo lớp sáu câu, rồi chọn lời nhờ theo du/Sie. |

Đã sửa 32/32 bước và 7 mục tự kiểm ở bốn learn; giữ 12 câu hỏi và chỉ mục
đáp án của các mục này. Ví dụ có nghĩa Việt; dạng sai được nêu là lỗi để đối
chiếu. Bảng và phần giải thích được giữ, sửa đúng phạm vi, không thay bằng
vài gạch đầu dòng ôn tắt.

## Các phần library sau khi chia

| Slug | Số nhóm từ theo khoảng trắng |
|---|---:|
| pronunciation-spelling | 868 |
| pronunciation-consonants-practice | 756 |
| gender-plural | 718 |
| plural-meaning-and-practice | 680 |
| present-sein-haben | 675 |
| sein-haben-and-introductions | 689 |
| verb-position | 727 |
| sentence-frames-and-requests | 754 |

Đếm nhóm theo khoảng trắng là kiểm kích thước biên tập, không phải số từ
ngôn ngữ học tiếng Việt. Text đã review trước khi chia được giữ đầy đủ qua
hai phần; các thay đổi câu chữ/kiến thức và thêm nghĩa đều có trước/sau trong
JSON. Tiêu chí tự kiểm không phải kết quả năng lực của người học thật.

## Lỗi runtime và render phát hiện thêm

Lượt render đầu dừng ở Akkusativ với lỗi React nhận object làm child.
Nguyên nhân: sáu mục `learn` trong Akkusativ/Dativ/Nebensätze chứa `: ` nhưng
chưa quote, nên YAML tạo mapping. Đã quote sáu chuỗi, giữ nội dung và ID.
Sửa kiểu dữ liệu không đồng nghĩa đã review ngữ nghĩa cả ba bài đó.

Sau đó đã chạy đủ 14 bài/110 bước: 234 trạng thái desktop/mobile/dark và
14 kiểm chuyển động. Lượt đầu tìm 40 lần lỗi hình học ở bốn bài: nhãn
phát âm đè node, nhãn chọn sein đè thời gian, nhãn tính từ vượt viewBox,
node Schluss bị cắt phía dưới. Chuyển ba nhãn vào note của bước tương ứng
và dịch node Schluss từ y=58 về 55; giữ cạnh/node ID và ý giải thích.
Việc dịch riêng Schluss sau đó gây năm lần chồng với Bitte/Frage; đã giãn
lại cả cột và hai node phụ mà không thay nội dung hoặc ID. Kết quả bản cuối
phải đọc từ `practice/runtime-evidence/final-all-diagrams-corrected/`,
không dùng kết quả cũ có lỗi để tuyên bố đạt.

Tám article được render qua React/Markdown/CSS thật ở ba chế độ (24 trạng
thái), không tràn trang hoặc lỗi JavaScript. Các fixture chặn API ghi tiến
độ; không seed hoặc ghi D1. Bốn audio nguồn đã phát hết, xem source-audit.md.

## Chưa xong và đề xuất code riêng

- Còn 10 learn và 11 library gốc cần review ngữ nghĩa; 20 deck/681 thẻ,
  125 dòng câu hỏi, 29 path lesson, month/blueprint/mốc chưa hoàn tất.
- Hai đề thay Q9/Q10 đã được duyệt và áp dụng; giữ Q11 cùng ID gốc, số ID
  phân biệt 123 → 125. Audit đạt tính duy nhất chính xác, nhưng chưa hoàn
  tất review ngữ nghĩa toàn bộ ngân hàng.
- Cần kiểm độc lập Goethe blueprint hiện hành, nguồn bài thi nghe/nói,
  điểm đạt và khác biệt giữa quiz nội bộ với kỳ thi chính thức.
- Đề xuất bổ sung validator kiểm mọi phần tử `learn` phải là string và
  phát hiện va chạm ID từ stem trước khi seed. Chưa sửa code ngoài track;
  các script trong practice đã kiểm riêng trường hợp cụ thể này.

Các file authoring một lần có guard chống chạy lại. Bản nháp helper library
đã dừng vì một chuỗi thay không khớp; chỉ các file do helper vừa ghi được
phục hồi từ snapshot, rồi helper được đổi sang kiểm đủ trước khi ghi. JSON
hiện hành kiểm được nguồn gốc, text, nội dung trước/sau và hash từng đầu ra.

## Kết quả cuối của lô

`check_render_evidence.py` đã đạt: đủ 14 learn/110 bước/234 trạng thái,
14 chuyển động, không lỗi hình học/JavaScript, hash khớp nguồn hiện hành;
đủ tám library/24 trạng thái và bốn audio phát hết. Đã xem trực tiếp ảnh
desktop sơ đồ email và ảnh mobile bộ giống danh từ, gồm ảnh kéo sang phải.
Canvas mobile có cuộn ngang chủ động; không khẳng định toàn bộ sơ đồ vừa
khung nhìn ban đầu hoặc đã thử cử chỉ tay trên điện thoại thật.

`npm run validate` và `npm run content:check` đều exit 0 sau thay đổi cuối.
Script bảo toàn giữ 681 ID thẻ, 123 ID câu hỏi gốc, 29 path lesson, 15 slug
library gốc và 14 learn; thêm bốn slug nối tiếp. Sau quyết định duyệt hai
câu hỏi, có 125 dòng/125 ID: 123 dòng khác nguyên trạng và hai ID mới đúng
phạm vi duyệt. Không từ tính duy nhất chính xác suy ra mọi câu đều hết
trùng ý. Không seed/deploy.
