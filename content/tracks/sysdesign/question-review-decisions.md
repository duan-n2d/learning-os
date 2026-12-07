# Đề xuất sửa câu hỏi System Design — chờ duyệt

Ngày 2026-12-04. Ba câu đầu tiên được ghi từ review SQL/NoSQL/index/storage.
Chưa áp dụng, chưa seed. Không phải báo cáo đã review toàn bộ 106 câu.
ID dùng SHA1 của `sysdesign + NUL + data + NUL + stem.trim()`, lấy 16 hex và thêm `s_`.

## Q3 — hai equality trong composite index

- ID giữ: `s_7ade7aade653b6d6`.
- Stem giữ nguyên: “Bảng orders 200 triệu dòng, truy vấn WHERE customer_id = ? AND status = 'open' ORDER BY created_at DESC LIMIT 20 chậm. Index nào hợp lý nhất?”
- Giữ phương án đúng số 4 `(customer_id, status, created_at)`.
- Đề thay phương án số 3 từ `(status, customer_id, created_at)` thành `(status, created_at)`.
- Explanation đề xuất: “Đưa cả customer_id và status vào phần equality trước created_at cho phép tìm đoạn của đúng khách và trạng thái rồi đọc theo thời gian. Phương án chỉ có status và created_at vẫn có thể phải lọc nhiều đơn của các khách khác trước khi đủ 20 dòng. Nếu cả hai index đều chứa hai equality ở đầu thì không loại một phương án chỉ vì status ít giá trị; thứ tự hai cột còn phải xét các truy vấn khác và dữ liệu.”
- Đây là sửa tính đúng/mơ hồ của câu, không chỉ câu chữ. Thay options/explanation không đổi ID; chưa áp dụng khi blueprint còn chờ duyệt.
- Fixture đã kiểm hai thứ tự equality bằng SQLite: kết quả giống nhau và không cần temp sort, không benchmark 200 triệu dòng.

## Q4 — điều kiện thiếu cột đầu

- ID cũ: `s_73123a5ddb1f460b`.
- Stem cũ: “Có index (country, city, age). Truy vấn nào sau đây KHÔNG dùng được index này để thu hẹp tìm kiếm?”
- Stem đề xuất: “Có index B-tree (country, city, age). Chỉ xét truy cập theo prefix liên tục, bỏ qua skip-scan và quét toàn bộ index. Truy vấn nào không dùng được một prefix bắt đầu bằng country để giới hạn phạm vi tìm kiếm?”
- ID đề xuất: `s_5c0e141c9b58c388`; old→new: `s_73123a5ddb1f460b` → `s_5c0e141c9b58c388`. Đây là ánh xạ đề xuất, chưa áp dụng.
- Giữ bốn options và đáp án số 2 như nguồn hiện tại.
- Explanation đề xuất: “Trong mô hình prefix liên tục được giới hạn ở đề, điều kiện chỉ có city và age không cố định được country ở cột đầu. Ngoài giới hạn này, một số engine/planner có thể dùng skip-scan hoặc quét index; cần EXPLAIN trên dữ liệu thật trước khi kết luận index vô ích.”
- Đây là sửa phạm vi khẳng định kỹ thuật. Stem thay làm đổi ID; chỉ ghi old→new ở receipt đề xuất, chưa di chuyển hoặc tạo source row.
- Mặc định giữ nguồn cũ cho đến khi được duyệt. Nếu được thay, phải có quyết định bảo toàn lịch sử trước seed; không xóa hàng cũ trong D1.

## Q6 — INCLUDE và MVCC

- ID giữ: `s_3c9364fe89d52584`.
- Giữ nguyên stem hỏi PostgreSQL và index `(user_id) INCLUDE (email)`.
- Đề thay phương án đúng số 2 thành “Có thể dùng index-only scan, giảm đọc heap khi visibility map cho phép”.
- Explanation đề xuất: “Index có đủ cột cho truy vấn nên có thể phục vụ index-only scan. PostgreSQL vẫn kiểm visibility map; với page chưa all-visible, engine phải thăm heap để kiểm MVCC. INCLUDE không bảo đảm Heap Fetches luôn bằng 0; cần kiểm plan thực.”
- Các phương án còn lại và chỉ số đáp án giữ nguyên. Đây là sửa điều kiện kỹ thuật bị thiếu, không đổi stem/ID.
- Chưa chạy PostgreSQL trong đợt này; phần MVCC đối chiếu tài liệu chính thức.

## Hồ sơ kiểm chứng

`practice/runtime-evidence/data-question-review-proposals.json` lưu đề xuất cụ thể,
ID tính bằng script và hash file nguồn. `practice/record_data_storage_review.py`
kiểm nguồn không đổi trước khi tạo receipt và cập nhật ledger. Cả ba đề xuất đều
`applied=false`; không tự coi duyệt release sửa hiển thị là duyệt các câu này.

## Lô replication/sharding/consistent hashing

Bốn đề xuất bổ sung Q10/Q14/Q15/Q17 ở
[replication-question-proposals.md](replication-question-proposals.md), đều giữ
stem/ID và chưa áp dụng. Receipt riêng `practice/runtime-evidence/replication-question-proposals.json`
lưu old/proposed đầy đủ. Tại mốc lô đó có bảy đề xuất, chỉ Q4 đề nghị đổi stem/ID; chưa seed.

## Lô CAP/isolation/failover

Bốn đề xuất mới ở [consistency-question-proposals.md](consistency-question-proposals.md):
data Q18/Q20/Q24 và reliability Q3. Chỉ data Q20 đề nghị thay stem; các câu khác
giữ ID. Tổng hiện hành 11 đề xuất, hai stem data Q4/Q20 cần duyệt riêng; tất cả
chưa áp dụng ở mốc đó. Receipt `practice/runtime-evidence/consistency-question-proposals.json`
lưu old→new cụ thể, không phải một migration đã được phép chạy.

## Lô queue/pubsub/stream

Năm đề xuất explanation communication Q7/Q8/Q10/Q11/Q13 ở
[messaging-question-proposals.md](messaging-question-proposals.md), đều giữ
stem/ID/options/answer. Tổng hiện hành **16 đề xuất**, vẫn chỉ hai stem data
Q4/Q20 cần duyệt ID. Receipt `practice/runtime-evidence/messaging-question-proposals.json`
lưu đầy đủ old/proposed; tất cả chưa áp dụng, chưa seed.

## Lô API/auth/rate limiting

Bảy đề xuất explanation ở [api-auth-rate-question-proposals.md](api-auth-rate-question-proposals.md)
giữ toàn bộ stem/ID/options/answer. Tổng hiện hành **23 đề xuất**, vẫn chỉ hai
stem data Q4/Q20 đề nghị đổi ID. Receipt
`practice/runtime-evidence/api-auth-rate-question-proposals.json` ghi old/proposed;
chưa áp dụng hoặc seed bất kỳ đề xuất nào.

## Lô retry/observability/CI-CD

Năm đề xuất ở [operations-question-proposals.md](operations-question-proposals.md):
reliability Q8/Q11/Q13 và architecture Q20/Q21. Hai stem reliability Q8/Q13 đề
nghị đổi ID để xác định số lớp retry và đơn vị SLI; ba câu khác giữ ID.
Tổng hiện hành **28 đề xuất**, bốn stem cần duyệt: data Q4/Q20 và reliability
Q8/Q13. Receipt `practice/runtime-evidence/operations-question-proposals.json`
lưu old→new; tất cả chưa áp dụng, chưa seed.

## Lô bốn thiết kế hệ thống

Tám đề xuất architecture Q5/Q6/Q12–Q17 ở
[system-design-question-proposals.md](system-design-question-proposals.md).
Chỉ Q6 đề nghị đổi stem để bỏ bảo đảm sai về đếm click bằng status 302:
`s_2f02322aae099f25` → `s_a2360fdab4797dab`; bảy câu khác giữ stem/ID.
Receipt `practice/runtime-evidence/system-design-question-proposals.json`
lưu đủ old/proposed. Tổng hiện hành **36 đề xuất/năm stem** (data Q4/Q20,
reliability Q8/Q13, architecture Q6); chưa áp dụng hoặc seed.

## Lô hoàn tất lần đọc đầu ngân hàng

Thêm [15 đề sửa](bank-completion-question-proposals.md), không lặp các ID đã có
đề sửa; data Q6 vẫn dùng đề cũ về visibility map. Tổng hiện hành **51 đề xuất,
10 stem đề nghị đổi ID**, chưa áp dụng. [Bảng old→new của năm stem mới](bank-completion-id-map.md)
gồm foundations Q1/Q3/Q5, architecture Q2 và reliability Q14. Ba câu foundations
cần làm rõ TCP, boundary Little và giả định độc lập; hai câu còn lại thay cho
[hai cặp gần trùng ý](question-bank-review.md). Các options mới ở hai câu thay
giữ đáp án đúng cùng vị trí, domain/difficulty và số câu của bank. Không seed.
