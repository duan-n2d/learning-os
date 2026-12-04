---
title: Ingest, quyền và độ mới của RAG
summary: Quản lý phiên bản, quyền, xóa dữ liệu và vị trí citation để RAG không dùng nguồn cũ hoặc trích sai đoạn.
category: Khái niệm
level: intermediate
minutes: 20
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

## Đo hai tầng
Với 20 câu có nguồn chuẩn, hit@5 là phần câu có ít nhất một nguồn đúng trong top năm. Nếu 16 câu có hit thì tỷ lệ là 16/20=0.8. Đây không phải recall đủ mọi tài liệu cần cho câu nhiều nguồn. Chấm generation riêng theo tính đúng và trích dẫn hỗ trợ từng khẳng định. Thêm năm câu không có đáp án để kiểm từ chối, không tính chúng vào mẫu số hit có nguồn.

## Bài thực hành
So hai cách chunk trên cùng snapshot và cùng câu hỏi. Lưu top-k, source version, đầu ra và latency cho từng ca. Tạo ba thay đổi: sửa số tiền trong nguồn, xóa nguồn, thu hồi ACL. Với mỗi thay đổi, viết expected behavior rồi chạy pipeline cập nhật. Nếu câu trả lời sai, xác định nguồn chưa nạp, chunk không tìm thấy hay generation thêm khẳng định không được hỗ trợ.

## Ví dụ trước và sau cập nhật
Manifest ban đầu ghi source=refund, version=1, hash=h1, tenant=A, chunks=[r1-1]. Nội dung nói 14 ngày. Version 2 đổi thành 7 ngày, hash=h2 và chunks=[r2-1]. Sau chuyển, query tenant A chỉ nhận r2-1; tenant B không nhận cả hai. Tombstone refund phải làm retrieval và response cache ngừng phục vụ nguồn này. Nếu nguồn đổi ACL nhưng text không đổi, h1 vẫn giống nhau: cập nhật chỉ dựa content hash sẽ bỏ sót thu hồi quyền. Vì vậy theo dõi policy version riêng và kiểm truy vấn sau thay đổi. Thực hành [top-k có số cụ thể](/library/ai-eng/retrieval-worked-example) trước khi chạy vòng đời này.

## Khi nào KHÔNG nên dùng
Không thêm vector DB chuyên dụng chỉ để làm demo trông giống production. Với kho nhỏ, một baseline local dễ kiểm có thể đủ để học nguyên lý. Không dùng retrieval score như xác suất câu trả lời đúng hoặc như quyền truy cập. Tái dùng [pipeline dữ liệu RAG](/library/data-eng/rag-pipeline), không xây lại bài tổng quan data engineering.
