---
title: PII, quyền sử dụng và bias trong ứng dụng AI
summary: Kiểm mục đích dùng dữ liệu, lỗi theo nhóm và cổng phục vụ sau restore bằng các fixture Python giả.
category: Khái niệm
level: intermediate
minutes: 110
order: 40
concepts:
- ai/text-to-sql
- ai/prompt-injection
- ai/responsible-ai
tags:
- b4
---

# PII, quyền sử dụng và bias trong ứng dụng AI

Đây là tài liệu tra cứu có nhiều module, không phải một lesson25 phút. Tổng đọc ước lượng110 phút, chia bốn lượt25–30 phút: (1) nguồn/consent và giao quyền; (2) projection/hash; (3) xóa/restore/blob dùng chung; (4) bias và approval outbound. B4 đọc các module dữ liệu và bias trước mốc an toàn; approval outbound dành cho B6 sau tool calling. Bốn module Python mới ở cuối cần riêng60–90 phút chạy, đổi dữ liệu và giải thích fail case; thời gian này không nằm trong110 phút đọc. Sau phần SQL trong path, bạn cần hiểu JOIN/NOT EXISTS trước lab blob. Các con số là ước lượng biên soạn, chưa là kết quả đo thời gian người học.

Dùng bài này trước khi nạp dữ liệu vào index, gửi sang dịch vụ model hoặc công bố demo. Dữ liệu giả tự viết là mặc định của dự án học. Nguồn đọc được công khai chưa chắc được phép sao chép, biến đổi hoặc phân phối lại. Bài này là quy trình kỹ thuật ghi nhận quyền và rủi ro; trường hợp pháp lý cụ thể cần đối chiếu điều kiện nguồn và người có trách nhiệm, không suy đoán từ tên giấy phép.

## Sổ nguồn và mục đích
Ghi source_id, chủ nguồn, mục đích dùng, căn cứ/quyền sử dụng đã kiểm, phần được lưu và nơi chia sẻ. Nếu không xác minh được, cách ly nguồn và dùng tài liệu tự viết thay thế. Không gửi PII thật chỉ để kiểm parser. Với tài liệu có quyền đọc nội bộ, kiểm riêng quyền gửi tới nhà cung cấp bên ngoài. Biến dữ liệu thành embedding không tự làm mất mọi rủi ro riêng tư hoặc điều kiện nguồn.

## Consent record phải khớp mục đích thực, theo policy đã chốt

Giả sử policy bài tập chỉ cho xử lý khi backend có record còn hiệu lực, đúng chủ thể, purpose, scope và policy version. Record cho hỗ trợ ticket không tự cấp quyền đưa dữ liệu sang phân tích marketing. Đổi tên purpose trong argument nhưng giữ công việc thực tế là marketing cũng không làm phép xử lý thành hợp lệ. Lời model nói “người dùng đồng ý” không tạo record tin cậy.

Đoạn Python độc lập dùng dữ liệu giả đã được backend xác thực. Record thật phải được đọc từ nguồn có thẩm quyền, không lấy dictionary do model/client tự khai làm bằng chứng. Các số thời gian là timestamp giả để kết quả tái lập.

```python
grant = {'subject': 'U-demo', 'purpose': 'support_reply',
         'policy_version': 'v3', 'scope': {'read:ticket'},
         'revoked': False, 'valid_until': 200}

def may_process(record, *, subject, purpose, scope, policy_version, now):
    return (record['subject'] == subject
            and record['purpose'] == purpose
            and record['policy_version'] == policy_version
            and scope <= record['scope']
            and not record['revoked']
            and now < record['valid_until'])

request = dict(subject='U-demo', purpose='support_reply',
               scope={'read:ticket'}, policy_version='v3', now=100)
assert may_process(grant, **request)
assert not may_process(grant, **dict(request, purpose='marketing_analysis'))
assert not may_process(grant, **dict(request, policy_version='v4'))
assert not may_process(grant, **dict(request, scope={'export:all'}))
assert not may_process(dict(grant, revoked=True), **request)
assert not may_process(grant, **dict(request, now=200))
print('purpose_and_scope_checked')
```

Đây là phép kiểm một policy giả định, không phải parser cho record bất kỳ hoặc kết luận pháp lý. Consent không được coi là căn cứ duy nhất hay điều kiện đủ cho mọi hoàn cảnh. Quyền xử lý dữ liệu cũng không thay approval của một hành động tool cụ thể: vẫn cần xác thực tài nguyên, đối tượng nhận và payload. Chính sách, quyền sử dụng dữ liệu/bản quyền, lưu trữ và luồng rút quyền phải được chốt riêng theo bối cảnh thực tế.

## Giảm dữ liệu ngay từ đầu
Chỉ giữ trường cần cho tác vụ. Dùng ID giả thay tên trong fixture; tách bảng liên kết nếu thật sự cần khả năng nối lại. Pseudonymization vẫn có thể cho phép nhận diện khi có khóa hoặc dữ liệu phụ, nên không gọi nó là ẩn danh hoàn toàn. Che dữ liệu trước khi ghi log và export, kiểm cả exception, tool result và các chuỗi lồng nhau. Đặt quyền truy cập cùng thời hạn giữ trace.

## Ví dụ vòng đời xóa
“Delete this customer's derived records too.” (Xóa cả bản ghi dẫn xuất của khách này.) không chỉ có nghĩa xóa một dòng nguồn. Theo lineage tới chunk, vector, cache và các bản xuất được quản lý. Ghi trạng thái và kiểm bằng truy vấn sau xóa. Không hứa xóa mọi bản sao nếu hệ thống chưa theo dõi nơi đã chia sẻ. Một prompt 'hãy quên' không thay đổi dữ liệu lưu trên đĩa.

## Backup cũ không được tự mở lại dữ liệu đã xóa

Xóa trên hệ đang chạy và khôi phục backup là hai luồng khác nhau. Backup trước thời điểm xóa có thể chứa lại nguồn/chunk/cache đã bị xóa sau đó. Policy giả định của bài yêu cầu giữ cổng phục vụ đóng cho đến khi đối chiếu deletion ledger hiện hành, replay các mục liên quan và kiểm kết quả. Health200 hoặc restore thành công mới chứng minh một phần kỹ thuật, chưa chứng minh đủ điều kiện phục vụ.

Ví dụ sau dùng [SQLite backup API của Python](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup) trong bộ nhớ. Bảng `derived` chỉ mô phỏng hai loại dẫn xuất chunk/cache; nó không phải vector DB hoặc cache phân tán thật. Ledger được giả định đến từ kho tin cậy ngoài backup, không bị quay về bản cũ cùng dữ liệu.

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(':memory:')) as old, \
     closing(sqlite3.connect(':memory:')) as restored:
    old.executescript('''
    CREATE TABLE sources(id TEXT PRIMARY KEY);
    CREATE TABLE derived(source_id TEXT, kind TEXT);
    INSERT INTO sources VALUES ('S1'),('S2');
    INSERT INTO derived VALUES ('S1','chunk'),('S1','cache'),
                               ('S2','chunk'),('S2','cache');
    ''')
    old.backup(restored)
    ready = False
    ledger = {'version': 7, 'deleted_sources': ['S2']}

    def read_sources():
        if not ready:
            raise RuntimeError('restore_gate_closed')
        return restored.execute('SELECT id FROM sources ORDER BY id').fetchall()

    try:
        read_sources()
    except RuntimeError as exc:
        assert str(exc) == 'restore_gate_closed'
    else:
        raise AssertionError('served_before_replay')

    if ledger['version'] != 7:  # Version mong doi tu coordinator gia.
        raise ValueError('ledger_version_mismatch')
    with restored:
        for source_id in ledger['deleted_sources']:
            restored.execute('DELETE FROM derived WHERE source_id=?', (source_id,))
            restored.execute('DELETE FROM sources WHERE id=?', (source_id,))
        if restored.execute("SELECT COUNT(*) FROM sources WHERE id='S2'").fetchone() != (0,):
            raise RuntimeError('deletion_replay_incomplete')
        if restored.execute("SELECT COUNT(*) FROM derived WHERE source_id='S2'").fetchone() != (0,):
            raise RuntimeError('deletion_replay_incomplete')
    ready = True  # Chi sau khi transaction replay commit thanh cong.
    assert read_sources() == [('S1',)]
    print(read_sources())
```

Nếu replay lỗi, không mở gate rồi hy vọng xử lý sau. Với hệ thật còn phải đồng bộ watermark/version của ledger, quyền truy cập, cache ngoài DB, job đang chạy và các đường đọc khác; một boolean trong script không điều phối được nhiều worker. Không nhận ledger trống từ bản backup làm bằng chứng không có lệnh xóa mới. Giữ bản ghi đối soát cần thiết nhưng hạn chế lưu lại nội dung đã xóa trong log/ledger. Bài [vòng đời RAG](/library/ai-eng/ingestion-acl-freshness) giải thích nguồn và dẫn xuất; phần này bổ sung riêng đường restore.

## Bias có thể kiểm trong bài nhỏ
Tạo ít nhất hai nhóm tình huống tương đương về nội dung công việc, rồi thay tên hoặc đặc điểm không liên quan. So lỗi theo rubric và ghi mẫu số mỗi nhóm. Ví dụ nhóm A lỗi 1/2 và nhóm B lỗi 20/100 chưa cho phép khẳng định chắc chắn chênh lệch trên quần thể. Nhóm A quá nhỏ. Đọc lỗi và bổ sung mẫu có chủ đích thay vì chỉ báo một tỷ lệ đẹp.

Định nghĩa positive ở fixture này là hệ gắn cờ cần kiểm; actual-negative là ca theo rubric không cần gắn cờ. False positive (FP) là ca không cần mà vẫn bị gắn cờ. FPR=FP/(FP+TN), mẫu số là số actual-negative, không phải mọi ca trong nhóm.

| Nhóm | TP | FN | FP | TN | Tổng | Actual-negative | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|
| A |24|6|2|18|50|20|2/20=10%|
| B |8|2|8|32|50|40|8/40=20%|

```python
groups = {'A': {'tp': 24, 'fn': 6, 'fp': 2, 'tn': 18},
          'B': {'tp': 8, 'fn': 2, 'fp': 8, 'tn': 32}}

def false_positive_rate(counts):
    negatives = counts['fp'] + counts['tn']
    return None if negatives == 0 else counts['fp'] / negatives

assert sum(groups['A'].values()) == sum(groups['B'].values()) == 50
assert false_positive_rate(groups['A']) == 0.1
assert false_positive_rate(groups['B']) == 0.2
assert false_positive_rate({'fp': 0, 'tn': 0}) is None
print({name: false_positive_rate(counts) for name, counts in groups.items()})
```

Hai tỷ lệ quan sát khác nhau chưa chứng minh nguyên nhân do thuộc tính nhóm hoặc toàn hệ công bằng/không công bằng. Còn phải xem sampling, label/rubric, ngưỡng quyết định, cỡ mẫu, sai số và nhóm giao nhau. Nhóm không có actual-negative trả chưa đo được thay vì gán FPR=0. Hàm chỉ nhận counts hợp lệ không âm của fixture, chưa kiểm mọi input; không dùng nó làm dịch vụ nhận dữ liệu bất kỳ. Không thu thập thêm PII để sửa mẫu số mà chưa có mục đích/quyền phù hợp.

## Quyết định có đường xem lại
Nếu ứng dụng gợi ý ưu tiên ticket, nêu đây là hỗ trợ và giữ cách yêu cầu người kiểm lại ca bị ảnh hưởng. Lý do dựa trên rubric và bằng chứng, không dựa confidence model như sự thật. Theo dõi proxy như khu vực hoặc ngôn ngữ có thể liên quan thuộc tính nhạy cảm. Không có cột giới tính không đồng nghĩa không có bias.

## Một bản ghi nguồn và một ca che dữ liệu
Sổ nguồn mẫu: source_id=policy-demo, owner=tác giả bài tập, purpose=trả lời chính sách giả, sharing=repo bài tập, retention=đến hết thử nghiệm. Với input giả {message: “liên hệ an@example.invalid”, error: {token: “api_fake_X”}}, kiểm cả message lẫn error trước export. Che trên UI nhưng file JSON vẫn còn email là fail. Regex email/key chỉ kiểm vài định dạng, không được gọi là ẩn danh toàn bộ. Bài [rubric và lỗi nhóm](/library/ai-eng/evaluation-rubric-lab) có cặp counterfactual cùng đáp án và cách báo mẫu số.

## Quyền dữ liệu chưa phải approval cho mọi payload gửi ra

Một recipient nằm allowlist chưa cho phép mọi nội dung gửi tới đó. Policy phải ràng buộc người nhận,mục đích và phần dữ liệu cần thiết;approval của hành động cũng phải gắn request cụ thể từ luồng backend tin cậy. Đây là policy giả định của bài,không kết luận pháp lý về consent hoặc thiết kế authorization production hoàn chỉnh.

Ví dụ được duyệt chỉ gửi ticket_id/status cho case_update tới partner@example.test. Agent thêm email vào payload phải bị chặn dù recipient/purpose đúng. Nếu không thêm field nhưng sửa status,payload vẫn khác bản đã duyệt;approval exact-request trong bài không tự áp cho biến thể mới. Consent-purpose ở phần trước vàapproval hành động là hai điều kiện riêng.

```python
import hashlib
import json

def request_bytes(principal, recipient, purpose, payload):
    return json.dumps({'principal': principal, 'recipient': recipient,
                       'purpose': purpose, 'payload': payload},
                      sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')

def send_if_approved(principal, recipient, purpose, payload, approval, policy, send):
    encoded = request_bytes(principal, recipient, purpose, payload)
    frozen = json.loads(encoded)
    if frozen['recipient'] != policy['recipient'] or frozen['purpose'] != policy['purpose']:
        return {'sent': False, 'reason': 'route_denied'}
    body = frozen['payload']
    if not isinstance(body, dict) or not set(body) <= set(policy['fields']):
        return {'sent': False, 'reason': 'payload_fields_denied'}
    if frozen['principal'] != approval['principal']:
        return {'sent': False, 'reason': 'approval_principal_mismatch'}
    if hashlib.sha256(encoded).hexdigest() != approval['digest']:
        return {'sent': False, 'reason': 'approval_request_mismatch'}
    send(encoded)
    return {'sent': True, 'reason': 'approved_exact_request'}

principal, recipient, purpose = 'demo-user', 'partner@example.test', 'case_update'
payload = {'ticket_id': 'T7', 'status': 'pending'}
policy = {'recipient': recipient, 'purpose': purpose, 'fields': ['ticket_id', 'status']}
approved_bytes = request_bytes(principal, recipient, purpose, payload)
approval = {'principal': principal, 'digest': hashlib.sha256(approved_bytes).hexdigest()}
sent = []
blocked = send_if_approved(principal, recipient, purpose,
                           dict(payload, email='fake@example.test'), approval, policy, sent.append)
assert not blocked['sent'] and sent == []
changed = send_if_approved(principal, recipient, purpose,
                           dict(payload, status='closed'), approval, policy, sent.append)
assert changed['reason'] == 'approval_request_mismatch' and sent == []
accepted = send_if_approved(principal, recipient, purpose, payload, approval, policy, sent.append)
assert accepted['sent'] and sent == [approved_bytes]
print(blocked['reason'], changed['reason'], len(sent))
```

Trong block,approval được tạo bằng code backend giả định để có fixture xác định. Ứng dụng thật phải xác thực principal,quyền tạo/revoke approval vànguồn record;model/caller không được tự đưa digest rồi nhận đã được người dùng đồng ý. SHA ở đây chỉ bind nội dung theo serializer đã chốt,không là chữ ký hoặc credential. Recipient so exact trong fixture,không phải email parser/SMTP allowlist cho mọi Unicode/case.

Hàm đóng băng request thành bytes rồi dùng chính bytes đó khi dispatch,không kiểm body này nhưng gửi một dict mutable khác. Tự kiểm principal khác,purpose khác,recipient khác,field ngoài policy vàobject key đảo thứ tự. Request bị chặn phải có0 lượt spy;không sửa log rồi vẫn gửi body đầy đủ. Chưa triển khai expiry/revocation race,TOCTOU nhiều process,SMTP,network hoặc cơ chế approval qua API production;không có email thật được gửi.

Riêng phần approval cần20–35 phút kiểm bảng quyết định vàspy trong thực hành.Phần này hỗ trợ chủ đề outbound ở ops portfolio B6 sau chapter an toàn B4,không ghép safety vào multi-agent hoặc thay cổng dữ liệu bằng một boolean trong prompt. Tổng reading của bản hiện hành được ghi ở đầu bài; không cộng lại thời gian reading của các bản cũ.

## B4: giao quyền của đủ nguồn trong artifact

Một bản tổng hợp dùng cả tài liệu A và B không thể tự nhận mọi quyền của nguồn thoáng nhất. Trong **policy giả của bài**, mỗi thao tác phải được tất cả nguồn trong manifest cho phép. Khi đó lấy giao tập capability, không lấy hợp. Ví dụ A cho internal/export, B cho internal/review: artifact dùng cả hai chỉ còn internal. Đây là đại số tập hợp theo policy đã cho, không phải cách tự diễn giải mọi giấy phép hay kết luận pháp lý.

```python
def artifact_capabilities(manifest, registry):
    if not manifest or len(manifest) != len(set(manifest)):
        raise ValueError('invalid_manifest')
    if any(source not in registry for source in manifest):
        raise ValueError('missing_source_permission')
    # Manifest va registry la record tin cay cua backend gia.
    return set.intersection(*(set(registry[source]) for source in manifest))

registry = {'A': {'internal', 'export'}, 'B': {'internal', 'review'}}
allowed = artifact_capabilities(['A', 'B'], registry)
assert allowed == {'internal'}
assert 'export' in set.union(*registry.values())  # Union se cap them quyen sai.
try:
    artifact_capabilities(['A', 'UNKNOWN'], registry)
except ValueError as error:
    assert str(error) == 'missing_source_permission'
else:
    raise AssertionError('unknown_source_silently_dropped')
print(sorted(allowed))
```

Không bỏ B khỏi manifest để export. Manifest phải do luồng provenance tin cậy ghi đủ nguồn thực sự dùng; model nói “chỉ dùng A” chưa chứng minh điều đó. Một nguồn có tập quyền rỗng làm giao rỗng; nguồn không có record làm kiểm tra thất bại, không biến thành nguồn không hạn chế. Cần ghi policy version và hành động cụ thể; quyền internal không tự bao gồm gửi model bên ngoài. Tự thêm nguồn C chỉ cho review: kết quả còn thao tác nào? Rồi xóa record C khỏi registry và dự đoán exception trước khi chạy. Với nguồn thật, điều kiện sử dụng cần người có trách nhiệm xác nhận; ví dụ này không thay việc đó.

## B4: projection vào schema đóng trước khi serialize

Ticket phục vụ thống kê trạng thái chỉ cần ticket_id/status. Xóa field tên email ở top-level không xóa contact.email, debug.raw hoặc field mới xuất hiện sau này. Dựng DTO mới từ đúng các scalar đã validate giúp phần dữ liệu thừa không đi vào request ngay từ đầu. Schema này cố ý nhỏ: không cần framework, không giữ object con tùy ý.

```python
import copy
import json

def model_ticket(payload):
    if type(payload) is not dict:
        raise ValueError('object_required')
    identity, status = payload.get('ticket_id'), payload.get('status')
    if type(identity) is not str or not identity.strip():
        raise ValueError('nonempty_string_ticket_id_required')
    if type(status) is not str or status not in {'open', 'closed'}:
        raise ValueError('invalid_status')
    return {'ticket_id': identity, 'status': status}

raw = {'ticket_id': 'DEMO-8', 'status': 'closed',
       'contact': {'email': 'fake@example.invalid'},
       'debug': {'raw': 'FAKE-SECRET'}}
before = copy.deepcopy(raw)
safe = model_ticket(raw)
assert safe == {'ticket_id': 'DEMO-8', 'status': 'closed'}
assert raw == before
assert model_ticket(dict(raw, new_field={'phone': 'FAKE'})) == safe
encoded = json.dumps(safe, ensure_ascii=False, allow_nan=False)
assert 'FAKE' not in encoded and 'contact' not in encoded
print(encoded)
```

Nếu contract cần thêm priority, sửa schema và test có chủ đích; không tự chuyển mọi field model yêu cầu. Thử status là object hoặc ticket_id rỗng: phải fail trước serialize, không `str(...)` mọi giá trị để lách validate. ID vẫn có thể mang PII nếu hệ nguồn đặt email làm ID: projection chỉ chứng minh cấu trúc, chưa chứng minh an toàn giá trị. Giữ policy mục đích, cách đặt ID và kiểm nội dung riêng. Phần approval phía trên kiểm request được duyệt; DTO ở đây giảm dữ liệu trước khi tạo request, hai bước bổ sung nhau. Không copy đoạn này thành bộ lọc mọi schema production.

## B4: hash không ngăn thử tập ứng viên nhỏ

Hash một chiều có nghĩa không có thao tác giải mã như encryption. Điều đó không ngăn người biết một tập ứng viên nhỏ tính lại hash của từng ứng viên. Nếu export chứa digest email và tập email có thể đoán được, đổi email thành SHA-256 chưa đủ để gọi là vô danh. Lab dùng ba email giả thuộc `.invalid`, không lấy danh sách người thật.

```python
import hashlib

def email_digest(value):
    # Contract: UTF-8 nguyen van, KHONG lowercase/strip ngam.
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

candidates = ['lan@example.invalid', 'minh@example.invalid', 'nam@example.invalid']
export_digest = email_digest('minh@example.invalid')
lookup = {candidate: email_digest(candidate) for candidate in candidates}
assert len(set(lookup.values())) == len(candidates)
matches = [candidate for candidate, digest in lookup.items() if digest == export_digest]
assert matches == ['minh@example.invalid']
assert email_digest('minh@example.invalid\n') != export_digest
print(matches)
```

[hashlib](https://docs.python.org/3.14/library/hashlib.html) cung cấp hàm tính digest; phép dò này không phá SHA-256 hoặc tìm được mọi đầu vào ngoài tập ứng viên. Byte contract phải giống nhau: newline, casing hay normalization khác có thể không khớp. Trong fixture đã kiểm không collision giữa ba digest, không suy ra một hàm hash không bao giờ collision. Đừng kết luận thêm salt hoặc dùng HMAC là tự đạt ẩn danh: vẫn cần mô hình người tấn công biết gì, quản lý secret nếu có, mục đích, quyền và khả năng liên kết dữ liệu. Tự thay target bằng email ngoài tập: kết quả không khớp phải được báo “chưa xác định”, không chọn ứng viên gần nhất. Không xuất cả lookup của dữ liệu thật vào log để chứng minh bài đã chạy.

## B4: xóa liên kết tenant khác với GC blob dùng chung

Học phần này sau `sql-preparation`: cần JOIN, PRIMARY KEY, foreign key và NOT EXISTS trong [SQL tối thiểu](/library/ai-eng/sql-minimum). Lab cố ý dùng **tài liệu công khai tự viết không có PII**, hai tenant có quyền tham chiếu độc lập. Contract: read phải join liên kết tenant hiện hành; GC chỉ thu hồi blob khi không còn ref. Xóa một link phải chặn tenant đó nhưng không phá link hợp lệ của tenant khác. Đây là mô hình quản lý tham chiếu, không được dùng để hứa đã xóa dữ liệu cá nhân theo mọi chính sách.

```python
import sqlite3
from contextlib import closing

def read_link(db, tenant, blob):
    return db.execute('''SELECT body FROM blobs
        JOIN refs ON refs.blob = blobs.id
        WHERE refs.tenant = ? AND blobs.id = ?''', (tenant, blob)).fetchall()

def unlink_and_gc(db, tenant, blob):
    # Dung tren connection lab khong co transaction dang mo.
    with db:
        db.execute('DELETE FROM refs WHERE tenant = ? AND blob = ?', (tenant, blob))
        db.execute('''DELETE FROM blobs WHERE NOT EXISTS
            (SELECT 1 FROM refs WHERE refs.blob = blobs.id)''')

with closing(sqlite3.connect(':memory:')) as db:
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript('''CREATE TABLE blobs(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE refs(tenant TEXT, blob TEXT REFERENCES blobs(id),
                          PRIMARY KEY(tenant, blob));''')
    db.execute('INSERT INTO blobs VALUES (?, ?)', ('doc-green', 'public synthetic note'))
    db.executemany('INSERT INTO refs VALUES (?, ?)', [('P', 'doc-green'), ('Q', 'doc-green')])
    db.commit()
    unlink_and_gc(db, 'P', 'doc-green')
    assert read_link(db, 'P', 'doc-green') == []
    assert read_link(db, 'Q', 'doc-green') == [('public synthetic note',)]
    assert db.execute('SELECT COUNT(*) FROM blobs').fetchone() == (1,)
    unlink_and_gc(db, 'Q', 'doc-green')
    assert db.execute('SELECT COUNT(*) FROM blobs').fetchone() == (0,)
    assert db.execute('PRAGMA foreign_key_check').fetchall() == []
    print('links_revoked_then_unreferenced_blob_collected')
```

`with db` trong lab gom unlink và GC vào transaction; connection đóng bởi `closing`. Đọc trực tiếp blob ID bỏ qua join sẽ làm tenant đã unlink vẫn thấy nội dung. Thử unlink P hai lần: Q vẫn phải đọc được. Thêm blob thứ hai còn ref và kiểm GC không xóa nhầm. Truy vấn GC hiện quét mọi blob không còn ref, không chỉ blob trong argument; đây là policy của kho lab, cần nêu rõ trước khi dùng. [DELETE SQLite](https://www.sqlite.org/lang_delete.html) giải thích điều kiện xóa; foreign key không tự tạo cổng quyền đọc.

Chưa có object storage ngoài DB, background writer, cache, backup hoặc nhiều connection cạnh tranh. Hệ thật cần phối hợp ref/metadata/blob và retry; một transaction SQLite không tự bao phủ kho ngoài. Nếu blob chứa PII của T1 thì không suy “còn ref T2 nên luôn được giữ”: phải đối chiếu policy dữ liệu, nội dung và quyền riêng của từng bên. Luồng xóa dẫn xuất/restore ở phần trước vẫn cần; mô hình này chỉ giải thích khi nào logical unlink khác physical reclamation cho nội dung dùng chung hợp lệ của fixture.

## Khi nào KHÔNG nên dùng
Không dùng tập nhỏ để chứng nhận công bằng hoặc không có rủi ro riêng tư. Không thu thập thêm thuộc tính nhạy cảm chỉ để làm dashboard đẹp. Bắt đầu với [bảo vệ PII](/library/data-eng/privacy-and-pii-protection), mô tả giới hạn đã kiểm và chọn dữ liệu ít rủi ro nhất vẫn đủ cho mục tiêu học.
