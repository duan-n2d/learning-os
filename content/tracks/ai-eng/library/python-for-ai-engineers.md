---
title: "Python tối thiểu cho AI engineer"
summary: "async/await, pydantic, httpx, typing và pytest: phần Python cần chắc để gọi LLM API, xử lý song song và viết code kiểm thử được."
category: "Công cụ"
level: "intermediate"
minutes: 9
order: 6
tags: ["python", "asyncio", "pydantic", "httpx", "pytest"]
---

# Python tối thiểu cho AI engineer

Ứng dụng LLM chủ yếu là **gọi API chậm (I/O), kiểm tra dữ liệu có cấu trúc và ghép các bước lại**. Vì vậy năm thứ cần chắc là: typing, pydantic, httpx, asyncio, pytest. Phần pandas/ETL xem [Python pipeline](/library/data-eng/data-pipelines).

## 1. Typing

Type hint giúp IDE và công cụ kiểm tra (mypy, pyright) bắt lỗi sớm, và là nền cho pydantic.

```python
from typing import Literal

def route(query: str, mode: Literal["fast", "deep"] = "fast") -> list[str]:
    ...

docs: dict[str, list[float]] = {}
maybe: str | None = None     # Python 3.10+
```

Biết dùng: `list[str]`, `dict[str, int]`, `X | None`, `Literal`, `TypedDict`, `Protocol` (để định nghĩa interface như "bất cứ thứ gì có `.embed()`"), `Callable`. Type hint không được ép lúc chạy; đó là việc của pydantic.

## 2. Pydantic: kiểm tra dữ liệu có cấu trúc

Đầu ra của LLM, input của tool, cấu hình đều nên đi qua model pydantic ([docs](https://docs.pydantic.dev/latest/)).

```python
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class Invoice(BaseModel):
    vendor: str
    total: float = Field(ge=0)
    currency: Literal["VND", "USD"]

raw = '{"vendor": "ACME", "total": 1200000, "currency": "VND"}'
inv = Invoice.model_validate_json(raw)

try:
    Invoice.model_validate_json('{"vendor": "ACME", "total": -5, "currency": "EUR"}')
except ValidationError as e:
    print(e.errors())   # danh sách lỗi có cấu trúc, có thể đưa lại cho LLM để sửa
```

Dùng cho: schema structured output (`Invoice.model_json_schema()` cho ra JSON schema để đưa vào tool/response format), validate đầu ra rồi retry khi sai, cấu hình ứng dụng. Tên phương thức ở pydantic v2 là `model_validate`, `model_dump`, `model_json_schema`; tài liệu cũ của v1 dùng tên khác.

## 3. httpx: gọi HTTP

`httpx` có API gần giống `requests` và hỗ trợ cả sync lẫn async ([async docs](https://www.python-httpx.org/async/)).

```python
import httpx

async def fetch(client: httpx.AsyncClient, url: str) -> dict:
    r = await client.get(url, timeout=10.0)
    r.raise_for_status()
    return r.json()
```

Thói quen tốt: dùng **một client dùng chung** (connection pooling) thay vì tạo mới mỗi lần; luôn đặt **timeout**; gọi `raise_for_status()`; thử lại có backoff cho lỗi tạm thời (429, 5xx) chứ không thử lại với lỗi 4xx do request sai. Trong thực tế, SDK chính thức của nhà cung cấp LLM thường đã lo retry và timeout; biết cách chỉnh chúng.

## 4. asyncio: song song cho việc I/O

`async def` định nghĩa coroutine; `await` nhường quyền chạy khi chờ I/O. Mục tiêu là gọi nhiều API cùng lúc ([asyncio docs](https://docs.python.org/3/library/asyncio.html)).

```python
import asyncio, httpx

async def embed_all(texts: list[str]) -> list[dict]:
    sem = asyncio.Semaphore(8)             # giới hạn đồng thời, tôn trọng rate limit
    async with httpx.AsyncClient() as client:
        async def one(t: str):
            async with sem:
                r = await client.post("https://api.example.com/embed", json={"input": t})
                r.raise_for_status()
                return r.json()
        return await asyncio.gather(*(one(t) for t in texts))

results = asyncio.run(embed_all(["a", "b", "c"]))
```

Điểm cần nhớ:
- asyncio hợp với **I/O-bound** (gọi API, DB). Với việc **CPU-bound** (tính toán nặng) dùng process pool, không phải async.
- Đừng gọi hàm blocking (như `requests.get`, `time.sleep`) trong coroutine: nó chặn cả event loop. Dùng `await asyncio.sleep`, hoặc `asyncio.to_thread` cho hàm blocking bắt buộc.
- Luôn giới hạn đồng thời (`Semaphore`) để không vượt rate limit.
- `asyncio.gather(..., return_exceptions=True)` khi muốn một lỗi không làm hỏng cả lô; hoặc `asyncio.TaskGroup` (Python 3.11+) để quản lý nhóm task có huỷ khi lỗi.
- Có thể stream phản hồi LLM bằng `async for` trên luồng token.

## 5. pytest: kiểm thử code có LLM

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

Thực hành:
- **Test đơn vị** cho parsing, chunking, tạo prompt, validate; không cần mạng.
- **Fake/mock** client LLM bằng một lớp giả trả về chuỗi cố định (dễ nếu bạn dùng `Protocol` cho dependency). Dùng fixture để tạo.
- Test async: dùng plugin như `pytest-asyncio` hoặc `anyio`.
- **Đánh giá chất lượng mô hình không phải unit test**: chạy golden set như một bước riêng, có ngưỡng và so với baseline ([LLMOps](/library/ai-eng/llmops-evaluation-guardrails)). Có thể dùng pytest làm bộ chạy, nhưng tách khỏi test nhanh trong CI.
- Không bao giờ commit API key; đọc từ biến môi trường hoặc secret manager.

## Gói gọn: mẫu dự án

```
app/
  config.py        # pydantic settings, đọc env
  models.py        # pydantic models: input/output/tool args
  llm.py           # client wrapper: timeout, retry, đo token/cost
  retrieval.py     # embed + search
  pipeline.py      # ghép các bước (async)
tests/
  test_parsing.py
  test_pipeline_fake_llm.py
evals/
  golden.jsonl
  run_eval.py
```

## Việc nên làm tiếp

- Logging có cấu trúc (JSON) kèm request id.
- Quản lý phụ thuộc và môi trường (`uv`, `venv`, `pyproject.toml`), khoá phiên bản.
- Container hoá bằng Docker để chạy giống nhau ở mọi nơi.
