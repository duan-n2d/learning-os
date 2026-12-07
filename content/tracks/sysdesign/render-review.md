# System Design — kiểm render và sửa bố trí

## Trạng thái nguồn sau sửa — 2026-12-07

Đã cập nhật coverage sau các sửa technical: 25 bài giữ nguyên hash so với lượt render đủ 699 trạng thái; năm bài đã sửa được render từng bước ở desktop/mobile sáng/tối, **156 trạng thái**, không có page error hoặc tràn ngang. Sơ đồ trong năm bài không đổi; lượt geometry trước đó vẫn bao phủ node/edge/show/flow/focus. Path mới được mở ở desktop/mobile sáng/tối, **24 trạng thái**, đã bấm cả sáu checkpoint và xác nhận payload quiz theo domain. Receipt tổng hợp `practice/runtime-evidence/current-source-render-audit.json`; receipt riêng bám hash hiện hành.

Blueprint và sáu checkpoint hiện có source; chưa seed. Việc render không thay thế review kỹ thuật/semantic cho 25 bài còn lại hoặc quyết định archive/migration thẻ/câu.

Ngày 2026-12-04. Kiểm mọi bước của 30 learn hiện có; chưa lập blueprint hoặc sinh nội dung mới khi Bước 0 còn chờ duyệt.

## Lỗi trước sửa

Lượt đầu có **111 lượt phát hiện hình học** ở 90 trạng thái; chúng lặp từ **8 nhãn trong 7 bài**, không phải 111 nguyên nhân độc lập. Không có tràn ngang toàn trang hoặc lỗi JavaScript. Bằng chứng lỗi giữ nguyên tại `practice/runtime-evidence/initial-all-diagrams/render-results.json`.

## Từng nhãn đã sửa

| Bài | Nhãn cạnh | Chuyển sang note ở bước |
|---|---|---:|
| `consistent-hashing` | vị trí trên vòng | 2 |
| `consistent-hashing` | theo chiều kim đồng hồ | 3 |
| `transactions-isolation` | kiểm soát đồng thời | 7 |
| `redundancy-failover` | traffic sau failover | 4 |
| `rate-limiting` | vượt giới hạn | 2 |
| `authentication-authorization` | tra role | 8 |
| `design-news-feed` | sự kiện | 4 |
| `design-chat` | offline/push | 8 |

Giữ nguyên tên/ID node, cạnh, hướng cạnh, show/flow/focus, body, check và ID bài. Nhãn được chuyển thành note ở bước giải thích cạnh đó, kèm tên hai đầu cạnh; không xóa ý để né lỗi. Consistent hashing có hai nhãn được sửa trong cùng một file, receipt lưu cả hai thao tác và so sánh YAML sau cùng.

## Độ phủ sau sửa

- **30 learn / 233 step × desktop/mobile/dark = 699 trạng thái**. Đây là một lượt đầy đủ trên nguồn cuối, không cộng 699 cũ và mới để phóng đại độ phủ.
- **30/30 motion check** đạt ở chế độ chuyển động bình thường; mọi node/cạnh theo từng show khớp nguồn, không chồng nhãn/node, cắt viewBox hoặc tràn ngang trang.
- Lượt cuối dùng `--no-screenshots`: vẫn đo DOM/SVG và motion, không tạo thêm một bộ 699 ảnh. Hai bài consistent-hashing/design-chat có lượt chụp mẫu riêng gồm 51 trạng thái; không coi đó là 51 bước mới ngoài tập 699.
- Đã xem contact sheet desktop của cả hai bài mẫu sau sửa. Các ảnh khác được đo bằng DOM/SVG, không tuyên bố đã nhìn bằng mắt từng ảnh.
- Track hiện có **0 library, 0 lesson path**; không có kiểm render library/path được giả lập để gọi các phần này đạt.
- Đối chiếu **211 thẻ và 106 câu** với mốc nguồn đầu: ID và nội dung thẻ/câu giữ nguyên. Chỉ bảy learn trong receipt thay đổi trình bày.

API nội dung được cấp từ YAML hiện hành bằng browser route interception, chạy React/CSS/SVG thật tại `127.0.0.1:4182`. PUT progress được chặn và trả fixture; không ghi D1. Không gọi AI hay triển khai.

`npm run validate` và `npm run content:check` toàn repo đều exit 0. Log ở `practice/runtime-evidence/render-validate.log` và `render-content-check.log`.

## Review độc lập chưa áp dụng

[Bốn cặp thẻ trùng](duplicate-card-review.md): đã so tám back/tags và đề xuất bản giữ. Chưa archive, suspend, xóa thẻ hoặc đổi front. Bốn nhóm trùng vẫn còn; không đánh dấu duplicate-free. Nếu sau này dùng archive để giữ lịch sử thì phải nói rõ ID rời manifest nguồn, không gọi đó là bộ ID nguồn không đổi.

[Hai bài nền tảng](foundation-review-findings.md): đã đọc request-lifecycle và latency-throughput, ghi các điều kiện TCP/HTTPS, boundary của Little, độc lập của fan-out và giới hạn số đo minh họa. Script dùng số hữu tỷ/trace giả để kiểm lập luận, không phải benchmark máy chủ thật. Các sửa kiến thức và stem ngân hàng chưa áp dụng.

## Bằng chứng và giới hạn

- `practice/runtime-evidence/current-render-check.json`: nguồn hiện hành, độ phủ và kiểm ID.
- `final-all-diagrams/render-results.json`: 699 trạng thái và 30 motion; `final-sample-diagrams/render-results.json`: mẫu chụp có hash khớp nguồn cuối.
- `diagram-geometry-amendments.json`: toàn văn/hash trước–sau và từng thao tác của bảy file.
- `duplicate-card-review.json`: phạm vi bốn cặp, chưa thay thẻ.
- `foundation-assumption-check.json`: phép kiểm giả thiết số học và hash nguồn hai bài/câu nền tảng.

Render đạt không chứng minh kiến thức đúng, thực hành triển khai/chịu tải đã chạy, mọi câu hết trùng ý hoặc người học đạt bậc. Blueprint, path, checkpoint/mini-project, review theo bậc và xử lý trùng còn chưa hoàn tất. **Chưa nghiệm thu toàn track. Không seed/deploy.**
