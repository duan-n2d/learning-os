# Microsoft DP-600 Fabric Analytics Engineer — Bước 0: kiểm kê

Ngày 2026-12-04. Đây là kiểm kê nguồn và khoảng thiếu, chưa phải nghiệm thu nội dung hoặc blueprint mới. Không sửa deck, câu hỏi, library, learn hoặc path trong đợt này; không seed/deploy.

## Tổng quan và mốc ID

**11 deck / 291 thẻ; 148 câu; 22 library; 8 learn / 57 step.** Path có 4 chapter / 29 lesson / 725 phút học khai báo. Chưa có dự toán giờ thực hành riêng đã được review.

Có **291 ID thẻ** và **148 ID câu** duy nhất. Lưu văn bản, hash từng file và ID ở `practice/runtime-evidence/initial-inventory.json`. ID câu neo theo domain cấp file như seed; retag domain từng câu không đồng nghĩa đổi neo file.

Trùng front chuẩn hóa: **0 nhóm**; trùng stem chuẩn hóa: **0 nhóm**. Đây là so khớp chính xác sau bỏ khác biệt hoa/thường và khoảng trắng, chưa phải review trùng ý.

## Deck

| Deck | Thẻ |
|---|---:|
| `dp600-dataflows-powerquery` | 27 |
| `dp600-dax` | 28 |
| `dp600-lakehouse-delta` | 26 |
| `dp600-lifecycle-devops` | 25 |
| `dp600-onelake-workspaces` | 26 |
| `dp600-performance-monitoring` | 26 |
| `dp600-pipelines-notebooks` | 25 |
| `dp600-rti-kql` | 27 |
| `dp600-security-governance` | 26 |
| `dp600-semantic-model-design` | 29 |
| `dp600-warehouse-tsql` | 26 |

## Domain và difficulty

| Domain | Dễ/TB/khó | Tổng | Single/multi/text/essay | Trọng số app |
|---|---:|---:|---:|---:|
| `maintain` | 2/31/6 | 39 | 33/3/3/0 | 27 |
| `prepare` | 4/59/7 | 70 | 62/4/4/0 | 47 |
| `semantic` | 0/29/10 | 39 | 34/2/3/0 | 26 |

Tổng dễ/TB/khó: **6/119/23**. Difficulty hiện là nhãn biên soạn, chưa đo bằng dữ liệu người học. Chưa chọn tỷ lệ/số câu mục tiêu theo bậc ở Bước 0.

## Chapter và toàn bộ lesson path

| Chapter | Lesson | Phút | Checkpoint theo quy ước |
|---|---|---:|---|
| `w1` | `exam-fabric-overview`, `workspaces-onelake`, `lakehouse-delta`, `warehouse-tsql`, `choose-data-store`, `dataflows-gen2`, `pipelines-mirroring` | 175 | Chưa có |
| `w2` | `notebooks-pyspark`, `power-query-m`, `tsql-transform`, `kql-basics`, `star-schema`, `semantic-storage-modes`, `relationships-composite` | 175 | Chưa có |
| `w3` | `dax-filter-context`, `dax-iterators-variables`, `dax-time-intelligence`, `calculation-groups`, `incremental-aggregations`, `security-workspace-item`, `security-rls-ols-cls` | 175 | Chưa có |
| `w4` | `labels-endorsement`, `git-deployment`, `xmla-tools`, `performance`, `monitoring-capacity`, `final-review`, `mock-exam-1`, `mock-exam-2` | 200 | Chưa có |

## Library

| Bài | Phút khai báo | Concept đã gắn |
|---|---:|---|
| `calculation-groups` | 8 | Chưa gắn |
| `dataflows-pipelines-notebooks` | 9 | Chưa gắn |
| `dax-filter-context-calculate` | 10 | Chưa gắn |
| `dax-time-intelligence` | 8 | Chưa gắn |
| `exam-strategy-4-week-plan` | 9 | Chưa gắn |
| `fabric-architecture-licensing` | 9 | Chưa gắn |
| `git-deployment-pipelines` | 10 | Chưa gắn |
| `incremental-refresh-aggregations` | 9 | Chưa gắn |
| `kql-real-time-intelligence` | 8 | Chưa gắn |
| `lakehouse-warehouse-eventhouse` | 9 | Chưa gắn |
| `monitoring-capacity` | 8 | Chưa gắn |
| `onelake-shortcuts` | 8 | Chưa gắn |
| `performance-tuning` | 10 | Chưa gắn |
| `power-query-m-essentials` | 9 | Chưa gắn |
| `pyspark-essentials` | 9 | Chưa gắn |
| `rls-ols-cls` | 10 | Chưa gắn |
| `semantic-storage-modes-direct-lake` | 10 | Chưa gắn |
| `sensitivity-labels-endorsement` | 8 | Chưa gắn |
| `star-schema-design` | 9 | `data/star-schema`, `data/semantic-layer` |
| `tsql-warehouse` | 10 | Chưa gắn |
| `workspace-roles-item-permissions` | 9 | Chưa gắn |
| `xmla-external-tools` | 8 | Chưa gắn |

## Learn

| Bài | Phút khai báo | Step | Câu check |
|---|---:|---:|---:|
| `dataflow-pipeline-notebook` | 12 | 7 | 3 |
| `deployment-pipelines-git` | 12 | 8 | 3 |
| `direct-lake-fallback` | 12 | 7 | 3 |
| `fabric-architecture-onelake` | 10 | 7 | 3 |
| `lakehouse-vs-warehouse` | 10 | 7 | 3 |
| `medallion-in-fabric` | 12 | 7 | 3 |
| `rls-ols-security` | 12 | 7 | 3 |
| `star-schema-semantic-model` | 10 | 7 | 3 |

Không cộng cơ học phút learn/library vào phút path: có thể các bài được đọc trong cùng buổi. Cần blueprint xác định thời gian học và thực hành trước khi đưa tổng giờ cho người học.

## Khoảng thiếu và giới hạn đã xác định

- Ngân hàng có 148 câu nhưng chỉ 6 câu dễ: semantic 0 câu dễ, maintain 2, prepare 4. Chưa có ánh xạ độ khó theo bậc; không đổi nhãn hàng loạt để ép tỷ lệ.
- Path có 29 lesson, trong khi description nói 28 buổi. Tuần 4 có tám lesson, hai tuần thi thử vẫn là lesson riêng. Cần chọn lại lịch hoặc cách mô tả sau khi lập blueprint, không xóa một buổi chỉ để khớp con số.
- Bốn chapter hiện là bốn tuần, chưa chứng minh đó là bốn bậc tăng dần có điều kiện vào/ra. Cả bốn chưa có checkpoint theo quy ước; cần mốc bậc và mini-project nối tiếp, giờ học/thực hành riêng.
- Gắn concept chung mới có data/delta-lake và data/lakehouse. Khi review cần đối chiếu star schema, semantic layer, PII và orchestration với registry có sẵn, tránh viết lại bài data-eng.
- Các bảng SKU, Direct Lake on OneLake/on SQL endpoint, quyền và tính năng preview cần đối chiếu tài liệu khi sửa từng bài. Chưa kết luận các khẳng định hiện có sai hoặc đúng chỉ từ tên bài.

## Đối chiếu chứng chỉ hiện hành

[Study guide Microsoft](https://learn.microsoft.com/en-gb/credentials/certifications/resources/study-guides/dp-600) ghi phiên bản 19/10/2026 và ba nhóm tỷ trọng 25–30%, 45–50%, 25–30%. Trọng số app 27/47/26 nằm trong các khoảng đó; không gọi chúng là tỷ lệ cố định Microsoft công bố.

[Trang chứng chỉ](https://learn.microsoft.com/en-us/credentials/certifications/fabric-analytics-engineer-associate/) xác nhận thời gian làm bài 100 phút. 40 câu là cấu hình luyện của app, không phải số câu thi chính thức đã được chứng minh.

[Quy tắc chấm Microsoft](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) nói 700 là điểm quy đổi và không nhất thiết bằng 70% điểm. `pass_pct: 70` trong app phải được diễn đạt là ngưỡng luyện nội bộ, không dùng để hứa đậu thi thật.

## Link và nguồn chưa kiểm

Đã đối chiếu tồn tại 140 tham chiếu nội bộ; không có link nội bộ thiếu đích. Registry có 2 concept được tham chiếu, thiếu đích: 0.

Direct GET: 73/75 URL nguồn trả 200; 0 cần kiểm lại; 2 host ví dụ không truy cập. Kết quả có thời điểm và URL đích ở `practice/runtime-evidence/source-links.json`. HTTP 200 không chứng minh tính đúng của tài liệu hoặc ví dụ.

## Bước tiếp theo

Trình duyệt kiểm kê Bước 0, sau đó mới lập blueprint và track point theo 4–6 bậc. Giữ tối đa nội dung, thêm kiến thức thiếu trước chỗ cần dùng, ghi rõ tiêu chí thực hành và từng bài cần ôn. Chưa có bậc nào được đánh dấu review hoàn tất trong đợt kiểm kê này.
