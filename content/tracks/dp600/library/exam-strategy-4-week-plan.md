---
title: Chiến lược thi DP-600 và kế hoạch 4 tuần
summary: Cấu trúc đề, trọng số domain, cách đọc câu hỏi tình huống, quản lý thời gian và lịch học 4 tuần cho kỳ thi ngày 26/12/2026.
category: Chiến lược thi
level: beginner
minutes: 9
order: 1
tags: [exam, strategy, study plan, dp-600]
---

# Chiến lược thi DP-600 và kế hoạch 4 tuần

## Thông tin kỳ thi (đã đối chiếu với Microsoft Learn)

| Mục | Nội dung |
| --- | --- |
| Tên | Exam DP-600: Implementing Analytics Solutions Using Microsoft Fabric |
| Chứng chỉ | Microsoft Certified: Fabric Analytics Engineer Associate |
| Thời gian | 100 phút |
| Điểm đậu | 700 trên thang 1000 |
| Skills measured | Phiên bản có hiệu lực từ 19/10/2026 |
| Ngôn ngữ | Anh, Nhật, Trung giản thể, Đức, Pháp, Tây Ban Nha, Bồ Đào Nha (Brazil) |
| Hình thức | Giám sát (proctored), có thể có thành phần tương tác |

Microsoft không công bố cố định số câu; trong app, bài thi thử dùng 40 câu trong 100 phút làm mốc luyện (khoảng 2,5 phút mỗi câu). Hãy luôn kiểm tra lại study guide và trang kỳ thi trước ngày thi vì đề cương có thể đổi.

## Trọng số các domain

| Domain | Tỷ trọng |
| --- | --- |
| Maintain a data analytics solution | 25 đến 30% |
| Prepare data | 45 đến 50% |
| Implement and manage semantic models | 25 đến 30% |

**Prepare data** gồm Get data, Transform data, Query and analyze data (SQL, KQL, DAX, visual query editor). Đây là nửa số điểm, nên dành khoảng nửa thời gian cho nó.

Một số mục mới nhấn mạnh trong phiên bản hiện tại: OneLake catalog và Real-Time hub, OneLake integration cho Eventhouse và semantic model, file-level access control, Power BI Project (.pbip), file .pbit/.pbids, **Direct Lake on OneLake so với on SQL endpoint**, window functions và information functions trong DAX.

## Cách đọc câu hỏi tình huống

1. **Đọc câu cuối trước** để biết đề hỏi gì (chọn công cụ, sửa lỗi, cấp quyền).
2. Gạch các **ràng buộc**: "không copy dữ liệu", "ít code nhất", "quyền tối thiểu", "gần thời gian thực", "không fallback".
3. Loại phương án vi phạm ràng buộc; còn lại hai phương án thì tìm khác biệt về **phạm vi** hay **điều kiện** (quyền ghi, SKU, region).
4. Với "chọn hai", kiểm tra từng phương án độc lập.
5. Với câu code (DAX, KQL, T-SQL, PySpark), nhận dạng ngôn ngữ trước rồi tìm lỗi cú pháp/logic.

## Bẫy hay gặp

- **Quyền**: Viewer không có ReadAll; RLS semantic model không áp cho role ghi; chỉ Admin kết nối Git.
- **Warehouse vs endpoint**: endpoint lakehouse chỉ đọc; key chỉ NOT ENFORCED; không trigger/materialized view.
- **Direct Lake**: on OneLake không fallback; on SQL endpoint fallback do view/SQL RLS/guardrail; chỉ capacity Fabric.
- **License**: Free xem được report từ F64 trở lên.
- **Deployment**: không copy dữ liệu; rule cho Direct Lake on OneLake là parameter rule.
- **DAX**: context transition; `ALL` bảng so với cột; date table liên tục và marked.

## Quản lý thời gian

- Chia: đề thường có nhiều dạng (câu đơn, nhiều lựa chọn, case study). Đừng dừng quá 3 phút ở một câu; đánh dấu để quay lại.
- Case study: đọc phần yêu cầu/ràng buộc trước, rồi tra thông tin khi cần.
- Để lại 10 phút cuối rà các câu đánh dấu.
- Không để trống: không bị trừ điểm khi sai.

## Kế hoạch 4 tuần (28 buổi, 25 phút, kèm ôn thẻ và câu hỏi hằng ngày)

**Tuần 1: Nền tảng và nạp dữ liệu.** Đề cương và licensing ([Kiến trúc Fabric, capacity và licensing](/library/dp600/fabric-architecture-licensing)), OneLake và shortcuts ([OneLake và shortcuts](/library/dp600/onelake-shortcuts)), lakehouse, warehouse ([Lakehouse vs Warehouse vs Eventhouse](/library/dp600/lakehouse-warehouse-eventhouse), [T-SQL trong Warehouse](/library/dp600/tsql-warehouse)), Dataflows, pipelines, mirroring, notebooks ([Dataflows, pipelines và notebooks](/library/dp600/dataflows-pipelines-notebooks)).

**Tuần 2: Biến đổi và mô hình hóa.** PySpark ([PySpark essentials](/library/dp600/pyspark-essentials)), Power Query M ([Power Query M thiết yếu](/library/dp600/power-query-m-essentials)), T-SQL, KQL ([KQL và Real-Time Intelligence](/library/dp600/kql-real-time-intelligence)), star schema ([Thiết kế star schema](/library/dp600/star-schema-design)), storage modes và Direct Lake ([Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake)), quan hệ và composite.

**Tuần 3: DAX và bảo mật.** DAX ([filter context](/library/dp600/dax-filter-context-calculate), [time intelligence](/library/dp600/dax-time-intelligence)), [calculation groups](/library/dp600/calculation-groups), [incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations), [workspace roles](/library/dp600/workspace-roles-item-permissions), [RLS, OLS, CLS](/library/dp600/rls-ols-cls).

**Tuần 4: Vòng đời, hiệu năng và thi thử.** [Labels và endorsement](/library/dp600/sensitivity-labels-endorsement), [Git và deployment pipelines](/library/dp600/git-deployment-pipelines), [XMLA và công cụ ngoài](/library/dp600/xmla-external-tools), [Performance tuning](/library/dp600/performance-tuning), [Monitoring và capacity](/library/dp600/monitoring-capacity), ôn tổng hợp, hai bài thi thử.

### Nhịp học mỗi ngày

1. 25 phút lesson trong app (đọc tài liệu + trả lời câu hỏi gợi ý).
2. 10 đến 15 phút ôn thẻ (spaced repetition).
3. 10 câu luyện tập theo domain, đọc kỹ giải thích kể cả khi đúng.
4. Cuối tuần: làm bài thi thử một phần, liệt kê điểm yếu.

## Thực hành là bắt buộc

Dùng tài khoản trial hoặc capacity nhỏ: tạo lakehouse, nạp CSV bằng Dataflow Gen2 và notebook, tạo warehouse và CTAS, tạo semantic model Direct Lake, viết measure DAX, đặt RLS, kết nối Git, thử deployment pipeline. Phần lớn lỗi trong đề thi là những thứ bạn sẽ nhớ nếu đã tự gặp.

## Hai tuần cuối trước ngày thi

- Làm lại các câu sai; viết 10 điểm hay nhầm lên giấy.
- Duyệt lại deck cho Security, Direct Lake, Warehouse T-SQL.
- Ngủ đủ; kiểm tra thiết bị và phòng thi proctored.
- Đối chiếu study guide lần cuối để chắc đề cương không đổi.

## Mẹo cuối

Khi hai đáp án đều có vẻ đúng, hỏi: phương án nào **ít quyền, ít copy, ít vận hành** hơn mà vẫn đáp ứng yêu cầu? Đó thường là đáp án Microsoft muốn.
