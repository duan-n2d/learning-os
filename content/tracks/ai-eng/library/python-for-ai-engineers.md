---
title: "Python tối thiểu cho AI engineer"
summary: "async/await, pydantic, httpx, typing và pytest: phần Python cần chắc để gọi LLM API, xử lý song song và viết code kiểm thử được."
category: "Công cụ"
level: "intermediate"
minutes: 25
order: 6
tags: ["python", "asyncio", "pydantic", "httpx", "pytest"]
---

# Python tối thiểu cho AI engineer

**Lộ trình đọc:** B1 chỉ đọc mục 0; HTTP cơ bản đọc bài [HTTP và lỗi](/library/ai-eng/http-api-failures). Các mục 1–5, Pydantic, structured output, SDK và embedding đọc lại ở B2 sau bài chuẩn bị tương ứng. Mẫu dự án cuối bài chỉ tham khảo sau B2.

B1 thực hành ở [CSV/JSON](/library/ai-eng/python-data-contracts), môi trường ở [Git và secret](/library/ai-eng/git-env-practice).

## 0. B1: CSV, JSON và kiểm dữ liệu thuần Python

Dùng `csv.DictReader` đọc hàng theo tên cột và `json.loads` đọc JSON. Giữ ID dạng chuỗi để không mất số 0 đầu; phân biệt thiếu khóa, null và chuỗi rỗng. Viết fixture đúng/sai trước khi nối API. Chưa cần học Pydantic, async hoặc gọi embedding cho lesson `python-data`.

```python
import csv, io, json
rows = list(csv.DictReader(io.StringIO("id,category\n0012,normal\n")))
assert rows[0]["id"] == "0012"
assert json.loads('{"due_date": null}')["due_date"] is None
```

### Truyền environment cho process con

Khi gọi tool local bằng `subprocess`, process con có thể nhận environment từ process cha. `env=None` dùng cơ chế kế thừa mặc định; truyền một mapping qua `env` chỉ định environment cho child. Vì vậy `{**os.environ, 'MODE': 'offline'}` vẫn mang các key khác, kể cả secret, theo. Việc che stdout sau đó không thu hồi key mà child đã nhận. Với tool không cần API key, hãy chọn biến cần truyền trước khi tạo process thay vì sao chép toàn bộ environment.

Ví dụ độc lập dưới chỉ tạo secret giả trong dictionary, không đọc hoặc thay API key thật. `subprocess.run` chạy executable Python hiện hành theo đường dẫn xác định, nhận output và chờ child thoát. `-I` tách cấu hình Python khỏi các biến như PYTHONPATH trong bài; đó không phải sandbox. Trên Windows giữ `SystemRoot` cho runtime khi cần; tool khác có thể cần thêm PATH, locale hoặc certificate config theo hợp đồng riêng. Không coi allowlist của ví dụ là danh sách đầy đủ cho mọi tool.

```python
import json
import os
import subprocess
import sys

runtime = {'SystemRoot': os.environ['SystemRoot']} if os.name == 'nt' else {}
fake_parent = dict(runtime, MODE='offline', APP_KEY='fixture-key-not-a-credential')
child_code = (
    "import os,json; print(json.dumps({"
    "'has_key':'APP_KEY' in os.environ,'mode':os.environ.get('MODE')}))"
)

def probe(environment):
    completed = subprocess.run(
        [sys.executable, '-I', '-c', child_code],
        env=environment, capture_output=True, text=True, timeout=10, check=True,
    )
    return json.loads(completed.stdout)

copied = dict(fake_parent, MODE='offline')
allowed = {key: value for key, value in fake_parent.items()
           if key in {'SystemRoot', 'MODE'}}
assert probe(copied) == {'has_key': True, 'mode': 'offline'}
assert probe(allowed) == {'has_key': False, 'mode': 'offline'}
assert 'APP_KEY' not in allowed
print('synthetic_child_environment_checked')
```

Ca đầu giữ key vì copy cả mapping; ca sau giữ MODE nhưng không truyền APP_KEY. Kết quả chỉ báo key có mặt hay không, không in giá trị key. Thử bỏ MODE khỏi allowlist: child phải thấy mode là null/None; đây là lỗi hợp đồng cấu hình cần phát hiện, không phải lý do truyền lại mọi biến. Xem [hợp đồng env của subprocess](https://docs.python.org/3.14/library/subprocess.html).

Environment chỉ là một đường truyền secret. Child vẫn có thể đọc file, argument, credential store hoặc mạng nếu quyền hệ điều hành cho phép. Tool không tin cậy cần giới hạn quyền thật; allowlist environment và `-I` không chứng minh đã cách ly các đường đó. Đọc phần tool/agent ở bậc sau khi cần sandbox, không tự chạy code do model sinh trong bài chuẩn bị này.

## 1. Typing — đọc lại ở B2

Type hint mô tả kiểu cho công cụ kiểm tra; không thay validation runtime.

```python
from typing import Literal

def route(query: str, mode: Literal["fast", "deep"] = "fast") -> list[str]:
    ...

docs: dict[str, list[float]] = {}
maybe: str | None = None     # Python 3.10+
```

Type hint không tự kiểm kiểu lúc chạy; validation runtime học ở B2.

## 2. Pydantic: kiểm tra dữ liệu có cấu trúc — đọc lại ở B2

Đầu ra của LLM, input của tool, cấu hình đều nên đi qua model pydantic ([docs](https://docs.pydantic.dev/latest/)).

```python
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    vendor: str
    total: float = Field(ge=0)
    currency: Literal["VND", "USD"]

raw = '{"vendor": "ACME", "total": 1200000, "currency": "VND"}'
inv = Invoice.model_validate_json(raw)

try:
    Invoice.model_validate_json('{"vendor": "ACME", "total": -5, "currency": "EUR"}')
except ValidationError as e:
    print([{"type": x["type"]} for x in e.errors()])  # chỉ mã lỗi
```

Ở B2, dùng schema để kiểm cấu trúc; tính đúng nghiệp vụ cần eval riêng.

## 3. httpx: gọi HTTP — đọc lại ở B2

`httpx` có API gần giống `requests` và hỗ trợ cả sync lẫn async ([async docs](https://www.python-httpx.org/async/)).

```python
import httpx

async def fetch(client: httpx.AsyncClient, url: str) -> dict:
    r = await client.get(url, timeout=10.0)
    r.raise_for_status()
    return r.json()
```

Thói quen tốt: dùng **một client dùng chung** (connection pooling) thay vì tạo mới mỗi lần; luôn đặt **timeout**; gọi `raise_for_status()`; thử lại có backoff cho lỗi tạm thời (429, 5xx) chứ không thử lại với lỗi 4xx do request sai. Trong thực tế, SDK chính thức của nhà cung cấp LLM thường đã lo retry và timeout; biết cách chỉnh chúng.

## 4. asyncio: concurrency khác rate limit — đọc ở B2

`Semaphore(3)` giới hạn tối đa ba request đang thực thi, không giới hạn request/giây. Khi phản hồi nhanh, ba slot vẫn có thể tạo rất nhiều request trong một giây. Ví dụ Python 3.11+ dưới đây tách semaphore khỏi bộ giãn cách hai lần bắt đầu/giây, tính cả retry. Đây là limiter một tiến trình, một event loop, không thay quota phân tán hoặc quota token của nhà cung cấp.

```python
import asyncio
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import httpx

class SpacingLimiter:
    def __init__(self, per_second):
        if per_second <= 0:
            raise ValueError("per_second must be positive")
        self.interval = 1.0 / per_second
        self.next_start = 0.0
        self.lock = asyncio.Lock()

    async def wait(self):
        async with self.lock:
            await asyncio.sleep(max(0.0, self.next_start - time.monotonic()))
            self.next_start = time.monotonic() + self.interval

def retry_delay(value, fallback):
    if value and value.strip().isascii() and value.strip().isdigit():
        return float(value.strip())
    try:
        instant = parsedate_to_datetime(value)
        if instant.tzinfo is None:
            instant = instant.replace(tzinfo=timezone.utc)
        return max(0.0, (instant - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError, AttributeError):
        return fallback

async def fetch_json(client, url, sem, limiter):
    async with asyncio.timeout(30):  # deadline gồm chờ limiter và retry
        for attempt in range(3):    # một lần đầu + tối đa hai retry
            async with sem:
                await limiter.wait()
                response = await client.get(url, timeout=5.0)
            if response.status_code != 429 or attempt == 2:
                response.raise_for_status()
                return response.json()
            delay = retry_delay(response.headers.get("Retry-After"), 2 ** attempt)
            await asyncio.sleep(delay)
```

Tạo một `Semaphore(3)`, một `SpacingLimiter(2)` và một `httpx.AsyncClient` dùng chung cho các coroutine. `Retry-After` có thể là số giây hoặc HTTP-date; code chờ đủ cho request bị 429, hoặc dừng vì deadline. Limiter này không áp cooldown chung cho mọi request khi một request bị 429. Không retry 401; kiểm SDK có tự retry để tránh nhân số lần gọi. Test với mock trước, không gửi mạng thật trong unit test. Theo dõi usage vì limiter request không kiểm quota token. Không dùng `time.sleep` trong coroutine.

## 5. pytest: kiểm thử code có LLM — đọc ở B2

Code gọi LLM vẫn kiểm thử được nếu tách phần xác định khỏi phần gọi mô hình ([pytest docs](https://docs.pytest.org/en/stable/)).

```python
import pytest

def parse_answer(text: str) -> str:
    return text.strip().removeprefix("Answer:").strip()

@pytest.mark.parametrize("raw, expected", [
    ("Answer: 42", "42"),
    ("  42 ", "42"),
])
def test_parse_answer(raw, expected):
    assert parse_answer(raw) == expected
```

Tách unit test parser/mock không cần mạng khỏi eval chất lượng model thật. Không commit API key. B1 dùng assert ở mục 0; pytest, client và schema đọc sau tiền đề B2.

## Khi nào KHÔNG nên dùng

Không cần học sâu framework bất đồng bộ hoặc toàn bộ pandas trước khi gọi API. Học từng phần theo bài: CSV/JSON ở B1, Pydantic ở B2, concurrency B2 chỉ đọc ý tưởng; thực hành có tải ở B6.
