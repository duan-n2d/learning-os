---
title: Jobs và Workflows (Lakeflow Jobs)
summary: Task, dependency, run if, parameter, task values, retry và repair run, trigger, quyền và danh tính chạy job.
category: Jobs and CI/CD
level: intermediate
minutes: 9
order: 2
tags: [jobs, workflows, repair run, task values]
---

# Jobs và Workflows

## Khái niệm

Lakeflow Jobs (trước đây gọi là Workflows) là dịch vụ điều phối của Databricks. Một **job** gồm một hay nhiều **task**; mỗi lần job chạy là một **run**. Loại task phổ biến: notebook, Python script, SQL, pipeline (Lakeflow Declarative Pipelines), dbt, JAR, và task chạy job khác. Job dùng cho cả ETL định kỳ lẫn các luồng kích hoạt theo sự kiện.

## Dependency và điều kiện chạy

Task khai báo `depends_on` để tạo DAG. Task độc lập chạy song song, nên hai bước ingest không phụ thuộc nhau không phải chờ nhau.

Điều kiện **Run if** quyết định khi nào task chạy dựa trên kết quả task phụ thuộc:

| Run if | Chạy khi |
|---|---|
| All succeeded (mặc định) | Mọi phụ thuộc thành công |
| At least one succeeded | Ít nhất một thành công |
| None failed | Không cái nào thất bại (bỏ qua được) |
| All done | Tất cả đã kết thúc, bất kể kết quả |
| At least one failed / All failed | Dùng cho nhánh cảnh báo |

"All done" phù hợp cho bước dọn dẹp hoặc gửi thông báo cuối. Ngoài ra có task **If/else condition** để rẽ nhánh và **For each** để lặp qua danh sách đầu vào.

## Tham số và truyền giá trị

Job parameter và task parameter truyền vào notebook qua widgets:

```python
dbutils.widgets.text("run_date", "")
run_date = dbutils.widgets.get("run_date")
```

Tham chiếu động trong cấu hình bằng `{{job.parameters.run_date}}` hoặc `{{job.start_time.iso_date}}`.

Để truyền giá trị **giữa task trong cùng run**, dùng task values:

```python
# task "ingest"
dbutils.jobs.taskValues.set(key="row_count", value=1234)

# task "validate"
n = dbutils.jobs.taskValues.get(taskKey="ingest", key="row_count", debugValue=0)
```

## Retry, timeout và repair

- **Retry** là cấu hình trên task: số lần thử lại và khoảng cách, tự động xảy ra trong cùng run. Hợp cho lỗi thoáng qua.
- **Timeout** huỷ task hoặc job chạy quá lâu.
- **Repair run** dùng khi run đã thất bại: chạy lại chỉ task lỗi và các task phụ thuộc nó, giữ kết quả task đã thành công. Tiết kiệm thời gian và chi phí so với chạy lại cả job.
- **Max concurrent runs** mặc định là 1. Run mới sẽ bị bỏ qua hoặc xếp hàng nếu bật queueing.

## Trigger

- **Scheduled**: cron hoặc chu kỳ.
- **File arrival**: khi có file mới ở volume hoặc external location.
- **Table update**: khi bảng Delta nguồn thay đổi.
- **Continuous**: luôn có một run đang chạy, khởi động lại khi xong.
- Manual hoặc gọi qua API/CLI.

Ví dụ ingest theo file arrival kết hợp Auto Loader với `trigger(availableNow=True)` tránh cluster chạy rỗng.

## Compute cho job

Mỗi task có thể dùng job cluster (tạo cho run, tự huỷ khi xong, đơn giá DBU thấp hơn all-purpose), cluster dùng chung trong job để giảm thời gian khởi động, hoặc **serverless compute** không cần cấu hình. Không nên chạy production trên all-purpose cluster dùng chung với người phát triển.

## Danh tính và quyền

Job chạy dưới danh tính "run as". Production nên dùng **service principal** để job không phụ thuộc tài khoản cá nhân. Quyền trên job gồm CAN VIEW, CAN MANAGE RUN (chạy, huỷ, repair), CAN MANAGE và IS OWNER. Service principal cần được cấp quyền Unity Catalog tường minh trên dữ liệu mà job truy cập.

## Thông báo và giám sát

Cấu hình thông báo email/Slack/webhook cho start, success, failure và duration vượt ngưỡng. Lịch sử run xem trong Jobs UI; có thể phân tích bằng system tables và API. Gắn tag để theo dõi chi phí theo team.

## Notebook workflows

`%run ./helpers` chạy notebook khác trong cùng context (dùng hàm và biến chung). `dbutils.notebook.run("child", 600, {"p": "1"})` chạy notebook như job con riêng và trả về chuỗi được `dbutils.notebook.exit` truyền lại.

## Lỗi hay gặp

- Nhầm retry (tự động) với repair run (thủ công sau khi thất bại).
- Giả định task chạy tuần tự dù không khai báo dependency.
- Truyền dữ liệu lớn bằng task values (chỉ nên cho giá trị nhỏ).
- Để job chạy bằng tài khoản cá nhân rồi người đó rời công ty.

Để đóng gói job thành mã và triển khai nhiều môi trường, xem [Asset Bundles và CI/CD](/library/databricks-de/asset-bundles-and-cicd).

## When not to use this approach

Do not split every SQL statement into an independently scheduled task when there is no useful dependency, retry boundary, ownership boundary, or observable output. Excess task boundaries add orchestration and make recovery harder to reason about.

## Worked example

A daily flow stages files, validates schema, merges the target, then publishes a quality summary. Make merge depend on validation; on a transient publish failure, retry only publish if its input is immutable and earlier outputs remain valid.
