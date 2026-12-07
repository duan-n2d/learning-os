# Review câu hỏi zh: sửa trường và đề nghị thay câu trùng

Người dùng đã chọn HSK 3.0 (9 bậc). Blueprint sáu bậc đã lập nhưng chưa được
duyệt; chưa phân lại level/difficulty hoặc áp dụng thay stem. Đã đọc101 câu ở10
file,đối cả options/answer/explanation và năm rubric essay. Đã sửa22 câu ở các
trường khác stem/ID. Bốn đề thay stem dưới đây vẫn chờ duyệt riêng.

## Các sửa đã áp dụng,giữ ID

| File / vị trí | ID | Trường sửa | Lý do |
|---|---|---|---|
| characters-pinyin.yaml /4 | `s_8af266978c7bffdd` | options, answer, explanation | Làm rõ hai lần xuất hiện của 妈 trong cùng từ;giữ nguyên stem/ID. |
| grammar.yaml /1 | `s_b53908280bcffbec` | explanation | Thu hẹp quy tắc cho đúng ngữ cảnh,không cấm cấu trúc nhấn mạnh. |
| grammar.yaml /4 | `s_05ecc35cc9a2c854` | explanation | Không biến lựa chọn lượng từ chuẩn thành khẳng định tuyệt đối về mọi khẩu ngữ. |
| grammar.yaml /5 | `s_9dd997210fc6bf26` | options, explanation | Bỏ distractor 不 có thể được hiểu theo ý định/ngữ cảnh khác;giữ đáp án 没 và ID. |
| grammar.yaml /6 | `s_4bb800702a2cd081` | explanation | Sửa lời giải sai khi giới hạn 没 chỉ dùng trong quá khứ. |
| grammar.yaml /7 | `s_57acf64bb1de99ff` | explanation | Giới hạn giải thích theo mẫu,chưa phân loại cấp HSK. |
| grammar.yaml /9 | `s_f8ed5ebc0164c462` | explanation | Bỏ khái quát quá mức về người/đồ vật. |
| grammar.yaml /10 | `s_3110db7d4434ca93` | options, explanation | Thay distractor có thể là cấu trúc đúng bằng câu lỗi rõ;giữ tập đáp án0,2. |
| grammar-2.yaml /2 | `s_0100ae6f48b733cd` | options, explanation | Bỏ hai distractor có thể biện hộ theo ngữ cảnh/văn phong;không sửa stem. |
| grammar-2.yaml /8 | `s_884a4ec012d5632b` | options, explanation | Sửa câu có hai đáp án dùng được:只 và 条;thay 条 bằng 张,giữ ID. |
| grammar-2.yaml /9 | `s_39e534703db1ae4d` | explanation | Bỏ quy tắc bao quát quá mức về mọi câu 把. |
| grammar-2.yaml /11 | `s_e145ad19c73b0ef9` | options, explanation | Sửa cách chấm sai câu nhấn mạnh;giữ stem và đáp án0,2. |
| vocabulary.yaml /7 | `s_69a6e0773c423b63` | options, explanation | Giữ nghĩa uống và bỏ distractor có cách dùng uống trà;không sửa stem. |
| vocabulary-2.yaml /7 | `s_3714e81439627000` | explanation | Giữ một đáp án theo nghĩa đề,không suy lịch sinh hoạt phổ quát. |
| vocabulary-2.yaml /9 | `s_0671b1e97cfdc350` | answer, explanation | Sửa accepted answer dài ba chữ và gây lặp 钱;giữ ID. |
| characters-pinyin-2.yaml /8 | `s_dab7026d4cc9c3d4` | answer, explanation | Remove breve character accepted as third-tone caron |

## Bốn đề nghị thay stem — chưa áp dụng

Yêu cầu giữ ID gốc chỉ có ngoại lệ khi được duyệt. Các lần duyệt data-eng/en/fr
không được tự mở rộng sang zh. Bảng dưới là kết quả review cụ thể để duyệt;chưa
sửa những stem này,chưa seed. Mỗi câu giữ type/difficulty gốc,mỗi cặp giữ một câu.
Hai câu multi ngữ pháp không gộp:chúng kiểm hai tập mẫu khác nhau;đã sửa distractor
là câu nhấn mạnh có thể đúng,thay vì tuyên bố mọi 是+tính từ đều sai.

| Câu thay / câu giữ | Old→new | Mục tiêu cũ → mới |
|---|---|---|
| questions/characters-pinyin-2.yaml /2;giữ questions/characters-pinyin.yaml /6 | `s_a5eb474361535582` → `s_5323f6f74c551001` | Hai câu cũ cùng kiểm 不 trước shì thanh4. Giữ câu nêu quy tắc ở file đầu;thay câu thứ hai bằng 不 trong A不A,có mục tiêu phát âm khác. |
| questions/characters-pinyin-2.yaml /3;giữ questions/characters-pinyin.yaml /11 | `s_8c3b08efc6a328ac` → `s_68831d3bd1fb4534` | Hai câu cũ cùng hỏi cách đọc 一个 yí ge. Câu mới kiểm trường hợp số thứ tự/giữ nguyên điệu,không chép lại quy tắc trước thanh4. |
| questions/characters-pinyin-2.yaml /12;giữ questions/characters-pinyin.yaml /5 | `s_70dd9f5a57bf7784` → `s_62b3b541e6bd9820` | 你好 và 水果 cũ cùng kiểm đúng một thao tác3+3→2+3. Giữ 你好;đổi câu 水果 sang half-third trước thanh1. Câu 老师 còn lại chỉ kiểm chính tả pinyin,không kiểm cách thực hiện đường thanh. |
| questions/grammar-2.yaml /2;giữ questions/grammar.yaml /5 | `s_0100ae6f48b733cd` → `s_dadf1a9d16fe8261` | Hai câu cũ chỉ đảo vị trí 昨天/我 và cùng hỏi 没去学校. Giữ câu file đầu;đổi câu thứ hai sang xin phép bằng 可以,mục tiêu chưa có ở bank grammar hiện tại. |

### Đề thay 1

Trong câu hỏi 去不去？(Đi hay không đi?),âm 不 ở giữa thường được đọc thế nào trong lời nói liền bình thường?

- A. bù,giữ trọn thanh4
- B. bú,thanh2
- C. bu,ngắn và nhẹ
- D. bū,thanh1

Đáp án:C. 不 giữa hai động từ trong câu hỏi A不A này thường được đọc nhẹ: qù bu qù. Đây là ngữ cảnh khác 不是 bú shì;không áp trước thanh4 thành bú cho mọi vị trí của 不.

### Đề thay 2

Khi đọc 第一 (thứ nhất) riêng như một số thứ tự,chữ 一 giữ cách đọc nào?

- A. yī
- B. yí
- C. yì
- D. yǐ

Đáp án:A. 一 trong 第一 ở cách dùng số thứ tự này giữ thanh1 yī. Không phải cứ thấy 一 trong cụm hai chữ là đổi thành yí/yì;đối chiếu với 一个 ở câu giữ lại.

### Đề thay 3

Với 老师 (lǎoshī),khi nói liền bình thường,mô tả nào đúng về lǎo trước shī?

- A. Luôn phải hạ rồi lên đầy đủ trong mọi ngữ cảnh.
- B. Đổi thành thanh4 vì shī là thanh1.
- C. Mất hẳn thanh điệu và luôn thành khinh thanh.
- D. Thường đọc thấp,không cần phần đi lên đầy đủ như khi đứng riêng.

Đáp án:D. Thanh3 trước thanh1 thường có phần thấp,không cần đường xuống-rồi-lên đầy đủ của cách đọc tách riêng. Đó không phải khinh thanh hoặc đổi sang thanh4;khác quy tắc3+3 ở 你好.

### Đề thay 4

Muốn xin phép ngồi ở đây,điền từ phù hợp: 我___坐在这里吗？

- A. 会
- B. 可以
- C. 是
- D. 很

Đáp án:B. Xin phép dùng 可以:我可以坐在这里吗？(Tôi có thể ngồi ở đây không?). 会 thường nói kỹ năng/khả năng hoặc dự đoán theo ngữ cảnh,không là lựa chọn xin phép trong tình huống này;是/很 không làm động từ năng nguyện.

### Đối chiếu nguồn phát âm cho ba đề thay

- [Tài liệu luyện ngữ lưu về 一 và 不](https://www.sxftc.edu.cn/cjc/info/1228/2997.htm), Trường Cao đẳng Tài chính Thuế Sơn Tây: 一 trong số thứ tự giữ thanh gốc; 不 ở giữa cấu trúc ba âm tiết có thể đọc nhẹ. Bài cũng phân biệt cách đọc thực tế với pinyin ghi thanh gốc. Điều này hỗ trợ câu đề xuất 1 và 2; câu 1 hỏi âm khi nói liền, không bảo rằng pinyin viết phải bỏ dấu.
- [Kiến thức ngữ âm Phổ thông](https://yywz.shou.edu.cn/2019/0412/c12149a242684/page.htm), Đại học Hải dương Thượng Hải: 不夹在动词/形容词之间 đọc nhẹ, ví dụ 穿不穿、好不好; 一 dùng trong số thứ tự giữ thanh1; thượng thanh trước thanh không phải thượng thanh thường rút thành bán thượng. Đây là đối chiếu trực tiếp cho 去不去、第一 và quy tắc chung của lǎo trước shī.

Các nguồn hỗ trợ quy tắc chung, không chứng minh mọi người nói cùng một đường cao độ trong mọi nhịp/nhấn mạnh. Các câu vẫn là đề xuất chưa áp dụng và chưa đổi ID.

### Đối chiếu nguồn cho đề thay 4

- [厦门大学中文系：引读《汉语》（二十八）](https://chinese.xmu.edu.cn/info/1491/33431.htm) phân biệt tình thái: 会 biểu thị khả năng/dự đoán, còn 可以 biểu thị sự cho phép; bài cũng lưu ý 能 có thể biểu thị cả khả năng lẫn sự cho phép. Vì vậy đề dùng tình huống xin phép cụ thể và các lựa chọn `是/很` không phải động từ năng nguyện; không khái quát rằng 会 không bao giờ mang nghĩa liên quan đến khả năng.
- Phạm vi chấm của câu là lựa chọn tự nhiên nhất trong câu hỏi xin phép `我___坐在这里吗？`; `可以` thể hiện rõ yêu cầu cho phép. Nguồn này ủng hộ sự phân biệt trong ngữ cảnh đề bài, không phải quy tắc loại trừ mọi cách dùng khác của 会/能.

## Việc chưa hoàn tất

- Chờ duyệt blueprint HSK 3.0 sáu bậc trước khi gán level, tổ chức mock và checkpoints. Nhãn HSK1–2 trên deck hiện tại chưa được xác nhận theo khung mới.
- 12/12 learn và 30/30 library hiện hành đã có báo cáo review; 33 guide trong path cũng đã rà. Việc ánh xạ prerequisite/cấp HSK và nghiệm thu toàn track chưa hoàn tất.
- 96 thẻ còn trống han_viet; để trống nếu chưa có căn cứ. Bảy bổ sung gần nhất có từ điển và bản ghi trước/sau trong `practice/runtime-evidence/han-viet-additions.json`.
- Năm rubric essay đã chuyển sang tiếng Việt, bỏ chấm nét viết từ input gõ; các model được kiểm khoảng chữ/câu, chi tiết `writing-and-render-review.md`.
- Render hiện hành 12 learn/206 trạng thái/motion 12 và 30 library/90 trạng thái đạt. Đây là kiểm render, không đánh giá năng lực nghe/nói hoặc AI grading.
- Bốn thay stem trong tài liệu này chờ người dùng duyệt; chưa đổi câu hỏi hoặc ID.

## Đợt viết/render — vẫn giữ ID

Thêm năm câu essay sửa answer/explanation và câu 女 chỉ giữ nǚ/nü3,không
nhận nü/nv thiếu thanh;đây là sáu câu thêm vào16 câu đợt đầu.Tổng22 câu sửa
trường,101 ID vẫn giữ.Bốn đề thay ở trên vẫn pending,không tự đổi stem.
Các sửa học liệu tương ứng và bằng chứng trước/sau trong writing-review.json,
additional-pinyin-fix.json,first-learn-fixes.json và first-tone-library-review.json.
