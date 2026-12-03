# Trùng câu và chính tả: giữ ID, ngoại lệ đúng hai câu đã duyệt

Snapshot ban đầu có **88 dòng câu hỏi nhưng 87 ID khác nhau**. Hai dòng grammar
index 5 và 13 cùng stem `Hier, nous ___ au cinéma.`, cùng đáp án sommes allés và
cùng ID `s_3fa9be4e4f838de9`. Index 13 là bản đứng sau, được giữ làm cơ sở bộ lựa chọn; gộp
giải thích từ index 5, đặt difficulty 2 vì cần trợ động từ và hòa hợp.

| Trước | Sau | ID |
|---|---|---|
| Hai dòng cùng câu, cùng ID; difficulty 2 và 1 | Một dòng canonical, difficulty 2 | `s_3fa9be4e4f838de9` giữ nguyên |

Không cần đổi stem, thêm thẻ hay migration để giải quyết cặp này. Đây là xóa một
dòng trùng của cùng ID, không làm mất một ID gốc. Baseline-ids.json giữ cả hai dòng
để kiểm lại nguồn, còn script so sánh theo tập ID báo 87/87 câu gốc được giữ.

Vocabulary index 6 giữ stem/ID, bỏ đáp án `soixante dix` không gạch nối; giữ đúng
`soixante-dix` cho phạm vi tiếng Pháp ở Pháp. Thay đáp án không thay input tạo ID.
Năm câu text gốc được bổ sung explanation về dấu phụ và giới hạn so khớp.

Đã kiểm fast path từ hàm normalize thật của worker: école khác ecole; Unicode
ghép/tách tương đương; chữ hoa/thường và dấu câu ở rìa được chuẩn hóa. Dấu nháy
thẳng/cong ở giữa từ và gạch nối không tự đồng nhất. Prompt AI yêu cầu dấu phụ,
nhưng không gọi AI để kiểm fallback. Evidence: practice/runtime-evidence/a1/answer-normalization.json.

Đã đọc cả 87 câu khác nhau và sửa các lỗi đáp án/rubric/distractor; hai mục cần đổi stem được áp dụng ở phần dưới. Thẻ gốc đã được review đủ 623; không suy exact-match 0 là chứng minh hết mọi chồng lấn kiến thức.
Không seed/deploy.

## Hai thay thế bổ sung đã được duyệt và áp dụng

Người dùng đã duyệt cả hai thay thế dưới đây, ghi old→new và không seed. Đã áp
dụng đúng stem/options/answer trong bản đề xuất. Câu giờ mới hỏi 12:30 và chấm Vrai;
câu hôtel mới hỏi nghĩa libre, giữ câu nhận diện đặt phòng còn lại. Không ghi DB.

| Mục | ID cũ | ID mới thực tế | Cách xử lý |
|---|---|---|---|
| vocabulary | `s_def6a87658329657` | `s_7fb0ebcbe524d004` | Câu 11 và 19 cùng hỏi chọn hôtel từ tình huống đặt chambre. Giữ câu 11; câu mới kiểm libre = còn trống, khác gratuit = miễn phí. |
| comprehension | `s_e1bd9001e0db6787` | `s_7b94c1dda3bd240f` | Câu cũ chấm Faux cho ouverte le samedi après-midi dù giờ mở 9–13 chứa 12–13. Hỏi 12:30 để loại mơ hồ; câu cùng đoạn về số sách giữ nguyên. |

### vocabulary

Cũ: Je cherche une chambre libre. Je réserve dans un ___.

Mới: À l’hôtel, la réception dit : « Il reste une chambre libre à 80 euros la nuit. » Ici, « libre » signifie :

Đáp án: disponible. Giữ type single, difficulty 2.

### comprehension

Cũ: Bibliothèque municipale — Horaires
Du mardi au vendredi : 10 h – 18 h
Samedi : 9 h – 13 h
Fermée le dimanche et le lundi.
Prêt : 5 livres maximum pour 3 semaines.

« La bibliothèque est ouverte le samedi après-midi. »

Mới: Bibliothèque municipale — Horaires
Du mardi au vendredi : 10 h – 18 h
Samedi : 9 h – 13 h
Fermée le dimanche et le lundi.
Prêt : 5 livres maximum pour 3 semaines.

« Le samedi, la bibliothèque est encore ouverte à 12 h 30. »

Đáp án: Vrai. Giữ type single, difficulty 1.

Bản đề xuất lưu tại pending-question-replacements.json nay được đánh dấu đã áp dụng. Manifest chính thức: practice/runtime-evidence/approved-question-migrations.json. Script audit chỉ chấp nhận đúng hai ID thay thế này; ngoài danh sách vẫn phải giữ ID gốc.

## Kiểm ID hiện hành

Baseline có 88 dòng/87 ID câu khác nhau. Giữ 85 ID và thay đúng hai ID được duyệt;
cặp duplicate cùng ID đã gộp trước đó không tạo mất ID thứ ba. Thẻ, lesson, library
và learn gốc giữ ID. Không seed/deploy. Báo cáo máy đọc ở
practice/runtime-evidence/approved-question-id-check.json.

## Sau đợt B1

Thêm54 quiz/một essay B1;không thay thêm stem gốc. Báo cáo ID hiện hành giữ85/87
ID câu baseline và thay đúng hai ID được duyệt trước,giữ623 ID thẻ/31 ID lesson
gốc. Các form mới không dùng lại ID form A1/A2. Không seed/deploy.

## Sau chương ngữ pháp B2

Thêm12 quiz B2,chưa thay thêm stem/ID gốc. Giữ623 ID thẻ,31 ID lesson và85/87
ID câu baseline;đúng hai old→new được duyệt vẫn là ngoại lệ duy nhất. Không
seed. Thêm mới không giao ID các form A1/A2/B1;không gọi đây là đủ gate B2.

## Hoàn tất B2

Thêm42quiz/một essay,cộng đợt đầu thành54quiz B2. Essay mới có ID`s_f254ff1542a32f62`.
Không thay thêm stem gốc,giữ85/87ID câu baseline và đúng hai old→new đã duyệt.
Tách library giữ toàn bộ15 ID bài gốc,không ảnh hưởng card/question IDs.
Không seed;so ID hiện hành trong approved-question-id-check.json.
