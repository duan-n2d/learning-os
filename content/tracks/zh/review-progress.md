<!-- month-review-current -->

## 2026-12-06 — kiểm tra khả dụng URL hiện dùng

Quét lại 25 URL ngoài duy nhất trong path/library/learn bằng GET trực tiếp, đọc một chunk rồi hủy stream: 25/25 trả HTTP 200. Đây chỉ xác nhận khả dụng; nội dung/ngữ pháp từng nguồn được ghi nhận trong các báo cáo review, không suy ra từ status. Bằng chứng: `practice/runtime-evidence/2026-12-06-source-recheck/source-links.json`. Chưa seed/deploy.

## 2026-12-05 — blueprint HSK 3.0 đã lập, chờ duyệt

[Blueprint/track point sáu bậc](hsk3-blueprint-and-track-points.md) trình toàn dải chín cấp, nêu rõ B1–B2 có nguồn sơ cấp để làm trước và B3–B6 còn là roadmap lớn. Có [ánh xạ 97 mục hiện có](hsk3-existing-content-map.md), đối chiếu 446 front với 11.000 dòng mục từ của syllabus chính thức, ngân sách học/thực hành tách riêng, chuỗi dự án và bảng difficulty/domain. Đây là kế hoạch chưa áp dụng: không đổi nhãn nguồn, front/stem/ID hoặc tự duyệt bốn đề thay stem. Các số mục từ khớp không là bằng chứng nắm nghĩa hoặc đạt cấp. Chưa seed/deploy; cần duyệt phạm vi và blueprint trước khi tái cấu trúc nội dung.

## 2026-12-05 — đã chốt HSK 3.0

Người dùng chọn **HSK 3.0 — 9 bậc**. [Quyết định khung](framework-decision-2026-12-05.md). Đã đối chiếu chuẩn/kỳ thi chính thức, lập blueprint sáu bậc và ánh xạ 97 mục; đang chờ duyệt, chưa gán lại level hoặc áp dụng bốn stem. Không khẳng định đã đủ chín bậc. Các ghi chú chờ chọn khung bên dưới thuộc lịch sử. Không seed/deploy.

Đã sửa hướng dẫn kế hoạch 30 ngày: phân biệt mốc tham khảo 60% với ngưỡng app 70%; tính lại lịch 720 phút và 740 phút khi một buổi được thay bằng bài viết/tự kiểm 50 phút (mock cần 40 phút liên tục). Giữ nguyên chỉ tiêu, danh sách bài/deck và ID; chưa đổi khung HSK hoặc app/schema. Render desktop/mobile/dark, validate/content:check đạt. [Chi tiết](month-lecture-review.md).

# Tiến độ zh

Đã chọn HSK 3.0 — 9 bậc; blueprint sáu bậc mới là đề xuất chờ duyệt, chưa
áp dụng. Bốn thay thế stem cũng chưa được áp dụng. Baseline446thẻ/101câu/
33lesson/30library (tách từ16slug gốc)/12learn vẫn giữ ID gốc,không seed/deploy.

Đã rà lại phép phân bổ difficulty trong blueprint: sửa làm tròn để mỗi bậc
khớp đồng thời tổng domain và tổng dễ/vừa/khó. Verifier mới kiểm hai lề,
bảng mục tiêu và addition floor; blueprint vẫn chờ duyệt, chưa áp dụng.

Đã đọc101 câu;22 câu sửa trường lựa chọn/đáp án/lời giải mà không đổi stem,
type,difficulty. Trong đó năm rubric viết đã chuyển sang tiếng Việt,chấm
văn bản gõ thay vì nét viết và nhận biến thể câu đúng. Bốn mẫu giả định đã
kiểm số chữ/số câu:62/6,86/6,80/6,109/7;đạt khoảng độ dài từng đề.

Đợt đầu rà/sửa năm learn và bài thanh điệu,không gán lại cấp HSK. Bỏ các khái quát
cứng về mỗi chữ=một âm tiết,了=quá khứ,tính từ luôn cần 很,câu nhấn mạnh 是
luôn sai,hoặc chuỗi ba thanh3 luôn2+2+3.Bài thanh điệu hiện854 nhóm từ.

Render đầu phát hiện42lỗi/33trạng thái ở ba sơ đồ. Đã chuyển nhãn cạnh phù
hợp sang note rồi chạy lại đủ12learn/206trạng thái/motion12bài,đạt.Libraries
hiện hành30bài/90trạng thái đạt,hash/bước/viewport khớp nguồn.Một ảnh pinyin
được xem trực quan để xác nhận chữ Hán hiển thị,không chỉ so số node.

Actual worker normalize được probe với accepted answers đọc từ YAML:caron
ghép/tách tương đương,breve khác caron,dấu thanh/ü được giữ,số thanh cần
variant rõ,IME nv không tự thành nǚ.Không gọi AI fallback hoặc chấm phát âm.
validate/content:check hiện hành đạt;không có ID bị mất/thay trái phép.

Chưa hoàn tất track: đã đọc rà đủ 446 thẻ, nhưng 96 trường Hán Việt còn
để trống cần cân nhắc/đối chiếu nếu phù hợp; 16 bài library gốc đã được
đọc rà và sửa; 12 learn cũng đã được đối chiếu ở đợt mới, còn ánh xạ
prerequisite theo khung và review path/mốc bậc.
Bài HSK đã ghi dữ kiện theo ngày; phân bậc/mock/project chờ duyệt blueprint
và đối chiếu cấp.Bốn đề thay old→new chưa áp dụng.Thông tin chi tiết ở
writing-and-render-review.md và practice/runtime-evidence/first-review-check.json.

## Đợt thẻ — hiện hành

Đã đọc rà đủ 446/446 thẻ trong 12 deck; 139 thẻ sửa trường.
Tổng cộng 32 reading, 112 back, 47 example và 22 han_viet thay đổi/bổ sung;
giữ mọi front/ID/tag. Bản ghi trước/sau có cho từng thẻ được rà.



Cập nhật 2026-12-06: đã thêm bốn trường có nguồn cho 哥哥=CA CA, 姐姐=TỶ TỶ,
弟弟=ĐỆ ĐỆ, 妹妹=MUỘI MUỘI. Hiện 354/446 thẻ có han_viet, 92 vẫn để trống;
các mục mơ hồ như 她 không tự điền. Bản ghi trước/sau và nguồn nằm trong
practice/runtime-evidence/han-viet-additions.json.
Kiểm bản ghi trước/sau, ID và validate/content:check đạt.

Bài lượng từ được review và chia thành hai phần 580/661 nhóm từ, giữ toàn
bộ nội dung đã giảng khi tách; thêm một library, giữ slug cũ và mọi lesson
ID. Hai bài mới đã render desktop/mobile/dark đủ 6 trạng thái. Tổng nguồn
hiện hành: 12 learn/206 trạng thái và 30 library/90 trạng thái. Bản kiểm
hash loại bằng chứng cũ của bài lượng từ đã đổi; không dùng ảnh cũ thay
cho nguồn mới. Xem card-review-progress.md; không seed/deploy hoặc đánh giá
phát âm người học. Chưa hoàn tất review toàn track.

Tính từ/bộ thủ đã sửa lỗi 云 không chứa 雨 trong dạng giản thể, âm Hán Việt
của 累 theo nghĩa mệt và phạm vi gợi nghĩa của thành phần chữ. Năm deck cuối
đã đối chiếu 来/去/到, 认识/知道, chức năng 在/给, các giới hạn của 会/很/几,
cách đếm 件/套 và nghĩa Hán Việt dễ gây hiểu sai. Mô tả deck bộ thủ sửa số
thẻ từ 38 thành 36. Bài library how-characters-work đã được review, sửa
cùng số đếm và chia thành hai phần 800/650 nhóm từ, giữ slug gốc. Phần một
dạy cấu tạo chữ/bộ/thành phần, phần hai dạy Hán Việt và nghĩa từ hiện đại;
mỗi phần có bài tự kiểm cùng đáp án, pinyin và dịch Việt. Đã bỏ lời hứa
tăng tốc học không có số liệu và phân biệt mẹo nhớ với từ nguyên. Hai bài
được liên kết từ cùng lesson cũ; tổng 33 lesson chưa thay đổi. Chưa hoàn tất
review ngữ nghĩa các bài library/learn còn lại.

## Đợt bài giảng ngữ pháp — hiện hành

Đã đọc và sửa sáu bài gốc: word-order, question-forms, le-particle,
guo-experience, de-structural-particles, zai-and-zhengzai. Giữ mọi slug;
năm bài dài tách phần nối tiếp, nên sáu bài gốc thành 11 bài 481–871 nhóm
từ. Có tình huống tự kiểm, mẫu đáp, pinyin và nghĩa Việt; không thêm câu
hỏi vào domain hoặc tự chấm năng lực người học.

Sửa phạm vi thời gian/nơi chốn, 都不/不都, 是 + tính từ, câu bao ngoài có 吗,
或者 trong câu có/không, 几 không bị chặn ở 10; phân biệt 了 sự kiện với
了 báo thay đổi và 过 kinh nghiệm trong ngữ cảnh. Cấu trúc 得 có tân ngữ
không bắt lặp động từ trong mọi câu; 在/正在 có thể nói tại mốc quá khứ,
không bắt hai 在 khi câu có cả nơi chốn và ý đang diễn ra.

Các guide trong path được sửa tương ứng và nối tới phần dạy cần dùng.
Giữ 33 lesson/ID và thời lượng session; chưa phân lại HSK. 11 bài đã render
desktop/mobile/dark đủ 33 trạng thái; nguồn toàn track hiện hành 23 bài/69
trạng thái ở đợt đó, không dùng hash render cũ cho sáu bài đã thay nội dung.

Sau đợt ngữ pháp đã review 9/16 bài gốc, thành 16 bài sau tách. Bảy bài
còn lại được xử lý trong đợt tiếp theo, ghi bên dưới.
Learn còn cần rà chi tiết ngoài năm bài đã xử lý; render đạt không chứng
minh xong phần ngữ nghĩa/prerequisite. Bốn migration câu hỏi và khung HSK
vẫn chờ quyết định. Không seed/deploy hoặc ghi D1.

## Bảy bài library cuối — hiện hành

Đã đọc và sửa ba-sentences, bi-comparisons, numbers-and-money,
time-and-dates, pinyin-initials-finals, stroke-order-rules và
hsk-exam-and-study-plan; mỗi bài tách một phần nối tiếp, giữ slug gốc và
mọi lesson ID. Bảy bài gốc thành 14 bài 500–895 nhóm từ. Tổng hiện hành
30 library từ 16 bài gốc; không có bài gốc nào chưa được đọc rà.

Hóa đơn giả định và lịch hẹn đã chạy kiểm Decimal/datetime: tổng 35 tệ,
trả 65, chênh giá 2,50; đúng thứ Hai 07/12/2026, đến sớm 5 phút, buổi học
90 phút. Hai lịch học 56/32 buổi × 25 phút lần lượt 23 giờ 20/13 giờ 20.
Không dùng chúng để bảo đảm đạt một cấp sau tám tuần.

Sửa 我 thiếu nét móc xiên thứ năm. Đã tải dữ liệu bảy chữ từ commit cố
định của Hanzi Writer Data, giữ license, kiểm số nét và render 35 bước ở
hai viewport = 70 trạng thái; xem riêng ảnh bước năm của 我. Không chấm
đường bút của người học hoặc coi ảnh tĩnh là kiểm hướng nét thực tế.

Bài HSK bỏ tuyên bố track đã chọn HSK2.0; snapshot nguồn chính thức có
ngày kiểm và bảng cấp 2 khác thông tin cũ. Ba URL GET đạt 200. Không suy
lịch triển khai từ trang thông báo không trả nội dung, không tự đổi tag,
trọng số mock, bậc hoặc mốc. Blueprint HSK 3.0 và bốn stem vẫn chờ duyệt.

14 bài mới render đủ 42 trạng thái desktop/mobile/dark. Bằng chứng hiện
hành toàn thư viện là 30 bài/90 trạng thái; 12 learn/206 trạng thái vẫn
khớp nguồn cũ, chưa đồng nghĩa đã rà xong ngữ nghĩa. Cần tiếp tục sửa các
learn liên quan, đặc biệt lượng từ/thời gian và bộ thủ ở thời điểm đó. Các
bài này đã được xử lý trong đợt learn bên dưới. Xem
final-library-lecture-review.md cùng các JSON kiểm ở practice/runtime-evidence.

## Đợt đủ 12 learn — hiện hành

Đã đọc đủ 12 bài/97 bước/36 câu tự kiểm và đối chiếu library; sửa 68 bước,
18 mục tự kiểm, giữ nguyên câu hỏi và chỉ mục đáp án. Các lựa chọn cần ngữ
cảnh được bỏ khỏi vai trò sai tuyệt đối. Không đổi lesson/node/cạnh ID,
chapter/order/level/minutes cũ. Chưa coi nhãn HSK đã được xác nhận đúng cấp.

Mỗi lesson có một bài áp dụng cùng mẫu đáp, pinyin, nghĩa Việt và tiêu chí
tự kiểm. Kiểm source xác nhận đủ 12 phần thực hành; đã chạy tiền trà
7/3 tệ, chênh chiều cao 6 cm, model hẹn bốn câu đủ giờ/nơi/việc/người.
Đây là kiểm dữ kiện và mẫu tham chiếu, không chấm phát âm hay năng lực thật.

Render đầu phát hiện 27 lỗi nhãn trong hai bài. Đã chuyển giải thích cạnh
sang note, giữ nội dung và ID. Render cuối đủ 206 trạng thái, 12 motion,
không lỗi hình học/JavaScript hoặc tràn trang, hash khớp từng nguồn. Đã
xem mobile SVO, ảnh kéo sang phải và bộ ảnh ghép có font CJK đúng; 36 tấm
ghép browser là bằng chứng đọc tiêu đề, không dùng font thiếu chữ của bộ
ghép ban đầu để kết luận lỗi trong ứng dụng.

Kiểm nối lịch sử năm learn sửa từ đợt đầu với lượt này đã đạt. Source và
ID vẫn đủ 446 thẻ, 101 câu domain, 33 path lesson, 16 slug library gốc và
12 learn gốc; có 14 library mới do chia. Cần review path, nguồn liên kết
và ánh xạ bậc/mốc/mini-project sau khi có quyết định khung. Bốn stem vẫn
chờ duyệt; không seed/deploy hoặc ghi D1. Xem learn-lecture-review.md.

## Đợt đủ 33 path lesson — sau lượt learn

Đã đọc và sửa riêng cả 33 hướng dẫn trong 9 chapter. Giữ thứ tự, ID,
deck/domain và 825 phút phiên tập trung hiện có; chưa coi đó là tổng giờ
thực hành hoặc thời gian đạt HSK. Mỗi bài có chuẩn bị, nhiệm vụ, mẫu tham
chiếu và tiêu chí tự kiểm. Những lượt ôn sâu dùng đầu ra khác bài nhập môn.

Sửa số bộ thủ 38 thành 36 theo deck, bỏ luật mọi nơi chốn đứng trước động
từ, không ép chữ bất kỳ thành hình thanh hay mọi SVO đổi sang 把; phân biệt
deck tính từ/phó từ hỗn hợp và các phủ định cần ngữ cảnh. Đổi slug trong lời
hướng dẫn thành tên tài liệu dễ đọc, bỏ đoạn nhắc thời lượng lặp 33 lần.
Thêm liên kết đọc tại chỗ nhưng giữ toàn bộ tài nguyên cũ.

30 URL library nội bộ có đích, 22 URL ngoài trả HTTP 200 ngày 2026-12-03.
Kiểm HTTP chỉ xác nhận khả năng truy cập. Bằng chứng Focus và hash hiện hành
ở path-review-check.json; báo cáo từng bài ở path-lecture-review.md. Sơ đồ
learn và library giữ nguồn đã render ở lượt trước.

Khung HSK 3.0 chín cấp đã được người dùng chọn; blueprint sáu bậc, phạm vi triển khai,
ánh xạ cấp, giờ học/thực hành và phân bổ mock vẫn là đề xuất chưa được duyệt, nên
chưa áp dụng vào nội dung nguồn. Bốn stem chưa được duyệt vẫn nguyên trạng. Đã ghi
bất nhất mock 60% trong month với 70% trong track và thiếu kiểm nghe tương ứng;
chưa kết luận track hoàn tất hoặc hết trùng. Không seed/deploy.

## Đối chiếu metadata validation (2026-12-06)

Đã đối chiếu `lecture-review-validation.json` với 446 thẻ YAML hiện tại: 354 thẻ có Hán Việt, 92 để trống. Sửa hai số tổng hợp và cờ quyết định khung trong báo cáo validation; không đổi thẻ, ID, tag cấp HSK hoặc 4 stem đang chờ duyệt. Khung HSK 3.0 đã chốt; phần ánh xạ path và kế hoạch cấp vẫn chờ duyệt.

## 2026-12-06 — render lại path tiếng Trung hiện hành

Một guide (`hsk-overview`) đã được cập nhật sau bằng chứng trước; review hash và render lại toàn bộ 33 guide ở desktop/mobile/dark. 99/99 trạng thái đạt, không lỗi trang; 30 liên kết nội bộ có đích và 22/22 URL ngoài trong phạm vi trả HTTP 200. Chạy `audit_content.py`: 0 duplicate front/stem chính xác trong 446 thẻ và 101 câu. Đây không chứng minh hết trùng ngữ nghĩa. Chọn HSK 3.0 không đồng nghĩa duyệt blueprint sáu bậc/giờ/mock; bốn stem vẫn giữ nguyên tới khi duyệt. Bằng chứng mới ở `practice/runtime-evidence/path-review-check.json`, `path-full-review.json` và `practice/runtime-evidence/2026-12-06-ba-sentences-current-render/article-render-results.json`. Không seed/deploy.


## 2026-12-06 ? reconcile receipts after HSK 3.0 decision

Repaired the four Han Viet addition records with exact card positions; corrected the three corrupted values for ??, ??, ?? using the cited dictionary entries. Rechecked all 446 original cards: all IDs/fronts remain, 11 sourced Han Viet additions are recorded, and 92 cards intentionally keep the field blank. No level tags were reassigned.

Updated four Writing rubric notes from the undecided `HSK2.0/3.0` wording to the selected HSK 3.0 framework. The four question stems and IDs remain unchanged; the rubric explicitly does not claim an official HSK score or approved level mapping. Four separate stem replacements remain unapproved and unapplied.

Reconciled stale checks for the later lesson rewrite, article continuation link, monthly-plan SQL, and blueprint source snapshot. Render evidence is current: 12 learn diagrams / 206 diagram states, 30 library articles / 90 viewport states, and all 33 path lessons / 99 desktop-mobile-dark states. The month plan rendered in three modes; its worker SQL was executed against SQLite fixtures including date and stage filters. Repo-wide seed/content checks passed using direct Node equivalents; no D1 writes, seed, or deploy occurred.

The HSK 3.0 framework is selected. The six-stage blueprint, stage/level mapping, study-hour targets, and mock allocation remain proposals requiring approval. Exact duplicate scan is zero for fronts/stems; semantic duplicate-free status is not proven. Full track review remains incomplete.
