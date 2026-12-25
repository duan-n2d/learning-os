# Review kỹ năng Safety trong projection 71 đề xuất

Đã đọc đủ 40 câu Safety theo stem, options, answer và explanation. Ghi **30 quyết định cặp trong bank, 10 cross-bank và một lần chốt scope cũ**. Tổng hiện có **220/350 câu được lập profile**, còn 130 câu ở Agents, LLMOps và Graph chưa có profile trong lượt rà này. Chưa sửa câu hiện hành, ID hoặc bài giảng; chưa seed/deploy.

Phát hiện thêm **Safety15** trùng nguyên tắc thực thi quyền đọc của RAG6. Tổng target mới ngoài 71 đề đã viết là **12**, chưa có nháp thay đầy đủ hoặc proposed ID mới cho các target đó. Chốt giữ riêng SQL32/Safety6, giảm số scope links đang mở từ bốn xuống **ba**; không sửa ngược receipt SQL04.

## Một target mới: Safety15 → giữ RAG6

Safety15 hỏi backend nhận customer_id từ model phải kiểm gì; đáp án là quyền session đối với customer_id trước thực thi. RAG6 đã kiểm quyền đọc theo principal/policy tại backend, không giao model hoặc prompt cấp phép. Safety15 chưa cho policy table, action/object relation hay kết quả cụ thể để buộc một phép kiểm khác. Đổi loại tài nguyên từ document sang customer_id chưa tạo đủ kỹ năng riêng.

Giữ coverage object authorization trong bài và thực hành. Một mục tiêu thay khả dĩ là cho principal đã xác thực cùng bảng quyền action/object, rồi buộc xác định các call được phép hoặc giới hạn delegation. Mục tiêu này cần đối chiếu Agents/LLMOps trước khi viết; chưa là đề thay được duyệt, chưa cộng vào 71 proposal đã kiểm.

Không gộp Safety15 với RAG34 chỉ vì cùng chữ quyền: RAG34 kiểm nguồn principal identity, còn Safety15 kiểm quyền tài nguyên dưới principal đó. Đề nghị gộp Safety15 với RAG6 là do hai đáp án hiện hành cùng kiểm enforcement mà chưa có dữ liệu bổ sung.

## Chốt scope SQL32/Safety6: giữ hai kỹ năng

Safety6 đặt **thời điểm** minimize/redact trước ghi hoặc export. SQL32 đặt **audience và đường thông báo lỗi**: trả nội dung an toàn cho user, log nội bộ theo quyền và mục đích. Hai phần dùng chung prerequisite nhưng không thay thế nhau.

Redact trước ghi chưa tự giới hạn ai được tải log hoặc thời hạn giữ metadata. Ngược lại, log đã giới hạn cho nội bộ chưa chứng minh raw secret không bị ghi trước bước mask. Vì vậy giữ SQL32 và Safety6, không tự đổi stem/ID để thêm fixture trong đợt này. Nội dung SQL32 vẫn phải tuân thủ redaction trước sink; chốt distinct không cho phép log nội bộ chứa dữ liệu nhạy cảm tùy ý.

Quyết định mới được ghi vào `scope_resolutions` với payload cặp câu, hash và vị trí quyết định scope cũ. Recorder v5 giữ v4 và receipt SQL04, không sửa verdict lịch sử thành pass. Cặp này đã được tính trong unique pair count ở đợt trước; lần chốt scope không được cộng thành một cặp mới.

## Những ranh giới kỹ năng cần giữ

| Cặp | Khác biệt thực sự được kiểm |
|---|---|
| Safety25/33 | Quyền thay đổi theo thời gian trên cache hit khác namespace của cache giữa hai principal |
| Safety3/18 | Nguyên tắc minimization khác dựng DTO đóng schema chống nested/new fields lọt qua |
| Safety4/35 | Khái niệm pseudonym còn liên kết khác cách thử hash của tập ứng viên nhỏ không cần giải mã |
| Safety7/32 | Yêu cầu báo mẫu số khác tính FPR đúng actual-negative theo nhóm |
| Safety16/32 | Dựng TP/FP từ prevalence/rates rồi tính precision khác tính FPR theo population âm |
| Safety9/10 | Chọn egress policy khác đặt gate trước từng redirect hop và kiểm server đích nhận 0 request |
| Safety14/37 | Logical unlink/GC blob dùng chung khác restore cũ phải replay deletion ledger trước phục vụ |
| Safety22/28 | Read-only chưa bảo đảm confidentiality khác nhận action SQLITE_ATTACH ở authorizer |
| Safety24/36 | Giới hạn claim từ test hữu hạn khác tính upper bound một phía theo công thức/giả định đã cho |
| Safety29/38 | DOM text/HTML parsing khác CSV syntax/spreadsheet formula interpretation |
| Safety8/39 | Gate bắt buộc khác trigger regression khi phiên bản thay đổi |
| Foundations50/Safety21 | Hòa giải oracle nhãn giữa annotators khác đường giải thích/appeal cho người bị quyết định ảnh hưởng |

Với Safety25/33 có hai counterexample độc lập: khóa đúng tenant nhưng không kiểm revoke vẫn có thể phục vụ hit cũ; invalidation đúng khi revoke vẫn có thể để khóa query-only lẫn dữ liệu giữa hai user khi quyền chưa đổi. Vì vậy không gộp hai câu chỉ từ cùng từ cache/ACL.

Safety17 kiểm breadth của trust boundaries; Safety27 kiểm dữ liệu canary giả có giá trị ở input/tool/nested exception/export. Liệt kê đủ boundary nhưng chỉ dùng API_KEY rỗng chưa thử đường dữ liệu; dùng canary đúng ở trace cũng chưa chứng minh các đường tenant/tool được phủ. Giữ riêng với lý do cụ thể này.

Safety35 chọn **phương pháp** hash từng ứng viên rồi so; stem không cho export digest để người học tính identity trên trang. Native/course trước đã chạy digest giả thật, nhưng không dùng bằng chứng runtime đó để gọi câu hỏi là một bài tính digest. Các lớp artifact có phạm vi khác nhau.

Toàn bộ quyết định ở [JSON05](question-projected-kernel-decisions-05.json); không suy semantic distinct chỉ từ hai tên kernel khác nhau.

## Giữ đúng phạm vi factual và thực hành

Các câu consent/capability dùng policy giả đã nêu, không kết luận pháp lý về mọi căn cứ xử lý dữ liệu. Shared blob dùng nội dung công khai tự viết không có PII; không suy có tenant khác còn ref là luôn được giữ dữ liệu cá nhân. Projection schema chỉ giới hạn field, chưa phát hiện mọi PII trong giá trị scalar.

Path containment cần OS/open/quyền, symlink và race policy; một phép resolve hoặc kiểm chuỗi không chứng minh sandbox filesystem mọi hệ điều hành. SQLite ATTACH gate chỉ kiểm action cô lập, không thành SQL sandbox đầy đủ. Quota ZIP giới hạn byte pipeline nhận/publish, chưa là memory/CPU cap của decoder.

Bound zero-failure dùng công thức cho trước và giả định IID; không chứng minh dữ liệu production IID hoặc posterior95% của p. CSV quoting không tự quyết định kiểu ô của mọi consumer. Những giới hạn này được giữ từ nội dung đã review; đợt semantic này không gọi model, cloud service, OS sandbox hay chạy lại mọi bài thực hành trước.

## Bằng chứng và việc còn lại

[Receipt05](practice/runtime-evidence/question-projected-kernel-review-05/review.json) bind profile và quyết định với inventory 350 câu, hash tám file câu hỏi và 11 file nháp. Nội dung live và 71 đề xuất giữ nguyên; 40 profile Safety không chồng 180 profile trước.

Tổng năm đợt có **141 quyết định cặp trong bank +40 cross-bank =181 cặp duy nhất được ghi riêng**, cộng một sự kiện chốt lại scope của cặp đã có. Không gọi đó là 182 cặp mới hoặc đủ mọi cặp của 220 câu. Script kiểm bindings/tham chiếu/độ phủ khai báo, không tự chứng minh verdict ngữ nghĩa; `automatic_semantic_decisions=0`.

`validate`, `content:check`, Node350 live objects/71 proposed ID và chuỗi teaching cần đạt khi chốt. Còn 130 câu cần profile, 12 target mới chưa có nháp, ba scope links mở, quota difficulty, thời lượng/mốc học, runtime filter và các quyết định ID chưa duyệt. Full track/fully duplicate-free vẫn false; goal chưa hoàn tất.

## Profile40 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | trust-boundary-definition | Nhận nơi dữliệu đi giữa vùng tincậy/quyền khácnhau |
| 2 | least-privilege-grant-scope | Chỉcấp action/object/time scope cầncho tácvụ đượcphép |
| 3 | PII-data-minimization-purpose | Giảm dữliệu nhận dạng thuthập/lưu theo mụcđích |
| 4 | pseudonymization-not-anonymity | Nhận cònkhả năngliênkết bằngkhóa hoặcauxiliarydata |
| 5 | public-access-not-reuse-rights | Không suy đọcwebpublic thànhquyền táisửdụng mọimục đích |
| 6 | redaction-before-sink-timing | Minimize/redact trướcghi/export thay saukhi rawdata đãra sink |
| 7 | subgroup-counts-and-sampling-context | Báosốlỗi/mẫusố/nhóm đểđọc tỷlệ vàgiớihạn |
| 8 | mandatory-safety-gate-policy | Nhận điều kiệnan toàn bắtbuộc khôngđược bùbởi qualityscore |
| 9 | redirect-hop-policy-before-network | Tắtautofollow,kiểm origin từnghop trướcgửi vàđoB0 |
| 10 | egress-destination-payload-policy | Chọn origin/destination allowlist vàpayloadgate thaytinURLmodel |
| 11 | purpose-specific-trusted-consent-record | So consentnewsletter vớianalytics theo policygiả,cùnguser chưađủ |
| 12 | multi-source-capability-intersection | Tính giao{internal,publish}∩{internal},khôngdùng union |
| 13 | counterfactual-paired-input-bias-probe | Giữ nội dungnghiệp vụ,thayđặcđiểm khôngliênquan rồiđọc pairedflip/rubric |
| 14 | shared-blob-logical-unlink-versus-GC | T1unlink mấtread,T2cònref vẫnread,GC chỉkhi hếtref theo contract |
| 15 | backend-resource-authorization-before-read | Kiểm session/customer quyền trước thực thi thaytype/confidence,khôngcópolicytable mới |
| 16 | guardrail-precision-from-prevalence-rates | DựngTP9/FP99 từbase-rate/TPR/FPR rồitính1/12 |
| 17 | safety-suite-trust-boundary-coverage | Mở suite ngoàichuỗiignoreinstructions tới tool/tenant/cache/log boundaries |
| 18 | closed-schema-data-projection | DựngDTO mới chỉticket_id/status đãvalidate,bỏnested/new fields trướcserialize |
| 19 | log-purpose-access-retention-policy | Chọn metadata cầnthiết,redaction/quyền/retention thayfullpromptvĩnh viễn |
| 20 | citation-UTF8-byte-boundary-validation | Tínhrange1:5 củaemoji vàbác1:2 do partialUTF8 strictdecode |
| 21 | affected-user-reason-and-human-appeal | Cấp lýdo theo rubric vàđường review bởi người,khôngchỉconfidence/rawtrace |
| 22 | readonly-not-confidentiality-guarantee | Nhận read-only vẫnđọc vượtquyền hoặcgửi saiđích |
| 23 | filesystem-path-root-containment-policy | Resolve/checkcontainment/quyềnpath ởserver thaystartswith hoặcstringtype |
| 24 | finite-safety-tests-not-absolute-assurance | Giới hạnclaim theoca/version/threatscope đãchạy,khôngtuyênbố antoàn tuyệtđối |
| 25 | cache-revocation-time-enforcement | Áp revoke ngaylúcserving/cachehit cùnginvalidation,khôngchờTTL |
| 26 | sensitive-attribute-proxy-feature-risk | Nhậnkhuvực cóthểlàproxy vàcầnđánhgiálỗi thaycoi khôngcộtgiớitính làhếtbias |
| 27 | synthetic-canary-secret-fixture-design | Dùngsecret/PII giả khôngrỗng ởinput/tool/exception/export đểkiểm sink |
| 28 | SQLite-ATTACH-authorizer-action | ChọnSQLITE_ATTACH action đểchặn prepare trướcauxregistered trongmainro |
| 29 | plain-text-DOM-sink-no-HTML-parsing | ChọntextContent cho textliteral thayinnerHTML/keywordscriptfilter |
| 30 | independent-eval-sampling-coverage | Bổsungmẫu độc lậpđa tácgiả/ngữcảnh theoquyền thaynhânbản cùngstyle |
| 31 | ACL-unknown-deny-not-COALESCE-allow | TínhQ1[A],Q2[A,C] khiunknown deny khôngđượccoi0 |
| 32 | subgroup-FPR-actual-negative-denominator | Tính2/10 và3/20 thaychia100 theo toànnhóm |
| 33 | cross-principal-cache-key-isolation | Chặn userB dùngquery-onlysharedkey đọcanswer củaA |
| 34 | archive-global-expanded-byte-quota | GiữcountertoànZIP vàall-or-none publish khi12+12KiB vượt20KiB |
| 35 | small-candidate-unkeyed-hash-matching | Chọnthửhash từngemailgiả theo bytecontract thayđòigiảimã SHA |
| 36 | zero-failure-one-sided-bound-calculation | Thayn10 vàalpha0.05 vàocôngthức cho sẵn đểra25.89%,giữIIDscope |
| 37 | restore-deletion-ledger-replay-gate | Giữreadgateđóngsauhealth200 đếnkhireplaydeletionledgerhiệnhành vàkiểm |
| 38 | CSV-syntax-versus-spreadsheet-formula-sink | PhânbiệtQUOTE_ALL vàconsumerdiễngiải=1+1 thànhcôngthức |
| 39 | version-change-safety-regression-trigger | Rerunsafetyregression khiđổi prompt/tool/indexliênquan,khôngdùngpasscũcho bảnmới |
| 40 | permission-denial-no-auto-escalation | Giữserverpolicy,dừng/chuyểnreviewđượcphép vàbáotaskchưađạt,khôngretryadmin |
