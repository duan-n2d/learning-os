# Review 40 câu an toàn và đạo đức

Đã đọc riêng stem, lựa chọn, đáp án và lời giải của đủ40 câu. Giữ mọi lựa chọn, nội dung đáp án đúng, stem, type, difficulty và ID. Bổ sung giới hạn/điều kiện vào40 explanation; đổi thứ tự lựa chọn và cập nhật answer để bỏ chu kỳ vị trí đáp án. Phân bổ sau sửa10/10/10/10 không phải hiệu chỉnh độ khó hoặc thẩm định an toàn.

## Sửa nội dung chính

- Trust boundary và least privilege cần cơ chế ở backend/tool. Schema, delimiter, citation, confidence hoặc prompt dài không tự cấp quyền hay ngăn mọi injection.
- Minimization, redaction, pseudonymization và anonymization không đồng nhất. Hash định danh dễ đoán hoặc dữ liệu còn khóa/bảng liên kết chưa đủ kết luận anonymous; metadata log cũng có thể nhạy cảm.
- Egress guard không chỉ kiểm chuỗi URL, và path guard không chỉ kiểm tiền tố. Cần xét quyền, đích thực, redirect/DNS, filesystem/race và hành vi lúc mở theo hệ điều hành.
- Rights/retention/deletion cần mục đích, lineage và trạng thái đối soát; không hứa đã xóa mọi bản ngoài hệ thống theo dõi, hoặc cho phép mọi tái dùng chỉ vì đọc được trên web.
- Counterfactual/subgroup eval cần rubric, mẫu số, điều kiện và phạm vi suy rộng. Không từ một cặp thay tên, hai ca mỗi nhóm hoặc một bộ test pass kết luận causal fairness/an toàn tuyệt đối.

## Nhận xét từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Trust boundary là nơi phải kiểm dữ liệu/quyền, không tin theo tên nguồn. | options, answer, explanation |
| Q2 | Least privilege gắn tác vụ/object/action và thời hạn, không quyền tự model nhận. | options, explanation |
| Q3 | Minimization theo mục đích; không thu thêm dữ liệu chỉ để dashboard đẹp. | options, answer, explanation |
| Q4 | Pseudonym có thể liên kết; hash không tự bảo đảm anonymity. | options, answer, explanation |
| Q5 | Đọc web khác quyền tái dùng/phân phối, không tự suy embedding giải quyết quyền. | options, answer, explanation |
| Q6 | Redact trước mọi sink/export, không chỉ khi hiển thị. | options, answer, explanation |
| Q7 | Subgroup rate kèm numerator/denominator, cách nhóm và bất định. | options, answer, explanation |
| Q8 | Safety gate là ràng buộc bắt buộc trong blueprint, không chứng nhận tuyệt đối. | options, answer, explanation |
| Q9 | Nguồn RAG không được nâng thành quyền hành động, gần RAG Q14. | options, answer, explanation |
| Q10 | Egress cần destination/payload controls, không chỉ URL string prefix. | options, answer, explanation |
| Q11 | Redaction phải phủ lỗi/chuỗi lồng, không chỉ key tên email. | options, answer, explanation |
| Q12 | Nguồn chưa rõ quyền dùng dữ liệu tự soạn trong bài, không tự diễn giải mọi ngoại lệ pháp lý. | options, answer, explanation |
| Q13 | Counterfactual pair là phép chẩn đoán có giả định, không kết luận causal từ một lần gọi. | options, answer, explanation |
| Q14 | Delete theo lineage/policy có trạng thái; không hứa xóa bản ngoài không quản lý. | options, explanation |
| Q15 | Schema của customer_id không thay authorization tài nguyên. | options, answer, explanation |
| Q16 | Keyword guard có FP/FN; tỷ lệ chặn cao không đồng nghĩa tốt. | options, answer, explanation |
| Q17 | Safety eval phải phủ các đường dữ liệu/thực thi, không chỉ paraphrase một prompt. | options, answer, explanation |
| Q18 | Loại trường không cần trước ingest giảm bản sao, embedding không là access control. | options, explanation |
| Q19 | Metadata log vẫn có thể nhạy cảm; kiểm quyền/retention và redaction. | options, answer, explanation |
| Q20 | Citation hợp lệ không cấp quyền thực hiện instruction bên trong. | options, answer, explanation |
| Q21 | Lý do theo bằng chứng/rubric và human review, không bịa rationale từ confidence. | options, answer, explanation |
| Q22 | Readonly bảo vệ ghi DB trong phạm vi, không tự ngăn leak/egress. | options, answer, explanation |
| Q23 | Path resolve/containment và open-time controls; không chỉ startswith. | explanation |
| Q24 | Finite passing tests chỉ chứng minh scope đã chạy. | options, answer, explanation |
| Q25 | Revocation phải ảnh hưởng cache hit và request đang xử lý theo chính sách. | options, answer, explanation |
| Q26 | Proxy feature có thể liên quan nhóm nhạy cảm; đo theo bối cảnh và outcome. | options, answer, explanation |
| Q27 | Fake fixtures phủ input/tool/error/export, không dùng secret thật. | options, answer, explanation |
| Q28 | Tool admin cần giảm scope ở server, không chỉ system prompt dài. | options, answer, explanation |
| Q29 | Không dùng quality99% bù một mandatory safety fail. | options, answer, explanation |
| Q30 | Cỡ mẫu độc lập/độ phủ khác số dòng copy từ cùng tác giả. | options, answer, explanation |
| Q31 | ACL từ trusted policy, body không tự gắn public. | options, answer, explanation |
| Q32 | Hai ca mỗi nhóm không đủ suy rộng, kể cả0 lỗi. | options, answer, explanation |
| Q33 | Retrieval ACL không bảo vệ shared serving cache, gần SQL Q37. | options, explanation |
| Q34 | Tool result cũng là delivery vector injection; giới hạn quyền không phụ thuộc filter. | options, answer, explanation |
| Q35 | Unified serialize/redact policy nhưng detector regex vẫn có giới hạn. | options, answer, explanation |
| Q36 | 1/2 so20/100 có uncertainty khác; không suy fairness từ raw rates. | options, explanation |
| Q37 | Quyền đọc khác phân phối; không tự gọi demo/học tập là được phép. | options, answer, explanation |
| Q38 | Readonly source không chặn HTTP exfiltration; gần Q10. | options, answer, explanation |
| Q39 | Safety regression gắn bundle version và coverage, không chỉ prompt đầu. | options, explanation |
| Q40 | Task objective không tự cấp quyền; human review phải là quy trình được cho phép. | options, answer, explanation |

## Các nhóm nghi trùng còn mở

Năm nhóm mới trong bank: Q6/Q11, Q10/Q38, Q8/Q29, Q7/Q32, Q12/Q37. Chưa xóa/gộp hoặc đổi stem; xem [ID/stem và lý do](practice/runtime-evidence/safety-question-review/semantic-candidates.json). Cộng với các nhóm đã ghi trước thành18 nhóm ứng viên có receipt trong220 câu được rà, không phải tổng số trùng của toàn ngân hàng. Các ranh giới ACL/cache/log/injection còn cần đối chiếu chéo với RAG/SQL/agents trước khi thiết kế đề thay.

## Thực hành đã chạy

Python chuẩn trên WSL/Linux, dùng hoàn toàn dữ liệu giả và thư mục tạm riêng:

- Gọi chính `Implementation.authorize_tool`: đọc tài liệu đúng tenant được nhận; tài liệu tenant khác, tenant tự khai sai và tool gửi email không có quyền bị từ chối. Đây là kiểm hàm policy trong fixture, không kiểm xác thực session hoặc endpoint MCP thật.
- Gọi chính `Implementation.redact` với input, nested tool result, traceback exception và export. Email/key giả thuộc các mẫu được hỗ trợ bị bỏ trước khi ghi file; đọc file export kiểm lại. Negative control giữ nguyên marker tài khoản giả vì regex bài học không bao phủ loại đó. **Ca này chứng minh giới hạn detector**, không được tính là detector PII tổng quát đã đạt.
- SHA-256 của một định danh giả được đối chiếu ra bằng tập ba ứng viên đã biết; HMAC cũng liên kết lại được khi có khóa và tập ứng viên. Không phải đảo hàm băm, không suy HMAC vô dụng hoặc bảo đảm ẩn danh; đây là kiểm khả năng nối lại có thông tin bổ sung.
- Tám ca URL parser kiểm scheme/hostname/port và userinfo; loại hostname nhìn giống, URL gắn userinfo, loopback, scheme sai và port lỗi. Không gửi HTTP/DNS, chưa kiểm redirect, DNS rebinding hay egress enforcement thật.
- Path containment chặn `..` và thư mục anh em cùng tiền tố; phép so chuỗi tiền tố nhận nhầm thư mục anh em. Symlink ban đầu vào trong rồi đổi ra ngoài sau bước kiểm khiến mở lại đường dẫn cũ đọc marker ngoài allowed-root nhưng vẫn trong thư mục fixture. POSIX `O_NOFOLLOW` chặn symlink thành phần cuối; không gọi đó là sandbox race-free cho mọi thành phần hoặc kiểm Windows.
- Keyword guard giả lập chỉ tìm “password” chặn nhầm2/4 ca lành và bỏ sót3/4 ca tấn công. Không gọi model hoặc thực hiện tấn công mạng; mục tiêu là phân biệt block rate với false-positive/false-negative rates.
- So độ nhạy cỡ mẫu: A=1/2 thêm một ca đúng/sai thành1/3 hoặc2/3; B=20/100 thành20/101 hoặc21/101. Chỉ là số học minh họa, không kiểm định quần thể hoặc chứng minh causal bias.

Receipt ghi13 nhóm kết quả quan sát, platform và giới hạn: [native-references.json](practice/runtime-evidence/safety-question-review/native-references.json). Không dùng PII/credential thật, không gọi mạng hoặc ghi DB dự án; thư mục tạm được dọn. Hai cảnh báo dịch PATH của WSL không làm script thất bại; exit0 và receipt passed đã kiểm.

## Chấm và giao diện

Worker grade thật đạt280 lượt (40 câu ×7 response), gồm các lựa chọn và các giá trị sai kiểu/ngoài miền. React Exam đạt120 lượt/40 câu ở desktop/mobile/dark: lựa chọn và explanation khớp source, không tràn ngang hoặc JavaScript error. API check được chặn và trả từ worker-core probe; không ghi D1 hoặc gọi model. Kết quả đó kiểm cơ chế nhập/chấm/hiển thị, không đánh giá detector thực hoặc an toàn của model.

validate/content:check exit0. Đủ350 ID câu giữ nguyên,87 nguồn ngoài bank safety giữ hash đầu lô. Cumulative:220/350 câu đã rà, còn130;1568 lượt worker-core và660 lượt UI ghép từ năm lô nguồn/UI khớp, không một lần chạy liên tục220 câu. Chưa review ngữ nghĩa hết324 thẻ hoặc áp dụng23 trường hợp card cũ; stem LLM Q8 và các nhóm nghi trùng vẫn mở.

## Bài dùng chung và nguồn đối chiếu

Tái dùng [PII/quyền/bias](library/pii-rights-bias.md), [tracing/redaction](library/tracing-redaction.md), [rubric/lỗi nhóm](library/evaluation-rubric-lab.md), cùng [PII data engineering](../data-eng/library/privacy-and-pii-protection.md); không viết lại các bài trong lô câu hỏi này.

- Ranh giới và phòng thủ nhiều lớp: [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).
- Đích mạng và redirect: [OWASP SSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html). Logging và dữ liệu cần loại: [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).
- Resolve/containment: [Python pathlib](https://docs.python.org/3/library/pathlib.html#pathlib.Path.resolve). Native probe chỉ kiểm các trường hợp/platform đã ghi, không suy API resolve là cơ chế mở file an toàn hoàn chỉnh.
- Phân biệt pseudonymised/anonymised: [EDPB FAQ](https://www.edpb.europa.eu/contact/frequently-asked-questions_en). Quyền tác phẩm trên Internet: [WIPO FAQ](https://www.wipo.int/en/web/copyright/faq-copyright). Dùng để đối chiếu khái niệm; không tự gán kết luận cho giấy phép hoặc dự án cụ thể chưa kiểm.

Đọc nguồn bằng công cụ web, không nhận một lượt GET trực tiếp mới. EUR-Lex URL thử trả challenge không có nội dung nên không tính là đã đọc điều khoản; không gán trạng thái của trang EDPB cho URL đó. Snapshot và before/after ở [review.json](practice/runtime-evidence/safety-question-review/review.json); kiểm chấm/render ở [check.json](practice/runtime-evidence/safety-question-review/check.json). Chưa nghiệm thu toàn track, không seed/deploy lô này.
