# 16 đề sửa platform — chưa áp dụng

Giữ stem/ID/answer/type/difficulty; Q1 và Q3 sửa một option kèm explanation,
14 câu còn lại chỉ explanation. Q16 cần đề thay riêng vì trùng và có “any
UC-enabled compute” quá tuyệt đối; chưa tự đổi stem/ID của câu đó.

## platform Q1

- Option 2 đề xuất: “It lets BI, SQL and ML share governed data in open table formats on object storage, reducing separate silos while supporting ACID transactions and performance features.”
- Explanation đề xuất: “Lakehouse cho nhiều workloads dùng chung governed data/table formats thay vì duy trì các silos riêng không liên kết. Không có nghĩa chỉ một physical copy: bronze/silver/gold, cache, replicas và backups có thể hợp lệ với lineage/retention phù hợp. ACID/table protocol, UC governance và compute performance là các thành phần khác nhau; object storage không bị thay bằng proprietary database file.”

## platform Q2

- Explanation đề xuất: “Trong classic deployment nêu trong đề, cluster VMs xử lý dữ liệu ở compute plane trong cloud account của khách hàng; serverless compute plane do Databricks quản lý trong account của họ. Control plane điều phối/UI/metadata, nhưng không nên suy nó tuyệt đối không bao giờ nhận metadata, results hoặc logs có dữ liệu. Cần đối chiếu deployment/cloud/network model, không dùng sơ đồ hai plane như cam kết data-residency toàn diện.”

## platform Q3

- Option 3 đề xuất: “Configure the task to use classic jobs compute or supported serverless compute for jobs instead of the shared all-purpose cluster”
- Explanation đề xuất: “Jobs compute hoặc supported serverless jobs tách batch khỏi interactive all-purpose workload và tránh giữ shared cluster chỉ để chờ job. Cost thực phụ thuộc SKU/region/contract, startup/runtime và nguồn lực khác; cần đo cùng output/SLA thay hứa luôn rẻ hơn. Serverless không có cùng lifecycle VM cluster per-run như classic jobs compute và vẫn cần environment/data permissions.”

## platform Q4

- Explanation đề xuất: “Photon là native vectorized execution engine tương thích Spark SQL/DataFrame APIs cho supported operations, không phải file format hay service lineage. Có operations fallback sang Spark; không bảo đảm mọi UDF/stateful streaming hoặc mọi workload được tăng tốc, và tổng chi phí phải đo. Enablement/default/API flags phụ thuộc compute interface/runtime, không chỉ chọn tên runtime chứa Photon.”

## platform Q6

- Explanation đề xuất: “Serverless giảm việc chọn instance/runtime và quản lý cluster cho workloads được hỗ trợ, thường khởi động nhanh và tự scale. Không là SLA mọi job bắt đầu trong đúng số giây hoặc không cấu hình gì: dependencies/environments, network/data access, quotas và language/API/task limits vẫn cần kiểm. Pool giúp giảm một phần provisioning nhưng không thay serverless management model.”

## platform Q7

- Explanation đề xuất: “Mô hình vật lý nền của Delta là Parquet data files cùng transaction-log/protocol để xác định snapshot hợp lệ. Đừng đọc mọi Parquet trong thư mục như đều active; native lab đã kiểm orphan file không có add action bị bỏ qua. Classic file-based JSON/checkpoint chỉ là một layout/protocol scope; checkpoint variants và catalog-managed access có yêu cầu riêng, không suy mọi managed table cho phép path-based reader bất kỳ.”

## platform Q9

- Explanation đề xuất: “Delta hỗ trợ ACID, time travel và schema enforcement trong table/protocol/writer được hỗ trợ. Time travel cần log và data files còn trong retention; open format không có nghĩa mọi engine/version đọc được mọi feature như deletion vectors hoặc catalog-managed tables. Không cần dedicated database server riêng cho mô hình file/log cơ bản, nhưng vẫn cần compatible compute và permissions.”

## platform Q11

- Explanation đề xuất: “Trong medallion pattern, bronze giữ raw/near-raw input cùng ingestion metadata để audit/replay khi source/retention/privacy policy cho phép. Silver làm sạch/conform và gold phục vụ business consumption, không bắt buộc chỉ aggregate hoặc mọi dự án ba bản vật lý. Không hứa raw history luôn vô hạn; platinum không thuộc ba lớp của pattern đang hỏi, không cấm tổ chức đặt tên lớp tùy nhu cầu.”

## platform Q13

- Explanation đề xuất: “UC metastore được assign cho các workspaces trong account/region phù hợp tạo governance model tập trung. Vẫn cần identity/groups, workspace bindings, object grants và compatible compute; dùng chung metastore không tự cho mọi workspace/user cùng quyền. Mount/cluster policy không thay quyền dữ liệu UC, còn cloud IAM paths ngoài UC cần quản lý riêng.”

## platform Q14

- Explanation đề xuất: “collect đưa kết quả về driver nên driver là điểm nghẽn memory phù hợp với lỗi nêu trong đề; Spark cũng có thể chặn bởi result-size limits trước OOM ở cấu hình khác. Không cố tái hiện bằng allocation 200GB. Giữ xử lý phân tán và chỉ collect mẫu/bounded aggregate thật nhỏ; limit không tự chứng minh toàn bộ upstream query rẻ.”

## platform Q15

- Explanation đề xuất: “%sql ở đầu cell chọn SQL cho cell đó trong notebook hỗ trợ; không cần đổi notebook extension hay print SQL string. Ngôn ngữ/magic khác còn theo compute/access mode: R không hỗ trợ trên standard/serverless hiện hành, nên không hứa mọi notebook đều dùng được mọi magic. Biến Python không tự trở thành SQL parameter hoặc temp view.”

## platform Q17

- Explanation đề xuất: “UniForm có thể tạo Iceberg metadata để compatible engines đọc cùng Delta data files, không thay Delta transaction log hay mã hóa dữ liệu. Cần table feature/protocol/runtime/client compatibility và metadata synchronization phù hợp; không suy mọi Iceberg engine đọc được ngay hoặc mọi schema feature đều dùng được. Chưa chạy UniForm reader/writer interoperability trong lô review.”

## platform Q18

- Explanation đề xuất: “system.billing.usage là nguồn phù hợp để tổng hợp usage kèm job/compute metadata khi có quyền và coverage. Lọc usage_unit nếu hỏi DBU, giữ signed correction records để tính net và xử lý metadata thiếu; account billing data được centralize nhưng không mọi row gắn đầy đủ job ID. Usage không tự là money cost: cần price interval/currency/contract và cloud charges riêng; DuckDB fixture chỉ kiểm logic trên dữ liệu giả.”

## platform Q19

- Explanation đề xuất: “Serverless quản lý instance/cluster scaling trong Databricks compute plane và thường giảm startup so với provisioning classic mới. Vẫn có environment/dependency, API/language/network/quotas và task support cần chọn; không bảo đảm mọi workload nhanh hơn hoặc mọi cấu hình đều không cần quản lý. Không nhầm compute account với nơi chứa toàn bộ customer storage/data hoặc data-residency policy.”

## platform Q21

- Explanation đề xuất: “Python open tạo local file tại tiến trình notebook; trong classic multi-node assumption, executors trên máy khác không có shared /tmp chỉ vì cùng URI file:. URI local được resolve tại máy/process đang đọc, không luôn trỏ về driver cho mọi API. Dùng supported shared volume/cloud path với quyền đúng; một local[2]/single-node lab không chứng minh lỗi cross-machine. Chưa chạy multi-node Databricks fixture.”

## platform Q23

- Explanation đề xuất: “Open sharing hỗ trợ non-Databricks recipients qua supported authentication/clients, ví dụ credential-file flow trong option; D2D tích hợp recipient UC identity/workspace. Có thể có authentication modes khác theo version/config, không coi token file là mọi trường hợp duy nhất. Không cần vận hành exported replica riêng khác cam kết không chuyển bytes hoặc recipient không lưu kết quả; read-only không là chống sao chép.”
