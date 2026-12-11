# Bổ sung17 câu bậc2 và giữ nguyên138 câu trước đó

Báo cáo này mô tả pha bậc2 (138→155 câu). Toàn ngân hàng hiện có258 câu; số155 và runtime310/465 bên dưới là bằng chứng lịch sử đã giữ riêng. Xem [lô bậc3](b3-core-question-additions.md) cho phần tiếp theo.

Đã thêm8 grammar và9 vocabulary, gồm10 dễ/4 trung bình/3 khó. Ngân hàng tăng138→155 câu, phân bố hiện75/76/4. Tất cả138 câu trước lô này giữ nguyên mọi trường và ID.17 ID mới là phần thêm, không migration. Không sửa thẻ/library/learn, không thêm domain hoặc field schema mới.

## Điều kiện vào và phạm vi

Bậc2 nội bộ gồm cả chapter cases và verbs; các câu mới dùng sau khi đã học cách, đại từ, modal, tiền tố và phủ định liên quan. Một câu có modal không được tự đưa vào mốc cases trước khi học modal chỉ vì cùng bậc sở hữu. App chưa có bộ lọc theo bậc/lesson, nên các phiếu cố định trong guide vẫn là mốc đang dùng. Bậc2 không phải CEFR B2.

Không dùng Perfekt hoặc mệnh đề phụ chưa dạy để tạo độ khó. G56 chỉ rõ nguồn learn đã dạy-n Dativ số nhiều và ngoại lệ. Với thứ tự đại từ, đề G58 giới hạn mẫu trung tính/không nhấn; không biến mọi thứ tự khác thành lỗi tuyệt đối. Các quy định/lịch hiện diện đều giả, không được coi là thông tin về cơ sở thật.

## Từng câu và lý do thêm

| Câu | ID mới | Khó | Mục tiêu và đáp án | Nguồn đã học / bài ôn | Khác tác vụ gần nhất |
|---|---|---:|---|---|---|
| grammar Q53 | `s_b6d628aa9bc0007a` | 1 | Nhận diện vai chủ ngữ Nominativ khác tân ngữ. Đáp án: Der Mann | [`library/cases-overview.md`](library/cases-overview.md) / `cases-overview` | Các câu cũ G1/G2 điền mạo từ tân ngữ; câu mới xác định vai của cả cụm trong câu, không đổi một danh từ trong cùng mẫu điền cách. |
| grammar Q54 | `s_918bb46c637cb1a2` | 1 | Nhận diện dạng modal muss không thêm-e theo ich. Đáp án: muss | [`library/modal-verbs.md`](library/modal-verbs.md) / `modal-verbs` | G16 cũ chọn nghĩa dürfen cho lời cấm; G35 chọn nguyên mẫu sau modal. Câu này kiểm dạng chia modal theo người nói, khác hai tác vụ đó. |
| grammar Q55 | `s_7380d3b04af57e9c` | 1 | Giữ tiền tố không tách của verstehen khi chia Präsens. Đáp án: verstehe | [`library/separable-forms-and-practice.md`](library/separable-forms-and-practice.md) / `separable-verbs` | G11 cũ kiểm anrufen tách; câu mới kiểm trường hợp không tách, ngăn áp một quy tắc cho mọi tiền tố. |
| grammar Q56 | `s_e3071454207877e6` | 1 | Nhận diện-n của danh từ Dativ số nhiều sau mit. Đáp án: Kindern | [`learn/dativ-praepositionen.yaml`](learn/dativ-praepositionen.yaml) / `prepositions` | V2 cũ chỉ hỏi số nhiều Kinder; G3 chọn giới từ mit. Câu này chuyển dạng số nhiều sang cách được giới từ yêu cầu. |
| grammar Q57 | `s_277f2c1c5d2a880c` | 1 | Dativ của cách xưng Sie và viết hoa theo người nhận. Đáp án: Ihnen | [`library/personal-pronouns.md`](library/personal-pronouns.md) / `personal-pronouns` | G26 cũ thay er bằng ihm; G52 bậc1 hỏi tên bằng Sie. Câu mới yêu cầu dạng Dativ của người đối thoại lịch sự. |
| grammar Q58 | `s_e86eee08a388bb03` | 2 | Kết hợp đại từ thay vật với thứ tự trung tính Akkusativ–Dativ. Đáp án: Ich gebe es dir. | [`library/pronoun-order-and-reflexives.md`](library/pronoun-order-and-reflexives.md) / `personal-pronouns` | G26/G27 cũ chỉ điền một đại từ; câu này giữ hai vai và chuyển sang mẫu hai đại từ, không thay tên người trong cùng một ô trống. |
| grammar Q59 | `s_d46e56232caa2c49` | 3 | Phối hợp hai hướng hành động với ngôi người nói/người nhận và Dativ. Đáp án: Können Sie mir helfen? Ich gebe Ihnen das Buch. | [`library/personal-pronouns.md`](library/personal-pronouns.md) / `personal-pronouns` | Tác vụ chuyển giao: G58 xét thứ tự đại từ trong một hành động; câu này phải giữ hai hành động ngược chiều giữa người nói và người nghe. Không cần Perfekt hoặc câu phụ. |
| grammar Q60 | `s_574739c8d42e476b` | 3 | Đối chiếu bắt buộc, không bắt buộc và bị cấm trong cùng hồ sơ. Đáp án: Lan muss nicht kommen. Nam muss kommen. Beide dürfen hier nicht rauchen. | [`library/modal-meaning-and-practice.md`](library/modal-meaning-and-practice.md) / `modal-verbs` | G16 cũ chỉ nhận diện một lời cấm. Câu mới phải bảo toàn đồng thời ba điều kiện; không chỉ đổi tên trong câu có darf. |
| vocabulary Q46 | `s_6d0497fe56f9ae69` | 1 | Nhận diện nghĩa kết thúc trạng thái của nicht mehr. Đáp án: nicht mehr | [`library/negation-scope-and-practice.md`](library/negation-scope-and-practice.md) / `negation` | Ngân hàng cũ có kein/nicht nhưng chưa kiểm cụm thời gian không còn nữa; khác việc chỉ điền phủ định trước danh từ/tính từ. |
| vocabulary Q47 | `s_c91d7a3fe8ec8a21` | 1 | Phân biệt phủ định tần suất với người/vật/địa điểm. Đáp án: nie | [`library/negation-scope-and-practice.md`](library/negation-scope-and-practice.md) / `negation` | G46 cũ kiểm lời đáp doch cho câu hỏi phủ định; câu mới kiểm nghĩa phủ định tần suất, không phải lời đáp đó. |
| vocabulary Q48 | `s_90f89e216619fd2c` | 1 | Chọn phủ định chủ thể là người: niemand. Đáp án: Niemand | [`library/negation-scope-and-practice.md`](library/negation-scope-and-practice.md) / `negation` | Khác V47 hỏi tần suất nie: câu này nhận diện loại đối tượng và vị trí chủ ngữ, không đổi trạng từ trong cùng bản dịch. |
| vocabulary Q49 | `s_7d47bc17069b4198` | 1 | Nhận diện nghĩa mitbringen khi mang vật theo. Đáp án: mitbringen | [`library/modal-meaning-and-practice.md`](library/modal-meaning-and-practice.md) / `separable-verbs` | V16 cũ dịch aufstehen; câu mới nhận diện hành động mang vật theo, không lặp cùng từ hoặc cùng đáp án. |
| vocabulary Q50 | `s_0b6b28651b5cda4d` | 1 | Khôi phục nguyên mẫu mitkommen và nghĩa đi cùng. Đáp án: mitkommen | [`library/separable-verbs.md`](library/separable-verbs.md) / `separable-verbs` | Khác V49 nhận diện mang vật theo: phải nối hai phần kommst/mit thành đúng động từ; không chỉ đoán từ cùng tiền tố. |
| vocabulary Q51 | `s_013e3d1eb2c46a66` | 2 | Giữ riêng khả năng và ý muốn bị phủ định. Đáp án: Lan có khả năng đến nhưng không muốn đến. | [`library/modal-verbs.md`](library/modal-verbs.md) / `modal-verbs` | G16 cũ kiểm cho phép/lời cấm; câu này đọc hai modal khác nghĩa trong cùng câu, không đồng nhất khả năng với ý muốn. |
| vocabulary Q52 | `s_b10b44c14c53d6df` | 2 | Nguồn yêu cầu của sollen khác ý muốn của wollen. Đáp án: Yêu cầu Lea nhận từ giáo viên. | [`library/modal-verbs.md`](library/modal-verbs.md) / `modal-verbs` | Khác V51 đối chiếu khả năng/ý muốn: câu này truy nguồn một yêu cầu từ người khác dựa ngữ cảnh, không đổi động từ cho cùng câu trả lời. |
| vocabulary Q53 | `s_7909b5a0af24cb18` | 2 | Hiểu phạm vi thêm vào của nicht nur ... sondern auch. Đáp án: Lea học cả tiếng Đức lẫn tiếng Anh. | [`library/negation-scope-and-practice.md`](library/negation-scope-and-practice.md) / `negation` | Khác các câu phủ định một việc: mẫu này khẳng định cả hai thành phần, không phải sửa từ Berlin sang Köln hoặc đáp doch. |
| vocabulary Q54 | `s_03a434422903cf6c` | 3 | Tích hợp chưa/không còn/không bao giờ theo ba người và không suy tương lai. Đáp án: Lan chưa ở đây; Mai không còn ở đây nữa; Nam không bao giờ ở đây theo phiếu. | [`library/negation-scope-and-practice.md`](library/negation-scope-and-practice.md) / `negation` | V46/V47 kiểm nghĩa thành phần. Câu này chuyển sang một phiếu có ba người, yêu cầu bảo toàn đồng thời trạng thái và giới hạn suy luận; không chỉ thay tên trong câu định nghĩa. |

## Vì sao ba câu khó không chỉ dài hơn

-G59 cần giữ hai hướng hành động, hai vai người nói/người nhận và dạng Dativ. Một cặp câu có thể đúng ngữ pháp nhưng đổi ai giúp ai hoặc ai đưa sách cho ai, nên chưa đủ khi chỉ nhận ra một lời nhờ lịch sự.
-G60 cần đồng thời giữ quyền chọn của Lan, sự bắt buộc của Nam và lệnh cấm chung. Nhầm müssen nicht với nicht dürfen làm thay đổi một điều kiện dù hai điều còn lại đúng.
-V54 ghép ba phạm vi thời gian với ba người. Chưa không đảm bảo sẽ đến; không còn khác chưa bao giờ; không bao giờ không được rút thành chỉ vắng hôm nay. Các câu đơn và từ phủ định đều đã dạy; việc phối hợp chúng là phần chuyển giao.

Nhãn difficulty là review biên tập theo tác vụ trong bậc, chưa có dữ liệu người học để chứng minh độ khó thực nghiệm hoặc độ phân biệt. Ba tác vụ này không chứng minh ngân hàng đã đủ toàn bộ câu khó còn thiếu.

## Tỷ lệ và câu còn treo

| Bậc2/domain | Trước dễ/TB/khó | Thêm | Hiện có | Không bị treo vì stem |
|---|---:|---:|---:|---:|
| Grammar |10/11/1 |5/1/2 |15/12/3 |15/10/2 |
| Vocabulary |0/1/0 |5/3/1 |5/4/1 |5/4/1 |

40 câu sở hữu chính theo50/40/10, nhưng G22/G24/G45 còn chờ làm rõ stem: chỉ37 câu không bị treo. Không báo đã có mốc tự động40 câu hợp lệ. Trong toàn ngân hàng, bốn câu mang nhãn khó gồm ba tác vụ mới và G24 đang chờ; không tính G24 vào bộ mới được đề xuất qua mốc.

Kịch bản thiếu toàn track giảm192→175 câu sau lô này, chưa kể10 dự phòng nếu stem tiếp tục treo.175 câu đó chưa được tạo. Ba nhóm trùng ý cũ chưa xử lý vì cần quyết định stem; không dùng kết quả kiểm trùng nguyên văn để gọi là không trùng ý toàn track.

## Kiểm chứng nguồn và thực hành

-So sánh trước/sau toàn bộ138 câu: không đổi bất cứ trường nào của câu cũ,138/138 ID cũ còn đủ;17 ID thêm không giao với ID cũ. Chuỗi receipt gốc/đã duyệt/sửa trường/difficulty/bậc1/bậc2 được kiểm theo đúng thứ tự.
-Đã giữ nguyên báo cáo runtime bậc1 ở pha138 câu và ảnh cũ. Renderer hiện dùng thư mục b2-bank-render riêng, tránh ghi đè bằng chứng ảnh trước đó. Checker lịch sử bậc1 kiểm toàn chuỗi hiện tại trước khi đọc snapshot pha bậc1.
-Actual worker grade/normalize:155 câu,310 lượt chính và5 biến thể text, không gọi model ngoài hoặc ghi DB. Essay dùng stub ghi nhận rubric; không chấm chất lượng viết thật.
-Giao diện155 câu ×desktop/mobile/dark =465 lượt, gồm51 lượt cho17 câu mới. Không tràn ngang/JS lỗi; đã xem mobile V54. Phản hồi HTTP dùng fixture từ worker-core probe, chưa phải tích hợp Worker/D1/provider sống.
-npm run validate và npm run content:check sau nguồn cuối đều exit0. Kiểm logic/nguồn/runtime không thay đánh giá ngôn ngữ độc lập hoặc dữ liệu người học.

Bằng chứng: [receipt và ID mới](practice/runtime-evidence/b2-question-additions.json), [kiểm138→155](practice/runtime-evidence/b2-question-additions-check.json), [grader](practice/runtime-evidence/b2-bank-worker-grading-check.json), [render](practice/runtime-evidence/b2-bank-render-check.json), [npm](practice/runtime-evidence/b2-questions-npm-checks.json).

Không seed/deploy. Toàn track chưa hoàn tất: còn các bậc sau, các stem/Grad chờ duyệt, trùng ý và giới hạn code đã ghi.
