# 13 đề sửa câu nền tảng/ingestion — chưa áp dụng

Ngày 2026-12-04. Hai stem cần duyệt ID: prepare-1 Q3 làm rõ identity/đường truy cập và prepare-2 Q24 thay câu gần trùng. Các đề còn lại chỉ sửa explanation. Giữ domain/type/difficulty và số lượng câu; Q24 đổi answer theo đề mới. Không seed, chưa đổi source.

## prepare-1 Q1

- Explanation đề xuất: “Trong các lựa chọn, shortcut tới S3 cho phép tham chiếu dữ liệu qua namespace OneLake mà không tự thiết kế ingestion copy hằng đêm. Cần quyền connection/nguồn và format/path phù hợp; external shortcut có thể dùng cache nên không suy không có lưu trữ local hoặc lúc nào cũng đọc trực tiếp bản nguồn. Mirroring và Copy có phạm vi nguồn/replication khác, không dùng mirroring như tên gọi chung cho bucket S3.”
- Lý do: bổ sung cache/quyền, không đồng nhất shortcut với không thể có bất kỳ bản cache nào.

## prepare-1 Q2

- Explanation đề xuất: “Với shortcut file thông thường của tình huống này, Parquet thuần không có transaction log không tự trở thành bảng Delta để SQL endpoint nhận diện. Có thể đặt ở Files rồi chuyển sang table format được hỗ trợ hoặc dùng tính năng chuyển đổi được cấu hình rõ; đừng suy mọi thư mục dưới Tables tự có _delta_log. Khi dạy shortcut/schema/format mới phải đối chiếu chức năng thực tế, không mở rộng quy tắc đơn giản sang mọi loại shortcut.”
- Lý do: giữ lựa chọn hợp lý cho ordinary shortcut, giới hạn quy tắc theo đường chuyển đổi/format.

## prepare-1 Q3

- Stem đề xuất: “Người dùng B đọc trực tiếp file qua OneLake API trong một shortcut nội bộ tới lakehouse khác cùng tenant, dùng danh tính của B, không qua T-SQL Delegated identity hay semantic model. B có quyền ở lakehouse chứa shortcut nhưng không có quyền đọc dữ liệu đích. Kết quả phù hợp là gì?”
- Explanation đề xuất: “Với direct OneLake user-identity path đã nêu, quyền B ở dữ liệu đích được kiểm tra nên request bị từ chối. Không mở rộng kết luận này sang mọi đường đọc: T-SQL Delegated identity hoặc Direct Lake over SQL có thể dùng item owner identity theo cấu hình. Quyền trên shortcut/connection và quyền dữ liệu đích phải được xét theo đúng engine và identity mode, không lấy tên shortcut thay quyết định quyền.”
- Lý do: đề cũ thiếu đường truy cập trong khi tài liệu hiện nêu ngoại lệ delegated identity. Cần duyệt old→new trước áp dụng.

## prepare-1 Q4

- Explanation đề xuất: “Mirroring cho nguồn Azure SQL được hỗ trợ là ứng viên giảm tự xây ingestion và tạo replica Delta phục vụ analytics gần thời gian thực. Vẫn cần cấu hình connection/quyền, kiểm loại bảng/schema được hỗ trợ, trạng thái initial load và replication lag; không hứa không có ETL/DQ/modeling hoặc dữ liệu tức thì sẵn cho mọi engine. Các phương án polling/batch trong đề cần tự điều phối nhiều hơn.”
- Lý do: giữ lựa chọn trong đề, thêm điều kiện và giới hạn replication.

## prepare-1 Q9

- Explanation đề xuất: “Ưu tiên giữ folding cho các bước có thể đẩy về nguồn, giảm dữ liệu trước ranh giới không fold khi phép đổi thứ tự vẫn giữ đúng ý nghĩa nghiệp vụ. Bỏ/tính Index ở nguồn hoặc đổi thứ tự cần kiểm tính tương đương, không di chuyển tùy tiện nếu Index phụ thuộc thứ tự/bộ dòng. Đánh giá staging/Fast Copy/incremental theo connector và phép biến đổi được hỗ trợ; Table.Buffer có thể chặn folding và không tự chữa bottleneck.”
- Lý do: tối ưu phải bảo toàn semantics, không chỉ đổi vị trí mọi bước cho nhanh.

## prepare-1 Q12

- Explanation đề xuất: “ROW_NUMBER theo CustomerID và UpdatedAt giảm dần là cách chọn version mới nhất trong các lựa chọn. Nếu nhiều dòng cùng UpdatedAt, cần tie-break theo source version/sequence đáng tin hoặc chính sách xử lý conflict; timestamp riêng không xác định một hàng duy nhất. DISTINCT/GROUP BY toàn cột không chọn latest, còn TRUNCATE không phải khử trùng.”
- Lý do: nêu tie-break/source contract, tránh kết quả tùy ý khi timestamp bằng nhau.

## prepare-2 Q1

- Explanation đề xuất: “Trong các item được nêu, Warehouse phù hợp T-SQL DML được hỗ trợ và transaction nhiều bảng. Điều này không có nghĩa hỗ trợ toàn bộ SQL Server DDL/DML/features; phải theo T-SQL surface area của Fabric. Lakehouse SQL analytics endpoint chỉ đọc dữ liệu bảng, còn Eventhouse/KQL dành cho kiểu workload khác. Đây là lựa chọn analytics trong các phương án, không tự là hướng thiết kế mọi ứng dụng OLTP.”
- Lý do: bỏ cách hiểu T-SQL đầy đủ theo nghĩa toàn bộ SQL Server và nêu ranh giới workload.

## prepare-2 Q6

- Explanation đề xuất: “Theo surface/types hiện tại của Warehouse, varchar với UTF-8 collation là lựa chọn lưu tiếng Việt trong các phương án; nchar/nvarchar/text không được hỗ trợ như đề nêu. varchar(100) giới hạn theo byte nên không tự chứa đủ 100 ký tự Unicode nhiều byte; chọn độ dài theo dữ liệu và kiểm collation. Không coi đổi sang UTF-8 là bỏ mọi yêu cầu kiểm kích thước/normalization.”
- Lý do: giữ datatype đúng, làm rõ byte và ký tự.

## prepare-2 Q7

- Explanation đề xuất: “Time travel với FOR TIMESTAMP AS OF là tính năng phù hợp khi timestamp cần xem còn trong lịch sử thực sự được giữ. Retention được cấu hình và tuổi bảng/dữ liệu quyết định có đọc được mốc bảy ngày hay không; không chỉ nhớ mặc định rồi hứa mọi warehouse có đủ lịch sử. Phải dùng đúng thời điểm/UTC và quyền; đây không phải VACUUM hoặc restore toàn warehouse.”
- Lý do: nêu điều kiện lịch sử tồn tại thay cho bảo đảm mặc định.

## prepare-2 Q8

- Explanation đề xuất: “Zero-copy clone tạo bảng dựa trên metadata/tham chiếu dữ liệu thay vì sao chép toàn bộ file ngay, phù hợp thử nghiệm trong các phương án. Không suy clone không có mọi chi phí hoặc độc lập hoàn toàn với vòng đời lịch sử; thay đổi sau clone và chính sách retention/storage cần được quản lý. CTAS/COPY tạo dữ liệu mới theo query/copy thay vì cơ chế clone này.”
- Lý do: giữ lợi ích metadata, tránh hứa miễn phí/độc lập mọi lifecycle.

## prepare-2 Q9

- Explanation đề xuất: “Cross-database query bằng database.schema.table phù hợp hai nguồn cùng workspace đã được expose qua SQL analytics endpoint/Warehouse và người chạy có quyền cần thiết. Tên database/schema thực tế phải khớp, không mặc định mọi bảng đều dbo. Query không bắt buộc copy chỉ để join, nhưng điều này không chứng minh cả kiến trúc không có replica/cache hoặc bỏ qua metadata sync/security.”
- Lý do: thêm prerequisites và tách no-copy query khỏi bảo đảm hệ thống chỉ một bản.

## prepare-2 Q19

- Explanation đề xuất: “Trong các lựa chọn, DeltaTable.merge với matched update và not-matched insert diễn tả upsert theo điều kiện đã chọn. Để đúng nghiệp vụ còn cần source unique theo key/version, xử lý update cũ/delete, schema và concurrent writer; MERGE không tự chọn latest hoặc bảo đảm mọi replay idempotent. Append/overwrite có vai trò hợp lệ cho workload khác, chỉ không diễn tả upsert được yêu cầu ở đây.”
- Lý do: không đồng nhất cú pháp MERGE với bảo đảm dữ liệu đúng hoặc nói mọi append/overwrite đều sai.

## prepare-2 Q24

- Stem đề xuất: “Fact sales có ba dòng (CustomerId, Amount): (C1, 12), (C3, 5), (missing, 2). Dimension có hai dòng khóa C1, một dòng khóa C3 và không có khóa missing. LEFT JOIN fact với dimension theo CustomerId rồi SUM Amount, không khử trùng hoặc lọc dòng, cho tổng bao nhiêu?”
- Answer đề xuất: ["31", "31.00", "31,00"]
- Explanation đề xuất: “Hai dòng dimension C1 nhân dòng fact Amount=12 thành hai dòng, C3 đóng góp 5 và missing vẫn giữ 2 do LEFT JOIN: 12×2+5+2=31. Tổng fact trước join là 19. Cần kiểm uniqueness/grain của dimension và xử lý unknown key trước publish; metadata NOT ENFORCED không tự chặn fan-out sai. Fixture Spark đã tái hiện 19→31.”
- Lý do: thay câu nhận diện FOREIGN KEY NOT ENFORCED gần trùng prepare-2 Q4 bằng kiểm cardinality/đối soát số liệu. Giữ text/difficulty 2, cần duyệt stem/answer/old→new.
