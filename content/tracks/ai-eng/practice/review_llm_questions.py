"""Review the existing LLM bank, preserving identities and recording factual corrections."""
from pathlib import Path
from collections import Counter
import copy
import hashlib
import json
import random
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/llm-question-review'
EDITS={
1:'Một giả thuyết cần kiểm là tokenizer của model tách bản tiếng Việt thành nhiều token hơn. So usage input/output/cached, model, cấu hình và số request thực trước khi kết luận nguyên nhân tăng tiền. Temperature không phải đơn vị tính phí, nhưng thay đổi sampling có thể làm độ dài output thay đổi; không nói nó không bao giờ ảnh hưởng số token hoặc chi phí.',
2:'Ở tình huống này, request mới chưa mang hoặc tham chiếu thông tin tên Lan nên model không có căn cứ nhớ tên. Có API yêu cầu gửi lại lịch sử, cũng có dịch vụ giữ conversation state hoặc nối bằng response ID; phải dùng đúng hợp đồng và kiểm dữ liệu được đưa vào lượt hiện tại. Không khái quát mọi API LLM đều stateless, cũng không cần fine-tune để nhớ một tên trong phiên.',
3:'Nếu model/API hỗ trợ tham số sampling này, temperature thấp là lựa chọn hợp lý trong các phương án để giảm độ ngẫu nhiên. Nó không bảo đảm lặp y hệt, đúng mã hóa đơn hoặc đúng schema. Cần kiểm dữ liệu, schema, nguồn và eval; max output tokens là giới hạn ngân sách chứ không thay validation.',
4:'Đây là hallucination: câu trả lời có vẻ hợp lý nhưng endpoint không được tài liệu hỗ trợ. Grounding bằng tài liệu hiện hành và kiểm citation/source có thể giảm lỗi, kèm abstention khi thiếu bằng chứng; không hứa cứ có tài liệu hoặc model lớn là hết bịa.',
5:'RAG cho phép đưa chính sách hiện hành vào context mà không cần huấn luyện lại chỉ để cập nhật tri thức. Cần quản lý phiên bản, ngày hiệu lực, quyền tài liệu và eval retrieval/answer; index mới không tự bảo đảm câu trả lời đúng. Fine-tuning có thể phục vụ hành vi khác, không bị cấm cho mọi dự án có dữ liệu thay đổi.',
6:'Ngân sách context thường gồm chỉ dẫn, lịch sử/tài liệu được cung cấp hoặc dịch vụ truy xuất và phần sinh đang dùng ngân sách của model. Tham số model không phải token context. Giới hạn input/output và token reasoning có hợp đồng riêng theo model; không đồng nhất context window với mọi token được tính tiền.',
7:'Retrieval chọn đoạn liên quan có thể giảm context dư thừa và chi phí/độ trễ. Không hứa tự lấy đúng đoạn: cần kiểm recall, quyền và tính đủ bằng chứng, so với baseline long-context phù hợp. Lost in the middle là một dạng hành vi đã quan sát, không luật buộc mọi model luôn bỏ phần giữa.',
8:'Hai cụm liên quan chủ đề hoàn tiền nhưng không đồng nghĩa hoàn toàn: refund policy là chính sách hoàn tiền. Embedding đa ngôn ngữ có thể đặt chúng tương đối gần nếu model phù hợp; cần đo trên tập thật, không mặc định vector giống hệt hoặc luôn thuộc top-k. Cách gọi cả hai là tiếng Việt trong stem còn chờ đề sửa riêng.',
9:'Nếu cả query và document vector đều có norm1 và khác vector0, dot product bằng cosine similarity về mặt toán học, nên exact scoring giữ thứ hạng ngoài sai số/tie. Không tự cam kết backend/ANN chạy nhanh hơn hoặc trả cùng tập candidates; phải kiểm cấu hình engine và đo. Vector0 không có cosine xác định theo công thức chuẩn.',
11:'Stop reason đã cho biết đầu ra chạm giới hạn nên kiểm output budget và rút gọn yêu cầu/schema khi phù hợp, rồi validate lại. Còn phải xét giới hạn context, hỗ trợ API và budget reasoning nếu có. Không dùng prefix JSON như kết quả hoàn chỉnh; refusal hoặc lỗi khác cần nhánh riêng, không chữa tất cả bằng tăng token.',
12:'Grounding và citation có thể giảm hallucination nhưng citation cũng cần đúng nguồn, nội dung và phiên bản. Temperature0 không xác minh sự thật; model lớn vẫn có thể bịa. Đánh giá bằng ca có/thiếu bằng chứng và rubric rõ, không chỉ xem giọng trả lời tự tin.',
13:'Token là đơn vị tokenizer xử lý. Với API đo usage theo token, input/output và token cached hoặc reasoning nếu có phải đọc theo hợp đồng của dịch vụ; không hứa mọi API hoặc mọi thành phần hóa đơn đều chỉ có một đơn giá token. Không suy số token cố định từ số từ hoặc số chữ tiếng Việt.',
14:'Nếu model hỗ trợ sampling, temperature cao hơn vừa phải có thể tăng đa dạng, kèm chỉ dẫn rõ và kiểm mức liên quan. Đây là xu hướng xác suất, không bảo đảm năm tiêu đề khác nhau hoặc luôn đúng chủ đề; temperature0 cũng không làm mọi nội dung giống nhau trong mọi cách gọi.',
15:'Đưa tài liệu vào context của lần suy luận không tự thực hiện một bước cập nhật trọng số. Lưu hội thoại hoặc ghi dữ liệu cho một quy trình huấn luyện về sau là việc khác, phụ thuộc thiết kế/chính sách; không đánh đồng state lưu ở dịch vụ với tham số đã được học.',
16:'Ở mức trực giác trong bài, attention lấy tổng có trọng số của value vectors theo mức phù hợp query/key. Đây là biến đổi biểu diễn, không công cụ xác minh dữ kiện. Hệ thống còn nhiều head/layer và phép biến đổi khác; ví dụ một chiều không là toàn bộ Transformer.',
21:'Softmax biến các logit hữu hạn thành trọng số không âm có tổng1 theo công thức chuẩn; triển khai cần ổn định số học và xử lý mask theo hợp đồng. Trọng số hoặc xác suất token cao không phải xác suất một phát biểu đúng sự thật.',
22:'Nullable cho phép giá trị null theo schema. Trường có bắt buộc xuất hiện không là ràng buộc required riêng; một trường có thể vừa required vừa nullable. Trong Pydantic v2, annotation str | None không có default vẫn có thể là trường bắt buộc.',
23:'Required yêu cầu key xuất hiện, không tự cấm null. Null có hợp lệ hay không do schema của giá trị quyết định. Thiếu key và có key với null là hai trường hợp khác nhau, cần fixture riêng.',
25:'Schema chỉ kiểm các ràng buộc được khai báo và validator thực thi. Một mã hóa đơn đúng regex hoặc nhãn hợp enum vẫn có thể không được nguồn hỗ trợ. Structured output cũng cần xử lý refusal/incomplete và kiểm nội dung nghiệp vụ; không tự coi schema-pass là task-pass.',
26:'Pydantic validate dữ liệu theo model và cấu hình; mặc định có thể chuyển kiểu, không tự là strict validation. Cần quyết định strictness, extra fields và validators nghiệp vụ, rồi kiểm các ca lỗi. Nó không tự gọi LLM hoặc chứng minh dữ liệu đã validate là đúng sự thật.',
28:'Ngày kết thúc không trước ngày bắt đầu là quan hệ nghiệp vụ; cần validator hoặc bước kiểm đã định. Parse JSON chỉ kiểm cú pháp, còn một chuỗi trông như ngày vẫn có thể không phải ngày lịch hợp lệ.',
30:'JSON bị cắt không đáp ứng hợp đồng của phản hồi hoàn chỉnh. Kiểm trạng thái/stop reason, budget và nhánh lỗi; có thể retry có giới hạn theo hợp đồng nhưng không tự nối thêm dấu ngoặc rồi xem nội dung đã đúng. Một số trường trong prefix đúng không chứng minh cả kết quả hoàn tất.',
33:'Báo accuracy từng trường với mẫu số và chính sách rõ cho thiếu trường, null hợp lệ, refusal và timeout; có thể báo coverage riêng. Không chỉ chấm các trường model đã trả đúng schema rồi bỏ ca khó. Macro và tổng có trọng số là hai cách gộp khác nhau, phải ghi cách dùng.',
34:'Lưu phiên bản prompt, model/config, dataset/rubric, mã và dependency cần thiết; nếu phù hợp lưu response/usage an toàn để truy vết. Các thông tin này giúp tái chạy nhưng không bảo đảm dịch vụ model bên ngoài sinh y hệt hoặc giữ nguyên giá/hành vi.',
36:'Enum đã định chỉ cho low/normal/high nên critical phải đi nhánh validation error, sửa có budget hoặc chuyển người kiểm theo hợp đồng. Không âm thầm mở enum hay bỏ ca khỏi eval. Một lần sửa cũng cần validate lại và giữ dấu vết an toàn, không ghi secret/PII thô.',
37:'So hai prompt trên cùng tập, rubric và điều kiện model/config tương ứng để giảm nhiễu do dữ liệu. Nếu đầu ra ngẫu nhiên, dùng cách lặp/báo biến thiên phù hợp. Tập dùng điều chỉnh không còn là final test giữ riêng; không tối ưu prompt liên tục trên test rồi nhận đó là đánh giá độc lập.',
38:'Chuỗi ngày hoặc annotation format chưa chắc được validator kiểm ngày lịch; phải bật cơ chế kiểm format phù hợp hoặc parse sang kiểu date và kiểm quan hệ nghiệp vụ. 31/02 không phải ngày hợp lệ. Không sửa lỗi đó bằng Content-Type hoặc tăng token.',
40:'Khi nguồn không có mã, dùng null/trạng thái thiếu bằng chứng nếu schema cho phép và theo rubric. Nếu schema chưa biểu diễn được tình huống này thì sửa hợp đồng có chủ đích; không bịa mã từ regex, few-shot hoặc customer_id. Abstention cũng phải được chấm theo nhiệm vụ, không tự loại khỏi mẫu số.'
}
OPTION_EDITS={
2:{1:'Request này chưa truyền hoặc tham chiếu lịch sử/state chứa tên Lan; cần dùng đúng cơ chế context của API'},
8:{1:'Vector có thể gần về chủ đề hoàn tiền nếu model đa ngôn ngữ phù hợp; cần kiểm trên dữ liệu thật'}
}
NOTES=[
'Phí cần so usage/model/request; sửa khẳng định temperature không ảnh hưởng token.',
'Sửa đáp án khái quát stateless; phân biệt context với state do dịch vụ quản lý.',
'Sampling thấp giảm ngẫu nhiên khi được hỗ trợ, không bảo đảm đúng/lặp tuyệt đối.',
'Grounding giảm rủi ro, vẫn cần kiểm nguồn và abstention.',
'RAG phù hợp freshness, không tự bảo đảm quyền/version hoặc cấm fine-tuning.',
'Context budget không gồm trọng số; giới hạn và reasoning tùy model.',
'Retrieval cần eval, không mặc định chọn đúng hoặc long context luôn kém.',
'Hai ngôn ngữ và nghĩa gần chủ đề, không cùng nghĩa chính xác; stem cần duyệt riêng.',
'Unit norm hai phía cho dot=cosine; không cam kết ANN/latency.',
'Khác chiều/không gian không thể trộn trực tiếp; cặp encoder cần tương thích.',
'Truncated output cần xử lý budget và trạng thái, không thêm ngoặc rồi coi thành công.',
'Citation có thể sai; temperature0 và model lớn không xóa hallucination.',
'Token là đơn vị xử lý/usage phổ biến, không suy mọi dòng phí đều một giá.',
'Đa dạng là xu hướng sampling, không bảo đảm năm tiêu đề khác nhau.',
'Context không tự cập nhật trọng số; lưu state và training về sau là việc riêng.',
'Attention tổng hợp value, không là oracle xác minh sự thật.',
'Tổng trọng số0.25×2+0.75×6=5; kiểm số học cục bộ.',
'Key vector tính liên quan, không là secret API.',
'Causal mask chặn vị trí tương lai, không chặn mọi prompt injection.',
'Logit là điểm trước chuẩn hóa, không là HTTP status.',
'Softmax cần ổn định số học; tổng1 không là độ đúng factual.',
'Nullable và required độc lập; chạy fixture Pydantic v2.',
'Missing key khác explicit null, chạy fixture schema.',
'Enum giới hạn giá trị, không chứng minh label đúng nguồn.',
'Schema-pass không là task-pass; xử lý refusal/incomplete riêng.',
'Pydantic có coercion mặc định, strictness phải chọn rõ.',
'Type hints không tự áp runtime checks trong mọi hàm.',
'Quan hệ hai ngày là business validation, khác JSON parse.',
'Abstention theo rubric và giữ mẫu số đã định.',
'Prefix JSON không là phản hồi hoàn chỉnh.',
'Adapter tách coupling, đổi model vẫn cần eval.',
'Replay kiểm ứng dụng với output ghi sẵn, không model quality mới.',
'Field accuracy cần denominator/coverage và chính sách missing/timeout.',
'Versioning giúp truy vết, không bảo đảm API trả y hệt.',
'Pretraining cập nhật tham số; inference không đồng nghĩa gọi HTTP.',
'Không mở enum hoặc bỏ case lỗi âm thầm; retry cần budget.',
'Cùng dataset/rubric/config; không tune final test.',
'Format date có thể chỉ là annotation; chạy kiểm lịch với validator bật.',
'Inject client mock để phủ các nhánh, không gọi mạng với key giả.',
'Thiếu nguồn cần null/status hợp schema, không mượn ID từ example.'
]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(q):return 's_'+hashlib.sha1(('ai-eng\0llm-basics\0'+q['stem'].strip()).encode()).hexdigest()[:16]


def main():
    OUT.mkdir(exist_ok=True);p=ROOT/'questions/llm-basics.yaml';snapshot=OUT/'before.json'
    assert not snapshot.exists(),'Inspect existing snapshot; do not apply twice'
    first=ROOT/'practice/runtime-evidence/foundation-question-review'
    foundation=json.loads((first/'check.json').read_text(encoding='utf-8'))
    baseline=json.loads((first/'before.json').read_text(encoding='utf-8'))
    assert sha(ROOT/'questions/foundations.yaml')==foundation['source_sha256']
    assert all(sha(ROOT/n)==h for n,h in baseline['protected_sources'].items())
    paths=[ROOT/'track.yaml',ROOT/'path.yaml']
    for folder,ext in [('decks','*.yaml'),('questions','*.yaml'),('learn','*.yaml'),('library','*.md')]:paths+=sorted((ROOT/folder).glob(ext))
    old=yaml.safe_load(p.read_text(encoding='utf-8'));new=copy.deepcopy(old)
    before=dict(before=old,before_text=p.read_text(encoding='utf-8'),before_sha256=sha(p),
                protected_sources={str(x.relative_to(ROOT)).replace('\\','/'):sha(x) for x in paths if x!=p})
    snapshot.write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    assert len(old['questions'])==len(NOTES)==40
    rng=random.Random(20261205);single_count=sum(q['type']=='single' for q in old['questions'])
    targets=[i%4 for i in range(single_count)];rng.shuffle(targets);rows=[];j=0
    for i,(a,b,note) in enumerate(zip(old['questions'],new['questions'],NOTES),1):
        for index,value in OPTION_EDITS.get(i,{}).items():b['options'][index]=value
        if b['type']=='single':
            distractors=[n for n in range(4) if n!=a['answer']];rng.shuffle(distractors)
            position=targets[j];j+=1;distractors.insert(position,a['answer'])
            b['options']=[b['options'][n] for n in distractors];b['answer']=position
        elif b['type']=='multi':
            order=list(range(len(b['options'])));rng.shuffle(order)
            b['options']=[b['options'][n] for n in order];b['answer']=sorted(order.index(n) for n in a['answer'])
        if i in EDITS:b['explanation']=EDITS[i]
        assert sid(a)==sid(b)
        rows.append(dict(number=i,id=sid(a),old=a,after=b,review_note=note,
                         changed_fields=[k for k in a if a[k]!=b[k]],
                         correct_option_text_changed=i in OPTION_EDITS))
    p.write_text(yaml.safe_dump(new,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    q8=old['questions'][7];proposed='Hai cụm “hoàn trả tiền” (tiếng Việt) và “refund policy” (tiếng Anh) được embed bằng cùng một model đa ngôn ngữ. Kỳ vọng hợp lý nhất là gì?'
    pending=dict(number=8,old_id=sid(q8),proposed_id=sid(dict(stem=proposed)),old_stem=q8['stem'],proposed_stem=proposed,
        reason='Stem gọi cả hai cụm là tiếng Việt dù cụm thứ hai là tiếng Anh; sửa mô tả ngôn ngữ, không tạo một câu thay thế trùng ý mới.',approval_received=False,applied=False)
    (OUT/'pending-stem.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(reviewed_questions=40,rows=rows,explanations_changed=len(EDITS),correct_option_text_corrections=[2,8],
        source_sha256=sha(p),before_snapshot_sha256=sha(snapshot),helper_sha256=sha(Path(__file__)),
        single_answer_positions=dict(Counter(q['answer'] for q in new['questions'] if q['type']=='single')),
        id_changes=0,stem_changes=0,difficulty_changes=0,pending_stem_changes=1,seeded=False,deployed=False)
    (OUT/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))


if __name__=='__main__':main()
