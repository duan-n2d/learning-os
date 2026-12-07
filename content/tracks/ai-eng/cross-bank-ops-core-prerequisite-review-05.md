# B6: dạy bốn chủ đề đánh giá/chi phí của lô05

Sửa [cache/cost](library/cache-cost-worked-example.md) và [evaluation rubric](library/evaluation-rubric-lab.md), giữ ID bài. Bốn chủ đề tương ứng Ops #24/#43/#31/#29 đã có ví dụ tự tính và code chạy độc lập. Đây là **bốn trong tám** chủ đề nháp lô05; không nhận đã dạy đủ partition completeness, trace context unsampled, per-case RNG hoặc outbound approval.

[Native receipt](practice/runtime-evidence/cross-bank-ops-core-prerequisite-review-05/native.json) ghi **4 block mới/40 ca biên/4 lượt chuyển fixture đề sang hàm trong bài**. Ba block Python cũ khác giữ nguyên, không chạy lại toàn bộ trong lô này. Bài học dùng số khác câu hỏi để người học hiểu phép tính thay vì chỉ nhớ đáp án.

| Chủ đề | Phần trước còn thiếu | Ví dụ mới trong bài | Fixture đề đã chạy qua hàm bài |
|---|---|---|---|
| TTL local | Có deadline HTTP nhưng chưa áp elapsed clock vào cache dưới wall adjustment | Tạo tại mono100,TTL5;104 hit,105/106 miss,dù wall500→490 | Mono20/TTL10/now31 miss;wall1000→990 không kéo lại thời gian |
| Billing chargeability | Có công thức cost/success nhưng chưa tách quote/charged/unknown | Phí1.25+0.75=2,quote9 không charged,timeout unresolved | Subtotal6,known ratio3 trên2 task đạt,không nhận final total |
| Target mix | Có lời khuyên so cùng workload nhưng thiếu phép gộp theo weight | A standardized0.45,B0.75,pooled A>B do mix khác | A1/2,B27/40 theo50/50,pooled91/110 so59/120 |
| Kappa | Có raw agreement/paired win-tie nhưng chưa có marginal chance baseline | Bảng8 ca cho p_o3/4,p_e17/32,kappa7/15 | Bảng20 ca cho p_o9/10,p_e41/50,kappa4/9 |

## Kiểm thực hành và giới hạn

TTL kiểm boundary độc quyền,zero TTL,âm elapsed/TTL,bool,NaN/infinity và deadline overflow. Native đọc `get_clock_info('monotonic')` trên runtime thật; timestamp vẫn giả lập, không chỉnh clock hệ thống hoặc đợi hết TTL. Bài phân biệt deadline trong một process với UTC/restart/nhiều máy. TTL không thay quyền hiện hành trên cache hit.

Billing dùng Decimal từ chuỗi, kiểm tổng0.1+0.2=0.3,quote không charged,missing giá của dòng đã charged,unknown chargeability và zero-success ratio=None. Dòng phí âm/NaN/infinity/không parse được,amount sai type,charged=1 thay bool và attempt ID trùng bị từ chối. Đây là ledger phí giả định đã có grain/manifest đúng; chưa join invoice thật,không xử lý refund âm/thuế/currency conversion hoặc gọi provider. Decimal cũng có precision/rounding context, không là số thực vô hạn.

Standardization dùng Fraction,giữ counts từng slice và weight đã chốt. Kiểm thiếu slice/denominator0,correct>total,bool,negative weights hoặc tổng weight khác1. Không tự bỏ slice thiếu rồi renormalize sau khi thấy kết quả. Tái lập aggregate reversal không kiểm causal effect,significance hoặc uncertainty; đọc cả raw counts thay chỉ báo một điểm chuẩn hóa.

Kappa kiểm rater constant với p_e1 trả None,balanced opposite đạt−1,perfect nonconstant đạt1,swap rater không đổi metric. Counts rỗng/âm/bool hoặc thiếu field phải bị từ chối. Bài yêu cầu alignment theo case ID,rubric vànhãn categorical;hai rater cùng sai vẫn có agreement cao. Không áp ngưỡng tốt/xấu hoặc coi kappa là oracle correctness. Chỉ dùng stdlib,không cài sklearn hoặc chạy judge thật.

## Render và bảo toàn

[Render receipt](practice/runtime-evidence/cross-bank-ops-core-prerequisite-review-05/render.json) ghi **12 presentation Library**: hai bài,ba viewport,hai theme. Heading/code khớp,không page error/overflow ngang toàn trang,code/table cuộn tới cuối. Đã xem hai ảnh mobile light. Đây là GET fixture/viewport emulation;chưa kiểm mọi hit target,sticky overlay,thiết bị thật hoặc AT.Không có sơ đồ mới.

Bốn câu nháp và cả60 proposed ID giữ nguyên. Grading/UI của lô05 được tái dùng sau kiểm SHA:80 probe/48 presentation của cả8 đề là bằng chứng đã đóng băng,không chạy lại hoặc biến thành kiểm Worker HTTP/auth/D1.Nguồn88 file ngoài hai bài giữ hash theo snapshot;324 ID thẻ/350 ID câu/ID bài không đổi.

[Map06](question-draft-assessment-map-06.md) hiện **56/60 proposal**,3 graph tùy chọn;không tự ghi60/60.Mốc phần rubric sau ops-eval/regression-and-release trước ops-evaluation-checkpoint;TTL/billing sau ops-cost trước ops-portfolio-checkpoint.App chưa cưỡng chế chapter/prerequisite,đây chưa là map toàn350 câu.

[Catalog10](question-cross-bank-draft-progress-10.json) giữ31/42 target thêm đã có đề,nhưng tăng chủ đề chuẩn bị đã dạy từ23 lên27.Còn4 đề ops #15/#33/#46/#9 thiếu bài chuẩn bị;11 target safety chưa có đề đầy đủ.Không gộp hai loại việc đó hoặc các quyết định factual stem/card migration chờ duyệt vào một số “còn11 là xong”.Toàn track chưa nghiệm thu;quota khó agent/RAG/SQL vẫn chưa giải quyết.

## Thời gian và phiên bản

Reading metadata hai bài tăng25+25=50 lên55+55=110 phút,tăng60 phút.Practice tách riêng25–40 phút cache/cost và30–50 phút metrics,tổng55–90 phút là ước lượng chưa đo với người học.B3/B4 chỉ đọc phần được chỉ định của bài rubric,các công thức mới đánh dấu B6;không yêu cầu dùng kappa trước khi được dạy.Khung66 lesson/tổng giờ B6 vẫn cần hiệu chỉnh sau mọi bổ sung/đề/thẻ.

Ba block cũ,bản before vàreceipt trước giữ nguyên.Teaching transition mới nối parent sau lô B5;finalizer v2 dùng config chọn đúng4 hàng,không sửa helper v1 hoặc nới kiểm lịch sử để nhận cả8 chủ đề đã xong.Hai bản bài mới chưa commit/seed/deploy,không nằm trong release `644a097`;không áp dụng stem/ID mới.
