# Bài chuẩn bị cho sáu đề nháp xuyên bank đầu tiên

Đã review rồi sửa bốn bài library hiện có để dạy sáu chủ đề còn thiếu của [lô đề nháp 01](question-cross-bank-drafts-01.md). Giữ toàn bộ **chín block Python cũ**, thêm sáu block độc lập và rút hai summary đang lặp mở đầu. Không thêm library/learn, không thay schema YAML, path, bank, stem/front hoặc ID. Các file đề nháp giữ nguyên; trạng thái thiếu prerequisite trong chúng là lịch sử lúc lập đề, được bổ sung bằng báo cáo này thay vì viết lại bằng chứng cũ.

| Bài | Phần bổ sung | Giờ đọc trước → sau |
|---|---|---|
| [Python tối thiểu](library/python-for-ai-engineers.md) | Mục 0 B1: environment allowlist trước spawn, copy mapping khác env=None, secret giả và giới hạn không phải sandbox | 9 → 25 phút |
| [Baseline/metrics](library/baseline-and-metrics.md) | Manifest nghĩa nhãn, chuẩn hóa trước F1, chấm lại output cố định để phân biệt lỗi evaluator với suy đoán từ gap | 10 → 25 phút |
| [Hợp đồng đầu ra](library/structured-contracts-eval.md) | Byte stream/decoder state, JSON duplicate key trước dict, coverage và accuracy-answered qua hai cổng riêng | 10 → 35 phút |
| [Schema ticket](library/ticket-schema-worked-example.md) | loc qua model/list, index từ 0, nhiều lỗi và chỉ xuất field/type cần thiết | 20 → 30 phút |

Tổng thời gian đọc bốn bài: **49 → 115 phút**; đây là metadata ước lượng, chưa đo thời gian người học. Dự kiến thực hành phần thêm **60–120 phút**, tách khỏi giờ đọc. Không nhồi toàn bài 35 phút vào một lesson 25 phút: đề xuất phân phần byte/adapter cho sdk-client, parser cho llm-prompt-structured, dual gate cho llm-eval-baseline, error location/repair cho validation-and-abstention. Phân phần này được ghi trong [assessment-map phiên bản 02](question-draft-assessment-map-02.md), chưa sửa path hoặc runtime.

## Thực hành đã kiểm

[Native receipt hiện hành](practice/runtime-evidence/cross-bank-prerequisite-review-01/native.json) thực thi **sáu block mới và 45 ca biên**, kiểm chín block cũ giữ nguyên nội dung. Chín block cũ không được tuyên bố chạy lại trong lượt này; bằng chứng review trước đó được giữ nguyên.

- Process con thật chỉ nhận environment tổng hợp và secret giả: copy còn key; allowlist không key; bỏ MODE lộ lỗi config; env=None kế thừa trong parent tổng hợp. Chờ các process thoát, không sửa environment của agent. Không nhận đã sandbox file/network hoặc mọi đường secret.
- F1 trên output cố định: trước normalize validation=0, sau mapping đúng nghĩa=1; một dự đoán sai thật vẫn làm F1 còn 2/3. Kiểm chiều dài, mã lạ, boolean, tập rỗng và mẫu số không xác định. Không train model hoặc đo generalization/shift thực.
- UTF-8 giữ text qua mọi điểm chia byte của payload, ký tự bốn byte và stream rỗng; FF hoặc kết thúc thiếu byte bị chặn. Không kiểm SSE framing/socket/provider.
- JSON parser thật chặn key lặp cùng value, lồng nhau hoặc Unicode escape tương đương; key ở hai object riêng và chữ trong string được phép. Hook không thay giới hạn kích thước hoặc toàn bộ contract JSON/schema.
- Dual gate dùng fixture 12 ca khác số liệu đề nháp: Wide/Careful fail hai loại cổng khác nhau; Balanced pass. Kiểm đúng ngưỡng, thiếu một correct, không trả lời, count âm/sai/bool. Không dùng fixture để khẳng định chất lượng model thật.
- Pydantic thực định vị phần tử đầu/hai/ba và nhiều lỗi; không xuất input/ctx của synthetic secret marker. Đây là đường lỗi của schema kiểm soát được, không phải bảo đảm mọi loc/key động đều an toàn.

Tài liệu chính thức được mở đối chiếu cho subprocess, codecs, json, Fraction và error handling; link nằm cạnh phần học tương ứng. Hai lần render đầu được giữ: bổ sung link Fraction cho bài baseline và sửa JSON inline tràn mobile. Receipt cuối gắn đúng source sau sửa, không dùng receipt trước sửa để nhận bản cuối đạt.

## Render bài và đề nháp

[Render library](practice/runtime-evidence/cross-bank-prerequisite-review-01/render.json): bốn bài × ba viewport × light/dark = **24 presentation**. Heading/code khớp, không lỗi JS hoặc tràn ngang toàn trang, code/table cuộn hết được. Đã xem bốn ảnh mobile; không thay renderer đóng băng để bỏ qua lỗi.

[Worker grading](practice/runtime-evidence/cross-bank-prerequisite-review-01/draft-worker-grading.json) chạy **60 response probe** trên chính body grade/normalize lấy từ worker/exam.ts cho sáu đề chưa áp dụng. [Render đề nháp](practice/runtime-evidence/cross-bank-prerequisite-review-01/draft-render.json) kiểm **36 presentation**, bốn lựa chọn, stem, đáp án đúng và explanation qua API fixture trả kết quả Worker đã kiểm. Đã xem sáu ảnh mobile. Đây không phải Worker HTTP/auth/D1 integration hoặc đánh giá độ phân biệt trên người học; không ghi đáp án/chat thật. Lượt đầu sai selector test vì option thực dùng span, đã sửa theo DOM và giữ helper cũ trong selector-attempt.

Các kiểm tra chỉ xác nhận text/code/feedback và overflow; chưa nghiệm thu mọi hit target, bàn phím vật lý hoặc assistive technology. Ảnh đề cuối có launcher chat nằm trên một đoạn explanation ở vị trí cuộn đã chụp; chưa kiểm hay sửa tổng thể việc che nội dung ở màn Exam, không nhận UI hoàn toàn không chồng lấp từ lượt này.

Validate/content:check và hai Node ID checker đạt: 350 câu hiện hành, 29 proposed ID cũ, 6 proposed ID mới; **0 ID hiện hành đổi**. Teaching chain hiện có **9 transition, 21/88 source đổi, 67 giữ nguyên**, không thay ID thẻ/câu/bài. Bốn bài vừa sửa chưa commit/seed/deploy. Bản phát hành 16 bài trước đó vẫn là bản riêng, không bao gồm các sửa mới này.

## Việc còn lại

Sáu chủ đề prerequisite đã có bài/ví dụ; vị trí đọc/mốc cho 35 proposal được xếp trong map 02. Điều đó không phải duyệt stem mới, áp dụng câu, cưỡng chế chapter hoặc nghiệm thu toàn bank. Vẫn còn **36 target chưa có đề đầy đủ**, các quyết định thẻ/stem chờ duyệt, assessment-map toàn 350 câu và kiểm chứng capstone theo phạm vi thực. Không nhận track đã hết trùng ý.
