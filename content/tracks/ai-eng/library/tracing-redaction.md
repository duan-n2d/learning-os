---
title: Tracing có ích và che dữ liệu trước khi ghi
summary: Đọc timeline song song, phân biệt sampling với thiếu instrumentation và che dữ liệu trước export.
category: Công cụ
level: advanced
minutes: 50
order: 60
concepts:
- ai/llmops
- ai/llm-observability
tags:
- b6
---

# Tracing có ích và che dữ liệu trước khi ghi

Đọc hai lượt khoảng25 phút: timeline/instrumentation và sampling/context/export. Dành thêm20–35 phút chạy SDK,đổi parent flag và ghi carrier/export count. Phần SDK dùng ID giả,không kết nối Collector hoặc dịch vụ telemetry thật.

Dùng tracing khi một tác vụ gồm retrieval, model và tool nên một điểm latency tổng không đủ xác định lỗi. Trace nối các bước theo task; span ghi thời gian và trạng thái của một hoạt động. Không cần thu toàn raw prompt để có ích. Mục tiêu bài thực hành là tái dựng đường đi, biết bước nào chậm hoặc lỗi và kiểm rằng dữ liệu nhạy cảm không đi vào log hay export.

## Hợp đồng trace tối thiểu
Ghi task_id, trace_id, span_id, parent, loại bước, thời gian bắt đầu/kết thúc, status và phiên bản cấu hình cần thiết. Usage và số lần thử phục vụ báo chi phí; source_id/version giúp tìm lỗi dữ liệu. Tránh ghi credential, body có PII hoặc kết quả SQL thô không cần thiết. Giới hạn độ dài field để một lỗi không làm log trở thành kho dữ liệu ngoài kiểm soát.

## Ví dụ đường đi
“Retrieval succeeded; generation timed out.” (Retrieval thành công; generation hết thời gian.) là chẩn đoán rõ hơn 'request fail'. Root span có hai span con: retrieve 40 ms và generate kết thúc timeout. Nếu retry model, ghi từng attempt dưới cùng task để tổng chi phí không bỏ sót. Một root span tồn tại không chứng minh trace đủ bước; phải so với hợp đồng pipeline của tác vụ đó.

## Che ở mọi đường ghi
Dùng một ranh giới serialize/redact trước khi gửi dữ liệu tới sink. Kiểm nested dict, exception message, tool result và export. Secret giả có thể xuất hiện trong traceback chứ không nằm ở field tên api_key. Giữ unit test chứa dữ liệu giả dễ nhận diện. Kiểm tệp export thực tế sau khi chạy, không chỉ đầu ra UI đã che. Cấp quyền đọc trace riêng và đặt retention theo mục đích debug.

## Độ phủ và mẫu số
Chạy 20 tác vụ gồm thành công, từ chối và lỗi. Yêu cầu 20/20 có span đúng đường đi, kể cả tác vụ không gọi tool hoặc dừng sớm theo thiết kế; expected spans phải ghi trước cho từng ca. Nếu 5 ca thiếu retrieval span khi lẽ ra phải có, báo độ phủ 15/20 thay vì loại chúng. Trace mất kết nối trong nhánh exception là lỗi observability cần sửa.

## Đọc latency
Đo duration từng span và toàn task. Call song song có thể có tổng duration lớn hơn wall time, nên không cộng mù để gọi đó là độ trễ người dùng. Báo p50/p95 cùng cỡ mẫu, concurrency, warmup và điều kiện cache. Một mẫu ba request không đủ đại diện p95 production. Dùng phép đo tải nhỏ để học cách ghi điều kiện chứ không đưa ra cam kết SLA từ demo.

## Nhánh song song và điểm join của trợ lý ticket

Tái dùng trợ lý B5: sau chuẩn bị, read_ticket và retrieve_policy độc lập chạy song song; answer chỉ chạy khi cả hai xong. Timeline giả định không có queue/retry hoặc khoảng trống khác: prepare0–20ms, read_ticket20–90ms, retrieve_policy20–70ms, answer90–130ms. Root là0–130ms. Mốc này dùng để học cách đọc trace, không phải benchmark tác vụ thật.

| Span | Bắt đầu ms | Kết thúc ms | Duration ms |
|---|---:|---:|---:|
| task/root |0|130|130|
| prepare |0|20|20|
| read_ticket |20|90|70|
| retrieve_policy |20|70|50|
| answer |90|130|40|

```python
intervals = {'prepare': (0, 20), 'read_ticket': (20, 90),
             'retrieve_policy': (20, 70), 'answer': (90, 130)}
durations = {name: end-start for name, (start, end) in intervals.items()}
root_ms = 130 - 0
sum_children_ms = sum(durations.values())
critical_path_ms = (durations['prepare']
                    + max(durations['read_ticket'], durations['retrieve_policy'])
                    + durations['answer'])
assert root_ms == critical_path_ms == 130
assert sum_children_ms == 180
assert intervals['answer'][0] == max(intervals['read_ticket'][1],
                                   intervals['retrieve_policy'][1])
print(root_ms, sum_children_ms, critical_path_ms)  # 130 180 130
```

50ms và70ms của hai nhánh chồng nhau; tổng180ms không phải latency người dùng130ms. Nếu chỉ làm retrieve_policy nhanh thêm10ms, read_ticket vẫn là nhánh dài hơn nên root chưa giảm theo10ms đó. Nếu read_ticket nhanh từ70 xuống40ms, retrieve_policy50ms trở thành nhánh dài hơn, root lý tưởng mới là20+50+40=110ms. Đo lại khi có queue, serialization, retry hoặc thay phụ thuộc; không dùng công thức max cho mọi pipeline.

Parent span cho biết quan hệ trace, chưa tự là đồ thị dependency đầy đủ. Phải biết hai read độc lập và answer chờ join để gọi đây là đường quyết định wall time trong fixture. Không cộng duration root thêm vào duration con để báo latency, cũng không lấy p95 từng nhánh rồi cộng thành p95 end-to-end. Đối chiếu [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/).

## Không recording vẫn có thể giữ trace context

Trace context gồm identity và flags để nối hoạt động; recording/export là quyết định khác. Với ParentBased(root=ALWAYS_ON),delegate mặc định theo parent hợp lệ. Remote parent sampled=false dẫn tới child không recording/export nhưng vẫn có SpanContext hợp lệ cùng trace ID để propagate. Root sampler chỉ dùng khi không có parent hợp lệ; không từ tên ALWAYS_ON trong cấu hình này suy mọi child đều sampled.

Trong venv bài tập,cặp API dưới đã kiểm bằng opentelemetry-sdk1.45.3 trên Python3.14.6. Cài phiên bản đã kiểm nếu muốn tái chạy cùng contract;không coi đó là thông báo bản mới nhất:

```sh
python -m pip install opentelemetry-sdk==1.45.3
```

Block độc lập dùng in-memory exporter. ID generator cố định chỉ để nhìn kết quả fixture,single child trên mỗi provider riêng;không dùng generator này trong production vì không tạo identity unique cho nhiều span.

```python
from opentelemetry.trace import NonRecordingSpan, SpanContext, TraceFlags, set_span_in_context
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.id_generator import IdGenerator
from opentelemetry.sdk.trace.sampling import ALWAYS_ON, ParentBased
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

class FixtureIDs(IdGenerator):
    def __init__(self, child_span_id):
        self.child_span_id = child_span_id
    def generate_span_id(self):
        return self.child_span_id
    def generate_trace_id(self):
        return int('d' * 32, 16)

def sampling_demo(parent_sampled=False, has_parent=True, force_on=False,
                  trace_id=int('a' * 32, 16), parent_span_id=int('b' * 16, 16),
                  child_span_id=int('c' * 16, 16)):
    exporter = InMemorySpanExporter()
    sampler = ALWAYS_ON if force_on else ParentBased(ALWAYS_ON)
    provider = TracerProvider(sampler=sampler, id_generator=FixtureIDs(child_span_id))
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    try:
        parent = SpanContext(trace_id=trace_id, span_id=parent_span_id,
                             is_remote=True, trace_flags=TraceFlags(1 if parent_sampled else 0))
        context = set_span_in_context(NonRecordingSpan(parent)) if has_parent else None
        carrier = {}
        with provider.get_tracer('context-demo-only').start_as_current_span('child', context=context) as child:
            current = child.get_span_context()
            TraceContextTextMapPropagator().inject(carrier)
            result = {'trace_id': f'{current.trace_id:032x}',
                      'span_id': f'{current.span_id:016x}', 'valid': current.is_valid,
                      'sampled': current.trace_flags.sampled,
                      'recording': child.is_recording(), 'carrier': carrier}
        result['exports'] = len(exporter.get_finished_spans())
        return result
    finally:
        provider.shutdown()

observed = sampling_demo()
assert observed['trace_id'] == 'a' * 32 and observed['valid']
assert observed['span_id'] == 'c' * 16
assert not observed['sampled'] and not observed['recording'] and observed['exports'] == 0
assert observed['carrier']['traceparent'].endswith('-00')
print(observed)
```

W3C traceparent vẫn có trace/span identity và sampled flag00. Nó không là bằng chứng rằng span được lưu trên dashboard,hoặc request thành công. Tự đổi parent_sampled=True:child được recording vàexport theo delegate mặc định;đổi has_parent=False:root sampler được dùng vàtrace ID mới;đổi force_on=True:ALWAYS_ON trực tiếp có thể override quyết định parent. Giữ cấu hình mỗi lần trong artifact,không nhập các kết quả thành một policy duy nhất.

Ví dụ không kiểm HTTP header trên mạng,Collector,tất cả sampler/delegate hoặc tracing của một provider LLM thật. Không ghi prompt/PII để chỉ chứng minh context propagation;context từ bên ngoài vẫn cần policy tại trust boundary. Xem [OpenTelemetry sampling SDK](https://opentelemetry-python.readthedocs.io/en/latest/sdk/trace.sampling.html) cho parent/root delegation. Phần lọc theo outcome phía dưới trả lời câu hỏi khác về mẫu số quan sát,không thay phép kiểm recording/context ở đây.

## Đủ instrumentation vẫn có thể export lệch theo outcome

Giả sử pipeline ghi root cho mọi task nhưng sau khi biết outcome chỉ xuất các task success. Dashboard thấy4 trace đều thành công; có thể toàn bộ workload chỉ có4 task success, cũng có thể có thêm12 task lỗi đã bị lọc. Nhìn4/4 exported không xác định được success rate của toàn workload.

```python
from fractions import Fraction

successes = [{'task_id': f'S{i}', 'outcome': 'success'} for i in range(4)]
small_workload = list(successes)
large_workload = successes + [
    {'task_id': f'F{i}', 'outcome': 'error'} for i in range(12)]

def export_success_only(tasks):
    return [task for task in tasks if task['outcome'] == 'success']

assert export_success_only(small_workload) == export_success_only(large_workload)
assert Fraction(len(export_success_only(small_workload)), len(small_workload)) == 1
assert Fraction(len(export_success_only(large_workload)), len(large_workload)) == Fraction(1, 4)
print(len(export_success_only(large_workload)), len(large_workload))  # 4 16
```

Đây là mô phỏng lọc export sau outcome, không phải cấu hình Collector tail sampler production. Head sampling ra quyết định sớm có thông tin khác tail sampling/lọc sau khi đã có kết quả. Ghi rõ policy, tầng lọc, mẫu số task upstream và tính đầy đủ span của trace được giữ. Không gọi mọi trace vắng trên dashboard là thiếu instrumentation, cũng không dùng sampling để che lỗi exception làm mất span. Xem [OpenTelemetry sampling](https://opentelemetry.io/docs/concepts/sampling/).

Muốn báo tỷ lệ lỗi trên workload, cần counter/tập đối soát đầy đủ hoặc thiết kế ước lượng phù hợp policy và xác suất chọn đã biết; không suy ra từ4 success trace được giữ. Task không được export không vì vậy mà miễn usage/chi phí. Xem [so A/B cùng mẫu](/library/ai-eng/evaluation-rubric-lab) khi đọc thay đổi chất lượng; số đo production còn cần điều kiện tải và nguồn dữ liệu rõ.

## Trace JSON và thời gian thực tế
Ví dụ đã bỏ payload: {task_id: T001, trace_id: tr1, span_id: s2, parent: s1, kind: model, status: timeout, attempt: 1, duration_ms: 5000}. Retrieval span s3 cùng parent có duration 40 ms. Retry thêm span khác, không ghi đè s2 để che attempt thất bại. Nếu hai hoạt động song song, lấy root wall time từ mốc bắt đầu/kết thúc, không cộng duration một cách mù quáng. [Bài cache/cost](/library/ai-eng/cache-cost-worked-example) có năm số để tính p50/p95 và ghi rõ phương pháp phân vị.

## Khi nào KHÔNG nên dùng
Không bật ghi toàn bộ dữ liệu vĩnh viễn với lý do có thể cần debug. Không dùng trace để thay expected output hoặc oracle nghiệp vụ; trace cho biết đã chạy gì, không tự chứng minh đúng. Tái dùng [LLMOps](/library/ai-eng/llmops-evaluation-guardrails) và [PII](/library/ai-eng/pii-rights-bias) khi chọn dữ liệu quan sát.
