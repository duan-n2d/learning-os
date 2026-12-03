---
title: Pydantic và hai prompt trích xuất ticket
summary: Một hợp đồng bốn trường, sáu phản hồi và cách chấm riêng schema với nội dung.
category: Thực hành
level: beginner
minutes: 15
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
