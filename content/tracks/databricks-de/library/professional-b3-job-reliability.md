---
title: "Job đáng tin cậy: dependency, retry và phục hồi"
summary: Thiết kế DAG và cách chạy lại sao cho lỗi có thể điều tra, side effect không nhân đôi và output được đối soát.
category: Chiến lược
level: Professional B3
minutes: 13
order: 7
tags: [jobs, orchestration, retry, reliability]
concepts: [data/orchestration, data/idempotency]
---

# Job đáng tin cậy: dependency, retry và phục hồi

## Mô hình hóa DAG bằng output contract

Một DAG gồm task và quan hệ phụ thuộc. Các task độc lập có thể chạy song song; publish chỉ bắt đầu khi ingest và validate đều thành công. Mỗi task cần tên output, schema, run/batch key và trạng thái xác nhận. “Task succeeded” không đảm bảo dữ liệu đúng nếu task không đối soát output.

Task value phù hợp truyền giá trị nhỏ trong một run, như số dòng hoặc partition được tạo; không truyền dataset lớn qua metadata. Dataset lớn nên đi qua storage có schema/ownership/version rõ. Parameter là cấu hình đầu vào của run; task output là kết quả của task trước—đừng trộn hai loại để tránh run khó tái hiện.

## Chọn hành động phục hồi

- **Retry:** lỗi tạm thời có khả năng tự hết; giới hạn số lần, backoff và loại lỗi được retry.
- **Repair:** một phần DAG thất bại, các task thành công trước đó vẫn hợp lệ và output chưa cần tính lại.
- **Rerun toàn job:** input hoặc logic upstream thay đổi, hoặc output trước không thể tin cậy.

Trước khi chạy lại, kiểm task nào đã ghi dữ liệu hoặc gọi API ngoài. Một lần retry có thể chạy code nhiều lần. Dùng idempotency key ổn định theo operation/input version; sink cần đảm bảo upsert hoặc ledger ngăn duplicate. Notification, email và API ngoài thường không nằm trong cùng transaction với bảng dữ liệu.

## Lỗi cuối DAG và cleanup

Cleanup/finalization có thể cần chạy sau thành công lẫn thất bại để đóng tài nguyên hoặc ghi trạng thái. Nhưng cleanup không nên che mất failure gốc. Ghi riêng trạng thái business result, cleanup result và alert. Với skip/cancel, nêu rõ behavior cần đạt thay vì dựa vào cài đặt mặc định chưa kiểm.

## Deploy và kiểm thử

Tách code, bundle/resource definition, target config và secret reference. CI có thể kiểm lint, unit test transformation, schema contract và cấu hình mà không cần production data. Sau deploy, integration run trên workspace kiểm identity/quyền/runtime, task graph, output và run link. Lưu commit, bundle target, run ID và output checksum. Validator cấu hình xanh không phải bằng chứng đã deploy hoặc chạy job thành công.

## Khi nào không nên dùng

Không retry vô hạn lỗi dữ liệu hoặc lỗi quyền. Không repair nếu upstream input đã đổi mà downstream output không còn nhất quán. Không gọi một local DAG emulator là test Lakeflow Jobs; semantics scheduler, retry, concurrency và task value cần được kiểm trong workspace/runtimes thực.

Tài liệu: [Task dependencies](https://docs.databricks.com/aws/en/jobs/run-if), [Repair failed job runs](https://docs.databricks.com/aws/en/jobs/repair-job-failures) và [For each task](https://docs.databricks.com/aws/en/jobs/tasks/for-each).

## Worked example

If a task times out after a merge, inspect target keys and commit/version before retrying. If the batch identity is already applied, the next attempt should be a verified no-op; otherwise preserve the same input version and retry within policy.
