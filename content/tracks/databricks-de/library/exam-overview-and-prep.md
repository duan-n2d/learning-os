---
title: Kỳ thi Databricks Data Engineer Professional và cách chuẩn bị
summary: Đọc đúng exam guide Professional hiện hành, hiểu chín domain và chuẩn bị bằng pipeline có thể kiểm chứng.
category: Chiến lược
level: advanced
minutes: 8
order: 1
tags: [exam, kế hoạch ôn, professional, domain]
concepts: [data/lakehouse, data/streaming, data/cdc, data/data-quality, security/access-control]
---

# Kỳ thi Databricks Data Engineer Professional

## Dùng đúng đề cương

Trang chứng chỉ liên kết [Exam Guide bản 9 tháng 10 năm 2026](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf). Bản này mô tả **60 câu tính điểm trong 120 phút**, theo chín section dưới đây. Guide cũng lưu ý đề có thể chứa câu không tính điểm. Trang giới thiệu và câu hỏi thường gặp có chỗ hiển thị outline cũ hoặc số câu khác; khi hai nguồn mâu thuẫn, mở bản PDF được trang chứng chỉ liên kết và kiểm tra ngày hiệu lực trước khi đăng ký thi.

Guide không công bố ngưỡng điểm đậu. Vì vậy, không coi 70%, 80% hay điểm của một bài thi thử là điểm đậu chính thức. Một năm kinh nghiệm thực hành là khuyến nghị chuẩn bị trong guide, không phải điều kiện đủ để tự nhận đã sẵn sàng.

| Section theo guide | Tỷ trọng | Năng lực cần luyện |
|---|---:|---|
| Code Processing | 23% | Viết và kiểm thử Python/SQL cho biến đổi; xử lý cấu trúc dữ liệu và lỗi có thể tái hiện. |
| Data Ingestion | 12% | Chọn cách nạp theo nguồn, schema, tính lặp lại và yêu cầu vận hành. |
| Data Manipulation | 12% | Biến đổi dữ liệu, xử lý Delta và CDC theo thứ tự nguồn có căn cứ. |
| Monitoring and Alerting | 10% | Phát hiện sai lệch bằng metric có mẫu số, log và ngưỡng cảnh báo. |
| Cost and Performance | 15% | Đo baseline, chẩn đoán bottleneck rồi so thay đổi trên cùng workload. |
| Security and Compliance | 8% | Giữ quyền tối thiểu và kiểm soát dữ liệu nhạy cảm theo đường truy cập. |
| Data Governance | 5% | Dùng metadata, lineage và chính sách quản trị đúng phạm vi. |
| Debugging and Deploying | 10% | Kiểm thử, triển khai, chẩn đoán và khôi phục thay đổi. |
| Data Modeling | 5% | Chọn grain, mô hình và metric phù hợp với cách dữ liệu được truy vấn. |

Tỷ trọng giúp phân bổ thời gian, không phải số câu chính xác từng section. Bài luyện trong ứng dụng cũng chưa phải đề thi chính thức hay dự báo điểm đậu.

## Kiểm tra đầu vào trước khi học

Bạn nên đọc và viết được Python/SQL cơ bản, dùng Git, kiểm tra grain và join, giải thích NULL, đọc DataFrame, cùng xử lý một giao dịch bảng. Bạn cũng cần hiểu event version, replay và CDC ở mức có thể lần theo một fixture. Hãy tự làm bài diagnostic trước khi chọn lịch học: sửa một join làm nhân dòng, chạy một kiểm tra Python, giải thích replay có thể tạo trùng ở đâu và chọn bản ghi thắng khi hai event đến sai thứ tự.

Nếu vướng một trong các phần đó, ôn đúng kiến thức nền ở [track Data Engineering](/tracks/data-eng) rồi quay lại. Đây là lộ trình học; không cần học lại toàn bộ track nền tảng.

## Lộ trình thực hành đề xuất

Blueprint Professional sáu bậc trong track đang được chuyển đổi. Cho đến khi việc chuyển đổi nguồn và các bài thực hành hoàn tất, hãy coi các mục sau là khung chuẩn bị, không phải lộ trình đã triển khai đầy đủ:

1. **Model và nền tảng:** ghi grain/key, kiểm join, so tổng theo nhóm và giải thích mẫu số của metric. Tái dùng [bài modeling và SCD2](/library/data-eng/b2-modeling-and-scd2-lab).
2. **Nạp dữ liệu:** tạo fixture file bất biến, nạp lại cùng input, kiểm schema mới/sai kiểu và đối soát raw, target, quarantine. Đọc [Auto Loader và COPY INTO](/library/databricks-de/auto-loader-and-copy-into).
3. **Biến đổi và pipeline:** viết test cho schema/hàm, xử lý NULL/array, kiểm replay, late update và delete bằng version/tombstone. Đối chiếu [Delta Lake essentials](/library/databricks-de/delta-lake-essentials) và [CDC/replay](/library/data-eng/b3-cdc-replay-lab).
4. **Governance và bảo mật:** dùng dữ liệu giả; kiểm quyền theo từng vai và phân biệt tag metadata với policy thực thi. Đọc [Unity Catalog essentials](/library/databricks-de/unity-catalog-essentials).
5. **Monitoring, cost và performance:** lưu baseline, chạy ít nhất ba lượt cùng workload, tách cold/warm và báo nguồn đo chi phí. Đọc [bài observability](/library/data-eng/data-quality-tooling-and-observability).
6. **Debug và deploy:** chạy test trước deploy, nối commit với run/output, tái hiện lỗi và chứng minh rollback khôi phục trạng thái mong đợi. Kết thúc bằng báo cáo regression, tracing và cost cho pipeline đã xây.

Với mỗi project, lưu input, version code/config, expected output, kết quả thực tế và lỗi. Nếu dùng workspace có tính phí, dừng compute khi xong và theo dõi chi phí trong tài khoản của bạn; không giả định có free tier hoặc giá cố định.

## Cách giải câu hỏi tình huống

1. Gạch chân ràng buộc: incremental hay full refresh, nguồn còn giữ bao lâu, replay có thể xảy ra không, ai được đọc, và metric đo ở đâu.
2. Tìm phạm vi bảo đảm. Checkpoint không tự dedup business key giữa hai file; table transaction không làm nhiều bảng thành một transaction; rollback job không đảo external side effect.
3. Loại lựa chọn không có bằng chứng: xóa checkpoint để “sửa trùng”, cấp quyền rộng để né lỗi, hoặc khẳng định tối ưu nhanh hơn mà không có baseline.
4. Kiểm cả failure path. Với CDC, xem event đến trễ, tie-break, tombstone và replay; với schema, xem field mới, type mismatch và dữ liệu bị rescue.
5. Sau mỗi bài, viết một câu nêu điều kiện làm đáp án đúng và một giới hạn của nó. Câu hỏi đổi bối cảnh vẫn giải được nếu bạn hiểu điều kiện.

## Tự đánh giá mà không nhầm với điểm thi

Khi làm bài luyện, ghi riêng tỷ lệ đúng theo domain, số câu đoán, thời gian và lỗi lặp lại. Dùng kết quả để chọn lesson ôn tiếp; không đổi nó thành dự báo đậu khi chưa có thang quy đổi chính thức. Trước ngày thi, mở lại PDF exam guide và xác nhận ngày hiệu lực, cách tổ chức thi, thời lượng và chính sách hiện tại.

## When not to use this approach

Do not use a preparation article or locally generated mock score to infer the official pass mark, current exam blueprint, or certification outcome. Verify those details against the current official guide and label practice results as diagnostics.
