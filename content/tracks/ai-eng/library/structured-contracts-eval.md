---
title: Hợp đồng đầu ra, validation và eval LLM
summary: Từ byte stream tới JSON không mơ hồ, schema và phép chấm có mẫu số rõ trước khi dùng kết quả LLM.
category: Chiến lược
level: beginner
minutes: 45
order: 20
concepts:
- ai/structured-output
- ai/embeddings
- ai/evaluation
tags:
- b2
---

# Hợp đồng đầu ra, validation và eval LLM

Dùng đầu ra có cấu trúc khi phần mềm cần đọc kết quả model để thực hiện bước tiếp theo. Ví dụ yêu cầu hỗ trợ được trích thành ticket_id, category, priority và due_date. Một chuỗi nghe hợp lý chưa phải dữ liệu hợp lệ. Hợp đồng phải nói trường nào bắt buộc, giá trị nào được phép và cách biểu diễn thiếu bằng chứng, rồi được kiểm ở backend trước khi chuyển downstream.

## Chuẩn bị trước SDK
Viết schema Pydantic và kiểm dữ liệu viết tay trước. Chọn enum cho category và priority; ticket_id là chuỗi để không mất số không đầu. due_date có thể nullable khi nguồn không nói ngày. Quy định trường thừa bị từ chối trong bài này. Phân biệt required với nullable: một trường bắt buộc có thể nhận null nếu kiểu cho phép. Kiểm thêm quan hệ nghiệp vụ mà kiểu dữ liệu không tự biểu diễn.

## Adapter mỏng
Đặt một hàm quanh SDK để ứng dụng nhận kết quả success, refusal hoặc error có cấu trúc. Không rải tên SDK khắp parser, evaluator và UI. Mock lần lượt cho thành công, từ chối, timeout, JSON bị cắt và trường sai. Các nhánh này là kiểm kỹ thuật offline; chúng không cho phép khẳng định model thật đạt độ đúng nào. Khi đổi nhà cung cấp, kiểm hợp đồng dịch vụ và chạy lại eval hành vi.

## Byte chunk chưa phải ký tự hoặc JSON hoàn chỉnh

Trước parser, xác định adapter đang nhận byte hay text/event đã được SDK giải mã. Ví dụ này chỉ dành cho byte stream khai báo UTF-8; nếu SDK đã trả chuỗi hoặc event có cấu trúc, không decode lại chuỗi đó như bytes. Một lần đọc mạng có thể dừng giữa các byte của một ký tự. Chữ ã có mã Unicode U+00E3 và hai byte UTF-8 C3 A3: nhận C3 trước không chứng minh văn bản hỏng nếu stream còn tiếp.

Một incremental decoder giữ phần byte đang dở giữa các lần gọi. Dùng `final=False` khi còn chunk; chỉ `final=True` khi stream thực sự kết thúc để phát hiện phần bị thiếu. `errors='ignore'` làm mất dữ liệu; `replace` thay dữ liệu bằng ký tự thay thế chứ không khôi phục được nguồn. Hai cách đó không thích hợp nếu hợp đồng yêu cầu giữ nguyên ID/nội dung. [Tài liệu codecs](https://docs.python.org/3.14/library/codecs.html#incrementaldecoder-objects) mô tả state và flush.

```python
import codecs

def decode_utf8(chunks):
    decoder = codecs.getincrementaldecoder('utf-8')(errors='strict')
    pieces = [decoder.decode(chunk, final=False) for chunk in chunks]
    pieces.append(decoder.decode(b'', final=True))
    return ''.join(pieces)

assert decode_utf8([b'M\xc3', b'\xa3 T1']) == 'Mã T1'
assert decode_utf8([b'', b'M\xc3\xa3 T1', b'']) == 'Mã T1'
try:
    decode_utf8([b'M\xc3'])       # stream ket thuc that nhung thieu byte
except UnicodeDecodeError:
    pass
else:
    raise AssertionError('incomplete_utf8_must_fail')
print('utf8_chunk_boundaries_checked')
```

Đổi chỗ chia byte qua mọi vị trí trong payload: ghép đủ byte theo đúng thứ tự phải cho cùng text. Đổi byte thành FF phải lỗi strict; chưa được coi đó là trường hợp tạm thiếu byte. Mỗi response cần decoder riêng; không dùng lại state giữa hai người dùng. Ranh giới chunk cũng không phải ranh giới token model, dòng SSE hay JSON document. Sau decode vẫn phải xử lý framing theo protocol rồi mới parse từng document theo hợp đồng. Hàm minh họa ghép toàn text trong bộ nhớ, chưa có giới hạn kích thước/deadline và không là parser SSE hoặc network client production.

## Key JSON lặp phải kiểm trước khi mất bằng chứng

Giả sử policy ứng dụng từ chối key lặp trong cùng object, kể cả hai value bằng nhau. Nếu category xuất hiện hai lần, lần đầu billing và lần sau account, `json.loads` mặc định có thể giữ value cuối. Cả billing/account đều thuộc enum vẫn không chứng minh raw output không mơ hồ. Khi đã chỉ còn dict, validator thường không biết key từng xuất hiện hai lần. JSON đầy đủ nằm trong code block bên dưới.

Để thực thi policy này ở Python, `object_pairs_hook` nhận danh sách cặp key/value của từng object trước khi tạo dict. Hàm dưới từ chối key đã thấy trong chính object đó. Nó không cấm hai object khác nhau cùng dùng field category và không đếm chữ category bên trong string. Đây là policy đã chọn cho bài, không phải tuyên bố mọi JSON parser phải dùng cùng quy tắc; xem [hành vi repeated names](https://docs.python.org/3.14/library/json.html#repeated-names-within-an-object).

```python
import json

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate_json_key')
        result[key] = value
    return result

def parse_unambiguous_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object)

raw = '{"category":"billing","category":"account"}'
assert json.loads(raw)['category'] == 'account'
try:
    parse_unambiguous_json(raw)
except ValueError as error:
    assert str(error) == 'duplicate_json_key'
else:
    raise AssertionError('duplicate_key_must_fail')

separate = '{"left":{"category":"billing"},"right":{"category":"account"}}'
assert parse_unambiguous_json(separate)['right']['category'] == 'account'
print('duplicate_json_key_scope_checked')
```

Thử cùng key/cùng value, key lặp trong object lồng và tên key có Unicode escape tương đương: vẫn phải bị từ chối. Chuỗi mô tả chứa chữ category nhiều lần không phải key lặp. Không dùng regex đếm tên field trên toàn response để thay parser. Message lỗi ở ví dụ không nối key/value không tin cậy vào log. Giới hạn kích thước đầu vào vẫn cần trước parse; hook này chỉ thực thi policy key lặp, không tự kiểm các yêu cầu JSON/number/top-level/schema khác của sản phẩm.

Tiếp theo mới đưa dữ liệu đã parse qua schema Ticket trong [bài Pydantic](/library/ai-eng/ticket-schema-worked-example). Không parse mặc định làm mất bằng chứng rồi mới gọi hook. Nếu chọn đường validate-JSON trực tiếp của thư viện hoặc provider khác, phải kiểm hành vi raw-input tương ứng; không mặc định nó đã áp dụng hook Python này.

## Ví dụ và oracle
Nguồn nói “Please review ticket 0012; no deadline is set.” (Hãy xem ticket 0012; chưa đặt hạn.) Kết quả cần giữ ticket_id là 0012 và ngày là null. Chuỗi 12 hợp kiểu số nhưng sai ID; ngày tự bịa đúng định dạng vẫn sai nội dung. Ghi oracle cho từng trường và phép chuẩn hóa cho phép. Một ca chỉ đạt khi các trường yêu cầu đúng theo rubric, không chỉ parse thành công.

## Sửa lỗi có giới hạn
Lỗi mạng tạm thời và lỗi schema có thể có chính sách thử lại khác nhau. Bài này cho tối đa hai retry; mọi call lỗi vẫn tính usage và deadline. Với dữ kiện thiếu, không gọi lại vô hạn để ép model tạo một giá trị. Trả trạng thái cần người kiểm hoặc null theo hợp đồng. Log mã lỗi đã che dữ liệu, số lần thử và phiên bản prompt để truy nguyên thất bại.

## So prompt sớm
So hai prompt trên cùng validation; báo exact-match toàn ca, độ đúng từng trường, tỷ lệ schema lỗi, refusal, latency và usage. Khóa cấu hình trước 20 ca test giữ riêng; mục tiêu dự án là ít nhất 16 ca đạt. So cả baseline từ B1 để biết model thêm giá trị ở nhóm nào. Nếu chưa gọi model thật, báo cổng chất lượng model chưa đo. Tuyến kỹ thuật offline vẫn có thể đạt bằng kiểm thử riêng; xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Không thay kết quả model bằng oracle.

## Coverage và độ đúng trên phần đã trả lời

Một policy có thể tăng độ đúng của câu đã trả bằng cách từ chối nhiều hơn. Vì vậy chốt ít nhất hai mẫu số khi so policy: **coverage = số ca trả lời / tổng ca**, và **accuracy-answered = số trả lời đúng / số ca trả lời**. Không đổi tên accuracy-answered thành success toàn tác vụ. Nếu không trả lời ca nào, accuracy-answered chưa xác định; không tự gán 100%.

Ví dụ có 12 ca và oracle xác nhận cả 12 đều có thể trả lời. Cổng bài tập yêu cầu coverage ít nhất 3/4 và accuracy-answered ít nhất 4/5. Wide trả lời 12/đúng 9; Careful trả lời 6/đúng 6; Balanced trả lời 10/đúng 9. Dùng `Fraction` của stdlib để so tỉ số chính xác, thay vì làm tròn điểm rồi vô tình đổi quyết định sát ngưỡng.

```python
from fractions import Fraction

def policy_summary(total, answered, correct):
    if any(type(value) is not int for value in [total, answered, correct]):
        raise ValueError('integer_counts_required')
    if total <= 0 or not 0 <= correct <= answered <= total:
        raise ValueError('invalid_counts')
    coverage = Fraction(answered, total)
    accuracy_answered = Fraction(correct, answered) if answered else None
    passed = (coverage >= Fraction(3, 4) and accuracy_answered is not None
              and accuracy_answered >= Fraction(4, 5))
    return {'coverage': coverage, 'accuracy_answered': accuracy_answered,
            'passed': passed}

counts = {'Wide': (12, 9), 'Careful': (6, 6), 'Balanced': (10, 9)}
results = {name: policy_summary(12, *values) for name, values in counts.items()}
assert results['Wide']['accuracy_answered'] == Fraction(3, 4)
assert results['Careful']['coverage'] == Fraction(1, 2)
assert [name for name, row in results.items() if row['passed']] == ['Balanced']
assert policy_summary(12, 0, 0)['accuracy_answered'] is None
print('dual_gate_policy_metrics_checked')
```

Wide thiếu accuracy, Careful thiếu coverage; Balanced có coverage 5/6 và accuracy 9/10 nên qua cả hai cổng. Chỉ nhìn số câu đúng hoặc chỉ nhìn accuracy của ca trả lời sẽ chọn sai. Kiểm thêm total=20/answered=15/correct=12: hai metric đúng ngưỡng đều được nhận. Giảm correct xuống 11 phải fail. Count âm, correct lớn hơn answered hoặc total=0 phải báo lỗi.

Hai ngưỡng là giả định của bài, không là chuẩn chất lượng chung. Trong sản phẩm có ca ngoài phạm vi, abstention đúng có thể là task success theo oracle; phải chấm nhánh đó riêng và nêu rõ mẫu số, không áp máy móc quy ước 12 ca đều có đáp án. Không dùng policy trả lời ít để giấu nhóm khó, và không loại ca từ chối/timeout khỏi báo cáo toàn tập. Các điểm trên fixture nhỏ không cho biết độ tin cậy thống kê hay kết quả model thật.

## Exact-match cần giữ alignment theo record

Một ticket có ba field được chấm: category, priority và due_date. Giữ case ID của ticket cùng correctness từng field, không cộng field đúng ở ba ticket khác nhau thành một ticket đúng. Giả sử X có correctness ba ca là TTT/FFF/FFF; Y là TFF/FTF/FFT. Cả hai đều đúng 1/3 ở mỗi field và micro field accuracy 3/9, nhưng X có một record đúng toàn bộ, Y không có record nào đúng toàn bộ.

```python
from fractions import Fraction

def aligned_scores(matrix):
    if not matrix or not matrix[0]:
        raise ValueError('empty_matrix')
    width = len(matrix[0])
    if any(len(row) != width or any(type(v) is not bool for v in row)
           for row in matrix):
        raise ValueError('rectangular_bool_matrix_required')
    fields = [Fraction(sum(row[i] for row in matrix), len(matrix))
              for i in range(width)]
    micro = Fraction(sum(sum(row) for row in matrix), len(matrix) * width)
    exact = Fraction(sum(all(row) for row in matrix), len(matrix))
    return {'fields': fields, 'micro': micro, 'exact': exact}

case_ids = ['T101', 'T102', 'T103']
x = [[True, True, True], [False, False, False], [False, False, False]]
y = [[True, False, False], [False, True, False], [False, False, True]]
assert len(case_ids) == len(set(case_ids)) == len(x) == len(y)
sx, sy = aligned_scores(x), aligned_scores(y)
assert sx['fields'] == sy['fields'] == [Fraction(1, 3)] * 3
assert sx['micro'] == sy['micro'] == Fraction(1, 3)
assert sx['exact'] == Fraction(1, 3) and sy['exact'] == 0
print(sx['exact'], sy['exact'])
```

Từng hàng thuộc một case ID, từng cột thuộc một field cố định. Khi join output với oracle, kiểm ID unique, tập ID và mapping field trước khi tạo matrix; sort cột hoặc ghép hàng không đồng bộ sẽ tạo kết quả sai. Đảo thứ tự toàn hàng không đổi metric, nhưng di chuyển một field đúng sang record khác có thể đổi exact-match. Ví dụ không đọc/đánh giá model thật và không phải hàm join để tự phát hiện mọi lỗi alignment.

Không suy exact-match bằng tích các field accuracy nếu chưa có giả định độc lập phù hợp; cùng marginal không quyết định joint correctness. Exact-match nhạy với số field nên không so hai task có schema khác như thể cùng bài toán. Missing/refusal/timeout cần quy ước trước: giữ ca trong manifest, chấm task success và coverage theo mục tiêu, không chỉ đưa những record model đã trả đủ vào matrix để giấu lỗi. Đọc phần coverage phía trên và [schema ticket](/library/ai-eng/ticket-schema-worked-example) để tách schema pass khỏi correctness.

Tự kiểm: tính lại nếu một record có hai field đúng trên ba; field accuracy có thể tăng mà exact-match vẫn 0 cho record đó. Chạy các ca matrix rỗng, row thiếu cột và giá trị 1 thay bool: hàm phải từ chối. Không dùng metric này thay kiểm PII, quyền hoặc safety gate.

## Bài làm có dữ liệu và kết quả mẫu
Đọc [schema ticket và hai prompt](/library/ai-eng/ticket-schema-worked-example) để chạy hợp đồng bốn trường. Bảng sáu response tách rõ schema pass nhưng nhãn sai, missing, null, extra và ngày không tồn tại. Với email “T001 bị tính phí hai lần, cần xử lý khẩn, chưa có hạn”, oracle là billing/high/null. Chỉ thay priority thành normal phải làm correctness fail dù parser vẫn pass. Lưu response gốc ở dữ liệu giả, mã lỗi an toàn ở report; không in toàn ValidationError có thể chứa input.

## Khi nào KHÔNG nên dùng
Không dùng schema để thay phân quyền hoặc xác minh sự thật. Một output hợp enum vẫn có thể chọn sai nhãn. Không tạo adapter quá tổng quát che mọi lỗi nhà cung cấp; chỉ giữ hợp đồng cần cho bài. Đầu ra của model là dữ liệu đề xuất, không có quyền tự cấp phép hành động cho backend.
