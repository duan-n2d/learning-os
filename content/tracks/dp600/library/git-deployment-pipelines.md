---
title: Git integration, PBIP và deployment pipelines
summary: Quản lý vòng đời với Git ở mức workspace, Power BI Project (TMDL), deployment pipelines và rules, cùng giới hạn khi deploy.
category: Maintain
level: intermediate
minutes: 10
order: 5
tags: [git, deployment pipelines, pbip, tmdl, alm, devops]
---

# Git integration, PBIP và deployment pipelines

Vòng đời phân tích (ALM) trong Fabric dựa trên ba mảnh ghép: **Git** để quản lý phiên bản và cộng tác, **Power BI Project (PBIP)** để lưu model/report thành văn bản, và **deployment pipelines** để đưa nội dung qua các môi trường. Chúng bổ sung nhau, không thay thế nhau.

## Git integration

- Tích hợp ở **mức workspace**; cấu trúc thư mục của workspace được giữ trong repo.
- Provider hỗ trợ: **Azure DevOps** (cloud), **GitHub** và **GitHub Enterprise** (cloud).
- Chỉ **Admin của workspace** kết nối workspace với Git repository.
- Thao tác chính: **Commit** (workspace lên Git), **Update** (Git về workspace), **Branch out** (tạo feature branch kèm workspace riêng), **Revert/Undo**.
- Item nào chưa hỗ trợ Git sẽ bị bỏ qua (không lưu, không bị xóa). Hỗ trợ có lakehouse, notebook, pipeline, Dataflow Gen2, warehouse, eventhouse/KQL, semantic model, report... (một số ở mức preview). **Dữ liệu (rows) không đi vào Git**, chỉ định nghĩa.
- Quyền thao tác phụ thuộc đồng thời vào quyền workspace và quyền trên repo/branch của Git provider.

Mô hình làm việc nhóm khuyến nghị: nhánh `main` gắn workspace tích hợp; mỗi dev **branch out** ra workspace riêng, làm việc xong tạo **pull request** về `main`, sau đó cập nhật workspace từ `main`.

## Power BI Project (PBIP)

PBIP lưu dự án Power BI Desktop thành thư mục văn bản thay cho một file PBIX nhị phân:

```text
Sales.pbip
Sales.SemanticModel/
    definition/            # TMDL: tables, relationships, expressions, roles...
    definition.pbism
Sales.Report/
    definition/            # PBIR hoặc report.json
    definition.pbir
```

- **TMDL** (Tabular Model Definition Language) là định dạng văn bản dễ đọc cho model, thân thiện với diff/merge và code review.
- PBIP phù hợp source control, làm việc nhóm và tự động hóa. PBIT (template không dữ liệu) và PBIDS (file khai báo nguồn dữ liệu) là các **tài sản tái sử dụng** khác, cùng shared semantic model cho nhiều report.

## Deployment pipelines

Deployment pipeline đưa nội dung giữa các stage (thường **Development, Test, Production**): chọn số stage và tên khi tạo pipeline, không đổi được sau đó.

Quy tắc quan trọng:
- **Chỉ metadata/định nghĩa được copy**, **không copy dữ liệu**. Sau deploy, semantic model Import cần refresh.
- Item được **ghép đôi (paired)**: deploy ghi đè item tương ứng ở stage đích nhưng giữ ID, URL, permissions.
- **Không copy**: permissions, workspace settings, role assignment, refresh schedule, data source credentials, endorsement.
- Có thể deploy toàn bộ hoặc chọn item (**selective deployment**), deploy sang stage kề theo cả hai chiều, và **compare** trước khi deploy.
- Workspace các stage phải thuộc **capacity**.
- Quyền: **pipeline admin** và ít nhất **Contributor** trên cả workspace nguồn lẫn đích để deploy; Admin workspace để gán workspace vào stage.

### Deployment rules

| Rule | Dùng để |
| --- | --- |
| Data source rule | Đổi server/database theo stage |
| Parameter rule | Đổi giá trị tham số (kiểu Text khi dùng để rebind) |
| Default lakehouse rule | Gắn lakehouse khác cho notebook ở stage đích |

Với **Direct Lake on SQL endpoint**, dùng data source rules; với **Direct Lake on OneLake**, dùng **M parameters và parameter rules** (data source rules không hỗ trợ). Direct Lake model không tự bind sang lakehouse của stage đích. Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

Incremental refresh được hỗ trợ: chính sách được copy cùng model, partition và dữ liệu ở đích giữ nguyên khi chỉ có thay đổi nhỏ. Xem [Incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations).

## Git so với deployment pipeline

| | Git integration | Deployment pipeline |
| --- | --- | --- |
| Mục tiêu | Phiên bản, cộng tác, backup | Đưa nội dung qua môi trường |
| Đơn vị | Workspace ↔ branch | Stage ↔ stage |
| Dùng nhau | Có: Git cho dev, pipeline cho Test/Prod | |

## Tự động hóa

Dùng Fabric REST API (Git API, deployment pipeline API) với Azure DevOps hoặc GitHub Actions để commit, update, deploy tự động. Công cụ XMLA (ALM Toolkit, Tabular Editor) bổ sung cho việc deploy metadata mà giữ partition: xem [XMLA endpoint và external tools](/library/dp600/xmla-external-tools).

## Impact analysis trước khi deploy

Trước khi thay đổi lakehouse, warehouse, dataflow hoặc semantic model, dùng **impact analysis** để biết item hạ lưu nào bị ảnh hưởng. Xem [Sensitivity labels, endorsement và impact analysis](/library/dp600/sensitivity-labels-endorsement).

## Sai lầm thường gặp

1. Nghĩ deploy mang theo dữ liệu hoặc permissions.
2. Dùng data source rule cho Direct Lake on OneLake.
3. Cho rằng deployment pipeline thay thế Git.
4. Cho Contributor kết nối Git (chỉ Admin).
5. Quên refresh model ở stage đích sau deploy.

## Mẹo làm bài

"Mỗi dev làm độc lập rồi review" là feature branch + pull request. "Test và Prod dùng database khác nhau" là deployment rules. "Lưu model dạng văn bản để diff" là PBIP/TMDL. "Giữ partition, chỉ đổi metadata" là ALM Toolkit hoặc Tabular Editor qua XMLA.
