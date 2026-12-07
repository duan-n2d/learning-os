# Bậc 6 — Grammar tích hợp, lô B

Thêm G86–G90 theo dễ/trung bình/khó **0/2/3**, giữ nguyên mọi trường và ID của
295 câu có trước lô. Ngân hàng hiện có **300 câu**, phân bố **86/161/53**.
Grammar B6 có đủ 10 câu theo mục tiêu **1/4/5**; đây là đủ số lượng theo blueprint,
không phải nghiệm thu cả B6, kết quả học hay độ khó thực nghiệm. Không seed/deploy.

| Câu / ID cuối | Khó | Nội dung kiểm và đáp án | Bài ôn trong path |
|---|---:|---|---|
| G86 · `s_f86c7260d2d97849` | 2 | Phản thân theo cấu trúc: **Du wäschst dir die Hände. Am Abend wäschst du dich.** | `cases-overview` |
| G87 · `s_d3392afcf0f520e1` | 2 | Vị ngữ/thuộc ngữ: **Die Zimmer sind ruhig. Wir suchen ein ruhiges Zimmer.** | `adjective-endings` |
| G88 · `s_66abb1b5cf8d1c0e` | 3 | Chủ sở hữu, cách và xưng hô: **Kann ich Ihren Pass sehen? Ich suche meine Tasche.** | `cases-overview` |
| G89 · `s_a3e344c82c92eb44` | 3 | Người đưa chưa biết, người nhận đã biết: **Ich weiß nicht, wer Frau Klein den Schlüssel gegeben hat.** | `subordinate-clauses` |
| G90 · `s_e67809d07f206163` | 3 | So hơn/so bằng và đuôi thuộc ngữ: **größer als / so groß wie / ein größeres Zimmer** | `adjective-endings` |

## Review từng câu

**G86:** Câu đầu nêu die Hände là phần được rửa ở Akkusativ nên người có tay được
rửa là dir ở Dativ. Câu sau nói tự rửa người, dùng dich ở Akkusativ. Lựa chọn
dich/dich áp một cách cho mọi phản thân, còn dir/dir mắc lỗi ngược lại. Bài
`pronoun-order-and-reflexives` đã dạy hai mẫu theo ich; câu kiểm vận dụng với du,
không đặt thêm một động từ phản thân chưa được chuẩn bị. Các câu đại từ trước
đây kiểm tân ngữ/người nhận, chưa có cặp phản thân này.

**G87:** Ruhig sau sind không mang đuôi cách chỉ vì chủ ngữ số nhiều; ruhiges
trước Zimmer trong ein ... Zimmer phải có đuôi của giống trung/Akkusativ. Cặp
ruhige/ruhiges đúng nửa sau nhưng sai nửa trước. Khác G19/G20/G41/G73 chỉ điền
thuộc ngữ và G79 đổi hai danh ngữ số nhiều: ở đây cùng một từ chuyển chức năng
vị ngữ/thuộc ngữ. Bài tính từ hiện hành đã giải thích cả hai chức năng.

**G88:** Nam hỏi xem hộ chiếu của người đang được xưng Sie nên chọn Ihr-, viết
hoa. Pass ở Akkusativ giống đực làm đuôi thành Ihren; không chọn Ihre theo giới
tính người sở hữu. Túi là của Nam nên dùng meine Tasche, không chuyển cả hai đồ
vật sang Ihr-. Distractor có Ihren Pass / Ihre Tasche đúng câu đầu nhưng đổi chủ
sở hữu ở câu sau. Khác G59/G83 về đại từ nhân xưng và hướng hành động: tác vụ này
kiểm hai bước riêng là xác định chủ sở hữu rồi chia từ sở hữu theo vật được nói tới.

**G89:** Wer là người đưa ở Nominativ; Frau Klein là người nhận ở Dativ và den
Schlüssel là vật được đưa ở Akkusativ. Wem Frau Klein den Schlüssel gegeben hat
là một câu gián tiếp hợp ngữ pháp nhưng hỏi bà Klein đưa cho ai, đổi vai bà từ
người nhận sang người đưa. Không thể chọn chỉ vì câu có hat ở cuối. Tác vụ khác
G65 với gehören hoặc G78 về thời điểm/có-không: nó giữ người nhận đã biết và chỉ
để người đưa là điều chưa biết, kết hợp cách của từ hỏi với khung Perfekt gián tiếp.

**G90:** B rộng hơn A vì 30 > 20 m², B rộng bằng C vì 30 = 30 m². Mẫu viết được
yêu cầu dùng größer als và so groß wie. Khi đứng trong ein ... Zimmer, dạng
so sánh größer nhận thêm đuôi -es thành größeres. Lựa chọn cuối giữ đúng hai phép
so nhưng quên đuôi ở danh ngữ. Không biến quy ước mẫu viết của bài thành phán xét
mọi biến thể größer wie trong khẩu ngữ/vùng miền. Khác G67 chỉ chọn lieber và
các câu đuôi chưa có so sánh hơn: câu này phối hợp ba chức năng trong một bản mô tả.

Khi rà cuối đã sửa một cụm của **G90 mới viết trong lô này**: từ cách nói gây hiểu
nhầm về vị trí trước ein sang “đuôi của tính từ so sánh trong cụm ein ... Zimmer”.
ID bản nháp `s_998322c75014a818` → ID cuối `s_e67809d07f206163`. Đây là chỉnh bản
nháp chưa seed của câu mới, không phải đổi một câu gốc hoặc một trong 295 câu
được bảo vệ trước lô. Receipt giữ bản trước, bản sau và nguồn bằng chứng của bản
nháp riêng; chỉ dùng bản cuối để nghiệm thu.

## Chuẩn bị trước khi dùng câu hỏi

Bổ sung mục câu hỏi gián tiếp vào `library/clause-meaning-and-practice.md`, giữ
nguyên phần cũ và ID; thời lượng 10 → 13 phút. Phần mới dạy giữ wann, viết liền
abfährt trong mệnh đề gián tiếp, đặt hat sau Partizip II trong mẫu Perfekt đơn,
và chọn wer/wem theo vai còn chưa biết. Có bảng cặp câu người đưa/người nhận,
bản dịch Việt, bài tự kiểm và câu giải đầy đủ. Không tự mở rộng sang mọi cấu trúc
nhiều động từ. Bài này đã nối từ `subordinate-clauses` trước B6 trong path.

Các mẫu phản thân, tính từ và từ sở hữu đều đã có trong các bài hiện hành;
không thêm một grammar topic chỉ để tạo câu khó. Mỗi câu có source và lý do khác
câu trước trong receipt, không lấy exact-match làm chứng minh hết trùng ý.

## Phạm vi kiểm chứng

- Kiểm chuỗi sửa nguồn: 295 câu trước lô giữ nguyên mọi trường; 300 ID hiện tại
  duy nhất. Hai thay stem gốc Q9/Q10 đã duyệt từ trước không mở rộng sang stem khác.
- Worker core chạy **600 lượt chấm chính**, chuyển rubric của 10 essay qua stub;
  không gọi LLM hoặc ghi D1. Không lấy điểm stub làm kết quả đánh giá bài viết thật.
- UI của **5 câu cuối** chạy 15 lượt desktop/mobile/dark sau sửa G90. Kết hợp với
  885 lượt đã kiểm của 295 câu không đổi, độ phủ nguồn hiện hành là **900 lượt**.
  Đây là bằng chứng ghép theo nguồn được giữ nguyên, không tuyên bố một lần chạy
  liên tục 300 câu trên bản cuối. Bản chạy trước sửa G90 giữ riêng, không dùng
  thay bằng chứng câu cuối. Đã xem ảnh mobile G89.
- Bài chuẩn bị render lại 3 chế độ; probe DOM xác nhận bảng/ví dụ mới, đã xem ảnh
  mobile. Kiểm hash toàn track vẫn phủ 14 learn/234 trạng thái sơ đồ và
  40 library/120 trạng thái. Sơ đồ không sửa trong lô này.
- Đã chạy `npm run validate` và `npm run content:check` trên bản nguồn cuối,
  cả hai exit 0; kết quả trong `b6-grammar-b-validate.log` và
  `b6-grammar-b-content-check.log`.

Bằng chứng chính: `practice/runtime-evidence/b6-grammar-b-question-additions-check.json`,
`b6-grammar-b-question-additions.json`, `b6-grammar-b-bank-target-render-check.json`,
`b6-grammar-b-bank-worker-grading-check.json`, `b6-grammar-b-prep-amendment.json`,
`b6-grammar-b-prep-render/article-render-results.json` và `current-render-check.json`.

## Phần còn lại

Grammar B6 đủ mục tiêu 1/4/5; còn **30 câu** gồm vocabulary 10, reading 10,
writing 10, mỗi domain theo 1/4/5. Ngoài dự toán này vẫn còn 10 câu dự phòng nếu
stem gốc đang chờ chưa được xử lý. Mười stem, front Grad và ba nhóm trùng ý cũ
vẫn treo. Chưa nghiệm thu toàn track, chưa có lọc pool theo bậc tự động.
