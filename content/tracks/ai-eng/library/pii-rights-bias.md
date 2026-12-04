---
title: PII, quyền sử dụng và bias trong ứng dụng AI
summary: Kiểm mục đích dùng dữ liệu, lỗi theo nhóm và cổng phục vụ sau restore bằng các fixture Python giả.
category: Khái niệm
level: intermediate
minutes: 30
order: 40
concepts:
- ai/text-to-sql
- ai/prompt-injection
- ai/responsible-ai
tags:
- b4
---

# PII, quyền sử dụng và bias trong ứng dụng AI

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

## Khi nào KHÔNG nên dùng
Không dùng tập nhỏ để chứng nhận công bằng hoặc không có rủi ro riêng tư. Không thu thập thêm thuộc tính nhạy cảm chỉ để làm dashboard đẹp. Bắt đầu với [bảo vệ PII](/library/data-eng/privacy-and-pii-protection), mô tả giới hạn đã kiểm và chọn dữ liệu ít rủi ro nhất vẫn đủ cho mục tiêu học.
