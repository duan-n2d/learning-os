---
title: Ingest, quyền và độ mới của RAG
summary: Quản lý phiên bản, quyền, xóa dữ liệu và vị trí citation để RAG không dùng nguồn cũ hoặc trích sai đoạn.
category: Khái niệm
level: intermediate
minutes: 40
order: 30
concepts:
- ai/rag
- ai/vector-search
tags:
- b3
---

# Ingest, quyền và độ mới của RAG

Dùng bài này khi RAG cần phản ánh tài liệu thay đổi và chỉ phục vụ nguồn người dùng được phép đọc. Một demo tĩnh có thể trả lời đúng dù ingest chưa có thiết kế vòng đời. Khi tài liệu được sửa, xóa hoặc đổi quyền, index và cache cũ có thể tiếp tục phục vụ thông tin sai. Cần quản lý các dữ liệu dẫn xuất với cùng mức nghiêm túc như nguồn gốc.

## Định danh và manifest
Mỗi nguồn có source_id ổn định, version nội dung, content hash và quyền lấy từ hệ thống tin cậy. Chunk có ID gắn phiên bản và vị trí phù hợp cách chia. Manifest liệt kê nguồn nào nạp thành công, bị cách ly hoặc đã xóa. Không hash chỉ tên file vì nội dung có thể đổi mà tên giữ nguyên. Không tạo ID ngẫu nhiên mỗi lần nạp nếu muốn đối soát và khử trùng ổn định.

## Citation cần đơn vị offset và đúng phiên bản văn bản

Một citation có `source_id` nhưng thiếu version và vị trí chưa đủ để đối chiếu khẳng định. Với span nửa mở `[start,end)`, lấy vị trí start và dừng trước end. Phải ghi đơn vị: byte UTF-8, Unicode code point hay đơn vị khác. Trong Python 3, index của `str` theo code point; index của `bytes` theo byte. Code point cũng chưa chắc bằng một ký tự người dùng nhìn thấy: chữ có dấu tổ hợp hoặc emoji có thể gồm nhiều code point.

Ví dụ nguồn “Mã A12” có chữ ã dựng sẵn thành một code point. Vị trí Python là M=0, ã=1, dấu cách=2, A=3, 1=4, 2=5. Citation `[3,6)` theo code point trỏ A12; cắt byte UTF-8 bằng đúng hai số ấy lại ra đoạn khác. Lưu thành `citation_offsets.py` rồi chạy độc lập bằng Python thuần:

```python
import hashlib
import unicodedata

source_v1 = 'Mã A12'
assert unicodedata.is_normalized('NFC', source_v1)
assert len(source_v1) == 6
assert len(source_v1.encode('utf-8')) == 7
assert source_v1[3:6] == 'A12'
assert source_v1.encode('utf-8')[3:6].decode('utf-8') == ' A1'

citation = {'source_id': 'code-list', 'version': 'v1',
            'offset_unit': 'unicode_code_point', 'start': 3, 'end': 6,
            'content_sha256': hashlib.sha256(source_v1.encode('utf-8')).hexdigest()}

def extract_span(text, source_id, version, ref):
    if source_id != ref['source_id'] or version != ref['version']:
        raise ValueError('source_version_mismatch')
    if ref['offset_unit'] != 'unicode_code_point':
        raise ValueError('offset_unit_mismatch')
    if hashlib.sha256(text.encode('utf-8')).hexdigest() != ref['content_sha256']:
        raise ValueError('content_mismatch')
    start, end = ref['start'], ref['end']
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text):
        raise ValueError('invalid_span')
    return text[start:end]

assert extract_span(source_v1, 'code-list', 'v1', citation) == 'A12'
source_nfd = unicodedata.normalize('NFD', source_v1)
assert len(source_nfd) == 7
assert source_nfd[3:6] == ' A1'  # Cung chu nhin thay, khac vi tri code point.
assert unicodedata.normalize('NFC', source_nfd) == source_v1
print(extract_span(source_v1, 'code-list', 'v1', citation))
```

Nếu ingest chuẩn hóa text, chốt chuẩn hóa trước khi tạo chunk/span/hash. Giữ phiên bản văn bản đã chuẩn hóa hoặc mapping về nguồn gốc nếu cần highlight bản gốc. Không chuẩn hóa sau khi tạo span rồi dùng lại offset cũ. Đổi nội dung hoặc normalization có thể làm vị trí lệch dù tên nguồn vẫn vậy. Đối chiếu [Python str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str) và [Unicode normalization](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize).

Hash giúp phát hiện nội dung khác với bản ghi, không chứng minh nguồn đáng tin hoặc có quyền đọc. Manifest và reference phải đến từ backend tin cậy; client/model không được tự khai hash/quyền để vượt kiểm. Hàm nhỏ này cũng chưa kiểm source có hỗ trợ khẳng định hay không; đó là phép chấm citation/generation riêng. Nếu frontend có quy ước index khác, chuyển đổi rõ tại ranh giới thay vì đổi nhãn đơn vị trên cùng hai số.

Tự kiểm: truyền bản NFD vào reference v1 phải lỗi `content_mismatch`; truyền version v2 phải lỗi `source_version_mismatch`. Đổi đơn vị sang byte, dùng start âm, end vượt chiều dài hoặc start boolean phải bị từ chối. Không cắt một phần byte giữa ký tự nhiều byte rồi bỏ qua lỗi decode để “cứu” citation. Các ca này kiểm integrity/vị trí, chưa kiểm thu hồi ACL hoặc chất lượng câu trả lời.

## Quyền không đến từ văn bản
Một tài liệu ghi chữ public trong body không được tự nâng quyền. Backend xây bộ lọc theo danh tính và chính sách, áp cho mọi đường tìm kiếm và cache. Thử cùng một câu hỏi với hai tenant, rồi thu hồi quyền để kiểm kết quả cũ không còn được phục vụ. Cache key chỉ có câu hỏi là thiếu nếu câu trả lời phụ thuộc người dùng. Tool và log cũng phải giữ cùng phạm vi quyền.

## Cập nhật và xóa
Thay một tài liệu từ version 1 sang 2, nạp chunk mới và loại bản cũ theo quy tắc đã định. Khi đổi model embedding, query và document phải thuộc không gian tương thích theo hợp đồng model; hai encoder/nhánh có thể khác nhau nhưng được thiết kế đi cùng. Không trộn vector tùy ý chỉ vì cùng số chiều. Với xóa nguồn, lan truyền tombstone tới index, cache và nơi dẫn xuất cần quản lý. Kiểm bằng truy vấn sau cập nhật, không chỉ nhìn thư mục nguồn đã mất file.

## Complete-through theo manifest partition, không theo event lớn nhất

Ở phần kiểm chứng B6, giả sử job ingest được chia partition và backend tin cậy cấp **complete-through**: mọi thay đổi có timestamp không vượt mốc của partition đã được xử lý theo contract này. Đây là giả định mạnh của fixture, không mặc định mọi watermark streaming có cùng nghĩa. Event timestamp lớn nhất đã nhìn thấy chỉ nói đã thấy một event, không chứng minh các event trước nó ở mọi partition đã hoàn tất.

Manifest có shard-left/shard-right. Hai marker đã xác nhận là120 và95 trên cùng timeline; mốc chung lớn nhất có thể bảo đảm là95. Nếu shard-right thiếu marker, không thể tự nhận120 từ shard-left. SQL MIN bỏ NULL nên phải kiểm coverage/ID theo manifest trước aggregate, không chỉ đếm có hai hàng bất kỳ.

```python
from contextlib import closing
import sqlite3

def complete_through(db, manifest):
    if not manifest or len(manifest) != len(set(manifest)):
        raise ValueError('nonempty_unique_partition_manifest_required')
    rows = dict(db.execute('SELECT partition_id,complete FROM marks').fetchall())
    if set(rows) != set(manifest) or any(value is None for value in rows.values()):
        return None
    if any(type(value) is not int or value < 0 for value in rows.values()):
        raise ValueError('nonnegative_integer_marker_required')
    return db.execute('SELECT MIN(complete) FROM marks').fetchone()[0]

with closing(sqlite3.connect(':memory:')) as db:
    db.execute('CREATE TABLE marks(partition_id TEXT PRIMARY KEY,complete INTEGER)')
    db.executemany('INSERT INTO marks VALUES(?,?)',
                   [('shard-left', 120), ('shard-right', 95)])
    manifest = ['shard-left', 'shard-right']
    assert complete_through(db, manifest) == 95
    db.execute("UPDATE marks SET complete=NULL WHERE partition_id='shard-right'")
    assert db.execute('SELECT MIN(complete) FROM marks').fetchone()[0] == 120
    assert complete_through(db, manifest) is None
    print('one known marker is not complete coverage')
```

Manifest phải đến từ cấu hình/epoch job đáng tin, không cho một partition bị thiếu tự đổi thành partition khác để đủ count. Table fixture chỉ thuộc một job/epoch; marker cập nhật/cấu hình phải được đọc ở snapshot tương ứng. Nếu nguồn báo marker sai thì phép MIN không phát hiện được lời cam kết sai đó. Native ở đây chỉ kiểm cách gộp/unknown, chưa xác nhận pipeline ngoài hệ thực sự xử lý đầy đủ.

Tự kiểm: xóa shard-right rồi thêm shard-other với marker lớn hơn để vẫn có hai hàng; kết quả vẫn phải unknown. Marker0 là mốc được xác nhận nếu contract cho, khác NULL chưa xác nhận. Empty/duplicate manifest bị từ chối. Timestamp ở đây là integer cùng timeline giả định, không parser UTC/DST hoặc giao thức checkpoint phân tán.

Đọc [lab Spark watermark của data engineering](/library/data-eng/b4-spark-watermark-lab) để phân biệt policy event-time/late data thực tế với complete-through mạnh đã giả định ở đây; không sao chép Spark lab hoặc coi ví dụ SQLite chứng minh Spark conformance. Xem [SQLite aggregate](https://www.sqlite.org/lang_aggfunc.html) cho MIN/NULL. Reading toàn bài40 phút chia hai lượt khoảng20 phút; dành thêm15–25 phút thực hành manifest/NULL, phần code mới học trước mốc ops portfolio B6, không bắt dùng trước khi dạy ở B3.

## Đo hai tầng
Với 20 câu có nguồn chuẩn, hit@5 là phần câu có ít nhất một nguồn đúng trong top năm. Nếu 16 câu có hit thì tỷ lệ là 16/20=0.8. Đây không phải recall đủ mọi tài liệu cần cho câu nhiều nguồn. Chấm generation riêng theo tính đúng và trích dẫn hỗ trợ từng khẳng định. Thêm năm câu không có đáp án để kiểm từ chối, không tính chúng vào mẫu số hit có nguồn.

## Bài thực hành
So hai cách chunk trên cùng snapshot và cùng câu hỏi. Lưu top-k, source version, đầu ra và latency cho từng ca. Tạo ba thay đổi: sửa số tiền trong nguồn, xóa nguồn, thu hồi ACL. Với mỗi thay đổi, viết expected behavior rồi chạy pipeline cập nhật. Nếu câu trả lời sai, xác định nguồn chưa nạp, chunk không tìm thấy hay generation thêm khẳng định không được hỗ trợ.

## Ví dụ trước và sau cập nhật
Manifest ban đầu ghi source=refund, version=1, hash=h1, tenant=A, chunks=[r1-1]. Nội dung nói 14 ngày. Version 2 đổi thành 7 ngày, hash=h2 và chunks=[r2-1]. Sau chuyển, query tenant A chỉ nhận r2-1; tenant B không nhận cả hai. Tombstone refund phải làm retrieval và response cache ngừng phục vụ nguồn này. Nếu nguồn đổi ACL nhưng text không đổi, h1 vẫn giống nhau: cập nhật chỉ dựa content hash sẽ bỏ sót thu hồi quyền. Vì vậy theo dõi policy version riêng và kiểm truy vấn sau thay đổi. Thực hành [top-k có số cụ thể](/library/ai-eng/retrieval-worked-example) trước khi chạy vòng đời này.

## Khi nào KHÔNG nên dùng
Không thêm vector DB chuyên dụng chỉ để làm demo trông giống production. Với kho nhỏ, một baseline local dễ kiểm có thể đủ để học nguyên lý. Không dùng retrieval score như xác suất câu trả lời đúng hoặc như quyền truy cập. Tái dùng [pipeline dữ liệu RAG](/library/data-eng/rag-pipeline), không xây lại bài tổng quan data engineering.
