---
title: Workspace roles và item permissions
summary: Bốn workspace role của Fabric, các quyền Read, ReadData, ReadAll, Build, Reshare khi share item và cách chọn quyền tối thiểu.
category: Maintain
level: intermediate
minutes: 9
order: 2
tags: [security, workspace roles, item permissions, readall, readdata]
---

# Workspace roles và item permissions

Phần bảo mật đầu tiên của domain Maintain là **kiểm soát truy cập ở mức workspace và item**. Nguyên tắc xuyên suốt: cấp **quyền tối thiểu** đáp ứng nhu cầu, và biết rõ điều gì một role làm được, không làm được.

## Bốn workspace role

Role gán cho cá nhân, security group, Microsoft 365 group hoặc distribution list; service principal cũng có thể được gán và có quyền tương đương cho thao tác API. Nếu một người thuộc nhiều nhóm, họ nhận **mức cao nhất**.

| Khả năng | Admin | Member | Contributor | Viewer |
| --- | :-: | :-: | :-: | :-: |
| Sửa/xóa workspace, thêm hoặc xóa người (kể cả Admin) | Có | | | |
| Thêm người có quyền thấp hơn (Member trở xuống), cho phép reshare | Có | Có | | |
| Kết nối workspace với Git repository, tạo workspace identity | Có | | | |
| Tạo/sửa warehouse, lakehouse data, pipeline, notebook, eventstream | Có | Có | Có | |
| Chạy/hủy notebook và pipeline | Có | Có | Có | |
| Đọc dữ liệu qua OneLake API và Spark (ReadAll) | Có | Có | Có | |
| Kết nối SQL analytics endpoint, đọc bằng T-SQL (ReadData) | Có | Có | Có | Có |
| Xem nội dung item và kết quả chạy | Có | Có | Có | Có |

Điểm quan trọng nhất: **Viewer không có ReadAll**, nên không đọc được file qua OneLake/Spark và không sửa item; nhưng Viewer vẫn kết nối SQL endpoint, và RLS/CLS của warehouse áp cho Viewer.

## Item permissions khi share

Có thể chia sẻ riêng một item mà không cấp role workspace. Các quyền chính:

| Quyền | Cho phép |
| --- | --- |
| Read | Xem/kết nối item |
| ReadData | Đọc dữ liệu bảng qua SQL analytics endpoint/T-SQL |
| ReadAll | Đọc toàn bộ dữ liệu trong OneLake bằng Spark/API (bỏ qua bảo mật SQL) |
| Build (semantic model) | Tạo report mới, Analyze in Excel, XMLA read nếu đủ điều kiện |
| Reshare | Chia sẻ tiếp cho người khác |
| Write / Execute | Sửa item / chạy item (tùy loại) |

Contributor và Viewer vẫn có thể share nếu được cấp Reshare.

## Chọn quyền tối thiểu: ví dụ

1. *Analyst chỉ truy vấn T-SQL trên lakehouse.* Share lakehouse với Read + ReadData, hoặc role Viewer. Không cấp ReadAll.
2. *Data scientist cần Spark đọc file trong lakehouse.* ReadAll hoặc Contributor nếu cũng phải ghi.
3. *Người dùng cuối cần tạo report từ semantic model.* Read + Build trên model, không cần role workspace.
4. *Một nhóm chỉ đọc hai thư mục trong Files.* OneLake data access roles (xem [RLS, OLS, CLS](/library/dp600/rls-ols-cls)).
5. *Người cấu hình Git integration.* Admin của workspace.

## Mối liên hệ với bảo mật dữ liệu

- RLS của **semantic model** không áp cho người có quyền ghi trên workspace chứa model (Admin, Member, Contributor). Viewer và người chỉ có Read/Build bị RLS lọc.
- ReadAll cho phép đọc file trực tiếp nên **bỏ qua** RLS/CLS đặt ở SQL endpoint; muốn bảo vệ lớp file dùng OneLake security.
- Quyền shortcut: kiểm tra ở cả nơi shortcut và dữ liệu đích. Xem [OneLake và shortcuts](/library/dp600/onelake-shortcuts).

## Workspace identity và trusted access

Workspace identity (do Admin tạo) là service principal gắn workspace, dùng với **trusted workspace access** để truy cập ADLS Gen2 có firewall mà không lưu secret. Xem [Kiến trúc Fabric, capacity và licensing](/library/dp600/fabric-architecture-licensing).

## Quyền trong deployment pipeline

Quyền pipeline (Admin) và quyền workspace tách biệt. Để deploy bạn cần là pipeline admin và ít nhất Contributor trên cả workspace nguồn lẫn đích; gán workspace vào stage cần Admin workspace. Xem [Git integration và deployment pipelines](/library/dp600/git-deployment-pipelines).

## Sai lầm thường gặp

1. Cấp Contributor "cho tiện" khi chỉ cần đọc.
2. Nghĩ Viewer đọc được file lakehouse bằng Spark.
3. Nghĩ RLS trong semantic model ngăn Contributor.
4. Nhầm ReadData và ReadAll.
5. Quên rằng Member không thêm được Admin.

## Mẹo làm bài

Khi đề nói "chỉ truy vấn SQL", ưu tiên Viewer hoặc Read + ReadData. Khi đề nói "đọc file bằng notebook", cần ReadAll hoặc Contributor trở lên. Khi đề nói "tạo report từ model đã có", chọn Build. Mọi lựa chọn "Admin" cho nhu cầu nhỏ thường sai.
