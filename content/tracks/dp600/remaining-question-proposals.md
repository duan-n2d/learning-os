# 18 đề sửa phần bank còn lại — chưa áp dụng

17 câu giữ stem/ID; prepare-4 Q9 cần duyệt stem mới. Giữ type/difficulty/answer. Options thay ở prepare-4 Q5/Q6/Q10 để code rõ hoặc đáp ứng đúng yêu cầu. Chưa sửa YAML, không seed/migration.

## prepare-3 Q1

- Explanation đề xuất: “arg_max(Timestamp, *) theo DeviceId trả một row tại timestamp lớn nhất trong mỗi nhóm. Nếu nhiều row cùng max timestamp nhưng khác dữ liệu, cần quy tắc tie-break nghiệp vụ nếu muốn kết quả deterministic. top 1 chỉ xét toàn bảng; sort và take không thực hiện latest per-key. Parser pass chưa chứng minh dữ liệu hoặc tie policy đúng.”

## prepare-3 Q3

- Explanation đề xuất: “OneLake availability tạo và cập nhật Delta representation để các engine được hỗ trợ đọc, tránh phải viết pipeline copy thủ công. Cần kiểm lag, schema mapping, schema synchronization cho SQL endpoint, quyền và framing của Direct Lake. Không hứa mọi engine thấy dữ liệu đồng thời với KQL hoặc coi đây là không có bản biểu diễn dữ liệu khác. Shortcut không trỏ trực tiếp vào một eventstream như bảng Delta.”

## prepare-3 Q4

- Explanation đề xuất: “Eventstream phù hợp ingest, transform và route event tới nhiều đích được hỗ trợ. Transform có thể gồm filter, aggregate, window và join theo capability hiện hành, không chỉ routing. Kiểm source Kafka-compatible connector, schema, partition/ordering và destination semantics; Dataflow batch không thay đường xử lý streaming được yêu cầu.”

## prepare-3 Q5

- Explanation đề xuất: “OneLake catalog hỗ trợ khám phá và lọc item theo metadata/endorsement trong phạm vi quyền và discoverability. Không phải mọi item tenant đều hiển thị hoặc được phép đọc chỉ vì tìm thấy. Capacity Metrics, Monitoring hub và deployment pipeline tập trung tài nguyên, execution và promotion thay vì nhiệm vụ discovery này.”

## prepare-3 Q13

- Explanation đề xuất: “Shortcut hoặc ABFS path là đường đọc dữ liệu được hỗ trợ mà không thiết kế bản sao ETL riêng. Path không cấp quyền: identity thực thi phải có quyền tại item và target cần thiết, schema/path phải đúng. Shortcut external có cache/authentication riêng theo cấu hình. Xuất CSV hoặc Copy mỗi ngày không đáp ứng mục tiêu truy cập trực tiếp.”

## prepare-3 Q14

- Explanation đề xuất: “Nguồn Oracle private cần connection có đường mạng và gateway được connector/workload hỗ trợ. Với on-premises gateway phải kiểm Oracle client/driver và cấu hình máy gateway theo docs; VNet gateway chỉ phù hợp khi network routing và connector support đáp ứng. Gateway không tự cấp Oracle credentials/permissions. Mirroring, Direct Lake hoặc shortcut S3 không thay điều kiện connection của Copy activity này.”

## prepare-3 Q21

- Explanation đề xuất: “from_json dùng schema để parse chuỗi thành struct/map/array tương ứng; cần chọn parse mode, kiểm trường null/schema mismatch và đưa malformed payload vào xử lý lỗi phù hợp. explode tách các phần tử array/map đã có, không thay bước parse JSON string; fillna và groupBy cũng không thực hiện nhiệm vụ đó.”

## prepare-4 Q1

- Explanation đề xuất: “OneLake integration cho semantic model Import xuất các import tables thành Delta representation theo settings/capacity được hỗ trợ. Phải kiểm export/refresh thành công, OneLake permissions và cách notebook/SQL truy cập; RLS của model không tự là quyền file cho mọi consumer. Mirroring database không phải tên feature cho model Import, và không tạo shortcut tới một PBIX để đọc như Delta.”

## prepare-4 Q2

- Explanation đề xuất: “CTAS tạo và lưu bảng mới từ JOIN/GROUP BY trong một câu lệnh phù hợp. Phải xác định grain và uniqueness của customers trước JOIN, nếu không doanh thu có thể fan-out dù SQL chạy thành công. Trigger không hỗ trợ trong Warehouse hiện hành; UPDATE hoặc loop INSERT không đáp ứng cách tạo bảng tổng hợp ngắn gọn này.”

## prepare-4 Q3

- Explanation đề xuất: “Left outer với Orders bên trái giữ mọi order, kể cả không có Customer match. Nếu CustomerId bên phải không unique, một order có thể nhân thành nhiều row; cần kiểm grain trước nhận tổng đúng. Inner loại unmatched orders; right anti trả unmatched phía phải; full outer còn giữ customer không có order, ngoài nhu cầu.”

## prepare-4 Q4

- Explanation đề xuất: “isNotNull loại SQL NULL của Quantity, không tự loại NaN, empty string hoặc invalid business value. Lab Spark với NULL, 1, NaN, 2 giữ ba row, trong đó có NaN. fillna thay giá trị, distinct bỏ duplicate, limit(0) bỏ toàn bộ nên không cùng nhiệm vụ lọc NULL được hỏi.”

## prepare-4 Q5

- Options đề xuất: ["Dùng COPY INTO trong lakehouse", "Đọc directory bằng spark.read.option(\"header\", True).schema(schema).csv(\"Files/raw/orders/\"), rồi write.format(\"delta\").saveAsTable(...) với schema đã chuẩn bị", "Dùng KQL", "Đọc từng file bằng vòng lặp pandas"]
- Explanation đề xuất: “Spark đọc directory theo schema đã định nghĩa rồi ghi format Delta rõ ràng, tránh phụ thuộc provider mặc định. Header chỉ xử lý tên cột, không tự xác minh types/schema quality; cần kiểm malformed records, nulls và duplicate keys trước publish. Loop pandas kéo xử lý về driver; COPY INTO của Warehouse không phải đường ghi lakehouse notebook được hỏi.”

## prepare-4 Q6

- Options đề xuất: ["Duyệt từng dòng bằng vòng for", "Dùng OPTIMIZE", "toPandas rồi isnull().sum()", "Dùng df.agg với F.avg(F.col(c).isNull().cast(\"double\")).alias(c) cho từng cột để tính tỷ lệ NULL trong một aggregation"]
- Explanation đề xuất: “Trung bình chỉ báo isNull dạng 0/1 là tỷ lệ NULL, dùng aggregation phân tán theo cột. Code cũ count(when(...)) chỉ trả số lượng, chưa chia mẫu số: lab bốn row cho count 1 nhưng rate 0.25. Với bảng rỗng, avg trả null và cần policy báo undefined; NaN không là NULL. toPandas kéo dữ liệu về driver và OPTIMIZE không tính metric chất lượng này.”

## prepare-4 Q7

- Explanation đề xuất: “Unknown surrogate key giúp giữ fact không match dimension trong thiết kế cho phép, kèm exception/reconciliation để cập nhật khi dimension tới. Phải giữ natural key/version/event time cho sửa đúng SCD2 và không thay mọi lỗi dimension bằng Unknown im lặng. Warehouse NOT ENFORCED không tự đảm bảo foreign-key integrity; xóa fact làm mất nghiệp vụ.”

## prepare-4 Q8

- Explanation đề xuất: “Aggregate trước Import có thể giảm rows/dung lượng nếu grain cửa hàng-ngày đáp ứng truy vấn. Cần bảo toàn yêu cầu drill detail và phép tổng hợp: average dùng sum/count, distinct count không cộng tùy tiện giữa nhóm. Visual aggregation không giảm rows được Import; calculated column vẫn được lưu theo grain nguồn.”

## prepare-4 Q9

- Stem đề xuất: “Nhóm cần JOIN hai bảng batch tĩnh Orders và Customers rồi lưu kết quả biến đổi theo lô, không có nguồn event stream. Chọn HAI công cụ phù hợp trực tiếp trong các lựa chọn mà không phải viết Python.”
- Explanation đề xuất: “T-SQL JOIN trong Warehouse và Merge queries của Dataflow Gen2 trực tiếp xử lý hai batch tables cho nhu cầu này. Eventstream hiện có stream/reference joins nên không thể nói công cụ đó không hỗ trợ join; nó không phải lựa chọn trực tiếp cho đầu vào thuần batch không có event stream đang hỏi. OneLake catalog là discovery/governance, không thực thi JOIN hai bảng.”

## prepare-4 Q10

- Options đề xuất: ["Orders | where OrderDate == 90d", "Orders | take 90", "Orders | where OrderDate > ago(90d) and OrderDate <= now()", "Orders | top 90 by OrderDate asc"]
- Explanation đề xuất: “ago(90d) xác lập đầu khoảng theo thời điểm query; upper bound now() loại timestamp tương lai, giữ khoảng gần nhất được hỏi. take/top giới hạn số row, không lọc duration. Biểu thức so OrderDate với 90d có thể không bị language parser báo lỗi nhưng vẫn không có nghĩa rolling 90-day range; cần expected data output để kiểm logic.”

## prepare-4 Q11

- Explanation đề xuất: “Lakehouse SQL analytics endpoint cho phép T-SQL views/functions/procedures trên bảng Delta trong supported surface, không ghi lại dữ liệu bảng bằng DML. Warehouse có thể query source qua supported cross-item path nếu identity có quyền. Không có thao tác convert tùy ý lakehouse thành warehouse; endpoint/shortcut không tự cấp source access hoặc cho Spark ghi ngược mọi managed/mirrored item.”
