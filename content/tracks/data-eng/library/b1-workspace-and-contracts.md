---
title: 'Bậc 1 — Từ checkout sạch tới hợp đồng đơn hàng'
summary: Chuẩn bị Python, Git và một hợp đồng đầu vào có lỗi phân loại được trước khi xây pipeline.
category: Thực hành nền tảng
level: beginner
minutes: 15
order: 101
tags: [b1, python, git, data-contract]
---
# Từ checkout sạch tới hợp đồng đơn hàng

## Bài toán và kiến thức đầu vào

Cửa hàng giả lập cần báo cáo doanh thu đơn đã thanh toán. File nguồn có cả đơn
chờ thanh toán, đơn hoàn tiền và dòng sai. Bạn cần Python cơ bản: biến, hàm,
`dict`, danh sách, vòng lặp và ngoại lệ. Chưa cần pandas, Spark, cloud hay Pydantic.
Nếu chưa viết được hàm nhận một dictionary và trả một dictionary mới, hãy làm lại
ví dụ trong phần dưới trước khi chuyển sang SQL.

Một pipeline chạy hết file vẫn có thể tạo báo cáo sai: ID `"001"` bị đổi thành số
`1`, `"NaN"` bị nhận làm tiền hoặc thời gian thiếu múi giờ bị hiểu theo máy chạy.
Hợp đồng cần xác định cả biểu diễn lẫn ý nghĩa, rồi mới lựa chọn thư viện.

## Chuẩn bị một môi trường tái tạo được

Tại thư mục `learning-os`, kiểm tra `python --version` và `git --version`.
Các bài bậc 1 dùng Python 3.11 trở lên và thư viện chuẩn; không cần cài package.
Tạo branch làm bài bằng `git switch -c practice/data-b1`. Khi làm trong checkout
đã có thay đổi, xem `git status --short` trước; không reset hay commit toàn bộ thay
đổi của người khác. Chỉ thêm đúng các file bài làm của bạn.

Lưu mã, dữ liệu giả và mô tả hợp đồng trong Git. File dữ liệu khách hàng thật,
token và file database cá nhân không thuộc repository. `git diff --check` phát
hiện một số lỗi khoảng trắng; nó không kiểm tra nghiệp vụ. Để bàn giao, một người
khác phải chạy được lệnh và nhận cùng các giá trị trong phần nghiệm thu, thay vì
phụ thuộc biến đã tồn tại trong notebook của bạn.

## Hợp đồng đơn hàng phiên bản 1

Một dòng biểu diễn một đơn, chưa phải một dòng hàng của đơn. Bộ dữ liệu này chỉ có
một tiền tệ giả định, VND; phần thập phân được giữ để luyện biểu diễn tiền theo
đơn vị nhỏ nhất, không nhằm mô tả quy tắc thanh toán thực tế của VND.

| Trường nguồn | Quy tắc | Đầu ra |
|---|---|---|
| `order_id` | Chuỗi không rỗng, không khoảng trắng ở hai đầu | Giữ nguyên định danh |
| `customer_id` | Chuỗi theo cùng quy tắc | Khóa khách hàng |
| `event_time` | ISO 8601 có múi giờ, độ chính xác giây, phải phân tích được | Chuỗi UTC có giây |
| `amount` | Chuỗi số không âm, tối đa 15 ký tự và hai chữ số thập phân | Số nguyên `amount_cents` |
| `status` | `paid`, `pending` hoặc `refunded` | Giữ enum đã kiểm |

Trường thiếu, null, dư và sai kiểu đều bị cách ly. Đây là chính sách đóng của lab,
không phải yêu cầu rằng mọi API phải cấm trường mới. Khi nguồn thêm cột hợp lệ,
cần nâng contract và test trước khi nhận. `refunded` là trạng thái của đơn: báo cáo
`paid` loại đơn đó; không tự đổi amount thành âm. Bài xử lý nhiều giao dịch hoàn
tiền trên một đơn cần grain giao dịch khác và được học sau.

## Tiền và định danh: hai lỗi dễ bỏ sót

```python
# lab: money-example
from decimal import Decimal
amount_cents = int(Decimal("100.25") * 100)
assert amount_cents == 10025
assert "001" != "1"
```

Ví dụ này chưa phải validator hoàn chỉnh: nó chưa từ chối số âm hay hơn hai chữ số
thập phân. Bộ thực hành kiểm chuỗi đầu vào trước khi chuyển kiểu. Không dùng
`int(float(amount) * 100)` vì số thực nhị phân và cắt phần lẻ có thể làm sai tiền.
Không dùng `str(record.get("order_id"))`: null sẽ thành chuỗi `"None"` và số ID đã
mất số zero đầu không thể được phục hồi bằng ép chuỗi.

## Lỗi phải giúp người vận hành quyết định

Ghi mã như `missing_field`, `unexpected_field`, `invalid_amount`, `invalid_time`
và chỉ số dòng, thay vì log toàn bộ payload. Đếm riêng dòng được ghi, bản trùng
đã tồn tại và dòng bị từ chối. Một lần chạy có 12 dòng vào không thể được báo là
“5 thành công” mà bỏ qua 7 dòng còn lại.

Chạy `python content/tracks/data-eng/practice/b1_lab.py`. Fixture có 12 dòng:
5 đơn hợp lệ khác nhau, 1 bản trùng và 6 dòng sai. Lần đầu phải ghi 5 đơn; lần hai
ghi thêm 0 đơn. Dữ liệu trong fixture đều tự tạo, không chứa PII thực.

## Khi nào chưa nên mở rộng stack?

Chưa thêm framework khi bạn chưa nêu được khóa, grain, quy tắc tiền và cách xử lý
lỗi. Chưa dùng notebook làm bằng chứng duy nhất nếu nó không chạy lại từ trạng
thái sạch. Sau khi hiểu contract, một thư viện schema có thể giảm công việc thủ
công; bạn vẫn phải viết quy tắc nghiệp vụ và test của mình.

Tự kiểm: nếu thay `"001"` bằng số `1`, validator phải từ chối; nếu chỉ kiểm tra
trường có tồn tại thì bài làm chưa đạt. Tiếp theo đọc [nạp file và HTTP](/library/data-eng/b1-ingestion-and-transactions).
