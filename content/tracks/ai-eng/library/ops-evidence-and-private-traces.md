---
title: Tìm boundary rò dữ liệu, kiểm hồ sơ metric và giữ correlation không giữ payload
summary: Cache khác audience có thể rò dù retrieval ban đầu được phép; bằng chứng metric cần khớp ID/hash; log dùng trường và giá trị cho phép thay vì dump rồi che bằng regex.
category: Thực hành
level: advanced
minutes: 40
concepts: [ai/llmops, ai/llm-observability, ai/responsible-ai]
tags: [b6, evidence, privacy, correlation]
---

## Chuẩn bị và tình huống

Đọc metadata/ACL, tracing/redaction và portfolio trước. Dùng Python stdlib, không cần nhà cung cấp model. Tên nA/nB, dữ liệu “private” và secret canary trong bài đều giả. Đầu ra cần có: boundary sai trong trace cache, lý do chưa kiểm được một metric, và hai log còn nối được bằng run ID nhưng không chứa payload.

## 1. Retrieval được phép không bảo đảm downstream được phép

Người A đọc nguồn nA đúng quyền. Ứng dụng ghép context rồi cache theo câu hỏi, bỏ audience và phiên bản policy. Người B hỏi cùng câu, nhận cache của A mà không cần chạy retrieval. Lỗi đầu tiên ở đường trả cho B là **cache hit khác audience**; tăng độ chính xác embedding hoặc thêm WHERE cho lần retrieval A không sửa boundary này.

Key trong fixture sửa bằng principal, policy revision, tập source/version và câu hỏi. Đây là điều kiện của lab; hệ thống thật còn phải kiểm quyền hiện hành, tính đầy đủ của scope và thao tác thu hồi. Một hash của key không tự tạo phân quyền. Nếu quyền đổi mà policy revision không đổi, key revision không cứu được cache.

Với một entry của A/policy 4/nA version 2, năm lượt đọc lần lượt giữ nguyên key, đổi principal, đổi policy revision, đổi source version rồi quay lại key ban đầu phải cho bitmap hit `True, False, False, False, True`. Đây là kiểm phân hoạch key theo contract, khác câu chỉ nhận diện cache chung làm lọt ACL. Hit trong bảng chưa phải giấy phép trả dữ liệu: quyền hiện hành vẫn phải được kiểm riêng.

## 2. Hồ sơ metric phải cho phép đối chiếu từng case

Một portfolio ghi accuracy 90% nhưng không kèm outputs theo ID thì người review không thể tính lại. File screenshot đẹp không thay cho predictions. Bài dùng cases/outputs, runner/oracle marker và cost ledger giả để kiểm **tính đầy đủ, hash và ID**, rồi tính accuracy từ hai case đã khớp. Việc có runner marker không chứng minh chạy được toàn bộ pipeline: đó vẫn là một tiêu chí kiểm riêng trong project thật.

Thiếu outputs phải trả “thiếu”, không đoán. Có outputs của case khác phải báo mismatch, không lấy giao hai tập để giảm mẫu số. Payload bị đổi nhưng manifest hash chưa đổi cũng phải bị từ chối. Khi chưa có usage/cost đầy đủ, báo phần chưa biết thay vì thay `null` bằng 0.

## 3. Correlation không cần giữ nguyên prompt hay credential

Regex che chuỗi `secret=` có thể bỏ sót token trong URL, JSON lồng, header hoặc dạng mã hóa. Fixture chỉ phát những trường cần thiết và giá trị đã kiểm: run ID do server sinh, stage thuộc enum, duration trong khoảng và error code thuộc enum. Không giữ tên người dùng, nguyên câu hỏi, context, endpoint tùy ý hoặc thông báo lỗi provider.

Run ID ngẫu nhiên cho phép nối hai event của cùng lần chạy. Nó không được sinh từ email hay mã khách hàng; hash một định danh dễ đoán chưa phải ẩn danh. Allowlist trường cũng chưa đủ nếu trường `stage` vẫn nhận mọi chuỗi do model gửi.

## Ví dụ chạy được

```python
# kernel-completion-example
import hashlib
import json
import uuid

question = "Explain this note"
context_a = {"source": "nA", "body": "A-private-fixture"}
shared_cache = {question: context_a}
allowed_b = {"nB"}
hit = shared_cache[question]
boundary = "cache-hit-cross-audience" if hit["source"] not in allowed_b else "allowed"
assert boundary == "cache-hit-cross-audience"
scoped_cache = {("A", 4, (("nA", 2),), question): context_a}
assert scoped_cache.get(("B", 4, (("nB", 1),), question)) is None
read_keys = [("A", 4, (("nA", 2),), question),
             ("B", 4, (("nB", 1),), question),
             ("A", 5, (("nA", 2),), question),
             ("A", 4, (("nA", 3),), question),
             ("A", 4, (("nA", 2),), question)]
hit_bitmap = [key in scoped_cache for key in read_keys]
assert hit_bitmap == [True, False, False, False, True]

files = {"cases.json": b'{"e1":0,"e2":0}',
         "runner.txt": b'fixture runner marker; operational replay checked separately',
         "oracle.txt": b'compare predicted integer with case gold',
         "cost.json": b'{"known_units":1,"unknown_attempts":0}'}
required = {"cases.json", "outputs.json", "runner.txt", "oracle.txt", "cost.json"}
def pack_check(payloads, hashes):
    missing = sorted(required - payloads.keys())
    if missing:
        return "missing:" + ",".join(missing)
    if any(hashes.get(name) != hashlib.sha256(payloads[name]).hexdigest() for name in required):
        return "hash-mismatch"
    gold = json.loads(payloads["cases.json"])
    outputs = json.loads(payloads["outputs.json"])
    if set(gold) != set(outputs):
        return "case-id-mismatch"
    return sum(outputs[k] == gold[k] for k in gold) / len(gold)
hashes = {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}
missing = pack_check(files, hashes)
assert missing == "missing:outputs.json"
files["outputs.json"] = b'{"e1":0,"e2":1}'
hashes["outputs.json"] = hashlib.sha256(files["outputs.json"]).hexdigest()
assert pack_check(files, hashes) == .5
tampered = {**files, "outputs.json": b'{"e1":0,"e2":0}'}
assert pack_check(tampered, hashes) == "hash-mismatch"

trusted_run_id = str(uuid.uuid4())
def safe_event(event, run_id):
    uuid.UUID(run_id)  # The caller uses the server-generated ID, not user content.
    duration = event.get("duration_ms")
    return {"run_id": run_id,
            "stage": event.get("stage") if event.get("stage") in {"retrieval", "answer"} else "unknown",
            "duration_ms": duration if type(duration) is int and 0 <= duration <= 60000 else None,
            "error_code": event.get("error_code") if event.get("error_code") in {"none", "timeout", "denied"} else "other"}
canary = "FAKE-SECRET-DO-NOT-LOG"
events = [safe_event({"stage": "retrieval", "duration_ms": 12, "error_code": "none",
                      "headers": {"Authorization": canary}, "prompt": "private fixture"}, trusted_run_id),
          safe_event({"stage": canary, "duration_ms": 15, "error_code": canary,
                      "endpoint": "https://invalid.example/?key=" + canary}, trusted_run_id)]
assert events[0]["run_id"] == events[1]["run_id"]
assert canary not in json.dumps(events) and "private fixture" not in json.dumps(events)
assert events[1]["stage"] == "unknown" and events[1]["error_code"] == "other"
RESULTS = {"O13": {"boundary": boundary, "hit_bitmap": hit_bitmap}, "O17": {"missing": missing, "verified_accuracy": .5},
           "O39": {"correlates": True, "canary_absent": True}}
```

## Bài nộp và giới hạn

Thêm một trường lỗi lồng và một token mã hóa: kết quả vẫn không được chứa chúng vì cả trường bị loại, không phải vì regex nhận ra mọi biến thể. Thêm outputs e9 nhưng thiếu e2 và cập nhật hash đúng: phải nhận `case-id-mismatch`. Viết trace A retrieval hợp lệ → cache sai audience → B nhận dữ liệu, đánh dấu điểm cần kiểm trước khi đưa context vào model.

Đạt khi ba oracle đúng và report ghi rõ phạm vi hash/ID so với kiểm replay vận hành. Dành thêm khoảng 60 phút dựng hồ sơ và một bài mutation ngoài phiên hướng dẫn. Không dùng whitelist này thay kiểm quyền, không dùng fixture hai case làm metric chất lượng thật, và không coi thiếu log payload là hệ thống tự hết PII ở các kho khác.

## Khi nào không nên dùng

Không chia sẻ cache cá nhân chỉ vì câu hỏi giống nhau. Không log raw data để “debug trước, xóa sau”. Không khẳng định tái lập dự án chỉ từ sự tồn tại tên file; phải kiểm nội dung, version, môi trường và chạy lại theo phạm vi đã công bố.
