"""Review existing B1 questions; preserve stems/IDs and the meaning of each answer."""
from pathlib import Path
import copy
import hashlib
import json
import random
from collections import Counter
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/foundation-question-review'
EDITS = {
    1: 'GET có ngữ nghĩa lấy biểu diễn của tài nguyên và là safe method: client không yêu cầu thay đổi tài nguyên. Server vẫn có thể ghi access log. POST xử lý body theo hợp đồng của endpoint, không phải mọi POST đều tạo bản mới; phương án POST trong đề này nói rõ tạo bản mới nên không phù hợp yêu cầu đọc.',
    6: 'csv.DictReader ánh xạ giá trị theo fieldnames; khi không truyền fieldnames thì lấy hàng đầu làm header. Cần kiểm header, số cột và kiểu dữ liệu theo hợp đồng; đọc ra dict không tự validate schema hoặc chọn version mới nhất.',
    9: 'Trong ví dụ, lấy khóa từ biến môi trường và không đưa vào Git. Biến môi trường không tự mã hóa secret hoặc ngăn lộ qua exception/log; không in khóa, giới hạn quyền và thu hồi/đổi khóa nếu đã lộ. Trong triển khai có thể dùng secret manager được hỗ trợ.',
    10: 'Read timeout giới hạn chờ đọc theo hợp đồng client; nhiều thư viện dùng khoảng chờ giữa các lần nhận dữ liệu, không phải deadline chung cho toàn bộ download. Cần kiểm tài liệu client và đặt ngân sách tổng riêng, gồm retry và các bước xử lý.',
    13: 'Idempotency key giúp server nhận cùng một thao tác khi endpoint thật sự hỗ trợ, trong phạm vi và thời hạn khử lặp được công bố. Không tự làm mọi API exactly-once; cần dùng lại khóa cho cùng payload theo hợp đồng, kiểm trạng thái khi kết quả chưa rõ và không dùng nó để sửa lỗi xác thực.',
    15: 'Trong bài kiểm parser này, dữ liệu đầu vào cùng kết quả kỳ vọng đã định nghĩa giúp tái chạy và so với oracle ổn định. Fixture nói chung còn có thể là trạng thái hoặc tài nguyên chuẩn bị cho test; dùng output kỳ vọng làm dự đoán thật không đo chất lượng model.',
    18: 'Ghi và khóa dependency version giúp tái tạo phần mềm, nhưng còn cần interpreter, hệ điều hành và cấu hình liên quan. Không từ đó suy dịch vụ model bên ngoài cố định hoặc có cùng dữ liệu/giá/hành vi qua mọi ngày.',
    19: 'Đó là input normalization theo hợp đồng định danh đã chọn. Không tự strip/gộp khoảng trắng hay đổi hoa/thường nếu hệ nguồn coi chúng có nghĩa; luôn giữ raw ID để truy vết và kiểm va chạm. Bước này không cập nhật trọng số model.',
    25: 'Với lớp dương đã xác định, precision = TP/(TP+FP): mẫu số là số ca dự đoán dương, không phải tổng số ca dương thật. Nếu không có dự đoán dương, phải công bố cách xử lý mẫu số 0; không tự gọi tỷ lệ đó bằng 1.',
    26: 'Với lớp dương đã xác định, recall = TP/(TP+FN): mẫu số là số ca dương thật. Nếu tập không có ca dương thật, cần ghi cách xử lý tỷ lệ không xác định, không suy model bắt được mọi ca hiếm.',
    27: 'Precision = 6/(6+2) = 0.75. Hai số TP và FP đã đủ cho phép tính này; chưa có FN nên chưa tính được recall. Không dùng số ca dương thật làm mẫu số precision.',
    31: 'Group split có thể giữ mọi dòng của cùng customer_id trong một phía, tránh rò rỉ do cùng khách xuất hiện ở train và test. Nó không tự xử lý feature tương lai, trùng giữa hai customer ID khác nhau hoặc thay đổi theo thời gian; cần chọn nhóm đúng với đối tượng triển khai.',
    35: 'Với success rate toàn tác vụ đã định trong track, timeout là ca không hoàn thành và vẫn nằm trong tổng số yêu cầu. Có thể báo thêm chất lượng trên các ca đã trả lời và tỷ lệ timeout, nhưng phải ghi rõ mẫu số từng metric; không lặng lẽ loại ca lỗi để làm điểm toàn tác vụ cao hơn.',
    43: 'Giữ các phiên bản của cùng ticket trong một nhóm trước khi split để nội dung gần giống không lọt qua hai tập. Nếu triển khai cho khách mới, còn phải group theo customer; nếu dự báo tương lai, còn phải tôn trọng thời gian. Group ticket không tự đáp ứng mọi mục tiêu đánh giá.',
    46: 'Chia tập trước; fit scaler trên train rồi dùng chính biến đổi đó cho validation/test. Trong cross-validation, fit lại bên trong từng train fold, không fit một lần trên toàn bộ dữ liệu rồi báo là CV độc lập. Đây là chống rò rỉ thống kê, không là bảo đảm mọi nguồn leakage đã hết.',
    48: 'Success rate toàn tác vụ = 18/25 = 72% vì có 25 yêu cầu và chỉ 18 kết quả đúng. Có thể báo thêm 18/20 = 90% trên ca đã phản hồi và timeout 5/25 = 20%, nhưng không đổi tên 90% thành điểm toàn tác vụ.',
    49: 'Group cross-validation giữ mọi ticket của cùng customer trong một fold; khi khách đó nằm ở validation thì không có ticket của họ trong train fold. Với 10 khách cần số folds không vượt số nhóm và kiểm phân bố nhãn/kích thước nhóm. Không suy metric đã hiệu chỉnh chỉ vì dùng đúng bộ chia.',
}
NOTES = [
    'GET safe semantics, phân biệt yêu cầu của client với access logging và POST theo hợp đồng.',
    '401 kiểm credential; không biến lỗi này thành yêu cầu chỉnh retrieval.',
    '429 là rate limit, không chứng minh API key hết hạn.',
    'HTTP success không xác nhận schema nghiệp vụ.',
    'Phân biệt JSON null với Python None và JavaScript undefined.',
    'DictReader dùng header/fieldnames; dict chưa là dữ liệu đã validate.',
    'Content-Type mô tả media type, không là quyền hay chứng cứ schema đúng.',
    'venv tách dependency; không gọi nó là security sandbox.',
    'Biến môi trường phù hợp ví dụ; thêm giới hạn chống lộ secret.',
    'Read timeout có hợp đồng riêng, khác deadline toàn tác vụ.',
    'Connection timeout chỉ giới hạn thiết lập kết nối theo client.',
    'Jitter giảm retry đồng bộ; không làm request tự hợp lệ.',
    'Idempotency key cần endpoint, phạm vi và thời hạn hỗ trợ.',
    'Parse cú pháp khác validate hợp đồng; các trường hợp có thể cùng thất bại.',
    'Fixture parser có oracle; phân biệt với định nghĩa fixture rộng hơn.',
    '0012 và 12 có thể là hai ID; không ép số máy móc.',
    'Pagination cần đi tiếp theo hợp đồng, không suy page đầu là đủ.',
    'Dependency pin không cố định model API hoặc toàn môi trường.',
    'Normalization phải được cho phép bởi hợp đồng ID và kiểm va chạm.',
    'Redaction trước log/export, không chỉ che ở UI cuối.',
    'Validation chọn cấu hình; test đã dùng để chọn không còn giữ riêng.',
    'Baseline đơn giản làm mốc; không cherry-pick test.',
    'Xác định urgent là lớp dương để gọi bỏ sót là FN.',
    'Báo urgent trên normal là FP; đối chiếu với FN ở câu trước.',
    'Precision dùng predicted positives, cần chính sách khi mẫu số 0.',
    'Recall dùng actual positives, cần chính sách khi không có ca dương.',
    'TP6/FP2 cho precision0.75; không suy recall khi thiếu FN.',
    'TP6/FN4 cho recall0.6; không dùng FP làm mẫu số.',
    'P=R=0.8 cho F1=0.8, không cộng hay nhân hai tỷ lệ.',
    'Majority baseline có thể 99% accuracy nhưng bỏ mọi urgent.',
    'Customer grouping chặn cùng khách qua hai tập, không chặn mọi leakage.',
    'Thông tin chỉ có sau đóng ticket không dùng dự đoán lúc mở.',
    'Train/validation gap là dấu hiệu cần chẩn đoán, không kết luận chỉ từ HTTP.',
    'Confusion matrix ghi phân loại thật/dự đoán, không là latency chart.',
    'Timeout giữ trong success-rate denominator đã định; metric điều kiện phải ghi riêng.',
    'Kết quả chưa rõ sau timeout cần kiểm trạng thái và cùng khóa được hỗ trợ.',
    'Lỗi credential lặp không giải bằng retry vô hạn.',
    'Version mới cần quy tắc tường minh, không đồng nhất thứ tự nhận với freshness.',
    'Giữ dạng chuỗi và raw ID; các thực thể 0012/12 không được gộp.',
    'HTML dưới status200 là lỗi hợp đồng JSON, không đếm thành công.',
    'Retry đồng bộ cần jitter/budget; số client không thay nguyên lý.',
    'Mock kiểm nhánh kỹ thuật, không đo model quality của lời gọi thật.',
    'Ticket revisions cần grouping; khác khách mới hoặc time split.',
    'Test bị nhìn nhiều lần phải coi là dữ liệu điều chỉnh, không chỉ đổi tên.',
    'Ưu tiên urgent recall cùng giới hạn false positives theo chi phí lỗi.',
    'Scaler fit trong train hoặc train fold, không fit test.',
    'F1 gap cần kiểm dữ liệu/nhãn/split trước khi tăng model size.',
    '18/25 là toàn tác vụ, 18/20 chỉ trên ca trả lời; ghi cả timeout.',
    'Grouped CV kiểm khách chưa thấy; số nhóm/folds và phân bố phải hợp lệ.',
    'Bất đồng nhãn cần rubric/adjudication, không xóa ca khó cho đẹp điểm.',
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sid(domain, row):
    return 's_' + hashlib.sha1(('ai-eng\0'+domain+'\0'+row['stem'].strip()).encode()).hexdigest()[:16]


def main():
    OUT.mkdir(exist_ok=True)
    path = ROOT / 'questions/foundations.yaml'
    saved = OUT / 'before.json'
    assert not saved.exists(), 'Review already applied; inspect existing snapshot instead of overwriting it'
    paths = [ROOT/'track.yaml', ROOT/'path.yaml']
    for folder, ext in [('decks','*.yaml'),('questions','*.yaml'),('learn','*.yaml'),('library','*.md')]:
        paths += sorted((ROOT/folder).glob(ext))
    before = yaml.safe_load(path.read_text(encoding='utf-8'))
    snapshot = dict(before=before, before_text=path.read_text(encoding='utf-8'), before_sha256=sha(path),
        protected_sources={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths if p != path})
    saved.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    after = copy.deepcopy(before)
    assert len(after['questions']) == len(NOTES) == 50
    assert all(q['type']=='single' and q['answer']==i%4 for i,q in enumerate(before['questions']))
    rng = random.Random(20261204)
    positions = [0]*13+[1]*13+[2]*12+[3]*12
    rng.shuffle(positions)
    rows = []
    for i,(old,new,target,note) in enumerate(zip(before['questions'],after['questions'],positions,NOTES),1):
        order = [n for n in range(4) if n != old['answer']]
        rng.shuffle(order)
        order.insert(target,old['answer'])
        new['options'] = [old['options'][n] for n in order]
        new['answer'] = target
        if i in EDITS:
            new['explanation'] = EDITS[i]
        assert new['options'][new['answer']] == old['options'][old['answer']]
        assert sid(before['domain'],old)==sid(after['domain'],new)
        rows.append(dict(number=i,id=sid(before['domain'],old),old=old,after=new,review_note=note,
                         changed_fields=[k for k in old if old[k]!=new[k]],
                         old_correct_option_index=old['answer'],new_correct_option_index=new['answer'],
                         correct_option_text_preserved=True))
    path.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    assert all(sha(ROOT/p)==h for p,h in snapshot['protected_sources'].items())
    result=dict(reviewed=50,explanations_changed=len(EDITS),rows=rows,
        source_after_sha256=sha(path),before_snapshot_sha256=sha(saved),
        answer_positions_before=dict(Counter(q['answer'] for q in before['questions'])),
        answer_positions_after=dict(Counter(q['answer'] for q in after['questions'])),
        cycle_guess_score_before=50,cycle_guess_score_after=sum(q['answer']==i%4 for i,q in enumerate(after['questions'])),
        id_changes=0,correct_answer_meaning_changes=0,stem_changes=0,difficulty_changes=0,
        seed=20261204,helper_sha256=sha(Path(__file__)),seeded=False,deployed=False,
        limits='Removes one predictable positional shortcut; not a calibrated item bank or proof of semantic uniqueness across all 350 questions.')
    (OUT/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['rows','limits']},ensure_ascii=False))


if __name__=='__main__':
    main()
