# Mười đề thay LLM, RAG và Text-to-SQL

Đã viết thêm10 câu hoàn chỉnh tại [bản nháp JSON](question-replacement-drafts-02.json), gồm2 LLM,5 RAG và3 Text-to-SQL. Mỗi câu có stem, bốn lựa chọn, đáp án, lời giải và prerequisite. Chúng vẫn nằm ngoài YAML, chưa được duyệt và chưa đổi ID hiện hành. Cộng với [ba câu nền tảng](question-replacement-drafts-01.md), có13/29 đề thay đã viết, còn16 trong nhóm ứng viên cũ; đây không phải số câu trùng cuối cùng của toàn bank.

## Old→new dự kiến

ID tính từ track, file-domain và stem theo đúng bộ seed. Giữ type/difficulty của vị trí cũ chỉ để không âm thầm đổi blueprint; chưa đo độ khó trên người học.

| Vị trí | ID cũ | ID mới dự kiến | Mục tiêu mới |
|---|---|---|---|
| llm-basics Q35 | `s_0084f94ace42f974` | `s_1e39686d9529082b` | Phân biệt query attention với query embedding retrieval. |
| llm-basics Q32 | `s_c151bb15f1486931` | `s_b06db8f849a8c733` | Dự đoán strict int validation trên Python dict, không nhầm với coercion. |
| rag Q45 | `s_6f0b2d0175f38490` | `s_5339fc35d23e7008` | Trích span theo code point/source version, không cắt nhầm byte UTF-8. |
| rag Q46 | `s_a6ad0d251b9046d1` | `s_388c780195b495f9` | Tính hai loại recall dùng hai oracle khác nhau. |
| rag Q43 | `s_65dcb3b9780a818b` | `s_73454aa7409ba5fa` | Tính đóng góp RRF từ hai ranking và chọn document thắng. |
| rag Q41 | `s_50de729641b52241` | `s_71f82f4a68ce9f5d` | Tính MRR gồm ca không hit, phân biệt với hit rate/trung bình có điều kiện. |
| rag Q32 | `s_fe8a1287a70e35a6` | `s_19d1d27524df10ac` | Sửa role query/document của adapter theo hợp đồng encoder đã cho. |
| text-to-sql Q29 | `s_0f4bd8240743603d` | `s_6e68eddb6093759a` | Phân biệt DISTINCT identity và DISTINCT amount qua tổng cụ thể. |
| text-to-sql Q38 | `s_df9e4c2d18fcd76f` | `s_a4487ec6e22b8c57` | Tính kết quả NOT IN chứa NULL so với NOT EXISTS. |
| text-to-sql Q36 | `s_0b4e6893aad71b7e` | `s_e7973485d402b86b` | Đọc kết quả predicate ON so với WHERE sau LEFT JOIN. |

## Đối chiếu với câu hiện hành gần chủ đề

Đã xem350 stem hiện hành trong snapshot và đọc lại nội dung đầy đủ của15 câu gần nhất được dùng trong bảng này. Không coi kiểm không trùng stem là bằng chứng hết trùng ý. Các tình huống phân biệt dưới đây giải thích vì sao đề mới không chỉ đổi tên ví dụ; vẫn cần audit xuyên bank trước áp dụng.

| Đề mới | Câu gần trong bank hiện hành | Phân biệt kỹ năng được chấm |
|---|---|---|
| llm Q35 | llm Q18: attention key so với API key | API key thuộc xác thực; đề mới phân biệt hai vector hợp lệ nhưng ở hai tầng tính toán khác nhau, không chỉ nhớ key không phải secret. |
| llm Q32 | llm Q26: nơi dùng Pydantic; Q27: type hint không tự validate | Phải dự đoán khác biệt qty='3' vàqty=3 khi runtime validator đã chạy strict. Biết cần validation chưa quyết định có coercion hay không. |
| rag Q45 | rag Q24: document version; Q28: citation phải hỗ trợ claim | Phải tính phần nguồn đúng đơn vị offset. Một link đúng version và claim có nguồn vẫn có thể hiển thị sai span nếu cắt nhầm byte. |
| rag Q46 | rag Q37: hit có thể chưa đủ hai nguồn; llm Q9: cosine/dot | Oracle exact-neighbor khác oracle relevance. Cùng kết quả có thể ANN recall1/3 nhưng relevance recall1, không chỉ phân biệt hit với coverage. |
| rag Q43 | rag Q4: chọn RRF khi thang điểm khác nhau | Đề mới buộc tính ba score và winner; biết tên thuật toán chưa đủ tránh cộng sai hạng hoặc nhầm c vớitop-k. |
| rag Q41 | rag Q37: hit so với recall nguồn | Vị trí hit đầu góp1/rank và query no-hit góp0 vào MRR; không dùng mỗi query có hit hoặc hit rate2/3 thay kết quả1/2. |
| rag Q32 | llm Q10: đổi encoder khác chiều; llmops Q12: đổi encoder cùng chiều | Encoder và index không đổi, chỉ query adapter sai role. Sửa request role khác quyết định migration/re-embed không gian document; chưa có căn cứ tái tính toàn index. |
| SQL Q29 | SQL Q9: COUNTDISTINCT ticket; Q33: chẩn đoán fanout | Hai identity hợp lệ có amount bằng nhau. Phải tìm tổng200 dù SUMDISTINCT cho100; không chỉ nhận ra fanout chung. |
| SQL Q38 | SQL Q3: ISNULL; Q26: NULL khác chuỗi rỗng | Phải theo logic NOTIN với NULL và subquery tồn tại; không chỉ nhớ phép kiểm NULL hoặc quy tắc so kết quả. |
| SQL Q36 | SQL Q22: chọn LEFTJOIN giữ ticket không event | Phải đọc hai query cụ thể và xác định [T1,T2,T3] so với[T1] do vị trí predicate, thay vì chọn tên loại join. |

RRF/aggregate/LEFT JOIN vẫn tái dùng kiến thức đã dạy, nhưng có thao tác tính/đọc kết quả riêng. Nếu review toàn bank sau đó tìm được câu đã kiểm chính thao tác này, đề nháp vẫn phải thay; không cố giữ chỉ vì đã có runtime receipt.

## Runtime và giới hạn

`python content/tracks/ai-eng/practice/check_question_replacement_batch02.py --check` chạy10 nhóm oracle và đối chiếu [receipt](practice/runtime-evidence/question-semantic-review/replacement-drafts-02.json):

- Pydantic2.14.4 thật: strict int nhận3, từ chối'3'/True bằng int_type; lax nhận'3' thành3. Chỉ kiểm đường Python dict, không suy mọi kiểu/JSON có cùng quy tắc.
- Chuỗi/bytes Python thật: source_v1[3:6] choA12, UTF-8 bytes cùng offset cho đoạn khác; normalization NFD hoặc source đổi cũng làm offset cũ sai.
- Phân số chính xác: ANN neighbor recall1/3, relevance recall1; RRF(A)=3/4,B=5/6,C=7/12 nênB thắng; MRR=1/2 khác hit2/3 và trung bình bỏ no-hit3/4.
- SQLite3.50.4 thật: SUM join=300, SUMDISTINCT amount=100, dedup identity/pre-aggregate=200. NOTIN trả rỗng khi subquery cóNULL, NOTEXISTS trảB; xóaNULL khỏi fixture làm NOTIN cũng trảB. LEFTJOIN predicateON giữ3 ticket, WHERE chỉ giữT1.
- Attention dùng vector đồ chơi/tổng có trọng số; role adapter dùng recording fixture kiểm request construction. Không gọi model/encoder thật hoặc đo chất lượng retrieval. SQL chỉ ở SQLite memory, không đọc/ghi D1.

Receipt giữ đủ nguồn88 file, hash hai bộ nháp, helper, ledger ngữ nghĩa và từng mapping/observation. Không có UI/worker-grading mới cho đề chưa áp dụng; native oracle không được diễn giải thành nghiệm thu bài test production.

## Chuẩn bị trước khi áp dụng

RRF và SUMDISTINCT đã có bài tính/fixture tại `retrieval-worked-example` và `sqlite-ticket-lab`. Các phần còn cần bổ sung hoặc làm rõ: hai nghĩa query, strict int Python dict, offset Unicode, hai oracle recall, MRR no-hit, role adapter, NOTIN/NOTEXISTS và predicateON/WHERE. Danh sách file cụ thể ở từng object trong JSON. Chưa sửa bài giảng hoặc checkpoint để tránh đưa kiến thức mới vào đề test trước khi được dạy.

Đã đối chiếu hành vi strict với [Pydantic](https://docs.pydantic.dev/latest/concepts/strict_mode/), logicNULL/EXISTS với [SQLite expressions](https://www.sqlite.org/lang_expr.html) và outer join với [SQLite SELECT](https://www.sqlite.org/lang_select.html). Không đặt giá provider, benchmark hoặc cam kết công nghệ vào các fixture giả lập này.
