---
title: Vòng tool calling Python thuần và checkpoint có thể kiểm
summary: Theo dõi proposal, quyền, thực thi, kết quả và khoảng crash bằng ticket mẫu.
category: Thực hành
level: intermediate
minutes: 25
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

## MCP đứng ở đâu?

MCP là adapter giao thức cho cùng tool, không thay vòng điều khiển hoặc policy. Contract test offline có thể đưa JSON sai, tool không biết và response quá lớn vào dispatcher. Muốn tuyên bố client/server MCP tương thích cần thực sự chạy cặp đó theo phiên bản đã chọn; mock Python ở đây chưa chứng minh transport hoặc authorization HTTP. Giữ phiên bản spec/SDK trong artifact, không học thuộc lifecycle của một bản thành mọi bản.

## Tự kiểm và khi không nên dùng

Chạy success, blocked, tool error, duplicate call_id, budget và crash. Expected phải ghi trước khi chạy. Không cần agent cho câu hỏi có một query cố định; workflow đọc metric đã định có thể rẻ và dễ kiểm hơn. Xem [workflow và phục hồi](/library/ai-eng/workflow-recovery) để so trên cùng tập tác vụ.
