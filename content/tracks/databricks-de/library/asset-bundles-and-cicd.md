---
title: Databricks Asset Bundles và CI/CD
summary: Mô tả job và pipeline bằng YAML, deploy theo target dev/prod bằng CLI, Git folders và luồng CI/CD cơ bản.
category: Jobs and CI/CD
level: intermediate
minutes: 8
order: 3
tags: [asset bundles, cicd, git, cli]
---

# Databricks Asset Bundles và CI/CD

## Vì sao cần bundle

Tạo job bằng giao diện thì khó review, khó nhân bản sang môi trường khác và dễ lệch cấu hình. **Databricks Asset Bundles (DABs)** là cách infrastructure-as-code của Databricks: bạn mô tả job, pipeline, notebook và cấu hình bằng YAML cùng mã nguồn, lưu trong Git, rồi deploy bằng Databricks CLI.

## Cấu trúc một bundle

```
my_project/
  databricks.yml
  resources/
    daily_job.yml
  src/
    ingest.py
    transform.sql
  tests/
```

`databricks.yml` gồm các khối chính: `bundle` (tên), `include` (file cấu hình khác), `variables`, `resources` (jobs, pipelines...) và `targets` (môi trường).

```yaml
bundle:
  name: etl_project

include:
  - resources/*.yml

variables:
  catalog:
    default: dev

resources:
  jobs:
    daily_etl:
      name: daily_etl
      schedule:
        quartz_cron_expression: "0 0 2 * * ?"
        timezone_id: Asia/Ho_Chi_Minh
      tasks:
        - task_key: ingest
          notebook_task:
            notebook_path: ../src/ingest.py
            base_parameters:
              catalog: ${var.catalog}

targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://dev-workspace.example.cloud.databricks.com
  prod:
    mode: production
    variables:
      catalog: prod
    workspace:
      host: https://prod-workspace.example.cloud.databricks.com
      root_path: /Workspace/Shared/.bundle/${bundle.name}
    run_as:
      service_principal_name: "00000000-0000-0000-0000-000000000000"
```

Host và id trong ví dụ chỉ là minh hoạ. Chế độ `development` thêm tiền tố tên người dùng cho tài nguyên và tạm dừng schedule để thử nghiệm an toàn; `production` yêu cầu cấu hình chặt như `run_as` và vị trí root cố định.

## Lệnh CLI

```bash
databricks bundle init            # tạo từ template
databricks bundle validate        # kiểm tra cấu hình
databricks bundle deploy -t dev   # deploy lên target dev
databricks bundle run daily_etl -t dev
databricks bundle destroy -t dev  # gỡ tài nguyên đã deploy
```

`validate` không deploy gì. `destroy` xoá các tài nguyên do bundle tạo.

## Git folders

**Git folders** (trước đây là Repos) tích hợp Git trong workspace: clone repo, tạo nhánh, commit, push, pull, đổi nhánh và giải quyết xung đột. Hỗ trợ GitHub, GitLab, Azure DevOps, Bitbucket. Quy ước nhóm điển hình: mỗi người làm trên feature branch trong Git folder riêng, mở pull request, review rồi merge vào `main`. Production không sửa trực tiếp trong workspace.

## Luồng CI/CD điển hình

1. Dev commit lên feature branch, mở pull request.
2. CI chạy lint, unit test (có thể bằng `pytest` cục bộ hoặc Databricks Connect) và `bundle validate`.
3. Merge vào `main` kích hoạt deploy `staging` bằng `databricks bundle deploy -t staging`.
4. Chạy test tích hợp (chạy job trên dữ liệu mẫu).
5. Sau khi duyệt, deploy `prod` bằng **service principal**, không phải tài khoản cá nhân.

```yaml
# Ví dụ GitHub Actions (rút gọn)
name: deploy
on: { push: { branches: [main] } }
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: databricks/setup-cli@main
      - run: databricks bundle validate -t prod
      - run: databricks bundle deploy -t prod
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
          DATABRICKS_CLIENT_SECRET: ${{ secrets.DATABRICKS_CLIENT_SECRET }}
```

Thông tin xác thực nằm trong secret của hệ thống CI, không bao giờ commit vào repo.

## Điểm hay bị hỏi

- Khối nào trong `databricks.yml` định nghĩa môi trường? **targets**.
- Lệnh nào kiểm tra cấu hình? **bundle validate**.
- Vì sao dùng service principal cho prod? Ổn định, không phụ thuộc cá nhân, quyền được kiểm soát.
- Bundle dùng để làm gì khác so với tạo job trên UI? Version control, tái lập, deploy nhiều môi trường.

## Lỗi hay gặp

- Hard-code đường dẫn hoặc catalog thay vì dùng biến theo target.
- Deploy production từ máy cá nhân.
- Sửa job trên UI sau khi deploy bằng bundle, gây lệch với mã trong Git.

Tìm hiểu cơ chế chạy job ở [Jobs và Workflows](/library/databricks-de/jobs-and-workflows) và cách chọn compute ở [Chi phí và lựa chọn cluster](/library/databricks-de/cost-and-cluster-choices).

## When not to use this approach

Do not introduce a deployment bundle for a one-off notebook whose logic and ownership are still changing. Stabilize the task boundary first; a bundle manages resources but does not itself validate data correctness or define a backfill/rollback policy.
