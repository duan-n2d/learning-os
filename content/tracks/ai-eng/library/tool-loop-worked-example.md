---
title: Vòng tool calling Python thuần và checkpoint có thể kiểm
summary: Theo dõi proposal, quyền, thực thi, kết quả và khoảng crash bằng ticket mẫu.
category: Thực hành
level: intermediate
minutes: 55
order: 55
concepts:
- ai/tool-calling
- ai/agents
- ai/mcp
tags:
- b5
- worked-example
---

# Ai thực hiện lời gọi tool?

Đọc theo hai lượt khoảng25–30 phút: hợp đồng/budget và output; checkpoint/cancellation và I/O đồng bộ. Dành riêng30–50 phút đổi fixture, giải thích marker và ghi giới hạn. Mỗi block dưới chạy độc lập; không coi cả bài55 phút là một lesson25 phút.

Người dùng hỏi “T001 đã đóng chưa, và chính sách áp dụng là gì?”. Model có thể đề xuất query_sql rồi read_document, nhưng backend mới quyết định có cho chạy. Ví dụ này mô phỏng proposal bằng hàm Python, không đo khả năng chọn tool của model thật. Tái dùng SQL runner B4 và retriever B3, không viết lại quyền chỉ trong prompt.

## Hợp đồng một vòng

Proposal có call_id, tool và args. Danh tính tenant lấy từ session tin cậy, không nhận tenant do model tự cấp. Backend kiểm tool có trong allowlist, args đúng schema, phạm vi tài nguyên và ngân sách; sau đó mới thực thi. Kết quả chứa call_id để ghép đúng proposal, status và dữ liệu cần thiết. Không đưa nguyên exception hoặc secret vào observation.

```python
def run(next_action, execute, allowed, max_calls=6):
    history = []
    for attempt in range(max_calls):
        proposal = next_action(list(history))
        if proposal is None:
            return {'status': 'finished', 'history': history}
        if not isinstance(proposal, dict) or not allowed(proposal):
            return {'status': 'blocked', 'history': history}
        output = execute(proposal)
        history.append({'call_id': proposal['call_id'], 'output': output})
    return {'status': 'budget', 'history': history}

def choose(history):
    if history:
        return None
    return {'call_id': 'c1', 'tool': 'read_ticket', 'args': {'id': 'T001'}}

def allowed(p):
    return (set(p) == {'call_id', 'tool', 'args'}
            and isinstance(p['call_id'], str)
            and p['tool'] == 'read_ticket'
            and p['args'] == {'id': 'T001'})

result = run(choose, lambda p: {'closed': True}, allowed)
assert result['status'] == 'finished'
assert len(result['history']) == 1
```

Hàm allowed cố ý chỉ mở một ticket trong ví dụ nhỏ, không là policy production. Thay choose bằng hàm luôn trả proposal sẽ đạt budget sau sáu attempt. Thay tool thành send_http phải bị chặn trước execute. Trạng thái finished nghĩa model dừng gọi, chưa đồng nghĩa đáp án nghiệp vụ đúng; evaluator còn phải đối chiếu nhiệm vụ và nguồn.

## Một transcript cần đọc được

Với câu hỏi cần cả SQL và chính sách, expected là c1/query_sql thành công, c2/read_document thành công, rồi final có hai bằng chứng. Nếu c1 timeout, giữ lỗi trong history và cho thử lại theo chính sách có giới hạn. Nếu c2 bị ACL chặn, không tiếp tục lấy nội dung từ tenant khác cho đủ đáp án. Một response có ba tool call phải tiêu ba attempt, không tính một vì chung lượt model.

## Checkpoint không xóa khoảng không chắc chắn

Xét timeline: ghi ý định call c1 → tool hoàn thành → lưu kết quả → đánh dấu completed. Crash sau lưu kết quả nhưng trước completed có thể được xử lý bằng đọc kết quả bền và không chạy lại. Crash sau tool nhưng trước lưu kết quả vẫn chưa biết tác động đã xảy ra. Với tool ghi, cần idempotency key được dịch vụ đích hỗ trợ hoặc reconciliation; lưu file state đơn thuần không bảo đảm exactly-once.

Trong fixture B5, c19 thử khoảng sau lưu kết quả; c20 thử hết budget. Đó là phạm vi kiểm cụ thể, chưa phủ mọi vị trí crash. Ghi riêng tool_attempts, executions và retries để không che việc model lặp call. Thử thay query với cùng call_id: cache phải từ chối xung đột, không trả kết quả cũ cho câu mới.

## Yêu cầu hủy chưa phải xác nhận đã dừng

Coordinator gửi cancel rồi ghi task đã dừng có thể tạo báo cáo sai: một nhánh còn cleanup, một thao tác ngoài hệ đã được nhận, hoặc kết quả đang trên đường về. Tách `cancel_requested` với trạng thái terminal được xác nhận. ACK “đã nhận yêu cầu hủy” cũng chưa mặc nhiên là “mọi tác động đã dừng/đảo ngược”; ý nghĩa ACK phải được định nghĩa trong hợp đồng dịch vụ.

Ví dụ độc lập sau chạy bằng `python cancel_demo.py`, dùng asyncio của Python, không cần LLM/MCP hoặc dịch vụ thật. Event giữ timeline xác định, không dựa vào ngủ một số mili giây rồi đoán worker đã dừng. `effects` chỉ là danh sách ghi nhận một tác động giả trong cleanup.

```python
import asyncio

async def demo():
    started, cleanup, finish_cleanup = asyncio.Event(), asyncio.Event(), asyncio.Event()
    events, effects = [], []

    async def worker():
        started.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            events.append('cleanup_started')
            cleanup.set()
            await finish_cleanup.wait()
            effects.append('synthetic_late_effect')
            events.append('late_effect')
            raise  # Khong nuot cancellation sau cleanup.

    task = asyncio.create_task(worker())
    await started.wait()
    cancel_accepted = task.cancel()
    assert cancel_accepted is True
    events.append('cancel_requested')
    await cleanup.wait()
    assert not task.done() and not task.cancelled()
    assert effects == []
    finish_cleanup.set()
    try:
        await task
    except asyncio.CancelledError:
        events.append('terminal_cancelled')
    assert task.done() and task.cancelled()
    assert effects == ['synthetic_late_effect']
    assert events == ['cancel_requested', 'cleanup_started', 'late_effect', 'terminal_cancelled']
    print(events, effects)

asyncio.run(asyncio.wait_for(demo(), timeout=3))
```

Tại `cleanup_started`, yêu cầu hủy đã gửi nhưng task chưa terminal. Tại `terminal_cancelled`, coroutine đã kết thúc nhưng danh sách vẫn chứa tác động giả: trạng thái hủy không chứng minh rollback. Đây là hành vi local asyncio, chưa kiểm một thao tác ghi ngoài hệ hoặc hủy MCP qua transport. Đối chiếu [Python Task.cancel](https://docs.python.org/3/library/asyncio-task.html#asyncio.Task.cancel).

Với dịch vụ thật, giữ operation ID/idempotency key, đối soát trạng thái đích và chọn compensation nếu hợp đồng cần. Nếu chưa xác định tác động, báo pending/unknown kèm việc phải đối soát thay vì bịa “đã hủy sạch”. Đừng đợi vô hạn: hết ngân sách theo dõi phải giữ một trạng thái không chắc chắn có thể tiếp tục điều tra. Không coi đóng UI hoặc bỏ kết quả nhánh là dừng tác vụ.

## Output budget tính sau serialization

Giới hạn row không ngăn một ô dài làm response quá lớn. Khi hợp đồng giới hạn **byte body JSON UTF-8**, phải serialize bằng đúng options rồi đếm byte, không dùng số ký tự hoặc ước lượng token. Ví dụ body chỉ có key rows; mỗi row là chuỗi. Serializer bỏ khoảng trắng và giữ Unicode, không thêm newline. Với row đầu là một chữ Hán, một Python code point có thể cần ba byte UTF-8.

```python
import json

def encode_rows(rows):
    return json.dumps({'rows': rows}, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')

def bounded_prefix(rows, byte_limit):
    if not isinstance(rows, list) or type(byte_limit) is not int or byte_limit < 0:
        raise ValueError('list_and_nonnegative_integer_budget_required')
    body = encode_rows([])
    if len(body) > byte_limit:
        raise ValueError('envelope_exceeds_budget')
    count = 0
    for n in range(1, len(rows) + 1):
        candidate = encode_rows(rows[:n])
        if len(candidate) > byte_limit:
            break
        count, body = n, candidate
    return {'rows': rows[:count], 'body': body,
            'truncated': count < len(rows)}

result = bounded_prefix(['漢', 'ok'], 20)
assert result['rows'] == ['漢'] and result['truncated']
assert len(result['body']) == 16
assert len(encode_rows(['漢', 'ok'])) == 21
assert json.loads(result['body']) == {'rows': ['漢']}
print(result['body'].decode('utf-8'), len(result['body']))
```

Chỉ đếm phần `body` mà contract bài quy định. Wrapper Python trả thêm truncated để caller biết chưa đủ; nếu đưa flag/next cursor/source vào response thật thì serializer phải tính cả phần đó cùng envelope tương ứng, không nhận cost16 của ví dụ là toàn message MCP. Budget dưới11 byte không chứa được ngay cả body rỗng nên báo lỗi thay vì cắt dấu đóng JSON. Nếu row đầu quá lớn, prefix rỗng là hợp lệ theo bài, nhưng ứng dụng cần báo tiếp tục/giới hạn rõ, không tạo cursor không tiến triển để loop mãi.

Tự kiểm bằng ký tự dựng sẵn, combining mark, emoji, quote và newline: escape JSON và UTF-8 đều ảnh hưởng cost. Không cắt raw bytes cho vừa vì có thể làm hỏng JSON hoặc ký tự. Đây là oracle trên list nhỏ đã có trong memory, serialize nhiều lần; chưa giới hạn memory khi đọc nguồn, chưa đo tokenizer, và chưa phải streamer cho hàng triệu row. Xem [Python JSON encoder](https://docs.python.org/3.14/library/json.html) cho các options phải giữ ổn định.

## SDK đồng bộ có thể chặn event loop

`async def` không tự biến một lời gọi SDK đồng bộ thành thao tác nhường event loop. Trong lúc hàm đó chặn I/O trực tiếp, callback/timeout trên cùng loop chưa được chạy. Nếu thư viện hỗ trợ API async thì dùng API phù hợp; nếu chỉ có I/O sync và an toàn khi dùng thread, có thể offload bằng `asyncio.to_thread`. Không từ đó suy tăng tốc CPU-bound hoặc tự hủy thread khi hủy coroutine.

Ví dụ dùng threading.Event giả lập I/O đang đợi. Callback loop_tick được đặt trước lời gọi; watchdog thread nhả sau một khoảng hữu hạn nếu loop bị chặn, tránh test treo. Chỉ kiểm thứ tự marker, không coi thời gian watchdog là benchmark latency. Lưu thành file riêng rồi chạy Python, không dán `asyncio.run` vào một notebook đã có loop đang chạy.

```python
import asyncio
import threading

async def io_probe(offload):
    events, lock = [], threading.Lock()
    started, release = threading.Event(), threading.Event()
    def mark(value):
        with lock:
            events.append(value)
    def tick():
        mark('loop_tick')
        release.set()
    def blocking_io():
        mark('io_begin')
        started.set()
        if not release.wait(5):
            raise RuntimeError('fixture_not_released')
        mark('io_end')
    def watchdog():
        if started.wait(5):
            release.wait(0.25)
        release.set()
    guard = threading.Thread(target=watchdog)
    guard.start()
    try:
        asyncio.get_running_loop().call_soon(tick)
        if offload:
            await asyncio.to_thread(blocking_io)
        else:
            blocking_io()
        await asyncio.sleep(0)
    finally:
        release.set()
        guard.join(timeout=5)
        assert not guard.is_alive()
    return events

direct = asyncio.run(io_probe(False))
threaded = asyncio.run(io_probe(True))
assert direct == ['io_begin', 'io_end', 'loop_tick']
assert threaded.index('loop_tick') < threaded.index('io_end')
print(direct, threaded)
```

Ở nhánh threaded, loop_tick có thể trước hoặc sau io_begin tùy scheduler; chỉ invariant trước io_end là điều cần chứng minh. Không áp thứ tự của một lần chạy thành quy luật hai thread. Watchdog chỉ là fixture hỗ trợ, không làm cách gọi trực tiếp thành non-blocking. Với SDK thật, kiểm thread safety và timeout ở đích; hủy await không mặc định dừng worker hoặc đảo tác dụng phụ. [Python to_thread](https://docs.python.org/3.14/library/asyncio-task.html#asyncio.to_thread) và phần hủy phía trên giải quyết hai ranh giới khác nhau.

## MCP đứng ở đâu?

MCP là adapter giao thức cho cùng tool, không thay vòng điều khiển hoặc policy. Contract test offline có thể đưa JSON sai, tool không biết và response quá lớn vào dispatcher. Muốn tuyên bố client/server MCP tương thích cần thực sự chạy cặp đó theo phiên bản đã chọn; mock Python ở đây chưa chứng minh transport hoặc authorization HTTP. Giữ phiên bản spec/SDK trong artifact, không học thuộc lifecycle của một bản thành mọi bản.

## Tự kiểm và khi không nên dùng

Chạy success, blocked, tool error, duplicate call_id, budget và crash. Expected phải ghi trước khi chạy. Không cần agent cho câu hỏi có một query cố định; workflow đọc metric đã định có thể rẻ và dễ kiểm hơn. Xem [workflow và phục hồi](/library/ai-eng/workflow-recovery) để so trên cùng tập tác vụ.
