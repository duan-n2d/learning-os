---
title: Workflow, agent và phục hồi tác vụ
summary: Dùng workflow xác định khi các bước và nhánh nghiệp vụ đã biết. Agent chỉ đáng thêm khi cần chọn hành động
  linh hoạt mà workflow đơn giản không đáp ứng đủ. So trên cùng tập tác vụ, không dựa vào việc hệ nhiều vai trông
  thông minh hơn. Một hệ agent đạt thêm một phần trăm chất lượng nhưng tốn tám lần chi phí và vượt độ trễ yêu cầu
  có thể là lựa chọn kém cho ứng dụng hiện tại.
category: Chiến lược
level: advanced
minutes: 65
order: 50
concepts:
- ai/agents
- ai/mcp
- ai/tool-calling
tags:
- b5
---

# Workflow, agent và phục hồi tác vụ

Chia ba lượt khoảng20–25 phút: state/retry; ledger và payload conflict; ownership epoch/fencing. Dành riêng45–75 phút thực hành thay payload, tiêm lỗi và ghi timeline commit. Hai block SQLite độc lập, không kết nối DB ứng dụng hoặc gọi dịch vụ ngoài. Các ví dụ không làm toàn bài nằm gọn trong một lesson25 phút.

Dùng workflow xác định khi các bước và nhánh nghiệp vụ đã biết. Agent chỉ đáng thêm khi cần chọn hành động linh hoạt mà workflow đơn giản không đáp ứng đủ. So trên cùng tập tác vụ, không dựa vào việc hệ nhiều vai trông thông minh hơn. Một hệ agent đạt thêm một phần trăm chất lượng nhưng tốn tám lần chi phí và vượt độ trễ yêu cầu có thể là lựa chọn kém cho ứng dụng hiện tại.

## State không chỉ là lịch sử chat
Lưu task_id, bước đã hoàn thành, kết quả tool, trạng thái cuối và version schema ngoài context. Context có thể bị cắt hoặc tóm tắt. Một câu model nói 'đã lưu file' không chứng minh file tồn tại; trạng thái done chỉ được ghi sau khi đầu ra đã được xác nhận theo hợp đồng. Không dùng memory làm nơi cấp quyền: session và policy backend phải được kiểm lại mỗi call.

## Retry và khoảng không chắc chắn
Giả sử tool gửi một tác vụ có side effect, trả thành công rồi tiến trình crash trước khi lưu checkpoint. Khi phục hồi, không biết call đã xảy ra nếu chỉ nhìn state cũ. Cần idempotency hoặc reconciliation để kiểm và tránh gửi lại bằng khóa mới. “Resume without repeating the action.” (Tiếp tục mà không lặp hành động.) là invariant phải thử bằng fixture crash ở nhiều vị trí, không chỉ happy path.

## Ngân sách toàn tác vụ
Bài B5 giới hạn tối đa sáu attempt tool, tính cả retry, lỗi và call song song. Một batch mười call không được đếm thành một. Nếu có agent con, ngân sách phải chia sẻ và backend từ chối vượt giới hạn. Deadline tổng cũng cần độc lập với timeout mỗi call. Khi hết ngân sách, trả trạng thái chưa hoàn thành có lý do, không tự điền output kỳ vọng để tính thành công.

## Kiểm hợp đồng và MCP
Schema mô tả tool chưa thay validation runtime. Server cần kiểm input, quyền, số dòng và kích thước phản hồi. Tách lỗi giao thức, lỗi thực thi và kết quả nghiệp vụ như không tìm thấy đơn. Trong bài MCP, dùng phiên bản tài liệu đã xác minh và chạy contract test client/server; không đóng cứng một tên endpoint hoặc version từ trí nhớ. Framework chỉ là phương án tham khảo, không cần để hiểu vòng lặp.

## Thực hành so sánh
Bọc RAG và SQL B4 thành tool chỉ đọc. Chạy workflow trước, rồi agent trên 20 tác vụ giữ riêng. Lưu đúng/sai đầu cuối, số call, latency, lỗi quyền và trạng thái kết thúc. Chạy thêm năm ca lỗi: timeout, tool bị cấm, input sai, crash sau lưu kết quả và hết budget; kiểm thêm rate limit/result quá lớn ngoài bộ năm ca chuẩn. Đọc ca agent kém workflow để quyết định route riêng thay dùng agent cho mọi câu.

## Timeline để tự kiểm phục hồi
Ghi intent c1, chạy tool, lưu result c1 rồi mới ghi completed. Thử crash ở từng ranh giới và ghi số execution trước/sau resume. Nếu result đã bền, dùng lại kết quả; nếu chỉ biết intent, phải đối soát ở đích hoặc dùng idempotency được hỗ trợ. [Vòng tool Python](/library/ai-eng/tool-loop-worked-example) tách finished khỏi success nghiệp vụ và minh họa budget. State có version và task_id; không đọc state của task khác hoặc thay args mà vẫn nhận cache của call_id cũ.

## Cùng key nhưng payload khác không còn là retry cùng thao tác

Chốt contract của server giả định: ledger định danh operation bằng cặp tenant/key; replay chỉ khi **canonical payload cùng khớp**. Tenant lấy từ session tin cậy, không nhận giá trị do model tự cấp. Nếu payload khác mà key cũ, trả conflict; không trả kết quả cũ như thể thao tác mới đã được thực hiện. Quy tắc này là contract của bài, không tự áp cho mọi API idempotency.

Ví dụ payload có đúng sku:string và qty:integer dương. Canonicalization sort object key, giữ giá trị/type theo schema; đổi thứ tự key không đổi ý nghĩa, đổi qty thì khác. Không coi JSON-RPC id, tool call_id hoặc tên tác vụ là idempotency key đã được dịch vụ đích cưỡng chế.

```python
from contextlib import closing
import json
import sqlite3

def canonical_payload(payload):
    if not isinstance(payload, dict) or set(payload) != {'sku', 'qty'}:
        raise ValueError('invalid_payload_fields')
    if not isinstance(payload['sku'], str) or type(payload['qty']) is not int or payload['qty'] < 1:
        raise ValueError('invalid_payload_types')
    return json.dumps(payload, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False)

def new_store():
    db = sqlite3.connect(':memory:', isolation_level=None)
    db.executescript('CREATE TABLE effects(id INTEGER PRIMARY KEY,tenant TEXT,payload TEXT);'
                     'CREATE TABLE ledger(tenant TEXT,key TEXT,payload TEXT,result TEXT,PRIMARY KEY(tenant,key));')
    return db

def execute_once(db, tenant, key, payload, fail_after_effect=False):
    encoded = canonical_payload(payload)
    db.execute('BEGIN IMMEDIATE')
    try:
        previous = db.execute('SELECT payload,result FROM ledger WHERE tenant=? AND key=?',
                              (tenant, key)).fetchone()
        if previous:
            db.execute('COMMIT')
            return {'status': 'replayed' if previous[0] == encoded else 'conflict',
                    'result': previous[1] if previous[0] == encoded else None}
        effect = db.execute('INSERT INTO effects(tenant,payload) VALUES(?,?)',
                            (tenant, encoded)).lastrowid
        if fail_after_effect:
            raise RuntimeError('synthetic_failure_before_ledger')
        result = 'R' + str(effect)
        db.execute('INSERT INTO ledger VALUES(?,?,?,?)', (tenant, key, encoded, result))
        db.execute('COMMIT')
        return {'status': 'created', 'result': result}
    except BaseException:
        db.execute('ROLLBACK')
        raise

with closing(new_store()) as db:
    first = execute_once(db, 'tenant-A', 'op-1', {'sku': 'B', 'qty': 2})
    retry = execute_once(db, 'tenant-A', 'op-1', {'qty': 2, 'sku': 'B'})
    changed = execute_once(db, 'tenant-A', 'op-1', {'sku': 'B', 'qty': 3})
    assert first == {'status': 'created', 'result': 'R1'}
    assert retry == {'status': 'replayed', 'result': 'R1'}
    assert changed == {'status': 'conflict', 'result': None}
    assert db.execute('SELECT COUNT(*) FROM effects').fetchone()[0] == 1
    print(first, retry, changed)
```

Effect và ledger ở **cùng DB transaction** nên có thể rollback cùng nhau. Tự tiêm `fail_after_effect=True` với key mới: sau exception, cả effect chưa commit và ledger của key đó phải không tồn tại; rồi retry key ấy mới tạo đúng một effect. Thử tenant khác dùng cùng key: đó là namespace khác, không đọc nhầm R1 của tenant-A. Trong ví dụ caller đã được xác thực và tenant/key là chuỗi tin cậy; chưa triển khai auth, token hoặc TTL.

Không coi sort key của JSON là chuẩn canonicalization liên ngôn ngữ cho chữ ký hoặc mọi kiểu số. Schema chốt type trước; bool không được nhận như integer qty. Payload ở ledger là dữ liệu giả; với dữ liệu thật cần chính sách lưu tối thiểu, quyền đọc và tránh log PII/secret. Đặc biệt, một thao tác HTTP ngoài hệ không nằm trong SQLite transaction này: crash sau dịch vụ đã ghi nhưng trước ledger vẫn cần idempotency tại đích hoặc reconciliation theo [transaction SQLite](https://www.sqlite.org/lang_transaction.html), không nhận ví dụ local chứng minh exactly-once phân tán.

## Owner mới chưa ghi vẫn phải chặn worker cũ

Một worker giữ lease không có nghĩa nó tự dừng khi owner đổi. Bài giả định authority đáng tin cấp epoch tăng dần; nơi nhận write phải kiểm token bằng **epoch hiện hành** trong cùng transaction với write. Token chỉ là dấu phiên ownership của fixture, không thay credential hoặc quyền lấy lease. Không cho model tự chọn epoch rồi nhận đó là quyền.

Ví dụ W1 giữ11. W2 nhận quyền mới, commit lease12 nhưng chưa ghi row task nên last_fence vẫn11. Guard chỉ so `incoming >= last_fence` sẽ cho W1/11 qua ở khoảng này. Guard đối chiếu lease hiện hành12 phải chặn W1 ngay, không đợi W2 ghi trước.

```python
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile

def fenced_write(db, token, value):
    if type(token) is not int or token < 1:
        raise ValueError('positive_integer_token_required')
    db.execute('BEGIN IMMEDIATE')
    try:
        changed = db.execute(
            'UPDATE task SET value=?,last_fence=? WHERE id=1 '
            'AND ?=(SELECT epoch FROM lease WHERE id=1)',
            (value, token, token)).rowcount
        db.execute('COMMIT')
        return changed == 1
    except BaseException:
        db.execute('ROLLBACK')
        raise

with tempfile.TemporaryDirectory(prefix='learning-fence-') as folder:
    directory = Path(folder).resolve()
    assert directory.parent == Path(tempfile.gettempdir()).resolve()
    assert directory.name.startswith('learning-fence-')
    path = directory / 'fixture.sqlite'
    with closing(sqlite3.connect(path, isolation_level=None)) as old, \
         closing(sqlite3.connect(path, isolation_level=None)) as owner:
        old.executescript('CREATE TABLE lease(id INTEGER PRIMARY KEY,epoch INTEGER);'
                          'CREATE TABLE task(id INTEGER PRIMARY KEY,value TEXT,last_fence INTEGER);'
                          "INSERT INTO lease VALUES(1,11);INSERT INTO task VALUES(1,'initial',11);")
        owner.execute('BEGIN IMMEDIATE')
        owner.execute('UPDATE lease SET epoch=12 WHERE id=1')
        owner.execute('COMMIT')
        assert old.execute('SELECT last_fence FROM task').fetchone()[0] == 11
        assert not fenced_write(old, 11, 'stale-W1')
        assert old.execute('SELECT value FROM task').fetchone()[0] == 'initial'
        assert fenced_write(owner, 12, 'current-W2')
        assert not fenced_write(old, 13, 'guessed-future')
        assert old.execute('SELECT value,last_fence FROM task').fetchone() == ('current-W2', 12)
        print('stale rejected before new owner wrote')
```

Đây là hai connection SQLite riêng, interleave có commit rõ, không phải hai DB phân tán hoặc kiểm mọi cuộc đua multithread. Guard nằm ở đích nhận write; chỉ kiểm epoch ở coordinator rồi gửi lệnh không ràng buộc tới một nơi khác vẫn có khoảng race. Điều kiện [SQLite UPDATE](https://www.sqlite.org/lang_update.html) bằng epoch hiện hành cũng chặn token tự đoán lớn hơn, thay vì nhận mọi số càng lớn càng tốt.

Tự kiểm: sau lease13 được commit nhưng trước write mới, token12 cũng phải bị chặn; xác nhận value trước còn nguyên. Khi epoch đúng, write lặp vẫn có thể xảy ra: fencing không tự khử lặp operation, cần ledger/idempotency tương ứng. Không tuyên bố đã có distributed lock, clock synchronization, xử lý network partition hay cơ chế lease expiry thật. Thư mục/file bài tập chỉ do block tạo và được dọn sau đóng cả hai connection; không chạy SQL trên DB công việc.

## Khi nào KHÔNG nên dùng
Không cần multi-agent chỉ để chia một chuỗi ba bước cố định. Không dùng handoff để bỏ qua việc mô tả state và quyền. Giữ [MCP và agent](/library/ai-eng/mcp-and-agents-cheatsheet) như bài tham khảo thuật ngữ; an toàn bắt buộc được học riêng ở [ranh giới thực thi](/library/ai-eng/injection-boundaries).
