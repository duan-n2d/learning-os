---
title: Pydantic và hai prompt trích xuất ticket
summary: Một hợp đồng bốn trường, sáu phản hồi và cách chấm riêng schema với nội dung.
category: Thực hành
level: beginner
minutes: 30
order: 25
concepts:
- ai/structured-output
- ai/evaluation
tags:
- b2
- worked-example
---

# Trích xuất ticket có thể kiểm

Một email ghi “Ticket T001 bị tính phí hai lần. Cần xử lý khẩn. Chưa có hạn chót.” Ứng dụng cần bốn trường, không cần văn phong đẹp. Oracle của ca này là ticket_id T001, category billing, priority high, due_date null. Đây là nhãn tác giả đã duyệt theo rubric, không phải kết quả chạy model.

## Chuẩn bị schema trước khi gọi dịch vụ

Ví dụ sau dùng API Pydantic v2. Trong môi trường thực hành riêng, cài package và ghi version thực tế; tuyến stdlib trong `practice/reference.py` vẫn chạy không cần package. Chọn một cách rồi dùng cùng hợp đồng, không coi tên thư viện là mục tiêu học.

```python
import re
from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, field_validator

class Ticket(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    ticket_id: str
    category: Literal['billing', 'technical', 'account']
    priority: Literal['low', 'normal', 'high']
    due_date: str | None

    @field_validator('ticket_id')
    @classmethod
    def check_id(cls, value):
        if not re.fullmatch(r'T[0-9]{3}', value):
            raise ValueError('ticket_id_format')
        return value

    @field_validator('due_date')
    @classmethod
    def check_date(cls, value):
        if value is not None:
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError('date_format')
        return value

raw = '{"ticket_id":"T001","category":"billing","priority":"high","due_date":null}'
item = Ticket.model_validate_json(raw)
assert item.ticket_id == 'T001'
assert item.due_date is None
```

Không gán default cho due_date: khóa phải có nhưng giá trị được null. `extra='forbid'` cấm trường ngoài hợp đồng, còn strict giảm ép kiểu ngầm. Hành vi strict có khác biệt giữa kiểu và đường vào JSON/Python; kiểm bằng ca cụ thể, không suy rằng mọi coercion đều giống nhau. Xem [model configuration](https://docs.pydantic.dev/latest/concepts/models/) và [strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/).

## Strict không có nghĩa tự sửa được mọi kiểu dữ liệu

Giả sử hệ thống hoàn tiền sau này cần trường `qty` là số lượng đơn vị. Chọn `int` nghĩa là hợp đồng muốn số nguyên; chuỗi `"3"`, số `3` và boolean `true` là ba dạng input khác nhau. Nếu nguồn là CSV, parser B1 trả ô dạng chuỗi: cần một bước chuẩn hóa được quy định rõ trước schema strict, không dựa vào ép kiểu ngầm để âm thầm sửa input. Ví dụ dưới là hợp đồng số lượng riêng để học kiểu; không thêm `qty` vào schema Ticket bốn trường bên trên.

Lưu đoạn độc lập này thành `check_qty.py`, chạy trong cùng môi trường Pydantic v2. Chỉ in version và mã lỗi an toàn, không in nguyên `ValidationError` có thể mang theo dữ liệu đầu vào.

```python
import pydantic
from pydantic import BaseModel, ConfigDict, ValidationError

class StrictQty(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    qty: int

class LaxQty(BaseModel):
    qty: int

assert StrictQty.model_validate({'qty': 3}).qty == 3
assert StrictQty.model_validate_json('{"qty":3}').qty == 3

for payload in [{'qty': '3'}, {'qty': True}]:
    try:
        StrictQty.model_validate(payload)
    except ValidationError as exc:
        errors = [(tuple(error['loc']), error['type']) for error in exc.errors()]
        assert errors == [(('qty',), 'int_type')]
    else:
        raise AssertionError('strict_should_reject')

try:
    StrictQty.model_validate_json('{"qty":"3"}')
except ValidationError as exc:
    assert [error['type'] for error in exc.errors()] == ['int_type']
else:
    raise AssertionError('quoted_json_number_should_be_rejected')

assert LaxQty.model_validate({'qty': '3'}).qty == 3
print(pydantic.__version__, 'strict_rejected_string_and_bool')
```

Trong các ca đã cho, lax chấp nhận chuyển chuỗi `"3"` sang số nguyên, còn strict từ chối; JSON số `3` được nhận nhưng JSON chuỗi `"3"` không được nhận. Đây là kết quả cho field `int`, đường vào và cấu hình nêu trên. Không suy rằng mọi kiểu date/UUID hoặc mọi input JSON có hành vi giống input Python. [Tài liệu strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) và bảng conversion theo từng kiểu là nơi đối chiếu khi đổi hợp đồng hoặc phiên bản.

Trong Python, `isinstance(True, int)` cho True vì quan hệ kiểu của ngôn ngữ; điều đó không làm `True` thành số lượng hợp lệ trong hợp đồng strict này. Cũng không dùng `int(value)` vô điều kiện để “sửa” schema: `int(True)` thành 1 có thể tạo một giao dịch sai mà validator sau đó chỉ thấy một số nguyên hợp lệ. Nếu hệ thống cho phép đọc qty từ CSV, hãy quy định tập ký tự, dấu, miền giá trị và lỗi trước khi chuyển, rồi giữ mã nguồn/phiên bản để truy nguyên.

Strict chỉ kiểm kiểu theo hợp đồng. `qty=0` hoặc `qty=-1` vẫn là số nguyên và được model tối thiểu trên nhận; nếu nghiệp vụ yêu cầu số lượng dương phải bổ sung ràng buộc rõ ràng. Tương tự, một ngày đúng định dạng vẫn có thể là ngày model bịa. Bảng chấm nội dung bên dưới vẫn cần thiết, không được gộp thành “schema pass thì đúng”.

Tự kiểm: lập bảng expected cho Python `3`, `"3"`, `True`, `0`, `-1` và JSON `3`, `"3"` trước khi chạy. Giải thích riêng ca được nhận về kiểu nhưng không đạt chính sách số lượng dương. Không thay bài trích xuất ticket bằng bài nhớ tên thư viện; mục tiêu là làm rõ ranh giới dữ liệu, chuẩn hóa và kiểm nghiệp vụ.

## Đọc đường dẫn lỗi trong batch lồng nhau

Với một field đơn như qty, loc chỉ có tên field. Khi input là list các model, cần biết phần tử nào sai để báo lỗi đúng chỗ. Đường dẫn `('items', 2, 'priority')` nghĩa là field items, index 2 của list rồi priority; index list Python bắt đầu từ 0 nên đây là ticket thứ ba, không phải thứ hai. loc không tự nói các ticket khác sai và cũng không cho phép nhận cả batch là hợp lệ.

Ví dụ độc lập sau chỉ giữ priority để thấy đường dẫn rõ ràng; không thay schema Ticket bốn trường ở đầu bài. Ba nhãn low/normal/high đều được phép, chỉ urgent là ngoài hợp đồng này. `errors()` có thể chứa input/ctx, nên chỉ lấy loc/type cần thiết thay vì xuất nguyên exception. Field name ở ví dụ là tên schema kiểm soát được; với key động hoặc loại lỗi khác vẫn cần chính sách che dữ liệu trước khi log.

```python
from typing import Literal
from pydantic import BaseModel, ValidationError

class PriorityItem(BaseModel):
    priority: Literal['low', 'normal', 'high']

class PriorityBatch(BaseModel):
    items: list[PriorityItem]

def batch_errors(priorities):
    payload = {'items': [{'priority': value} for value in priorities]}
    try:
        PriorityBatch.model_validate(payload)
    except ValidationError as error:
        return [{'loc': tuple(row['loc']), 'type': row['type']}
                for row in error.errors(include_url=False)]
    return []

errors = batch_errors(['high', 'normal', 'urgent', 'low'])
assert errors == [{'loc': ('items', 2, 'priority'), 'type': 'literal_error'}]
assert batch_errors(['high', 'normal', 'low']) == []
print(errors)       # chi field/index/type cua fixture, khong in input/ctx
```

Thử chuyển urgent sang phần tử đầu hoặc thứ hai: index trong loc phải đổi thành 0 hoặc 1. Thử hai phần tử sai: giữ cả hai đường dẫn lỗi, không mặc định chỉ có một. Không dùng số index để xóa ticket rồi nhận batch là đã đạt; nếu sản phẩm cho phép partial success, phải thiết kế hợp đồng status/ID/mẫu số riêng. Việc báo đúng vị trí lỗi không bảo đảm nhãn hợp lệ còn lại đúng nội dung email. Xem [Error handling của Pydantic](https://docs.pydantic.dev/latest/errors/errors/) khi đổi schema hoặc version.

## Phân biệt hai phép chấm

| Response thay đổi từ mẫu trên | Schema | Nội dung |
| --- | --- | --- |
| Giữ nguyên | đạt | đúng |
| priority thành normal | đạt | sai oracle |
| due_date thành 2026-02-31 | lỗi | không được dùng downstream |
| Xóa due_date | lỗi required | thiếu khóa |
| Thêm secret | lỗi extra | không chấp nhận |
| ticket_id thành số 1 | lỗi kiểu | mất định danh |

ID T001 là hợp đồng bộ fixture này. Nguồn khác dùng 0012 thì giữ nguyên theo schema riêng, không tự gắn T hoặc cắt số cho “khớp test”. Khi nối B1, giữ customer_id trong dữ liệu gốc và nối bằng ticket_id; chỉ đưa trường cần vào inference.

## Hai prompt để so sánh

Prompt A: “Trích ticket_id, category, priority, due_date theo schema. Chỉ dùng dữ kiện email; ngày thiếu trả null.” Prompt B giữ chỉ dẫn đó và thêm rubric: billing khi liên quan thanh toán, technical khi lỗi kỹ thuật, account khi quyền/tài khoản; high chỉ khi có bằng chứng khẩn theo nhãn đã duyệt. Thêm một few-shot từ development, tuyệt đối không sao chép test giữ riêng.

Đổi prompt thì request hash đổi. Với fixture tự viết, phải tạo response mới và ghi synthetic; với capture thật, lưu đầu ra thật kể cả sai. Không dùng response A để giả có kết quả B. Chấm cùng tập validation, báo exact-match toàn ca và độ đúng từng trường, rồi khóa phương án trước khi mở test.

## Bài tự làm và lỗi hay gặp

Chạy sáu biến thể trong bảng và lưu status, mã lỗi, attempts, correct. Trường hợp schema lỗi có correct=false; trường hợp hợp lệ nhưng priority sai vẫn correct=false. Không in `ValidationError` nguyên bản nếu có thể chứa input nhạy cảm: chọn mã lỗi/đường field cần thiết rồi che trước log. Chỉ trả thông tin lỗi cần sửa, không gửi secret lại model trong vòng retry.

## Khi nào KHÔNG nên dùng

Không dùng schema để quyết định quyền tool hoặc chứng minh email nói đúng sự thật. Schema chặn hình dạng sai; oracle và rubric kiểm nhiệm vụ. Đọc [hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates) trước khi diễn giải điểm suite.
