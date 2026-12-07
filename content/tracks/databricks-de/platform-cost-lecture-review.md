# Platform, cost và exam preparation — review chưa áp dụng

Đã đọc thêm cả hai library còn lại, 26 thẻ platform-workspace, 40 thẻ key-facts
và 23 câu platform. Cộng các lô trước, toàn bộ learn/library/cards/questions
hiện có đã qua một lượt đọc với nhận xét; **không đồng nghĩa đã sửa/nghiệm thu**.
19 path guides chưa qua review chi tiết của các lô này. Target Associate hay
Professional và blueprint vẫn chờ người dùng chốt.

## Library chi phí: từng phần

| Phần | Nhận xét/hướng sửa |
|---|---|
| Thành phần chi phí | Giữ DBU/cloud separation cho classic, nhưng usage_unit không luôn DBU và serverless không xóa mọi storage/network/other charges. Nêu list estimate khác contracted bill/credit/tax và retention/delivery delay của dữ liệu đo. |
| SQL usage | SUM signed usage có thể net correction đúng; không lọc chỉ ORIGINAL. Alias dbus sai ý nghĩa khi có unit khác; cần filter/group unit, scope account/workspace/job metadata. Date-based lookback có thể gồm ngày hiện tại chưa chốt, không phải đúng 30×24 giờ hoặc tháng lịch trước. |
| Classic/serverless | Giữ compute-plane responsibility nhưng không “không cấu hình gì”: environment, dependencies, network, grants, quotas và task/language/API support vẫn cần. Không hứa khởi động trong số giây cố định. |
| Chọn compute | SQL warehouse cho BI và jobs/serverless cho batch phù hợp, nhưng cheapest phải đo cùng output/SLA/SKU. Classic GPU/init-script use cases có constraints theo access mode; không mọi classic configuration hỗ trợ mọi tính năng. |
| Access mode | Giữ standard/dedicated/legacy distinction; compatibility thay theo runtime, R không hỗ trợ trên standard/serverless hiện hành. Multi-user isolation khác compute size. |
| Photon | Giữ C++/vectorized/API compatibility nhưng chỉ supported operations, có fallback. Current docs có defaults/toggle và API flags, không chỉ runtime-name choice. Không biến benchmark/DBU rate thành cam kết tổng cost luôn thấp hơn. |
| Checklist cost | Auto-stop/autoscale/pools/incremental/maintenance phải theo workload; pool idle có cloud cost, predictive maintenance có billing và không miễn phí. Budget alert không tự là hard spending cap. |
| Python config | 15.4.x/i3.xlarge đã đánh dấu minh họa, giữ caveat; cần runtime/node availability, policy/access mode và đủ supported task setup. Không nâng version bừa hoặc gọi dict này đã chạy cloud cluster. |

Tài liệu đối chiếu: [usage](https://docs.databricks.com/aws/en/admin/system-tables/billing),
[price history](https://docs.databricks.com/aws/en/admin/system-tables/pricing),
[Photon](https://docs.databricks.com/aws/en/compute/photon),
[serverless limits](https://docs.databricks.com/aws/en/compute/serverless/limitations).

### Thực nghiệm billing SQL cục bộ

[Runner](practice/check_billing_reference.py) chạy DuckDB2.0.1, in-memory,
không truy vấn account Databricks. DuckDB cấm catalog tên system: lượt đầu
dừng ở BinderException; bản fixture sau thay **chỉ catalog name** thành
billing_fixture, giữ logic aggregation của SQL nguồn. Không báo nguyên SQL
chạy verbatim trên Databricks.

Fixture dùng ORIGINAL100, RETRACTION-100, RESTATEMENT80 và usage20: net100DBU;
lọc ORIGINAL sai thành120. Một SKU storage300 ở đơn vị khác cũng được SQL gốc
đặt tên dbus, cho thấy cần unit-safe metric. Giá đều tự đặt, không phải giá dịch vụ:
join SKU bỏ time interval nhân usage ra estimate130USD; join đúng account/cloud/
SKU/unit/currency và effective interval cho DBU56USD, storage6USD.

Original aggregation không có price join sai; phần join là counterexample
bổ sung cho bài cost đầy đủ, không gán lỗi chưa có cho code nguồn. Fixture
không có usage interval vượt ranh giới thay giá; trường hợp đó cần split/policy
riêng. Flattened rate cũng là schema fixture, không copy như pricing struct
thực. Không so list estimate này với invoice/contract/cloud bill.
[Kết quả và limits](practice/runtime-evidence/billing-reference.json).

## Library kỳ thi: xác minh và giới hạn

Trang chứng chỉ và guide được chính trang ấy liên kết hiện vẫn là Associate,
45 câu tính điểm/90 phút, fee200USD, validity2 năm và weights6/21/22/16/10/10/15.
Nội dung nguồn/track đã ghi đúng pass70 là ngưỡng app, không điểm đậu chính thức.
Giữ các thông tin còn khớp, thêm ngày kiểm/guide version khi sửa sau duyệt,
không tự đổi track thành Professional hoặc mặc định người dùng đã chọn Associate.
[Trang chứng chỉ](https://www.databricks.com/learn/certification/data-engineer-associate).

Kế hoạch bốn tuần chưa nêu tổng giờ thực hành, prerequisites, output fixture
hoặc tiêu chí qua mốc. Không giả định ai cũng hoàn thành cùng thời gian hay
workspace free/trial đều có đủ classic cluster, privileges và features để chạy
mọi bài. Free Edition hiện serverless-only và có quota/feature limits; trial
có điều kiện khác. Chưa tạo account/trial hoặc bật dịch vụ tính phí.
[Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

Các mẹo “native thường đúng” chỉ là heuristic, không thay requirements/SLA/
privacy/compatibility; không học chọn nhãn sản phẩm thay lý do kỹ thuật. Hai
mock cùng bank không là hai đề độc lập hoặc chứng minh proficiency. Không
tái tạo sample questions của guide hoặc coi app là chứng nhận năng lực thật.

## Từng câu platform

| Q | Kết luận |
|---|---|
| 1 | Lakehouse phù hợp nhưng single copy quá tuyệt đối; đề sửa option/explanation thành shared governed data, không cấm nhiều lớp vật lý. |
| 2 | Classic VMs ở customer compute plane đúng; bỏ “control plane không xử lý dữ liệu” tuyệt đối. |
| 3 | Jobs/serverless thay shared interactive compute đúng; sửa option/exp phân biệt lifecycle và measured cost. |
| 4 | Photon đúng, thêm supported operations/fallback. |
| 5 | SQL warehouse đúng; trùng quyết định Q20. |
| 6 | Serverless đúng; thêm API/language/network/quotas và startup không là SLA. |
| 7 | Parquet+log đúng mô hình nền, thêm snapshot reconciliation/protocol scope. |
| 8 | Git folders đúng; giữ, khác productionizing Q31 kiểm nhóm capabilities. |
| 9 | Delta capabilities đúng; time travel/protocol/client support có điều kiện. |
| 10 | Standard access mode đúng cho yêu cầu multi-user isolation đã cho; giữ, bổ sung limits trong bài. |
| 11 | Bronze đúng; retention/privacy/replay và pattern không bắt mọi dự án ba bản vật lý. |
| 12 | Predictive maintenance đúng; trùng Q22. |
| 13 | Metastore đúng nhưng assignment/binding/perms vẫn cần. |
| 14 | Driver là đáp án hợp lỗi nêu; có thể result-size guard trước OOM ở cấu hình khác, không tạo 200GB fixture. |
| 15 | %sql đúng; các magic khác còn theo compute/language support. |
| 16 | Volume đúng hướng nhưng trùng governance Q9 và “any UC-enabled compute” quá rộng; cần đề thay riêng, chưa đổi stem. |
| 17 | UniForm metadata đúng; compatibility/synchronization cần nêu, chưa native interoperability test. |
| 18 | Billing usage đúng nguồn, không tự money invoice; unit/corrections/job attribution phải kiểm. |
| 19 | Serverless benefits multi-select đúng; giữ khác Q6 vì kiểm responsibility/benefits classification, không chỉ chọn tên feature. |
| 20 | Trùng SQL warehouse Q5; cần thay sau duyệt. |
| 21 | Local file không shared đúng multi-node assumption; URI resolve tại process đọc, local[2] không chứng minh cross-machine lỗi. |
| 22 | Trùng predictive maintenance Q12; cần thay sau duyệt. |
| 23 | Recipient-mode contrast đúng; sửa “không sao chép” tuyệt đối và scope authentication options. |

Thêm bốn cặp duplicate decisions: platform Q5/Q20, Q12/Q22,
governance Q9/platform Q16, platform Q3/productionizing Q24. Giữ câu đầu và
đề thay câu sau. Tổng hiện16 cặp đang chờ, chưa có đề thay stem cụ thể cho các
cặp này. Các câu giữ vì năng lực khác đã nêu lý do, không nhận whole-track
semantic duplicate-free chỉ từ exact string search.

## Thẻ lặp: phương án cụ thể, chưa archive

Đã có nhận xét riêng từng thẻ trong [card review](platform-card-review.md).
[24 đề gộp/retire](card-retirement-proposals.json) và
[bảng front/ID/canonical](card-retirement-review.md) chỉ rõ từng thẻ:
23 thẻ key-facts và một platform lặp lại definitions ở deck chuyên đề.
Exact front Repair run: giữ jobs-production#8, đề retire key-facts#33.
Những thẻ so sánh/khả năng khác được giữ với phạm vi rõ, không coi mọi thẻ
cùng nhắc một sản phẩm đều trùng.

Nếu duyệt đủ24 đề thì active cards211→187; platform26→25, key-facts40→17.
Key-facts17 dưới sàn25 của goal: phải giải quyết cấu trúc deck/path trong
blueprint, không thêm8 thẻ filler. Chuyển17 thẻ sang deck khác sẽ đổi IDs theo
schema hiện tại; không tự làm để đủ kích thước hoặc bỏ qua quyền duyệt ID.

Archive phải bảo toàn ID/history và thực sự loại khỏi learner review flow;
không mặc định xóa YAML đủ để seed retire DB rows hoặc suspended đủ để ẩn mọi
giao diện. Thiết kế code/migration và tác động path cần trình riêng sau chốt
blueprint. Chưa sửa code/schema/YAML, chưa chuyển thẻ, chưa seed/deploy.
