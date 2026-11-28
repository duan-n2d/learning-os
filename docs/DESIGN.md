# Thiết kế — learning-os

Trạng thái: **Bước 1–3 (đề xuất, chờ chủ sản phẩm duyệt).** Chưa có dòng code UI nào. Sau khi duyệt, Bước 4 code theo đúng tài liệu này.

---

## Bước 1. Định hướng

### Đối tượng và công việc chính
- **Một người:** data engineer người Việt, nhìn dashboard cả ngày ở chỗ làm. Tối về tự học 30–60 phút trên laptop, ôn thẻ vài phút trên điện thoại lúc đi đường.
  Học năm mảng cùng lúc: IELTS 7+, tiếng Pháp A1→A2 (DELF A2), tiếng Trung HSK 1–2 (chữ giản thể), data engineering, chứng chỉ Databricks DE Associate.
- **Công việc chính của sản phẩm:** mở ra là biết *tối nay học gì, ôn gì, mất bao lâu*. Sau đó tránh đường để người học làm việc đó, rồi giữ lại dấu vết (ghi chú, phản tư) để tuần sau học tốt hơn.
- **Không phải:** bảng điều khiển, trò chơi giữ chuỗi ngày, nơi so điểm.

### Vật thể và thói quen của việc tự học (10)
1. **Vở ô li**: giấy trắng hơi xanh, kẻ ô li tím nhạt, một **vạch lề đỏ** dọc bên trái.
2. **Mực tím, bút máy**: màu chữ của học trò Việt Nam; chữ mình viết ra.
3. **Bút đỏ của cô giáo**: chấm điểm ở lề, gạch chỗ sai, ghi điểm góc trên.
4. **Giấy ô chữ điền (田字格)**: ô vuông có chữ thập nét đứt để tập viết chữ Hán.
5. **Thẻ ghi nhớ xâu vòng**: tấm bìa trắng, mặt trước từ, mặt sau nghĩa.
6. **Mục lục giáo trình**: chương, bài, số trang, dòng chấm dẫn.
7. **Thời khoá biểu** dán đầu bàn: lưới thứ × môn.
8. **Dấu trang**: dải ruy băng kẹp đúng trang đang học.
9. **Giấy than**: tờ giấy xanh tím sẫm lót để chép bài, mặt sau của trang vở.
10. **Đồng hồ cát / hẹn giờ trên bàn**: thời gian trôi thấy được, không cần đọc số.

### Ý tưởng gốc: **vở ô li với lề đỏ và mực tím**
- **Lề đỏ** là cột sống của mọi màn. Trong vở, lề giữ *ngày tháng, điểm, lời phê*: tức là "khi nào" và "đánh giá". Thân trang giữ "cái gì".
  App này xoay quanh thời gian (thẻ đến hạn, phiên 25 phút, hạn thi, tuần), nên lề có việc thật để làm.
- **Mực tím** là chữ của chính người học: nút hành động, câu trả lời, ghi nhanh. Nội dung có sẵn (từ, câu ví dụ, câu hỏi) viết bằng "than chì".
- **Giấy than** cho dark mode: mặt tối của trang vở là tờ giấy than xanh tím, không phải nền đen.

**Vì sao hợp với người này:** tự học sau giờ làm là "đi học lại", và hình ảnh đi học của một người Việt là vở ô li, mực tím, bút đỏ, chứ không phải cuốn sổ moleskine kem ấm.
Màu tím mực và đỏ lề không xuất hiện trong công cụ dữ liệu người dùng nhìn cả ngày (xanh dương, xám), nên mở app là đổi không khí.
Hai thứ tác động thẳng đến người học ba thứ tiếng: ô chữ điền cho chữ Hán, và kiểu chữ "chữ dạy viết" (a, g một tầng như chữ viết tay tiểu học) để đọc IPA và dấu thanh pinyin không nhầm.

### Hai hướng khác hẳn nhau

**Hướng A: "Vở ô li" (đề xuất).** Nền giấy trắng hơi xanh, chữ than chì, hành động bằng mực tím, một vạch lề đỏ dọc chạy suốt mọi màn và chia trang thành lề (thời gian, mốc, lời phê) và thân (nội dung).
Không có card: mọi thứ nằm trực tiếp trên giấy, chỉ thẻ ghi nhớ là vật thể nổi. Một họ chữ "dạy viết" (Andika) cho chữ Latin, chữ Khải (楷体) cho chữ Hán.
Khoảnh khắc chuyển động duy nhất: vạch lề được kẻ từ trên xuống khi bắt đầu phiên học, rồi mực tím thấm dần xuống vạch theo thời gian.

**Hướng B: "Bảng xanh lớp tối".** Mặc định tối: nền xanh rêu của bảng lớp học (#1F3A33), chữ trắng phấn, một màu phấn vàng để nhấn.
Bố cục căn giữa như viết lên bảng, mỗi màn chỉ một "bảng" nội dung. Chuyển động là động tác lau bảng khi xong một thẻ.
Dark là bản chính, light mode là "bảng trắng" phụ.

**Chọn A vì:** (1) ghi chú dài và chữ Hán nhiều nét đọc tốt hơn nhiều trên nền sáng, còn B buộc đọc dài trên nền tối; (2) điện thoại ngoài trời lúc đi đường cần nền sáng;
(3) B dễ thành đồ trang trí (phấn, giẻ lau) và có font phấn rất kitsch; A có cấu trúc thật (lề = thời gian) để dựa vào; (4) A vẫn có dark mode riêng (giấy than), B thì light mode chỉ là phụ.

---

## Bước 2. Hệ token cho hướng A

### Màu
Năm màu có tên. Các sắc độ phụ (chữ mờ, viền đậm, nền nhấn) là biến thể của màu có tên, không phải màu mới.

| Tên | Vai trò | Light | Dark ("giấy than") |
|---|---|---|---|
| **Giấy vở** | Nền trang | `#F6F7FB` | `#1C1A30` |
| └ Giấy thẻ | Mặt thẻ ghi nhớ, ô nhập, hộp thoại | `#FFFFFF` | `#25233F` |
| **Than chì** | Chữ nội dung | `#25233A` | `#E8E6F4` |
| └ Than chì mờ | Chữ phụ, lề | `#5C5A72` | `#ABA8C6` |
| **Mực tím** | Chữ của người học, nút chính, link, focus ring, tiến trình | `#4B2E9E` | `#B4A3F2` |
| └ Nước tím | Nền chọn/đánh dấu, dòng đang học | `#ECE8F8` | `#2E2950` |
| **Lề đỏ** | Vạch lề, ô chữ điền. **Chỉ là nét, không bao giờ là chữ nhỏ** | `#D3445A` | `#E27A8B` |
| └ Bút đỏ | Chữ chấm sai, lỗi, nút xoá | `#AD1F33` | `#F1949F` |
| **Dòng kẻ** | Đường chia nhẹ (trang trí, không mang nghĩa bắt buộc) | `#CFD3EA` | `#3A375C` |
| └ Dòng kẻ đậm | Viền ô nhập, viền nút phụ (cần 3:1) | `#7F84AD` | `#77739F` |

Dark mode không phải đảo màu: nền là xanh tím của giấy than (độ sáng ~8%, không phải gần đen), mực tím chuyển thành tím oải hương nhạt độ bão hoà thấp (không neon),
lề đỏ chuyển hồng san hô dịu, thẻ không có bóng mà sáng hơn nền một bậc. Mặc định theo hệ thống, có công tắc "Sáng / Tối" trong cài đặt.

**Độ tương phản (WCAG 2.x, tính bằng script `contrast.py`, công thức relative luminance):**

| Cặp | Light | Dark | Dùng cho | Đạt |
|---|---|---|---|---|
| Than chì / Giấy vở | 14.21 | 13.76 | Chữ nội dung | AAA |
| Than chì / Giấy thẻ | 15.22 | 12.26 | Chữ trên thẻ | AAA |
| Than chì mờ / Giấy vở | 6.21 | 7.38 | Chữ phụ, lề | AA |
| Than chì mờ / Giấy thẻ | 6.64 | 6.58 | Chữ phụ trên thẻ | AA |
| Mực tím / Giấy vở | 8.98 | 7.63 | Link, chữ người học, focus ring | AAA |
| Mực tím / Nước tím | 8.00 | 6.11 | Dòng đang học | AA |
| Than chì / Nước tím | 12.65 | 11.01 | Chữ trong vùng chọn | AAA |
| Chữ nút chính (Giấy thẻ trên Mực tím / Giấy vở trên Mực tím) | 9.62 | 7.63 | Nút chính | AAA |
| Bút đỏ / Giấy vở | 6.49 | 7.64 | Lỗi, chấm sai | AA |
| Bút đỏ / Giấy thẻ | 6.95 | 6.81 | Chấm sai trên thẻ | AA |
| Lề đỏ / Giấy vở | 4.13 | 5.96 | Vạch lề, ô chữ điền (UI, cần 3:1) | AA UI; **cấm dùng cho chữ nhỏ** ở light |
| Dòng kẻ đậm / Giấy vở | 3.38 | 3.82 | Viền ô nhập, nút phụ | AA UI |
| Dòng kẻ đậm / Giấy thẻ | 3.62 | 3.41 | Viền ô nhập trên thẻ | AA UI |
| Dòng kẻ / Giấy vở | 1.39 | 1.52 | Chỉ trang trí, không mang thông tin | (không cần) |

Không có màu xanh lá "thành công". Đúng/sai được chấm như cô giáo: sai thì bút đỏ + chữ "Sai", đúng thì mực tím + chữ "Đúng". Không bao giờ chỉ dựa vào màu.

### Chữ

**Hai giọng chữ, chia theo hệ chữ, không chia theo "tiêu đề/nội dung":**

| Vai trò | Font | Lý do |
|---|---|---|
| Mọi chữ Latin (tiếng Việt, Anh, Pháp, IPA, pinyin), giao diện và đọc dài | **Andika** (SIL, OFL), 400 và 700, có nghiêng | Thiết kế cho người mới học đọc: a và g một tầng, I l 1 phân biệt rõ, giống chữ viết tay tiểu học Việt Nam. Đủ IPA và dấu thanh. |
| Chữ Hán giản thể | **LXGW WenKai Screen** (霞鹜文楷, OFL; gói npm `lxgw-wenkai-screen-webfont`) | Chữ Khải (楷体) là kiểu chữ sách giáo khoa dạy viết; nét giống nét tay, khác Hắc thể/Tống thể. Bản "Screen" đậm hơn cho màn hình. |
| Mã (SQL, PySpark) trong ghi chú và câu hỏi Databricks | Stack hệ thống: `ui-monospace, "Cascadia Code", Consolas, "SF Mono", monospace` | Chỉ cho khối mã thật. Không dùng monospace cho nhãn hay số liệu. |

**Đã kiểm tra glyph thực tế (không đoán):** tải file TTF gốc từ `github.com/google/fonts` và file subset từ CDN Fontsource, đọc bảng `cmap` bằng fontTools.
- Andika-Regular.ttf: đủ tiếng Việt (toàn bộ ă â đ ê ô ơ ư × 5 dấu, hoa và thường), tiếng Pháp (œ æ ç « »), IPA (ə æ ʃ ʒ ˈ ˌ ː ɪ ʊ ɔ ɑ ɜ ʌ θ ð ŋ ɛ ʁ ɥ ø ɲ, dấu mũi U+0303), pinyin (ā á ǎ à … ǖ ǘ ǚ ǜ).
- Fontsource API `andika`: subsets latin, latin-ext, vietnamese, cyrillic(-ext); weights 400/700; normal + italic; OFL-1.1.
  **Nhưng** gộp các file subset của Fontsource thì thiếu **θ (U+03B8)** vì Andika trên Fontsource không có subset greek.
- (Đã thử Gentium Book Plus làm font đọc: TTF gốc đủ, nhưng subset Fontsource thiếu 17 ký tự IPA. Loại, xem Bước 3.)
- LXGW WenKai Screen 1.7.0: CSS chia 97 khối `unicode-range`; đã kiểm tra các chữ HSK mẫu (学 们 话 汉 语 我 你 他 好 谢 再 见 吃 喝 飞 机) đều thuộc range đã khai báo.
  Fontsource `lxgw-wenkai` chỉ có subset latin và `unicodeRange` rỗng, nên **không** dùng Fontsource cho font này.

**Kế hoạch tự host:**
1. Andika: lấy TTF gốc từ google/fonts, tự subset bằng `pyftsubset` thành woff2 theo 3 range: Latin + Latin-ext + Việt; IPA + dấu kết hợp (U+0250–02FF, U+0300–036F); Hy Lạp tối thiểu (θ). Mỗi khối một `@font-face` có `unicode-range`.
2. LXGW WenKai Screen: import `lxgw-wenkai-screen-webfont/lxgwwenkaiscreen.css` (trình duyệt chỉ tải khối chứa chữ đang hiện). Đặt **sau** Andika trong stack để Latin/pinyin luôn là Andika.
3. Stack:
   - `--font-text: "Andika", "LXGW WenKai Screen", "Segoe UI", "Noto Sans", sans-serif;`
   - `--font-han: "LXGW WenKai Screen", "KaiTi", "STKaiti", "Kaiti SC", "Noto Sans SC", "Microsoft YaHei", "PingFang SC", sans-serif;`
   - Phần tử chứa chữ Hán có `lang="zh-Hans"`, IPA có `lang="en-fonipa"` / `fr-fonipa`, pinyin `lang="zh-Latn-pinyin"`.
4. `font-display: swap` cho Andika; `optional` cho WenKai không được (chữ Hán là nội dung chính của thẻ), dùng `swap` và giữ fallback Khải hệ thống.

**Thang cỡ** (gốc 16px = 1rem; tỉ lệ theo thang cổ điển của Bringhurst, không theo tỉ lệ hình học):

| Token | px / rem | Weight | Line-height | Dùng cho |
|---|---|---|---|---|
| `--t-small` | 13 / 0.8125 | 400 | 1.45 | Chú thích lề, phím tắt |
| `--t-ui` | 15 / 0.9375 | 400, 700 | 1.45 | Nút, điều hướng, nhãn trường |
| `--t-body` | 17 / 1.0625 | 400 | 1.65 | Đọc: ghi chú, giải thích, câu hỏi |
| `--t-lead` | 21 / 1.3125 | 400 | 1.45 | Câu mở đầu màn ("Tối nay, khoảng 45 phút") |
| `--t-h` | 24 / 1.5 | 700 | 1.35 | Tiêu đề màn, tên bài |
| `--t-word` | 36 / 2.25 | 400 | 1.3 | Từ trên mặt thẻ (Latin) |
| `--t-han` | 72 / 4.5 | 400 | 1 | Chữ Hán trong ô chữ điền 112px |

- Letter-spacing: 0 ở mọi cỡ. Không giãn chữ, không IN HOA. Cỡ 36px trở lên: −0.01em.
- Line-height tối thiểu 1.3 cho cả tiêu đề vì tiếng Việt có dấu chồng (Ễ, Ở, Ậ) và IPA có dấu trên dưới (ɛ̃).
- Độ dài dòng: thân đọc `max-width: 34em` (~66 ký tự). Câu hỏi thi 36em.
- Bold chỉ cho tiêu đề và đáp án người học chọn. Nghiêng cho câu ví dụ (ngôn ngữ đang học), không dùng nghiêng để nhấn trong tiếng Việt.
- Số giờ, số thẻ dùng chữ số mặc định của Andika, `font-variant-numeric: tabular-nums` chỉ ở bộ hẹn giờ và bảng kết quả.

### Không gian và hình khối
- **Đơn vị ô li = 4px, ô lớn = 16px** (vở ô li: 1 ô lớn chia 4 dòng nhỏ). Thang spacing: `4, 8, 12, 16, 24, 32, 48, 64, 96`.
  Khoảng dọc giữa các mục trên một trang là bội của 16; trong một mục là bội của 4.
- **Bo góc theo cấp, không một giá trị chung:**
  - Trang, khu vực, danh sách, mục lục, ghi chú: **0**, vì chúng không phải hộp, chúng là chữ trên giấy (không có khung nào để bo).
  - Nút, ô nhập, nhãn track: **3px** (đầu bút, gần vuông).
  - Thẻ ghi nhớ, hộp thoại: **10px** (góc tấm bìa cắt sẵn).
  - Ô chữ điền: 0 (ô kẻ in).
- **Viền:** chỉ ở nơi có ranh giới thật: ô nhập (Dòng kẻ đậm), bảng kết quả (Dòng kẻ), vạch lề (Lề đỏ, 2px). Không viền quanh khu vực nội dung.
- **Bóng:** chỉ thẻ ghi nhớ và hộp thoại, vì chúng là vật nằm *trên* trang giấy:
  `0 1px 0 rgba(37,35,58,.08), 0 8px 20px -10px rgba(37,35,58,.35)` (bóng nhuộm màu than chì, lệch xuống, không phải bóng xám đều).
  Dark: không bóng; Giấy thẻ sáng hơn nền + viền 1px Dòng kẻ.
- **Focus:** viền 2px Mực tím, offset 2px, ở mọi phần tử tương tác. Vùng chạm ≥ 44×44px trên mobile.

### Bố cục
**Một câu:** mỗi màn là một trang vở: cột lề hẹp bên trái vạch đỏ giữ "khi nào" (ngày, thời lượng, hạn, điểm), cột thân bên phải giữ "cái gì", căn trái, rộng tối đa 34em.

- Desktop: lề 168px, vạch đỏ 2px, khoảng cách 32px, thân 34–40em. Cả trang đặt lệch trái (bắt đầu cách mép 64px), không căn giữa màn hình: vở mở ra trên bàn, không phải poster.
- Điều hướng: một dòng chữ trên cùng, trong cột thân: `Hôm nay  Lộ trình  Ghi chú  Ôn tập  Nhìn lại`. Trang hiện tại được gạch chân Mực tím 2px. Không icon, không sidebar.
- Mobile (≤ 640px): vạch đỏ giữ nguyên ở x = 16px; nội dung lề chuyển thành dòng đầu của mỗi mục (Than chì mờ, cỡ small). Điều hướng xuống đáy: 5 nhãn chữ, mỗi ô ≥ 44px cao.
- **Căn trái** ở mọi nơi có đọc hoặc quét danh sách (mắt người Việt quét từ lề trái).
  **Căn giữa** chỉ ở hai chỗ: mặt thẻ ghi nhớ (thẻ là một vật, chữ nằm giữa tấm bìa) và chữ Hán trong ô chữ điền (ô tập viết luôn căn tâm).

**Hôm nay, desktop (~1280px):**
```
      Hôm nay   Lộ trình   Ghi chú   Ôn tập   Nhìn lại                     Sáng/Tối
      ‾‾‾‾‾‾‾
 Thứ Bảy 28/11       ┃  Tối nay, khoảng 45 phút
                     ┃
 12 phút             ┃  1  Ôn 42 thẻ đến hạn
                     ┃     18 tiếng Trung, 15 IELTS, 9 Databricks
                     ┃     [ Ôn 42 thẻ ]     Chỉ ôn tiếng Trung
                     ┃
 25 phút             ┃  2  Học tiếp: Spark shuffle và partition
                     ┃     Data engineering, chương 3, bài 2
                     ┃     [ Bắt đầu 25 phút ]
                     ┃
 8 phút              ┃  3  Test ngắn Databricks: Delta Lake, 10 câu
                     ┃     Lần trước đúng 6/10
                     ┃
                     ┃  Còn dở
 2 ngày trước        ┃  SCD type 2 khác snapshot ở chỗ mỗi lần đổi giá trị…
                     ┃
 Hạn thi             ┃  Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút.
 Databricks 09/01    ┃  Nhìn lại tuần vào Chủ nhật.
 còn 42 ngày         ┃
```
Đánh số 1–2–3 vì đây là thứ tự đề xuất thật (ôn trước khi học bài mới, test cuối). Chỉ có một nút chính (mực tím đặc): bước đầu tiên chưa làm. Các bước sau là nút viền.

**Hôm nay, mobile 360px (lúc đi đường: ôn là việc chính):**
```
┃ Thứ Bảy 28/11
┃ Tối nay, khoảng 45 phút
┃
┃ 12 phút
┃ 1  Ôn 42 thẻ đến hạn
┃    18 tiếng Trung, 15 IELTS,
┃    9 Databricks
┃ ┌──────────────────────────┐
┃ │ Ôn 42 thẻ                │  (cao 48px, rộng hết cột)
┃ └──────────────────────────┘
┃   Chỉ ôn tiếng Trung (18)
┃
┃ 25 phút
┃ 2  Học tiếp: Spark shuffle…
┃    [ Bắt đầu 25 phút ]
┃
┃ Hạn thi Databricks 09/01,
┃ còn 42 ngày
──────────────────────────────
 Hôm nay Lộ trình Ghi chú Ôn tập Nhìn lại
```

**Phiên học tập trung, desktop:** điều hướng biến mất; chỉ còn lề, bài, ô ghi nhanh.
```
                                                         Kết thúc sớm
 Bắt đầu 19:42       ┃  Spark shuffle và partition
                     ┃  Data engineering, chương 3, bài 2
                     █
 còn 17 phút         █  Đọc: Spark docs, mục "Shuffle operations"  (mở tab mới)
                     █  Câu hỏi cho bài: wide transformation nào
 (mực tím thấm từ    ┃  gây shuffle, và vì sao groupByKey tốn hơn
  trên xuống: đã     ┃  reduceByKey?
  học 8/25 phút)     ┃
                     ┃  Ghi nhanh
                     ┃  ┌────────────────────────────────────────┐
                     ┃  │ reduceByKey gộp trước ở từng partition │  (chữ mực tím)
                     ┃  │ nên dữ liệu qua mạng ít hơn            │
                     ┃  └────────────────────────────────────────┘
                     ┃  Tự lưu. Đã lưu ghi chú lúc 19:51
```
- Vạch lề là đồng hồ: đoạn mực tím dày 4px chạy dọc vạch đỏ, dài theo phần thời gian đã qua. Số "còn 17 phút" chỉ theo phút (không đếm giây, đỡ sốt ruột).
- Hết giờ: không âm thanh chói, không pháo giấy. Vạch đầy mực tím, thân trang đổi thành: "Hết 25 phút. Ghi lại một câu: hôm nay bạn hiểu thêm điều gì?" + `[ Lưu và đánh dấu đã học ]` `[ Học thêm 10 phút ]`.

### Các màn khác: hình thức khác nhau theo loại khối
- **Lộ trình = mục lục giáo trình.** Chương đánh số thật (Chương 3), bài là một dòng chữ với dòng chấm dẫn tới trạng thái viết bằng chữ: "đã nắm", "đang học", "chưa học".
  Bài "đã nắm" có dấu ✓ mực tím ở lề (chữ, không phải icon set). Vị trí hiện tại là **dấu trang**: dòng nền Nước tím và một dải mực tím 4px chìa ra lề.
  Lề ghi ngày học xong. Không thanh %, không vòng tròn.
- **Ghi chú = trang vở chép sạch.** Không khung. Tiêu đề 24px, thân 17px/1.65, 34em. Lề ghi bài học liên kết ("Chương 3, bài 2") và ngày sửa.
  Khối mã có nền Nước tím, mono. Ô soạn thảo là cùng trang đó (soạn tại chỗ), không có thanh công cụ định dạng: markdown gõ tay.
- **Ôn tập = thẻ bìa nổi trên giấy.** Thẻ duy nhất có bóng và bo 10px, căn giữa, rộng tối đa 520px. Mặt trước: từ 36px (hoặc chữ Hán 72px trong ô chữ điền 112px, nét lề đỏ, chữ thập nét đứt Dòng kẻ).
  Lật thẻ: mặt sau **mở ra bên dưới** trên cùng tấm thẻ (mặt trước vẫn còn, kẻ một dòng ngăn), thẻ cao ra 200ms; không xoay 3D.
  Mặt sau: nghĩa tiếng Việt, IPA/pinyin, âm Hán Việt, câu ví dụ nghiêng, nút "Đọc to".
  Bốn mức tự đánh giá (tên theo người học, dòng dưới là khoảng ôn tiếp theo, phím 1–4):

  | Phím | Nút | Dòng phụ (ví dụ) |
  |---|---|---|
  | 1 | **Quên mất** | gặp lại sau 1 phút |
  | 2 | **Nhớ lờ mờ** | gặp lại sau 8 phút |
  | 3 | **Nhớ ra** | gặp lại sau 3 ngày |
  | 4 | **Thuộc rồi** | gặp lại sau 9 ngày |

  Bốn nút cùng kiểu viền, không tô màu đèn giao thông; "Quên mất" có chữ bút đỏ. Lề phía trái thẻ: "còn 31 thẻ".
- **Nhìn lại tuần = thời khoá biểu + trang phản tư.** Trên: lưới thứ × track, ô ghi số phút bằng chữ ("35"), ô trống để trống (không tô đậm nhạt kiểu heatmap).
  Dưới: ba câu hỏi phản tư, người học trả lời bằng mực tím: "Tuần này điều gì vào đầu nhanh nhất?", "Chỗ nào còn vướng?", "Tuần sau bỏ bớt hoặc thêm gì?".
  Lề: tuần (23/11–29/11), số thẻ đã ôn, số bài xong. Không so với tuần trước bằng mũi tên xanh/đỏ.
- **Test ngắn:** một câu một trang, căn trái, số câu thật ở lề ("Câu 4/10"). Chọn đáp án là đánh dấu mực tím. Phản hồi hiện ngay dưới câu: "Sai. Đáp án: …" bằng bút đỏ ở lề + giải thích.
- **Thi dài:** lề trái là danh sách 45 số câu (chuỗi thật), câu đã làm có chấm mực tím, câu cần xem lại có dấu "?" bút đỏ. Đồng hồ ở lề trên, vạch lề cũng là thời gian như phiên học.
  Nộp xong là **bài được chấm**: điểm "34/45" viết bút đỏ ở lề trên như cô giáo phê, "Đạt (cần 70%)" hoặc "Chưa đạt"; bảng domain thường (tên, đúng/tổng, %), không biểu đồ tròn.
  Câu sai có gạch bút đỏ ở lề và nút "Giải thích vì sao sai".
- **Trạng thái:** *đang tải* = vạch lề hiện trước, thân hiện dòng "Đang lấy thẻ đến hạn…" (không skeleton nhấp nháy); *trống* = lời mời hành động (xem copy);
  *lỗi* = một đoạn bút đỏ ở lề + câu giải thích trong thân, kèm nút sửa.

### Chuyển động: một khoảnh khắc được dàn dựng
**Kẻ lề khi bắt đầu phiên học.** Bấm "Bắt đầu 25 phút": điều hướng và mục khác mờ đi (150ms), vạch đỏ được kẻ từ đầu trang xuống đáy như kẻ bằng thước (700ms, ease-out),
rồi thân bài hiện ra. Từ đó mực tím thấm xuống vạch theo thời gian thật. Toàn app chỉ có cảnh này.
- Phản hồi hành động (được phép, vì cho thấy cái gì vừa đổi): thẻ cao ra khi lật (200ms); dòng bài chuyển "đã nắm" thì dấu ✓ hiện ở lề (120ms); "Lưu ghi chú" đổi thành "Đã lưu ghi chú".
- Không fade-in section, không hover nâng card. `prefers-reduced-motion`: vạch hiện ngay, thẻ mở không chuyển động.

### Nguyên tắc riêng của sản phẩm
1. **Lề giữ "khi nào", thân giữ "cái gì".** Thời gian, hạn, điểm, ngày luôn ở lề. Không đưa con số lên thân để làm tiêu đề.
2. **Mực tím là tay của người học.** Chỉ những gì người học làm hoặc viết ra (nút chính, đáp án đã chọn, ghi nhanh, câu phản tư) mới màu tím. Nội dung có sẵn là than chì. Mỗi màn một nút tím đặc.
3. **Đỏ là để chấm.** Lề đỏ là nét kẻ; bút đỏ là chấm sai và lỗi. Không dùng đỏ để trang trí hay giục.
4. **Chỉ thẻ ghi nhớ là vật thể.** Mọi thứ khác là chữ trên giấy, không hộp, không bóng.
5. **Tiến bộ viết thành câu.** "Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút", không vòng phần trăm, không chuỗi ngày.

### Chữ trong giao diện (ví dụ)
| Chỗ | Chữ |
|---|---|
| Nút ôn | `Ôn 42 thẻ` → trong phiên: `Lật thẻ` (Space) → kết thúc: `Ôn xong 42 thẻ` |
| Nút phiên học | `Bắt đầu 25 phút`, `Học thêm 10 phút`, `Kết thúc sớm` |
| Ghi chú | `Lưu ghi chú` → `Đã lưu ghi chú` |
| Test/thi | `Làm test 10 câu`, `Nộp bài`, `Đánh dấu xem lại`, `Giải thích vì sao sai`, `Thêm câu này vào thẻ ôn` → `Đã thêm vào thẻ ôn` |
| Thẻ | `Đọc to`, `Hỏi AI về từ này` |
| Trống: không có thẻ đến hạn | "Hôm nay không còn thẻ đến hạn. Học tiếp bài Spark shuffle, 25 phút?" + `Bắt đầu 25 phút` |
| Trống: chưa có ghi chú | "Chưa có ghi chú nào. Viết lại một điều bạn vừa hiểu, ví dụ CDC khác batch ở đâu, dù chỉ một câu." + `Viết ghi chú` |
| Trống: chưa nhìn lại tuần | "Tuần này chưa nhìn lại. Ba câu hỏi, khoảng 5 phút." + `Nhìn lại tuần này` |
| Lỗi lưu | "Chưa lưu được ghi chú vì mất kết nối. Nội dung vẫn còn trên máy này; bấm Lưu ghi chú khi có mạng." |
| Lỗi AI | "Chưa tạo được giải thích: cả bốn nhà cung cấp AI đều báo lỗi lúc 21:04. Thử lại sau vài phút, hoặc đọc giải thích có sẵn bên dưới." |
| Lỗi đăng nhập | "Mã truy cập không đúng. Kiểm tra APP_TOKEN trong cài đặt Worker rồi nhập lại." |
| Hết giờ thi | "Hết 90 phút, bài đã tự nộp. Bạn làm 41/45 câu." |

Quy tắc: không "Tiếp tục", "OK", "Xem thêm" chung chung; không "Rất tiếc"; không chấm than; không "→" cuối nút.

---

## Bước 3. Tự phản biện

### "Nhận brief tương tự cho app học khác, mình có ra đúng thế này không?"

| Quyết định ban đầu | Có phải mặc định? | Đã đổi gì, vì sao |
|---|---|---|
| Ý tưởng gốc "cuốn sổ/notebook" | **Có.** Sổ ghi chép là chủ đề của rất nhiều app ghi chú. | Thu hẹp thành *vở ô li Việt Nam*: mực tím, lề đỏ, giấy than. Bỏ hẳn họa tiết dòng kẻ ô li phủ nền (món phụ kiện bị loại). Chỉ giữ vạch lề, và cho nó việc thật: trục thời gian và đồng hồ. |
| Nền giấy trắng ngà ấm | **Có**, và dính cấm #1. | Đổi sang trắng hơi xanh `#F6F7FB` (màu giấy vở Hồng Hà/Campus dưới đèn tuýp), không ngả vàng. |
| Màu nhấn tím | **Có nguy cơ:** tím/indigo (#6366F1, #7C3AED) là màu "AI SaaS" quen thuộc. | Tím mực `#4B2E9E` tối, ngả đỏ hơn indigo; không gradient, không mảng tím lớn; chỉ dùng như mực (chữ, nét, một nút đặc mỗi màn). Nguồn là mực bút máy, không phải brand. |
| Font Be Vietnam Pro | **Có.** Lựa chọn phản xạ cho mọi sản phẩm Việt. | Andika: chữ dạy đọc, a/g một tầng giống chữ viết tay tiểu học, đủ IPA. Gắn với ý tưởng "đi học lại". |
| Thêm serif đọc dài (Gentium Book Plus) cho ghi chú | **Có:** "sans cho UI, serif cho đọc" là công thức. Thêm nữa subset Fontsource thiếu 17 ký tự IPA. | Bỏ. Một họ Latin duy nhất; khác biệt thật là Latin (Andika) và Hán (Khải). |
| Chữ Hán bằng Noto Sans SC | **Có.** | LXGW WenKai Screen, chữ Khải dạy viết, đi cùng ô chữ điền. Noto Sans SC chỉ còn là fallback. |
| Flashcard lật 3D, căn giữa, có bóng | **Có:** mọi app thẻ đều thế. | Giữ căn giữa và bóng (thẻ là vật thật). Bỏ xoay 3D: mặt sau mở ra *dưới* mặt trước, nên thấy cả câu hỏi lẫn đáp án. Chữ Hán trong ô chữ điền. Bốn nút tên theo người học. |
| Hôm nay mở đầu bằng "42 thẻ" cỡ to + chỉ số phụ | **Có**, dính cấm #8. | Câu "Tối nay, khoảng 45 phút" + kế hoạch 3 bước có thứ tự. Số nằm trong câu hoặc ở lề. |
| Streak + heatmap 20 tuần ở Hôm nay | **Có**, dính cấm #10 và giống GitHub/dashboard ở chỗ làm. | Bỏ cả hai (xem bên dưới). |
| Sidebar trái có icon | **Có.** | Một dòng chữ điều hướng; lề trái dành cho thời gian. Mobile: 5 nhãn chữ ở đáy. |
| Kết quả thi bằng biểu đồ tròn/thanh màu theo domain | **Có.** | Bài được chấm: điểm bút đỏ ở lề, bảng domain bằng chữ, gạch đỏ câu sai. |
| Nhìn lại tuần bằng biểu đồ cột | **Có.** | Thời khoá biểu ghi số phút + ba câu phản tư. |
| Màu xanh lá cho "đúng/đã nắm" | **Có.** | Không có xanh lá. Đúng/đã nắm là mực tím + chữ; sai là bút đỏ + chữ. |
| Dark mode = nền #121212 + chữ trắng | **Có**, gần cấm #2. | "Giấy than" `#1C1A30`, tím oải hương độ bão hoà thấp, không neon. |
| Fade-in khi tải trang | **Có.** | Chỉ một cảnh: kẻ lề khi bắt đầu phiên học. |

### Streak và heatmap: quyết định
- **Streak: bỏ.** Đúng cấm #10, và nó trừng phạt người đi làm có tối bận (một tối nghỉ là "mất chuỗi"), trái với cảm giác "bàn học của riêng mình".
- **Heatmap 20 tuần: bỏ khỏi Hôm nay.** Đó là ô màu kiểu GitHub contribution, đúng loại dashboard người dùng nhìn cả ngày, và nó trả lời "đã chăm chưa" thay vì "tối nay học gì".
- **Thay bằng:**
  1. Hôm nay: một câu ở cuối trang "Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút." và hạn thi gần nhất ở lề.
  2. Nhìn lại tuần: thời khoá biểu thứ × track với số phút viết bằng chữ, cộng phản tư. Lướt về các tuần trước bằng "Tuần trước" / "Tuần sau".
- `study_days` vẫn giữ ở backend (cần cho tổng tuần); bỏ trường streak khỏi API Hôm nay.

### Đối chiếu danh sách cấm
| # | Mục cấm | Cách tránh |
|---|---|---|
| 1 | Nền kem + serif tương phản cao + đất nung | Nền trắng xanh `#F6F7FB`, chữ Andika sans tương phản thấp, nhấn tím mực và đỏ lề. Không có serif. |
| 2 | Nền gần đen + một màu neon | Dark là giấy than xanh tím `#1C1A30`; nhấn tím oải hương `#B4A3F2` độ bão hoà thấp; đỏ lề dịu `#E27A8B`. |
| 3 | Báo giấy: kẻ mảnh, radius 0, cột chữ dày | Chỉ một vạch dọc 2px có nghĩa; không kẻ ngang giữa mục; radius theo cấp (0/3/10); cột thân 34em, khoảng thở 16–48px. |
| 4 | SaaS card giống hệt | Không có card nào ngoài thẻ ghi nhớ. Bài học, ghi chú, câu hỏi, mục tiêu có hình thức riêng (mục lục, trang, bài thi, dòng ở lề). Bóng nhuộm than chì, chỉ ở thẻ. Không gradient. |
| 5 | Template chrome | Không chữ IN HOA giãn; không chuỗi "A · B · C" (meta viết thành câu hoặc tách dòng; đổi tên bộ "Lỗi sai · <track>", xem backend); không nhãn "TỪ — cụm từ"; than chì `#25233A` thay #111; monospace chỉ cho khối mã; không "→" cuối nút. |
| 6 | Tô nổi một từ trong tiêu đề | Tiêu đề một màu, một weight. |
| 7 | Số 01/02/03 trang trí | Số chỉ dùng cho trình tự thật: kế hoạch tối nay 1–2–3, chương/bài, câu 4/10. Không viết số có số 0 đứng đầu. |
| 8 | Hero số to + nhãn + gradient | Hôm nay mở bằng câu 21px; con số nằm trong câu hoặc ở lề. |
| 9 | Fade-slide-up mỗi section, hover mọi card | Một cảnh duy nhất (kẻ lề). Hover chỉ đổi gạch chân link/nút, không nâng khối. |
| 10 | Gamification: streak, huy hiệu, confetti, vòng % | Bỏ streak, heatmap; không huy hiệu, không confetti khi hết phiên; tiến độ viết thành câu; lộ trình ghi "đã nắm/đang học/chưa học". |
| 11 | Icon set rải đều, emoji | Không icon set. Ký hiệu duy nhất là ✓ và ? dạng chữ ở lề, mang nghĩa chấm bài. Nút "Đọc to" là chữ. Không emoji. |

### Còn lo
- Andika chỉ có 400/700: phân cấp phải dựa vào cỡ và vị trí lề. Chấp nhận, vì đó là kỷ luật.
- WenKai nặng (~30 MB toàn bộ), nhưng chia 97 khối; HSK 1–2 chỉ kéo vài khối. Cần đo lần đầu trên 4G khi code.
- Mobile mất cột lề thật; vạch đỏ vẫn còn nhưng thời gian chuyển vào dòng đầu. Cần thử trên máy thật xem có còn "là vở" không.

---

## Câu hỏi cần chủ sản phẩm quyết định
1. **Nội dung bài học nằm ở đâu?** (a) soạn trong app (markdown, đọc ngay trong phiên học) hay (b) chỉ là liên kết ra tài liệu ngoài (sách, Databricks Academy, video) kèm câu hỏi định hướng.
   Wireframe phiên học đang giả định (b) + một đoạn hướng dẫn ngắn; (a) cần màn đọc dài trong phiên.
2. **Phiên học: một khối liền hay chia nhịp?** Mặc định đề xuất một khối 25 phút, cho "Học thêm 10 phút". Nếu muốn 25/5 lặp kiểu Pomodoro, vạch lề sẽ chia đoạn.
3. **Kế hoạch "Tối nay" do app tự xếp hay bạn tự xếp?** Đề xuất: app tự xếp theo luật đơn giản (thẻ đến hạn → bài tiếp theo của track có hạn thi gần nhất → test ngắn), bạn kéo đổi thứ tự hoặc bỏ bước được.

## Thay đổi backend cần có
| Cần | Đề xuất dữ liệu / API |
|---|---|
| Lộ trình chương–bài | Bảng `chapters` (track_id, số thứ tự, tên), `lessons` (chapter_id, thứ tự, tên, `est_minutes`, `guide_md` hoặc `resource_url`, deck/domain liên quan). YAML `content/tracks/<id>/path.yaml`. |
| Trạng thái bài | `lesson_progress` (lesson_id, status: `todo`/`learning`/`mastered`, `started_at`, `mastered_at`). |
| Phiên học tập trung | `focus_sessions` (id, lesson_id null được, `planned_min`, `started_at`, `ended_at`, `ended_early`, `extra_min`). Tính phút vào `study_days`. |
| Ghi chú | `notes` (id, track_id, lesson_id null được, title, `body_md`, `kind`: `quick`/`long`, `session_id` null được, created_at, updated_at). Ghi nhanh trong phiên tự lưu (debounce) và chuyển thành ghi chú dài được. AI sinh thẻ từ ghi chú đã có endpoint. |
| Nhìn lại tuần | `weekly_reflections` (week_start theo giờ VN, thứ Hai, `answers` JSON ba câu, updated_at). API trả kèm lưới thứ × track (phút, số thẻ, bài xong) từ `study_days` + `focus_sessions` + `review_log`. |
| Mục tiêu / hạn thi | `goals` (track_id, tên, `target_date`, ví dụ "Databricks DE Associate 09/01/2027", "DELF A2 06/2027"). |
| API Hôm nay | `GET /api/today` trả: thẻ đến hạn theo track + ước tính phút (từ thời gian trung bình trong `review_log`), bài tiếp theo, test ngắn gợi ý (domain yếu nhất), ghi chú còn dở, hạn thi gần nhất, tổng tuần (buổi, phút). **Bỏ streak và heatmap 20 tuần khỏi response.** |
| Cần thêm cho thẻ | Trả khoảng ôn tiếp theo của cả 4 mức kèm thẻ (đã có trong kế hoạch); thêm trường `han_viet` riêng cho thẻ tiếng Trung (hiện có thể đang nhét vào `back`). |
| Thời lượng ôn | `review_log` lưu `duration_ms` mỗi lần chấm để ước tính "khoảng 12 phút". |
| Cài đặt | `settings`: `session_minutes` (mặc định 25), `theme` (`system`/`light`/`dark`). |
| Đặt tên | Đổi tên bộ thẻ tự sinh "Lỗi sai · <track>" thành "Câu làm sai (<tên track>)" để không có chuỗi chấm giữa (cấm #5). |

---

## Bước 4. Đã xây (tóm tắt)
- Mã nguồn: `src/` (React 19 + react-router), `vite.config.ts`, `index.html`. Token ở `src/styles/tokens.css`, khung trang ở `base.css`, hình thức từng màn ở `screens.css`. Không có màu hard-code ngoài `tokens.css`.
- Font: `scripts/build-fonts.py` tải TTF Andika gốc từ google/fonts rồi subset ra `public/fonts/andika-{regular,bold,italic}.woff2` (~110 KB mỗi file; đã kiểm tra đủ tiếng Việt, tiếng Pháp, IPA kể cả θ, pinyin).
  Chữ Hán: `lxgw-wenkai-screen-webfont`, dùng bản **GB** (`lxgwwenkaigbscreen.css`, nét theo chuẩn chữ giản thể đại lục), 97 khối `unicode-range`.
- Bố cục: `Page` (vạch lề + điều hướng) và `Row` (ô lề + ô thân) dùng ở mọi màn. Trên mobile, nội dung lề thành dòng đầu của mục, vạch đỏ ở x = 16px.
- Khoảnh khắc dàn dựng: bấm "Bắt đầu 25 phút" thì vạch lề được kẻ từ trên xuống (700ms) rồi thân bài hiện ra; mực tím thấm dần xuống vạch theo thời gian. Thi dài dùng lại vạch này làm đồng hồ, nhưng không có cảnh kẻ lề.
- Khác so với Bước 2:
  - Bốn nút tự đánh giá thành mép dưới của tấm thẻ (xem Bước 5).
  - Đáp án trắc nghiệm là các dòng kẻ, chọn thì chữ cái được khoanh tròn.
  - Kế hoạch tối nay có "Để sau cùng" và "Bỏ qua tối nay", lưu theo ngày trong localStorage.

## Bước 5. Tự phê bình sau khi xây
Chụp màn hình bằng Playwright (Chrome) ở 1280px và 360px, sáng và tối, cho mọi màn. Dưới đây là ba chỗ còn "giống template" và cách đã sửa:

| Chỗ còn giống template | Vì sao | Đã sửa |
|---|---|---|
| Đáp án trắc nghiệm là 4 hộp viền bo góc có nút radio | Giao diện quiz mặc định của mọi app | Mỗi đáp án là một dòng trên tờ đề. Chọn thì chữ cái A/B/C/D được **khoanh tròn** bằng mực tím, đúng thói quen khoanh đáp án trên giấy thi. Radio vẫn còn (ẩn) để dùng bàn phím và trình đọc màn hình. |
| Bốn nút tự đánh giá là 4 hộp viền giống hệt nhau nằm dưới thẻ | Bộ "SaaS card" thu nhỏ (cấm #4) | Bốn mức thành **mép dưới của chính tấm thẻ**: một dải kẻ chia 4 ô (mobile 2×2), không viền riêng, không bo riêng. Đánh giá là việc làm trên tấm thẻ, không phải một bảng nút khác. |
| Nhãn lặp và chữ nói sai việc sẽ xảy ra | Template chrome (cấm #5) và sai quy tắc copy | Test ngắn bỏ tên track lặp ở lề (tiêu đề đã có). Nút ôn đổi thành "Học 20 thẻ mới" khi chưa có thẻ đến hạn (trước đó là "Ôn 20 thẻ"). Thẻ khái niệm hiện "Hỏi AI về thẻ này", không còn "về từ này". Khoảng ôn dưới 1 phút ghi "1 phút", không ghi "dưới 1 phút". |

Các lỗi khác đã sửa khi xem ảnh:
- "còn 25 phút" ở lề phiên học bị selector `.m strong` đè màu, nên mất màu mực tím.
- Trình soạn ghi chú bị remount khi ghi chú mới nhận id (gõ dở bị nháy). Đã gộp `/notes/new` vào `/notes/:id`.

**Yếu tố đáng nhớ duy nhất:** vạch lề đỏ. Nó chia mọi trang thành "khi nào" và "cái gì", và trong phiên học nó chính là đồng hồ: mực tím thấm xuống theo thời gian.

**Còn lại, chưa sửa:**
- Bộ lọc track ở Ôn tập vẫn là ô select mặc định.
- Nút bị tắt chỉ mờ đi (opacity).
- Tên track, bộ thẻ và tiêu đề bài test (do server sinh) còn chứa " — ". Cần đổi trong nội dung và backend, không sửa ở giao diện.
