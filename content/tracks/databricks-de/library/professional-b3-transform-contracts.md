---
title: Hợp đồng transformation và unit test trên fixture
summary: Đóng gói phép biến đổi thành hàm có schema, null policy và oracle kiểm được trước khi ghi dữ liệu.
category: Thực hành
level: Professional B3
minutes: 12
order: 3
tags: [pyspark, transformation, testing, schema]
concepts: [data/data-quality, data/sql-querying]
---

# Hợp đồng transformation và unit test trên fixture

## Bắt đầu từ hợp đồng dữ liệu

Một transformation không chỉ là biểu thức tạo cột. Hợp đồng cần ghi: grain của output, khóa, schema, quy tắc NULL, giá trị hợp lệ, hành vi với input hỏng và invariants sau biến đổi. Nếu thiếu một trong các ý này, hai implementation đều có thể “chạy xanh” nhưng tạo nghĩa khác nhau.

Ví dụ đầu vào đơn hàng có `qty`, `unit_price_cents` và `order_id`. Output là một dòng trên mỗi `order_id`; `qty` phải là số nguyên dương, `unit_price_cents` là số nguyên không âm, `line_total_cents = qty × unit_price_cents`. Cần quyết định rõ `qty = NULL` là lỗi hay được xem như 0. Không đổi NULL thành 0 chỉ để tránh exception: điều đó biến “không biết số lượng” thành “không có hàng”.

## Tách transformation thuần khỏi I/O

Giữ logic biến đổi trong hàm nhận DataFrame và trả DataFrame. Đọc nguồn, ghi đích, lấy credential và gọi API nằm ở lớp điều phối. Nhờ vậy unit test tạo input nhỏ ngay trong tiến trình, không phụ thuộc quyền cloud, lịch job hoặc tài khoản thật.

```python
def add_line_total(df):
    return df.withColumn("line_total_cents", F.col("qty") * F.col("unit_price_cents"))
```

Một test nhỏ có thể dùng hai hàng: `(qty=3, price=125)` phải cho `375`; hàng có `qty=NULL` phải khớp đúng policy đã chọn. So sánh schema cùng giá trị. Nếu chỉ so count, test không bắt được đổi kiểu `LONG` sang `STRING`, mất cột hoặc nhân dòng vì join.

## Chọn hàm dựng sẵn trước UDF

Biểu thức Spark SQL dựng sẵn cho phép planner hiểu phép tính và tối ưu kế hoạch. Python UDF có thể hợp lý với logic đặc thù, nhưng cần tính serialization, xử lý NULL, kiểu trả về và khả năng tối ưu. Trước khi thêm UDF, thử hàm dựng sẵn, kiểm kết quả trên edge case và đo cùng input, compute, cấu hình và số lần chạy. Không suy ra nhanh/chậm từ vài dòng hoặc từ cảm giác đọc code.

## Ba nhóm test

1. **Giá trị:** output khớp oracle tính tay.
2. **Schema:** tên, kiểu, nullability và grain phù hợp contract.
3. **Invariant:** uniqueness, tổng tiền, quan hệ giữa count đầu vào và các nhánh output.

Với dữ liệu bị quarantine, đối soát `raw = accepted + rejected` nếu các nhóm loại trừ nhau; duplicate cần định nghĩa rõ có nằm trong accepted hay là nhóm riêng. Lưu `source_path`, `record_position`, `batch_id` và `reason` để có thể lần về nguồn. Giữ payload raw theo thời hạn đã duyệt.

## Lỗi thường gặp

- Dùng `dropDuplicates(key)` rồi gọi đó là giữ bản mới nhất; không có thứ tự thì winner không được xác định.
- Dùng `coalesce(value, 0)` trên cột mà NULL có nghĩa “chưa biết”.
- Chỉ test trên input sạch, bỏ qua rỗng, sai kiểu, NULL và duplicate.
- Tạo DataFrame bằng schema suy luận từ vài mẫu rồi coi schema đó là hợp đồng.
- Đếm hàng trước và sau nhưng không kiểm cùng grain hoặc không xét join làm nhân dòng.

## Khi nào không nên dùng

Unit test thuần không thay integration test cho quyền, connector, transaction, checkpoint hay behavior của managed runtime. Tách hai lớp: fixture test kiểm logic; workspace test kiểm platform contract và phải lưu runtime/version, input, output oracle, run ID cùng grants. Nếu chưa có workspace, ghi phạm vi chưa kiểm thay vì gắn nhãn platform test.

Tài liệu: [Python scalar UDFs trên Databricks](https://docs.databricks.com/aws/en/udf/python), [pandas UDFs](https://docs.databricks.com/aws/en/udf/pandas), [VARIANT ingestion](https://docs.databricks.com/aws/en/ingestion/variant), [parse_json](https://docs.databricks.com/aws/en/sql/language-manual/functions/parse_json), [try_variant_get](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_variant_get), [GROUP BY và GROUPING SETS](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-groupby), [GROUPING](https://docs.databricks.com/aws/en/sql/language-manual/functions/grouping), [UNPIVOT](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-unpivot), [count_if](https://docs.databricks.com/aws/en/sql/language-manual/functions/count_if), [try_divide](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_divide), [approx_count_distinct](https://docs.databricks.com/aws/en/sql/language-manual/functions/approx_count_distinct), [percentile_approx](https://docs.databricks.com/aws/en/sql/language-manual/functions/percentile_approx), [map_filter](https://docs.databricks.com/aws/en/sql/language-manual/functions/map_filter), [arrays_zip](https://docs.databricks.com/aws/en/sql/language-manual/functions/arrays_zip), [set operators](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-setops).

