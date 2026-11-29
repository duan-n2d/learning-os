---
title: Sensitivity labels, endorsement và impact analysis
summary: Gắn nhãn Purview, kế thừa label, chứng nhận Promoted/Certified/Master data, lineage và impact analysis trong governance Fabric.
category: Maintain
level: intermediate
minutes: 8
order: 4
tags: [sensitivity label, endorsement, governance, impact analysis, purview]
---

# Sensitivity labels, endorsement và impact analysis

Governance trong Fabric trả lời ba câu hỏi: dữ liệu này **nhạy cảm đến đâu**, nó **đáng tin cậy không**, và **thay đổi nó ảnh hưởng ai**. Mỗi câu có một tính năng riêng, đề thi hay hỏi để bạn không nhầm chúng.

## Sensitivity labels

Sensitivity label đến từ **Microsoft Purview Information Protection** (cùng bộ label với Office). Label phân loại và có thể kèm mã hóa/hạn chế quyền (ví dụ Confidential, Highly Confidential).

Đặc điểm:
- Gắn lên item Fabric (semantic model, report, lakehouse, warehouse...).
- **Đi theo dữ liệu**: khi export sang Excel, PowerPoint, PDF, file xuất có cùng label và bảo vệ.
- **Downstream inheritance**: item tạo từ item có label (report từ semantic model) kế thừa label khi tạo.
- Admin có thể bật **mandatory labeling** (bắt buộc gắn label), **default label**, và yêu cầu **lý do** khi hạ cấp label.
- Người gắn label cần quyền edit trên item và nằm trong phạm vi policy label của Purview.

Label **phân loại và bảo vệ file**, không lọc dòng/cột của dữ liệu (đó là việc của [RLS, OLS, CLS](/library/dp600/rls-ols-cls)).

Khi deploy qua pipeline, label chỉ được copy trong một số điều kiện (item mới hoặc stage trống, hoặc nguồn có label có bảo vệ còn đích chưa có). Xem [Git integration và deployment pipelines](/library/dp600/git-deployment-pipelines).

## Endorsement

Endorsement là dấu hiệu tin cậy giúp người dùng tìm đúng nội dung.

| Mức | Ai gắn | Ý nghĩa |
| --- | --- | --- |
| Promoted | Chủ item hoặc người có quyền ghi | "Tôi tin item này sẵn sàng dùng chung" |
| Certified | Reviewer được admin chỉ định (nhóm được phép certify) | Đã được kiểm tra theo chuẩn của tổ chức |
| Master data | Người được phép, chỉ cho item chứa dữ liệu (lakehouse, warehouse...) | Nguồn dữ liệu chính thức, đáng tin cậy cho một thực thể |

Badge hiển thị trên item, và bạn có thể lọc theo endorsement trong **OneLake catalog**. Admin bật certification và chọn ai được certify trong tenant settings. Endorsement **không mã hóa** và không đổi quyền truy cập; deployment pipeline cũng không copy endorsement sang stage đích.

## Lineage và impact analysis

- **Lineage view**: sơ đồ phụ thuộc giữa nguồn dữ liệu, lakehouse/warehouse, dataflow, semantic model, report, dashboard.
- **Impact analysis**: xem item **hạ lưu** (kể cả ở workspace khác) bị ảnh hưởng nếu thay đổi item hiện tại, và gửi thông báo cho chủ sở hữu. Dùng trước khi đổi tên cột, đổi schema bảng, xóa dataflow.

Đề DP-600 liệt kê rõ "perform impact analysis of downstream dependencies from lakehouses, warehouses, dataflows, and semantic models".

## Khám phá nội dung: OneLake catalog

OneLake catalog có tab **Explore** để tìm item theo từ khóa, loại, owner, endorsement, tab **Govern** cho tổng quan quản trị, và tab **Secure** để xem/quản lý workspace role và OneLake security role. Real-Time hub dùng để khám phá luồng streaming. Xem [OneLake và shortcuts](/library/dp600/onelake-shortcuts).

## Phân biệt nhanh

| Câu hỏi | Tính năng |
| --- | --- |
| Dữ liệu nhạy cảm cỡ nào, cần mã hóa khi export? | Sensitivity label |
| Người dùng nên tin item nào? | Endorsement |
| Đổi cột này ai bị ảnh hưởng? | Impact analysis / lineage |
| Ai xem được dòng nào? | RLS |
| Ai làm gì trong workspace? | Workspace roles ([Workspace roles và item permissions](/library/dp600/workspace-roles-item-permissions)) |
| Ai đã mở/export dữ liệu? | Audit log (Purview) |

## Mẫu quy trình governance cho một semantic model dùng chung

1. Gắn label theo mức nhạy cảm (Confidential).
2. Thiết lập RLS/OLS theo vai trò.
3. Promoted khi hoàn thành, Certified sau khi reviewer kiểm tra.
4. Đưa vào deployment pipeline Dev, Test, Prod.
5. Dùng impact analysis trước mỗi thay đổi lớn.

## Sai lầm thường gặp

1. Nhầm label với quyền truy cập: label không cấp/ngăn quyền xem trong Fabric.
2. Nghĩ ai có quyền edit cũng certify được (cần reviewer được chỉ định).
3. Dùng endorsement như biện pháp bảo mật.
4. Quên rằng label và endorsement không tự copy mọi lúc khi deploy.
5. Bỏ qua impact analysis trước khi đổi schema.

## Mẹo làm bài

Từ khóa "export", "mã hóa", "Purview" là sensitivity label. "Đáng tin", "badge", "certified" là endorsement. "Hạ lưu", "ai bị ảnh hưởng" là impact analysis. "Master data" chỉ dành cho item chứa dữ liệu.
