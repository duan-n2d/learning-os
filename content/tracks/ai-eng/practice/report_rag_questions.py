"""Record the RAG review and its source-matched cumulative coverage."""
from pathlib import Path
import copy
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/rag-question-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    review=read(OUT/'review.json');check=read(OUT/'check.json');before=read(OUT/'before.json')
    native=read(OUT/'native-references.json');prior=before['prior_chain']
    assert check['passed'] and native['passed'] and sha(ROOT/'questions/rag.yaml')==check['source_sha256']
    assert check['source_sha256']==review['source_sha256']==native['source_sha256']
    assert all(sha(ROOT/p)==h for p,h in before['protected_sources'].items())
    assert all(x['exit_code']==0 and sha(ROOT/x['log'])==x['sha256'] for x in check['commands'])
    assert prior['ui_sha256']==check['ui_sha256']==sha(ROOT.parents[2]/'src/screens/Exam.tsx')
    llm_out=ROOT/'practice/runtime-evidence/llm-question-review'
    historical={}
    for name,receipt in [('check_question_bank_grading.mjs','worker-grading.json'),('check_question_bank_review.py','check.json')]:
        p=llm_out/('harness-before-rag-'+name);expected=read(llm_out/receipt)['helper_sha256']
        assert sha(p)==expected
        historical[str(p.relative_to(ROOT)).replace('\\','/')]=expected
    llm=read(llm_out/'review.json')['rows'];pairs=[]
    for keep,replace,reason in [(2,45,'Cùng sửa mất ngữ cảnh tại biên bằng chunk theo cấu trúc/tiêu đề.'),
        (13,46,'Cùng chọn no-answer/abstention thay vì ép trả lời khi retrieval không đủ bằng chứng.'),
        (28,43,'Cùng kiểm citation phải hỗ trợ claim, không chỉ có link cùng chủ đề.'),
        (31,41,'Cùng cố định snapshot để so cấu hình; cần nhiệm vụ khác nếu giữ cả hai như câu độc lập.')]:
        a=review['rows'][keep-1];b=review['rows'][replace-1]
        pairs.append(dict(keep=dict(bank='rag',number=keep,id=a['id'],stem=a['after']['stem']),candidate_replace=dict(bank='rag',number=replace,id=b['id'],stem=b['after']['stem']),reason=reason,applied=False,approval_received=False,replacement_stem_proposed=False))
    a=llm[9];b=review['rows'][31]
    pairs.append(dict(keep=dict(bank='llm-basics',number=10,id=a['id'],stem=a['after']['stem']),candidate_replace=dict(bank='rag',number=32,id=b['id'],stem=b['after']['stem']),reason='Cùng kiểm query/document encoder compatibility khi đổi model; câu RAG không có điều kiện khác rõ để tạo quyết định mới.',applied=False,approval_received=False,replacement_stem_proposed=False))
    (OUT/'semantic-candidates.json').write_text(json.dumps(dict(rows=pairs,fully_duplicate_free=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Review 50 câu RAG', '',
        'Đã đọc từng stem/options/answer/explanation của50 câu. Sửa40 lời giải, đổi thứ tự lựa chọn và cập nhật '
        'answer tương ứng; giữ mọi lựa chọn, nội dung đáp án đúng, stem, type, difficulty, thứ tự câu và ID. '
        'Rubric10điểm của Q22 giữ nguyên. Không từ đủ số câu suy đã hết trùng ý hoặc đã hiệu chỉnh difficulty.', '',
        '## Các sửa chính', '',
        '- Reranker không bảo đảm nâng chunk đúng và không phục hồi candidate đã bị loại; top-k nearest không có nghĩa '
        'đủ k kết quả hoặc có liên quan. Threshold và pool size cần eval.',
        '- Recall trung bình không phải tỷ lệ query có ít nhất một hit. Tách relevance, faithfulness, correctness và '
        'chất lượng có điều kiện; không mặc định generation tốt trên mọi slice.',
        '- Sync từ bảng không tự kế thừa mọi row/column control; ACL phải có nguồn tin cậy và được kiểm ở retrieval, '
        'rerank, packing, cache và citation. Prompt/metadata tự khai không cấp quyền.',
        '- Incremental sync/rebuild, tombstone/cache invalidation, snapshot/release/rollback cần version và kiểm quyền hiện hành. '
        'Không dùng snapshot lịch sử để bỏ qua thu hồi quyền hoặc khôi phục dữ liệu đã xóa.',
        '- Q22 bỏ phát biểu không có số đo rằng phần lớn lỗi RAG nằm ở dữ liệu/retrieval; yêu cầu đo và chẩn đoán trước. '
        'Các câu lựa chọn công nghệ chỉ là ứng viên theo workload, không capacity/latency guarantee.', '',
        '## Từng câu', '', '| Câu | Nhận xét | Trường thay đổi |', '|---|---|---|']
    for r in review['rows']:lines.append(f"| Q{r['number']} | {r['review_note']} | {', '.join(r['changed_fields']) or 'Giữ'} |")
    lines += ['', '## Các nhóm nghi trùng chưa áp dụng thay thế', '',
        'Năm nhóm mới: **RAG Q2/Q45, Q13/Q46, Q28/Q43, Q31/Q41; LLM Q10/RAG Q32**. '
        'Cộng năm nhóm của hai bank trước thành10 nhóm đang mở trong140 câu đã đọc. '
        'Đây là ứng viên review theo quyết định cần làm, chưa xóa/gộp hoặc tự duyệt đổi stem/ID. '
        'Đề thay phải kiểm kỹ năng khác, không chỉ đổi tên/số. '
        '[ID/stem và lý do](practice/runtime-evidence/rag-question-review/semantic-candidates.json).', '',
        '## Kiểm thực hành', '',
        'RRF reference dùng hai ranking A/B/C và B/C/A, constant60 cho thứ tự fusion B/A/C. '
        'Hai query đều có hit, nhưng một query lấy1/10 nguồn và query kia lấy10/10: macro recall0.55, hit rate1. '
        'Đó là phản ví dụ cho việc gọi recall55% là chỉ55% query có kết quả đúng.', '',
        'Lexical reference hiện có trả đúng tenant từ corpus giả. SQLite trong bộ nhớ tái hiện cache chỉ theo query '
        'lấy nhầm tenant; lọc theo tenant/current source version/deleted flag ngăn trả trong fixture. '
        'Tombstone ở source vẫn để lại raw cache row; kiểm current state chặn trả rồi delete cache tường minh. '
        'Không suy đã kiểm identity service, pgvector, managed index, ANN hoặc xóa mọi replica/backup.', '',
        '[Native receipt](practice/runtime-evidence/rag-question-review/native-references.json) gắn hash source/reference. '
        'Không sửa `reference.py` hoặc app/schema.', '',
        '## Chấm và render', '',
        'Worker grade/normalize thật đạt362 lượt:46 single,hai multi,một text,một essay. Essay dùng fixture score8 '
        'để kiểm truyền đúng stem/rubric/response và chuẩn hóa điểm; kiểm bài rỗng và grader unavailable giữ chưa chấm. '
        'Điểm8 là stub, không phải nhận xét chuyên môn hoặc điểm model thật.', '',
        'React Exam đạt150 lượt/50 câu ở desktop/mobile/dark. API check được chặn và trả từ worker-core probe, '
        'không ghi D1 hoặc gọi model. Có kiểm đủ feedback nguồn, lựa chọn, input text/essay và tràn ngang. '
        'validate/content:check đều exit0;350 ID câu giữ nguyên,87 file nguồn ngoài rag giữ hash đầu lô.', '',
        'Harness được bổ sung nhánh essay; hai phiên bản harness đã chạy lô LLM được giữ bằng byte/hash '
        'trong thư mục receipt LLM (`harness-before-rag-*`). Không ghi đè kết quả cũ hoặc chạy lại không cần thiết '
        'để nhận các nội dung cũ đã được kiểm bằng harness mới.', '',
        'Cumulative nguồn hiện hành:140/350 câu,1008 lượt worker-core,420 lượt UI từ ba lô có source/UI hashes khớp; '
        'không phải một lần chạy liên tục140 câu. Còn210 câu và review ngữ nghĩa324 thẻ; '
        '23 trường hợp card cũ và stem LLM Q8 vẫn chưa áp dụng.', '',
        '## Nguồn đã đối chiếu', '',
        '- RRF: [Microsoft hybrid ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking). '
        'Tài liệu có banner authorization nhưng phần giải thích được công cụ web trả; không nhận đã truy cập dịch vụ Azure.',
        '- Giới hạn/filter pgvector: [README chính thức](https://github.com/pgvector/pgvector). '
        'Chỉ đối chiếu tài liệu hiện hành, chưa chạy extension trong lô này.',
        '- Sync/quyền index và giới hạn quyền: [Databricks AI Search](https://docs.databricks.com/aws/en/ai-search/ai-search). '
        'Không dùng tích hợp governance để suy tự có mọi chính sách bảng.',
        '- Direct/indirect prompt injection: [OWASP](https://community.owasp.org/attacks/PromptInjection). '
        'Kiểm delimiter không được tính là security guarantee.', '',
        'Các nguồn được đọc qua công cụ web, không nhận một lượt GET trực tiếp mới. '
        'URL access-control thử trước không đọc được; dùng trang AI Search đã đọc, không gán trang lỗi thành đã xác minh. '
        'Không seed/deploy lô này.', '']
    report=ROOT/'rag-question-review.md';report.write_text('\n'.join(lines),encoding='utf-8')
    current=dict(before['protected_sources']);current['questions/rag.yaml']=check['source_sha256']
    chain=copy.deepcopy(prior);chain['source_sha256']=current;chain['reviewed_banks']['rag']=50
    chain.update(reviewed_questions=140,remaining_questions=210,worker_checks=1008,browser_presentations=420,
        semantic_candidate_groups=10,historical_harness_snapshots_sha256=historical)
    chain['phases'].append(dict(name='rag',check_sha256=sha(OUT/'check.json')))
    (ROOT/'practice/runtime-evidence/question-review-chain.json').write_text(json.dumps(chain,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    status_path=ROOT/'lecture-review-validation.json';status=read(status_path)
    status['latest_rag_question_review']=dict(evidence='practice/runtime-evidence/rag-question-review/check.json',
        reviewed_questions=50,explanations_changed=40,id_changes=0,worker_checks=362,browser_presentations=150,
        essay_grader_stub=True,pgvector_tested=False,managed_search_tested=False)
    status['current_question_review_chain']=dict(evidence='practice/runtime-evidence/question-review-chain.json',
        reviewed_questions=140,total=350,remaining=210,semantic_candidates=10,id_changes=0)
    status['full_track_review_complete']=False
    status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=ROOT/'review-progress.md';old=p.read_text(encoding='utf-8');marker='<!-- rag-bank-current -->';assert marker not in old
    prefix=marker+'\n\nHiện hành: đã rà140/350 câu (foundations50, LLM40, RAG50), còn210. RAG sửa40 lời giải và thứ tự lựa chọn; không đổi stem/ID/rubric/difficulty. Native reference kiểm RRF, recall khác hit và ranh giới cache/tenant/delete; chưa chạy pgvector hoặc managed search. Worker362 lượt và UI150 lượt đạt; essay dùng stub. Có10 nhóm nghi trùng còn mở, chưa áp dụng thay thế. [Review RAG](rag-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Những số phía dưới là lịch sử từng lô. Chưa nghiệm thu toàn track, không seed/deploy.\n\n'
    p.write_text(prefix+old,encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed_questions=140,remaining_questions=210,semantic_candidates=10,id_changes=0)))


if __name__=='__main__':main()
