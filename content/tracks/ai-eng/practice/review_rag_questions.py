"""Review all existing RAG questions without changing stems, IDs or rubric weights."""
from pathlib import Path
from collections import Counter
import copy
import hashlib
import json
import random
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/rag-question-review'
EDITS={
1:'Đây là thứ tự điển hình của RAG dựa trên dense-vector index trong bài: ingest/chunk/embed/index, rồi retrieve/augment/generate khi hỏi. RAG không bắt buộc mọi hệ dùng embedding hoặc chỉ có hai pha offline/online; hệ lexical, cập nhật liên tục hoặc truy hồi nhiều lượt có thể khác. Chọn phương án phù hợp pipeline đang học, không coi đó là định nghĩa duy nhất của mọi RAG.',
2:'Ưu tiên giữ nguyên đơn vị Q&A và cấu trúc tài liệu; overlap phù hợp có thể giữ ngữ cảnh ở biên. Không tăng overlap vô hạn: nó tạo bản gần trùng, tốn index/context và cần kiểm độ phủ/chi phí. Đánh giá bằng các câu hỏi bị cắt trong tình huống, không mặc định mọi FAQ phải có cùng chunk size.',
3:'BM25/hybrid là hướng thử hợp lý cho mã lỗi vì thành phần lexical giúp tìm token/mã chính xác. Cần kiểm analyzer có giữ ERR_4021 hay tách/làm mất dấu và cách fusion/rerank; không hứa cứ thêm BM25 là tìm đúng mọi mã hoặc không cần eval.',
4:'RRF cộng đóng góp từ thứ hạng của cùng document ID trong các danh sách, thường dạng 1/(c+rank). Hằng c của fusion khác số kết quả top-k. Nó tránh cộng trực tiếp hai thang điểm khác nhau nhưng không bảo đảm chất lượng cao hơn mọi cách gộp; cần identity nhất quán, xử lý danh sách thiếu ứng viên và đo trên cùng tập.',
5:'Chunk đúng đã ở candidate pool nên reranker là hướng thử để cải thiện thứ tự trước khi chọn context. Cross-encoder không bảo đảm đưa chunk đúng lên đầu và không lấy lại được chunk ngoài pool; so ranking metric, chất lượng câu trả lời và latency/cost. Giảm pool xuống5 trước khi rerank có thể loại mất bằng chứng đang ở hạng20–40.',
6:'Quyền phải được gán từ hệ thống tin cậy và kiểm ở backend trước khi nội dung vượt ranh giới được phép, gồm retrieve/rerank/context/cache/citation. Metadata ACL chỉ hữu ích khi đúng, còn hiệu lực và được áp ở mọi đường đọc; prompt không là cơ chế phân quyền. Không lấy ACL tự khai trong tài liệu hoặc tenant_id do người dùng gửi làm nguồn quyền.',
7:'Recall@10 thấp là tín hiệu ưu tiên chẩn đoán retrieval vì phép đo đã tách chất lượng khi có bằng chứng; chưa đủ để khẳng định generation luôn tốt hoặc mọi lỗi do retrieval. Recall trung bình0.55 không đồng nghĩa chỉ55% câu có hit: nhiều câu cần nhiều nguồn có thể cùng hit nhưng thiếu bằng chứng. Kiểm gold labels, hit/recall/ranking và slice, rồi thay từng yếu tố và đo lại.',
10:'Đối chiếu judge với nhãn người trên mẫu đại diện, gồm ca sai/ngoài nguồn và các nhóm khó; khóa hoặc ghi phiên bản rubric, prompt, model/config và kiểm drift. Nhãn người cũng cần hướng dẫn và hòa giải bất đồng. Điểm đồng thuận hoặc một lần chạy không tự bảo đảm judge đúng trên mọi ca tương lai.',
11:'Ingest cần metadata tin cậy, kiểm chất lượng parse/OCR và đồng bộ add/update/delete theo định danh nguồn. Incremental re-embed thường đủ khi chỉ nội dung một nguồn đổi, nhưng đổi embedding model, parser/chunking hoặc cấu trúc index có thể cần rebuild rộng hơn. Xóa/upsert phải có version và retry không làm hồi sinh bản cũ.',
12:'Sync/index stale là giả thuyết đầu tiên hợp lý trong các lựa chọn, không phải kết luận từ câu trả lời cũ. Truy trace source version, sync watermark, index snapshot, context thực và cache; tài liệu mới ở nguồn chưa chứng minh index hoặc cache đã cập nhật đúng.',
13:'Top-k nearest không bảo đảm liên quan, và backend có thể trả ít hơn k do filter, threshold hoặc thiếu dữ liệu. Thiết kế no-answer cần tín hiệu retrieval, rubric và nhánh abstention được đo bằng ca có/không có đáp án. Threshold phải được hiệu chỉnh theo model/dữ liệu; chỉ dặn model hoặc đặt một ngưỡng similarity không là bảo đảm hết bịa.',
14:'Chỉ dẫn độc trong tài liệu là indirect prompt injection. Coi nguồn là dữ liệu không tin cậy, tách instructions, hạn chế tool/quyền mạng, kiểm hành động ở backend và yêu cầu xác nhận khi phù hợp. Bọc thẻ hoặc lọc đầu ra một mình không bảo đảm an toàn; không thử gửi dữ liệu thật đến địa chỉ trong tài liệu.',
15:'Với Postgres đã có và nhu cầu JOIN, pgvector là ứng viên khởi đầu để giảm thêm hệ thống vận hành. Số200nghìn chunk không tự chứng minh đủ RAM, recall, concurrency hoặc chi phí; kiểm dimension, index/filter, backup và tải đại diện. Không kết luận pgvector luôn rẻ/nhanh hơn mọi vector service.',
16:'Với pgvector approximate index, filter có thể làm số dòng còn lại thấp hơn LIMIT. README có iterative scan từ0.8.0 để quét thêm trong giới hạn cấu hình; tăng ef_search, partial index hoặc partition là các hướng theo workload. Không cách nào tự tạo thêm dữ liệu nếu tenant thật sự có dưới10 dòng; kiểm phiên bản, plan và recall.',
17:'Ở giới hạn HNSW được README pgvector mô tả, vector hỗ trợ đến2000 chiều và halfvec đến4000; đây là giới hạn index/type tương ứng, không phải mọi vector lưu trữ đều chỉ2000. 3072 chiều có thể cần halfvec expression/index và query cast/operator phù hợp, hoặc giảm chiều được encoder hỗ trợ rồi rebuild/eval; không cắt tùy ý và hứa chất lượng giữ nguyên.',
18:'Index đồng bộ từ bảng là lựa chọn đáng cân nhắc để giảm tự viết sync, nhưng cần kiểm loại sync, freshness, delete và quyền endpoint/index. Không suy quyền bảng, row filter hoặc column mask tự được kế thừa đầy đủ sang mọi vector service. Ví dụ Databricks yêu cầu kiểm giới hạn quyền index và thiết kế ACL ứng dụng phù hợp; tích hợp governance không thay kiểm quyền end-to-end.',
19:'Pha loãng chủ đề là một giả thuyết phù hợp khi chunk dài kém khớp, không kết luận nguyên nhân chỉ từ kích thước. Kiểm embedding input limits, truncation, boundaries, query/gold set và thử cấu trúc/parent-child; đo cùng dữ liệu và ngân sách trước quyết định.',
20:'Phòng thủ nhiều lớp gồm coi nguồn là dữ liệu không tin cậy, quyền tối thiểu, nguồn được kiểm và kiểm hành động/đầu ra. Thẻ phân cách không là sandbox hoặc cơ chế quyền. Temperature không thay các biện pháp này và không được dùng làm bằng chứng đã chặn prompt injection.',
22:'Gợi ý dàn ý: chốt yêu cầu và rubric; tạo tập có nhãn, ca ngoài kho và split phù hợp; kiểm parse/freshness/ACL trước, đo retrieval và generation tách rồi end-to-end; thử từng thay đổi với quality/latency/cost và artifact tái chạy. Không mặc định phần lớn lỗi nằm ở retrieval khi chưa có số đo. Judge cần đối chiếu người; giữ final test riêng và nêu phần chưa chạy.',
25:'Manifest nên ghi nguồn, phiên bản/hash, trạng thái parse/embed/index/delete và lỗi được phân loại để đối soát. Một dòng đã nhận nguồn không chứng minh mọi bước hoặc mọi chunk đã publish; cần liên kết với trạng thái hoàn tất và đối soát version an toàn.',
26:'Tombstone biểu diễn việc xóa theo định danh/version để lan truyền tới index, cache và dữ liệu dẫn xuất theo chính sách. Nó không tự xóa backup hoặc bản sao bên ngoài; cần retention/cleanup/retry chống dữ liệu cũ hồi sinh và chứng cứ xử lý.',
27:'Theo bài thực hành, Hit@5 của một query là1 nếu có ít nhất một nguồn đúng trong top5, ngược lại0; trung bình trên queries là hit rate. Recall phải đo phần nguồn liên quan thu hồi được theo định nghĩa đã chốt, không đồng nhất một hit với đủ mọi bằng chứng.',
28:'Citation span phải hỗ trợ chính khẳng định được gắn, đủ ngữ cảnh và đúng version/quyền. Link đúng chủ đề hoặc mở được không chứng minh số liệu/nội dung trong câu trả lời. Nguồn cũng có thể sai hoặc mâu thuẫn; groundedness không đồng nghĩa correctness ngoài đời.',
30:'Context packing chọn/sắp bằng chứng trong token budget, giữ provenance và quyền. Cần khử bản gần trùng có kiểm, giữ đủ đoạn cho câu đa nguồn và kiểm truncation; thêm thật nhiều chunk hoặc xóa metadata để tiết kiệm token không tự cải thiện đầu ra.',
31:'Snapshot cố định nội dung/index/config phù hợp giúp so hai phiên bản trên cùng căn cứ. Vẫn cần khóa queries/rubric và ghi model/config; snapshot không làm dịch vụ generation tất định. Không dùng snapshot lịch sử như cách bỏ qua thu hồi quyền hoặc yêu cầu xóa đang có hiệu lực.',
33:'Xóa ở nguồn cần lan truyền tới index, cache và các sản phẩm dẫn xuất được quản lý, kèm version/invalidation và đối soát. Kiểm cả context/citation và cache theo tenant/quyền; TTL chỉ là giới hạn stale có điều kiện, không thay thu hồi quyền hoặc xác nhận xóa đã hoàn tất.',
35:'Kiểm parser và độ phủ bảng trước vì không thể trích bằng chứng từ phần nguồn đã bị bỏ. Model có thể đoán hoặc dùng kiến thức khác nhưng đó không là bằng chứng từ bảng gốc; không nhận suy đoán đúng là parser đã hoạt động. Giữ ca lỗi vào quarantine và sửa/đối soát rồi index lại.',
36:'Khử trùng theo source/version/span hoặc nội dung phù hợp trước packing giúp tránh hai bản sao chiếm context. Không gộp mọi đoạn giống chữ nếu chúng có quyền, thời điểm hoặc nghĩa khác; giữ provenance nhiều nguồn và kiểm nguồn thứ hai có được thu hồi thật không.',
37:'Một trong hai tài liệu liên quan cho hit1 nhưng chưa đủ bằng chứng. Nếu hai tài liệu đều bắt buộc và mỗi nguồn chỉ tính một lần, recall theo nguồn là1/2; còn cần kiểm generation có kết hợp đúng hai nguồn. Không dùng số chunk trùng của nguồn đầu để tăng độ phủ giả.',
38:'So end-to-end trên cùng queries/rubric, snapshot và budget, gồm context đủ/thiếu/nhiễu và số ca timeout. Hit tăng chưa chứng minh câu trả lời tốt hơn; chunk dài có thể gây nhiễu hoặc truncation nhưng cần trace/test để chẩn đoán, không suy nguyên nhân tuyệt đối.',
39:'Giảm candidate pool là thử nghiệm có trade-off recall/rerank/latency cần đo trên cùng tải và queries. p95 cần đủ mẫu/điều kiện rõ; không chỉ đổi sang p50 để che chậm hoặc bỏ ACL. Cũng kiểm batching/concurrency/budget nếu thích hợp, không hứa pool nhỏ luôn giữ chất lượng.',
40:'Hash nội dung đã định cùng source version phản ánh thay đổi tốt hơn hash tên file. Cần nêu hash raw bytes hay canonical content và giữ metadata quyền/parser/model riêng; hash không đổi chưa chứng minh quyền hoặc mọi trạng thái xử lý không đổi. Timestamp request không là version nội dung.',
41:'Cố định snapshot cùng query/rubric/config rồi so cả hai; nếu cần đánh giá freshness thì làm một thí nghiệm riêng có mốc thời gian rõ. Không đóng băng snapshot để bỏ qua thay đổi quyền/xóa hiện hành hoặc dùng final test để chọn cấu hình liên tục.',
42:'ACL phải được gán/kiểm từ hệ thống quyền tin cậy, gắn với danh tính và chính sách server. Văn bản upload không tự cấp quyền public; metadata có tên ACL cũng không trở nên tin cậy chỉ vì nằm ngoài body. Kiểm quyền lại khi có thay đổi và ở mọi đường phục vụ dữ liệu.',
44:'Build index/config mới tương thích, kiểm dữ liệu và eval rồi chuyển routing có kiểm soát; rollback phải giữ cặp query encoder/index cùng version. Cần chứng minh atomicity hoặc điều phối chuyển, kiểm delete/ACL/cache và tránh hồi sinh dữ liệu cũ. Không mặc định đổi tên collection là phát hành nguyên tử.',
45:'Giữ tiêu đề/đơn vị cấu trúc gắn với đoạn liên quan có thể sửa thiếu ngữ cảnh ở biên; thử trên các ca bị ảnh hưởng và theo dõi duplicate/token cost. Không mặc định sao tiêu đề vào mọi chunk hoặc tăng overlap luôn tốt hơn.',
46:'Kiểm no-answer rubric, tín hiệu retrieval và nhánh abstention trên ca có/không có bằng chứng; similarity thấp không phải xác suất câu trả lời sai đã được hiệu chỉnh. Không bỏ ca ngoài nguồn khỏi test hoặc coi prompt dặn nói không biết là đủ.',
47:'Cố định corpus, embeddings, queries và metric, đồng thời ghi filter, index parameters, concurrency, warm/cold state và phần cứng. So quality/latency/memory trong ngân sách; không kết luận một DB tốt hơn chỉ từ một ảnh dashboard hoặc cấu hình mặc định khác nhau.',
48:'Báo source/index version, lần sync và độ trễ đo được, phân biệt tài liệu còn hiệu lực với nội dung mới chưa searchable. Timestamp mới không chứng minh dữ liệu đã có hoặc đúng quyền; cần kiểm lỗi/lag theo nguồn và chính sách freshness cho câu trả lời.',
50:'Trace cho thấy cấu hình encoder/index không khớp; kiểm hợp đồng tương thích và phục hồi cả bundle config/dữ liệu/cache liên quan, không chỉ prompt. Tên model A/B khác nhau không tự chứng minh mọi cặp encoder đều không tương thích, nhưng tình huống rollback này thiếu bằng chứng tương thích và phải kiểm trước khi phục vụ.'
}
NOTES=[
'Thứ tự dense RAG điển hình, không định nghĩa duy nhất mọi kiến trúc RAG.',
'Q&A boundary và overlap có chi phí/duplicate; cần giữ đơn vị ý.',
'Mã lỗi cần lexical/analyzer phù hợp, hybrid không bảo đảm match.',
'RRF dựa rank và ID, constant khác top-k; chạy reference.',
'Reranker không bảo đảm nâng chunk đúng và không cứu candidate bị loại.',
'ACL metadata cần nguồn tin cậy và kiểm mọi đường đọc/cache.',
'Recall0.55 không tương đương hit55%; chẩn đoán tầng, không suy generation hoàn hảo.',
'Faithfulness khác factual correctness; số không có context là thiếu hỗ trợ.',
'Bám nguồn nhưng lạc đề làm relevance thấp, không lẫn recall.',
'Judge cần nhãn người/rubric/version và kiểm drift, không một lần xác nhận vĩnh viễn.',
'Incremental sync cần add/update/delete; đổi model/chunker có thể cần rebuild.',
'Index stale là giả thuyết; còn kiểm context/cache trace.',
'Top-k có thể ít hơn k và nearest không là relevant; threshold cần hiệu chỉnh.',
'Indirect injection cần nhiều lớp và hạn chế hành động, không chỉ delimiter.',
'pgvector là ứng viên theo workload, không lấy200k làm capacity guarantee.',
'Filter approximate scan có thể hụt LIMIT; kiểm phiên bản/scan budget và số dòng thật.',
'Tách giới hạn HNSW vector/halfvec khỏi kiểu lưu trữ; query cast/index phải tương ứng.',
'Sync không tự kế thừa mọi row/column control; kiểm index ACL thật.',
'Chunk dài pha loãng chỉ là giả thuyết, kiểm truncation/gold trước.',
'Prompt boundary không là security boundary; temperature không là biện pháp kiểm quyền.',
'BM25 là lexical scoring, giữ accepted spellings; chấm text qua worker.',
'Rubric10điểm giữ trọng số, sửa lời giải không có số liệu về phần lớn lỗi.',
'Source ID ổn định khác offset/index position hoặc similarity.',
'Version không tự cấp quyền hay tăng recall bằng duplication.',
'Manifest cần phân biệt nhận nguồn với publish thành công.',
'Tombstone cần truyền xóa, không tự xóa mọi backup/bản ngoài.',
'Hit theo query khác recall nhiều nguồn; chạy phản ví dụ.',
'Citation cần hỗ trợ claim cụ thể, không chỉ đúng domain/chủ đề.',
'Quarantine giữ lỗi có trạng thái, không âm thầm tính đã nạp.',
'Packing giữ đủ nguồn/budget/quyền, không chỉ tăng số chunk.',
'Snapshot giúp reproducibility nhưng không được bỏ qua revocation.',
'Encoder compatibility không sửa bằng tăng top-k; gần LLM Q10.',
'Delete cần tới cache/derived data, không chỉ index.',
'Tenant filter lấy identity/policy server, không prompt.',
'Parser mất bảng là lỗi bằng chứng; model đoán không khôi phục parser.',
'Dedup phải giữ source/version/ACL/provenance phù hợp.',
'Hit1 vẫn recall1/2 khi cần hai nguồn, không đếm bản sao tăng recall.',
'End-to-end quality/budget quyết định, hit tăng chưa đủ.',
'Candidate-pool trade-off cần p95 đủ mẫu và tải rõ.',
'Content hash cần canonicalization policy và metadata riêng.',
'So config cần cùng snapshot, freshness là thí nghiệm khác.',
'ACL nhãn tự khai ngoài body vẫn không tin cậy.',
'Citation link hợp lệ không hỗ trợ số tiền mới được bịa.',
'Release cần chuyển cấu hình tương thích, rollback giữ delete/ACL.',
'Title boundary là cùng nhóm lỗi structural chunk, còn rà trùng Q2.',
'No-answer cùng nhóm quyết định Q13; chưa coi hết trùng.',
'So DB cần filter/parameters/hardware/tải và cold/warm.',
'Freshness có version/time/lag, không đổi ngày hiển thị để giả cập nhật.',
'ACL là release gate độc lập, quality không bù rò quyền.',
'Rollback encoder/index bundle cần hợp đồng, không chỉ prompt.'
]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(q):return 's_'+hashlib.sha1(('ai-eng\0rag\0'+q['stem'].strip()).encode()).hexdigest()[:16]


def main():
    OUT.mkdir(exist_ok=True);p=ROOT/'questions/rag.yaml';snapshot=OUT/'before.json';assert not snapshot.exists()
    chain=json.loads((ROOT/'practice/runtime-evidence/question-review-chain.json').read_text(encoding='utf-8'))
    assert chain['reviewed_questions']==90 and all(sha(ROOT/n)==h for n,h in chain['source_sha256'].items())
    old=yaml.safe_load(p.read_text(encoding='utf-8'));new=copy.deepcopy(old);assert len(old['questions'])==len(NOTES)==50
    before=dict(before=old,before_text=p.read_text(encoding='utf-8'),before_sha256=sha(p),
                protected_sources={n:h for n,h in chain['source_sha256'].items() if n!='questions/rag.yaml'},prior_chain=chain)
    snapshot.write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    rng=random.Random(20261206);count=sum(q['type']=='single' for q in old['questions'])
    positions=[i%4 for i in range(count)];rng.shuffle(positions);j=0;rows=[]
    for i,(a,b,note) in enumerate(zip(old['questions'],new['questions'],NOTES),1):
        if b['type']=='single':
            order=[n for n in range(4) if n!=a['answer']];rng.shuffle(order);order.insert(positions[j],a['answer']);j+=1
            b['options']=[a['options'][n] for n in order];b['answer']=order.index(a['answer'])
        elif b['type']=='multi':
            order=list(range(4));rng.shuffle(order);b['options']=[a['options'][n] for n in order];b['answer']=sorted(order.index(n) for n in a['answer'])
        if i in EDITS:b['explanation']=EDITS[i]
        assert sid(a)==sid(b)
        rows.append(dict(number=i,id=sid(a),old=a,after=b,review_note=note,changed_fields=[k for k in a if a[k]!=b[k]]))
    p.write_text(yaml.safe_dump(new,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    result=dict(reviewed_questions=50,rows=rows,explanations_changed=len(EDITS),source_sha256=sha(p),
        before_snapshot_sha256=sha(snapshot),helper_sha256=sha(Path(__file__)),id_changes=0,stem_changes=0,
        rubric_changed=False,difficulty_changes=0,single_answer_positions=dict(Counter(q['answer'] for q in new['questions'] if q['type']=='single')),
        seeded=False,deployed=False)
    (OUT/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    essay='Tôi tạo tập câu hỏi có nguồn/đáp án và ca ngoài kho, tách tập điều chỉnh với test giữ riêng. Tôi kiểm parser, phiên bản tài liệu và quyền trước; đo hit, recall, thứ hạng và chất lượng câu trả lời tách riêng. Sau đó thử một thay đổi mỗi lần trên cùng snapshot, báo latency và chi phí. Tôi lưu rubric, trace an toàn và các lỗi còn lại; kiểm judge bằng mẫu nhãn người, không gọi replay là model quality thật.'
    (OUT/'essay-fixtures.json').write_text(json.dumps({sid(new['questions'][21]):{'response':essay,'score':8,'feedback':'Fixture kiểm delegation rubric; không phải điểm AI thật.'}},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))


if __name__=='__main__':main()
