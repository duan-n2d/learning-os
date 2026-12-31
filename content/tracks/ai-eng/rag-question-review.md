# Review 50 câu RAG

Đã đọc từng stem/options/answer/explanation của50 câu. Sửa40 lời giải, đổi thứ tự lựa chọn và cập nhật answer tương ứng; giữ mọi lựa chọn, nội dung đáp án đúng, stem, type, difficulty, thứ tự câu và ID. Rubric10điểm của Q22 giữ nguyên. Không từ đủ số câu suy đã hết trùng ý hoặc đã hiệu chỉnh difficulty.

## Các sửa chính

- Reranker không bảo đảm nâng chunk đúng và không phục hồi candidate đã bị loại; top-k nearest không có nghĩa đủ k kết quả hoặc có liên quan. Threshold và pool size cần eval.
- Recall trung bình không phải tỷ lệ query có ít nhất một hit. Tách relevance, faithfulness, correctness và chất lượng có điều kiện; không mặc định generation tốt trên mọi slice.
- Sync từ bảng không tự kế thừa mọi row/column control; ACL phải có nguồn tin cậy và được kiểm ở retrieval, rerank, packing, cache và citation. Prompt/metadata tự khai không cấp quyền.
- Incremental sync/rebuild, tombstone/cache invalidation, snapshot/release/rollback cần version và kiểm quyền hiện hành. Không dùng snapshot lịch sử để bỏ qua thu hồi quyền hoặc khôi phục dữ liệu đã xóa.
- Q22 bỏ phát biểu không có số đo rằng phần lớn lỗi RAG nằm ở dữ liệu/retrieval; yêu cầu đo và chẩn đoán trước. Các câu lựa chọn công nghệ chỉ là ứng viên theo workload, không capacity/latency guarantee.

## Từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Thứ tự dense RAG điển hình, không định nghĩa duy nhất mọi kiến trúc RAG. | options, answer, explanation |
| Q2 | Q&A boundary và overlap có chi phí/duplicate; cần giữ đơn vị ý. | options, answer, explanation |
| Q3 | Mã lỗi cần lexical/analyzer phù hợp, hybrid không bảo đảm match. | options, answer, explanation |
| Q4 | RRF dựa rank và ID, constant khác top-k; chạy reference. | options, explanation |
| Q5 | Reranker không bảo đảm nâng chunk đúng và không cứu candidate bị loại. | options, answer, explanation |
| Q6 | ACL metadata cần nguồn tin cậy và kiểm mọi đường đọc/cache. | options, answer, explanation |
| Q7 | Recall0.55 không tương đương hit55%; chẩn đoán tầng, không suy generation hoàn hảo. | options, answer, explanation |
| Q8 | Faithfulness khác factual correctness; số không có context là thiếu hỗ trợ. | options, answer |
| Q9 | Bám nguồn nhưng lạc đề làm relevance thấp, không lẫn recall. | options |
| Q10 | Judge cần nhãn người/rubric/version và kiểm drift, không một lần xác nhận vĩnh viễn. | options, explanation |
| Q11 | Incremental sync cần add/update/delete; đổi model/chunker có thể cần rebuild. | options, explanation |
| Q12 | Index stale là giả thuyết; còn kiểm context/cache trace. | options, answer, explanation |
| Q13 | Top-k có thể ít hơn k và nearest không là relevant; threshold cần hiệu chỉnh. | options, answer, explanation |
| Q14 | Indirect injection cần nhiều lớp và hạn chế hành động, không chỉ delimiter. | options, answer, explanation |
| Q15 | pgvector là ứng viên theo workload, không lấy200k làm capacity guarantee. | options, explanation |
| Q16 | Filter approximate scan có thể hụt LIMIT; kiểm phiên bản/scan budget và số dòng thật. | options, answer, explanation |
| Q17 | Tách giới hạn HNSW vector/halfvec khỏi kiểu lưu trữ; query cast/index phải tương ứng. | options, answer, explanation |
| Q18 | Sync không tự kế thừa mọi row/column control; kiểm index ACL thật. | options, answer, explanation |
| Q19 | Chunk dài pha loãng chỉ là giả thuyết, kiểm truncation/gold trước. | options, answer, explanation |
| Q20 | Prompt boundary không là security boundary; temperature không là biện pháp kiểm quyền. | options, answer, explanation |
| Q21 | BM25 là lexical scoring, giữ accepted spellings; chấm text qua worker. | Giữ |
| Q22 | Rubric10điểm giữ trọng số, sửa lời giải không có số liệu về phần lớn lỗi. | explanation |
| Q23 | Source ID ổn định khác offset/index position hoặc similarity. | options, answer |
| Q24 | Version không tự cấp quyền hay tăng recall bằng duplication. | options |
| Q25 | Manifest cần phân biệt nhận nguồn với publish thành công. | options, answer, explanation |
| Q26 | Tombstone cần truyền xóa, không tự xóa mọi backup/bản ngoài. | options, answer, explanation |
| Q27 | Hit theo query khác recall nhiều nguồn; chạy phản ví dụ. | options, answer, explanation |
| Q28 | Citation cần hỗ trợ claim cụ thể, không chỉ đúng domain/chủ đề. | options, answer, explanation |
| Q29 | Quarantine giữ lỗi có trạng thái, không âm thầm tính đã nạp. | options, answer |
| Q30 | Packing giữ đủ nguồn/budget/quyền, không chỉ tăng số chunk. | options, answer, explanation |
| Q31 | Snapshot giúp reproducibility nhưng không được bỏ qua revocation. | options, explanation |
| Q32 | Encoder compatibility không sửa bằng tăng top-k; gần LLM Q10. | options, answer |
| Q33 | Delete cần tới cache/derived data, không chỉ index. | options, answer, explanation |
| Q34 | Tenant filter lấy identity/policy server, không prompt. | options, answer |
| Q35 | Parser mất bảng là lỗi bằng chứng; model đoán không khôi phục parser. | options, answer, explanation |
| Q36 | Dedup phải giữ source/version/ACL/provenance phù hợp. | options, answer, explanation |
| Q37 | Hit1 vẫn recall1/2 khi cần hai nguồn, không đếm bản sao tăng recall. | options, answer, explanation |
| Q38 | End-to-end quality/budget quyết định, hit tăng chưa đủ. | options, explanation |
| Q39 | Candidate-pool trade-off cần p95 đủ mẫu và tải rõ. | options, answer, explanation |
| Q40 | Content hash cần canonicalization policy và metadata riêng. | options, explanation |
| Q41 | So config cần cùng snapshot, freshness là thí nghiệm khác. | options, answer, explanation |
| Q42 | ACL nhãn tự khai ngoài body vẫn không tin cậy. | options, explanation |
| Q43 | Citation link hợp lệ không hỗ trợ số tiền mới được bịa. | options |
| Q44 | Release cần chuyển cấu hình tương thích, rollback giữ delete/ACL. | options, answer, explanation |
| Q45 | Title boundary là cùng nhóm lỗi structural chunk, còn rà trùng Q2. | options, explanation |
| Q46 | No-answer cùng nhóm quyết định Q13; chưa coi hết trùng. | options, answer, explanation |
| Q47 | So DB cần filter/parameters/hardware/tải và cold/warm. | options, answer, explanation |
| Q48 | Freshness có version/time/lag, không đổi ngày hiển thị để giả cập nhật. | explanation |
| Q49 | ACL là release gate độc lập, quality không bù rò quyền. | options, answer |
| Q50 | Rollback encoder/index bundle cần hợp đồng, không chỉ prompt. | options, answer, explanation |

## Các nhóm nghi trùng chưa áp dụng thay thế

Năm nhóm mới: **RAG Q2/Q45, Q13/Q46, Q28/Q43, Q31/Q41; LLM Q10/RAG Q32**. Cộng năm nhóm của hai bank trước thành10 nhóm đang mở trong140 câu đã đọc. Đây là ứng viên review theo quyết định cần làm, chưa xóa/gộp hoặc tự duyệt đổi stem/ID. Đề thay phải kiểm kỹ năng khác, không chỉ đổi tên/số. [ID/stem và lý do](practice/runtime-evidence/rag-question-review/semantic-candidates.json).

## Kiểm thực hành

RRF reference dùng hai ranking A/B/C và B/C/A, constant60 cho thứ tự fusion B/A/C. Hai query đều có hit, nhưng một query lấy1/10 nguồn và query kia lấy10/10: macro recall0.55, hit rate1. Đó là phản ví dụ cho việc gọi recall55% là chỉ55% query có kết quả đúng.

Lexical reference hiện có trả đúng tenant từ corpus giả. SQLite trong bộ nhớ tái hiện cache chỉ theo query lấy nhầm tenant; lọc theo tenant/current source version/deleted flag ngăn trả trong fixture. Tombstone ở source vẫn để lại raw cache row; kiểm current state chặn trả rồi delete cache tường minh. Không suy đã kiểm identity service, pgvector, managed index, ANN hoặc xóa mọi replica/backup.

[Native receipt](practice/runtime-evidence/rag-question-review/native-references.json) gắn hash source/reference. Không sửa `reference.py` hoặc app/schema.

## Chấm và render

Worker grade/normalize thật đạt362 lượt:46 single,hai multi,một text,một essay. Essay dùng fixture score8 để kiểm truyền đúng stem/rubric/response và chuẩn hóa điểm; kiểm bài rỗng và grader unavailable giữ chưa chấm. Điểm8 là stub, không phải nhận xét chuyên môn hoặc điểm model thật.

React Exam đạt150 lượt/50 câu ở desktop/mobile/dark. API check được chặn và trả từ worker-core probe, không ghi D1 hoặc gọi model. Có kiểm đủ feedback nguồn, lựa chọn, input text/essay và tràn ngang. validate/content:check đều exit0;350 ID câu giữ nguyên,87 file nguồn ngoài rag giữ hash đầu lô.

Harness được bổ sung nhánh essay; hai phiên bản harness đã chạy lô LLM được giữ bằng byte/hash trong thư mục receipt LLM (`harness-before-rag-*`). Không ghi đè kết quả cũ hoặc chạy lại không cần thiết để nhận các nội dung cũ đã được kiểm bằng harness mới.

Cumulative nguồn hiện hành:140/350 câu,1008 lượt worker-core,420 lượt UI từ ba lô có source/UI hashes khớp; không phải một lần chạy liên tục140 câu. Còn210 câu và review ngữ nghĩa324 thẻ; 23 trường hợp card cũ và stem LLM Q8 vẫn chưa áp dụng.

## Nguồn đã đối chiếu

- RRF: [Microsoft hybrid ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking). Tài liệu có banner authorization nhưng phần giải thích được công cụ web trả; không nhận đã truy cập dịch vụ Azure.
- Giới hạn/filter pgvector: [README chính thức](https://github.com/pgvector/pgvector). Chỉ đối chiếu tài liệu hiện hành, chưa chạy extension trong lô này.
- Sync/quyền index và giới hạn quyền: [Databricks AI Search](https://docs.databricks.com/aws/en/ai-search/ai-search). Không dùng tích hợp governance để suy tự có mọi chính sách bảng.
- Direct/indirect prompt injection: [OWASP](https://community.owasp.org/attacks/PromptInjection). Kiểm delimiter không được tính là security guarantee.

Các nguồn được đọc qua công cụ web, không nhận một lượt GET trực tiếp mới. URL access-control thử trước không đọc được; dùng trang AI Search đã đọc, không gán trang lỗi thành đã xác minh. Không seed/deploy lô này.
