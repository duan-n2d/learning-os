# System Design — review bốn cặp thẻ trùng

Chỉ review tám thẻ thuộc bốn front đã phát hiện; chưa review hết 211 thẻ. Không sửa/xóa thẻ, đổi ID, seed hoặc chạy migration. Bảng là đề xuất chờ duyệt, chưa phải xử lý trùng hoàn tất.

## Kết quả từng cặp

| Front | Đề xuất giữ | Bản trùng cần xử lý |
|---|---|---|
| Session store dùng chung | `s_c53277991caa3609` trong `decks/sd-foundations-scaling.yaml` | `s_fd058e2fc009812f` trong `decks/sd-architecture.yaml` |
| JWT | `s_263a24da5cb2619a` trong `decks/sd-foundations-scaling.yaml` | `s_c46931daec3fd9d1` trong `decks/sd-architecture.yaml` |
| Single point of failure (SPOF) | `s_439b6deb3a7ab8bd` trong `decks/sd-comm-reliability.yaml` | `s_868814c2ec3c0fa3` trong `decks/sd-foundations-scaling.yaml` |
| Split-brain | `s_09942c4287ad075b` trong `decks/sd-data-storage.yaml` | `s_07cf292c8c701c76` trong `decks/sd-comm-reliability.yaml` |

## Session store dùng chung

**`s_fd058e2fc009812f` — `decks/sd-architecture.yaml` #3**

Back hiện tại: Lưu session ở Redis/DB thay vì RAM từng máy để nhiều app server dùng chung, giữ server stateless và cho phép thu hồi session ngay.

Tags: auth.

**`s_c53277991caa3609` — `decks/sd-foundations-scaling.yaml` #33**

Back hiện tại: Lưu session ở Redis/Memcached, cookie chỉ có session id. Mọi server đọc được; thu hồi ngay bằng cách xoá key; cần dự phòng cho store.

Tags: stateless.

**Đánh giá trùng:** Cùng hỏi nơi lưu session dùng chung để app server stateless. Bản foundations nói rõ cookie chỉ mang session id và cần dự phòng; bản architecture không tạo một mục tiêu nhớ khác. Lời thu hồi ngay cần hiểu mọi nơi xác thực dùng cùng nguồn session và không giữ cache cho phép truy cập tiếp.

**Sự thật hay câu chữ:** Trùng mục tiêu, chủ yếu khác mức chi tiết; chưa có bằng chứng hai ví dụ cụ thể đã chạy. Không gán mọi cơ chế cache/session đều thu hồi tức thì.


## JWT

**`s_c46931daec3fd9d1` — `decks/sd-architecture.yaml` #9**

Back hiện tại: Token tự chứa claim, ký bằng khoá (header.payload.signature). API xác thực chữ ký và exp mà không cần tra DB, nhưng khó thu hồi trước hạn.

Tags: auth.

**`s_263a24da5cb2619a` — `decks/sd-foundations-scaling.yaml` #34**

Back hiện tại: JSON Web Token, token ký số chứa claims và hạn dùng. Server kiểm tra chữ ký không cần tra store. Khó thu hồi trước hạn; payload không bí mật.

Tags: stateless, auth.

**Đánh giá trùng:** Cùng đối chiếu token tự chứa với session store, kiểm chữ ký và khó thu hồi. Bản foundations thêm payload không bí mật. Cả hai đang mô tả dạng JWS phổ biến mà chưa giới hạn tên JWT chung.

**Sự thật hay câu chữ:** Cần giới hạn phạm vi: JWT còn có dạng JWE mã hóa; không biến mô tả JWS ba phần thành định nghĩa mọi JWT. Đây là thiếu điều kiện kỹ thuật, ngoài vấn đề trùng ý.


## Single point of failure (SPOF)

**`s_439b6deb3a7ab8bd` — `decks/sd-comm-reliability.yaml` #33**

Back hiện tại: Thành phần mà hỏng là cả hệ thống ngừng. Loại bỏ bằng dự phòng (redundancy) độc lập ở mọi tầng: LB, app, DB, mạng.

Tags: reliability.

**`s_868814c2ec3c0fa3` — `decks/sd-foundations-scaling.yaml` #20**

Back hiện tại: Thành phần mà hỏng thì cả hệ thống hỏng. Khắc phục bằng dự phòng (redundancy) và failover.

Tags: scaling, reliability.

**Đánh giá trùng:** Cùng hỏi một thành phần hỏng kéo theo mất dịch vụ và cách dùng redundancy/failover. Bản comm-reliability nêu dự phòng độc lập và các tầng cụ thể, phù hợp nơi ôn reliability hơn.

**Sự thật hay câu chữ:** Khác độ chi tiết, chưa xác định sai sự thật ở cặp này. Dự phòng có cùng failure domain vẫn cần kiểm; không dùng câu mô tả như bằng chứng thiết kế đã chịu lỗi.


## Split-brain

**`s_07cf292c8c701c76` — `decks/sd-comm-reliability.yaml` #37**

Back hiện tại: Hai nút cùng tin mình là Primary (thường do cô lập mạng) và cùng nhận ghi, dữ liệu phân kỳ. Phòng bằng quorum, số node lẻ và fencing node cũ.

Tags: reliability.

**`s_09942c4287ad075b` — `decks/sd-data-storage.yaml` #30**

Back hiện tại: Hai node cùng tin mình là leader và cùng nhận ghi, khiến dữ liệu phân kỳ. Ngăn bằng bầu cử theo đa số (quorum), fencing token hoặc tắt hẳn leader cũ (STONITH).

Tags: replication, reliability.

**Đánh giá trùng:** Cùng hỏi nhiều node tự coi là leader/primary và nhận ghi gây phân kỳ. Bản data-storage nêu quorum/fencing/STONITH, bản comm-reliability thêm số node lẻ. Không cần hai thẻ cùng một câu hỏi ở hai deck.

**Sự thật hay câu chữ:** Số node lẻ tự nó không ngăn split-brain; phải nêu giao thức bầu cử, quorum và cách ngăn leader cũ tiếp tục tác động. Hai thẻ có ý cốt lõi giống nhau, nhưng phần điều kiện phòng lỗi cần làm rõ.

## Cách xử lý được đề xuất, chưa áp dụng

Giữ một thẻ nguồn theo bảng, lưu toàn bộ thẻ còn lại cùng ID trong hồ sơ archive và loại nó khỏi nguồn học hiện hành sau khi được duyệt. Nếu đã tồn tại trong D1, dùng đúng ID seed của thẻ trùng để suspend, giữ nguyên card_state/review_log; không tự chuyển số lần ôn hoặc điểm nhớ sang thẻ được giữ. Cần kiểm cả danh sách thẻ: suspended chỉ chứng minh không vào hàng ôn, không chứng minh mọi màn hình đều ẩn bản lưu trữ.

Nếu chọn phương án này, nguồn học từ 211 còn 207 thẻ; bốn ID rời manifest đang seed nhưng vẫn tồn tại trong archive và database cũ. Đây không phải tuyên bố bộ ID nguồn không đổi. Không xóa hàng lịch sử hoặc xóa rồi tạo lại ID. Chưa có migration/archive nào được áp dụng.

Chưa chọn phương án đổi front để tạo ID mới: đổi vài chữ nhưng giữ cùng mục tiêu vẫn là trùng ý. Nếu muốn giữ cả tám thẻ hoạt động thì phải thiết kế bốn tác vụ nhớ khác nhau và duyệt ID old→new trước.

## Giới hạn code đã kiểm

`scripts/seed.mjs` tính ID thẻ từ deck ID + front; seed chỉ INSERT/UPSERT, không tự xóa thẻ cũ khi dòng YAML bị bỏ. `worker/srs.ts` lọc `c.suspended = 0` cho cả thẻ đến hạn và thẻ mới. Schema `cards.suspended` giữ được hàng cũ; khóa card_state/review_log liên kết theo card_id. Đây là đọc code/schema hiện có, chưa chạy migration hoặc kiểm toàn bộ UI archive.

## Nguồn đối chiếu kỹ thuật

[RFC 7519, mục 3](https://www.rfc-editor.org/rfc/rfc7519.html#section-3) phân biệt JWT dạng JWS và JWE. Ghi chú JWT hiện cần giới hạn về JWS khi nói ba phần/chữ ký và payload đọc được.

[Bài báo Raft của Ongaro và Ousterhout](https://raft.github.io/raft.pdf), mục 5.2, mô tả nhận phiếu đa số và điều kiện theo term. Điều kiện này khác với chỉ đếm số node lẻ; không dùng số node lẻ đơn độc như bảo đảm an toàn ghi.

Bằng chứng nguồn/ID/back đầy đủ: `practice/runtime-evidence/duplicate-card-review.json`. Blueprint và quyết định xử lý bốn bản trùng vẫn chưa duyệt.
