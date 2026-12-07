# 18 đề sửa storage/refresh — chưa áp dụng

Bốn stem đổi để khử mâu thuẫn hoặc làm rõ giả thiết, cần duyệt riêng trước đổi ID. 14 câu chỉ sửa explanation. Giữ type/difficulty/options/answer của cả 18 câu. Câu nguồn đầy đủ và trường đề xuất được lưu vào JSON khi chạy recorder; không sửa bank YAML.

## semantic-1 Q1

- Lý do: bảng 2 tỷ dòng vượt row guardrail F64 hiện hành; điều kiện cũ không đủ để hứa Direct Lake gần Import.
- Stem đề xuất: “Gold layer có bảng Delta trong OneLake. Nhóm đã kiểm tra bảng và model nằm trong guardrails của capacity hiện có; workload phù hợp đọc cột vào bộ nhớ khi cần. Cần tránh refresh sao chép toàn bộ dữ liệu và ưu tiên hiệu năng tương tự Import. Storage mode phù hợp nhất?”
- Explanation đề xuất: “Direct Lake đọc các cột cần thiết từ Delta vào bộ nhớ và dùng framing để cập nhật tham chiếu, phù hợp các điều kiện đã nêu. Hiệu năng phải đo cold/warm, không được bảo đảm chỉ từ tên mode. DirectQuery thực thi qua nguồn; Import duy trì bản sao và cần chiến lược refresh; Dual chủ yếu giải quyết bảng dimension có thể dùng cache hoặc DirectQuery.”

## semantic-1 Q2

- Lý do: câu chỉ DirectLakeOnly mới lỗi bỏ qua permission denial, lỗi nguồn hoặc khả năng thực thi.
- Explanation đề xuất: “Với on SQL analytics endpoint và Automatic, truy vấn non-materialized SQL view dùng fallback DirectQuery khi identity có quyền và đường thực thi khả dụng. DirectLakeOnly chặn fallback nên trường hợp đó lỗi; những lỗi quyền hoặc nguồn vẫn có thể gây thất bại khi Automatic. On OneLake không tạo Direct Lake table từ non-materialized SQL view.”

## semantic-1 Q3

- Lý do: DirectLakeBehavior cần phạm vi on SQL, vì on OneLake vốn không fallback.
- Stem đề xuất: “Một Direct Lake on SQL analytics endpoint model đang cho phép fallback. Nhóm muốn query báo lỗi khi không thể chạy Direct Lake, thay vì tự dùng DirectQuery, để phát hiện sớm vấn đề trong môi trường kiểm thử. Thiết lập nào?”
- Explanation đề xuất: “DirectLakeBehavior = DirectLakeOnly vô hiệu hóa fallback ở Direct Lake on SQL analytics endpoint. Automatic cho phép fallback; DirectQueryOnly ép đường DirectQuery. Cấu hình này giúp quan sát lỗi, không sửa nguyên nhân về dữ liệu, quyền hay guardrails; Direct Lake on OneLake không có fallback này.”

## semantic-1 Q4

- Lý do: giải thích cũ chỉ nêu DirectQuery/Dual, thiếu Import trong so sánh composite.
- Explanation đề xuất: “Direct Lake on OneLake hỗ trợ các bảng từ nhiều Fabric item và composite với Import, đồng thời không fallback qua SQL endpoint. On SQL analytics endpoint không hỗ trợ composite thông thường với Import, DirectQuery hoặc Dual; các bảng calculation group, what-if và field parameter thuộc ngoại lệ được tài liệu nêu. Không dùng Dual cho mọi bảng để thay thế kiến trúc này.”

## semantic-1 Q5

- Lý do: compaction/V-Order/row count là các cơ chế khác nhau.
- Explanation đề xuất: “Đề đã xác định vượt số file, nên ưu tiên compaction rồi đo lại active file count và query. V-Order tối ưu layout nhưng không tự bảo đảm số file hoặc số dòng nằm trong guardrails; compaction không làm giảm row count của dữ liệu cần giữ. Chỉ cân nhắc SKU phù hợp sau khi kiểm layout, workload và giới hạn hiện hành. License Pro không thay capacity guardrails.”

## semantic-1 Q18

- Lý do: không phải mỗi lần chỉ nạp một partition mới nhất, cũng không miễn initial history load.
- Explanation đề xuất: “Incremental refresh chia dữ liệu theo thời gian và refresh cửa sổ gần đây theo policy, giữ các partition lịch sử ngoài cửa sổ. Lần đầu thường phải nạp store period; cần kiểm folding, thời gian/nguồn lực và xử lý late update hoặc delete lịch sử bằng refresh/backfill phù hợp. Tăng tần suất full refresh không giải quyết chi phí quét lại toàn bảng.”

## semantic-1 Q20

- Lý do: hiện tượng đề hợp với filter không pushdown nhưng explanation tuyệt đối hóa mọi nguồn.
- Explanation đề xuất: “Với hiện tượng tải toàn bộ rồi lọc, cần kiểm bộ lọc RangeStart/RangeEnd có được đẩy xuống nguồn hay không bằng query diagnostics hoặc trace nguồn. Mất folding ở bước lọc có thể gây quét/tải lặp rất lớn; cơ chế cụ thể còn tùy connector và cách tổ chức dữ liệu nguồn. Star schema không tự bảo đảm partition pruning hoặc filter pushdown.”

## semantic-1 Q21

- Lý do: không phải mọi query tổng hợp đều tự hit aggregation.
- Explanation đề xuất: “User-defined aggregation Import có thể trả lời query cấp tháng khi mapping, grain, phép tổng hợp, quan hệ và security phù hợp với fact DirectQuery. Query không match sẽ dùng đường chi tiết. Cần đo aggregation hit và đối chiếu kết quả; DISTINCTCOUNT hoặc average không được tái tổng hợp tùy tiện như SUM. Tắt RLS để tăng tốc là sai yêu cầu bảo mật.”

## semantic-1 Q22

- Lý do: large format không đồng nghĩa quyền quản lý partition qua XMLA.
- Explanation đề xuất: “Trong các lựa chọn, Large semantic model storage format phù hợp model Import lớn. Để refresh partition qua XMLA còn cần capacity và endpoint hỗ trợ read-write, quyền truy cập cần thiết cùng partition/refresh policy phù hợp. Bật large format không tự cấp những quyền đó. Perspectives và Auto date/time không giải quyết kích thước hay quyền XMLA.”

## semantic-1 Q23

- Lý do: chuyển ETL không tự làm nhỏ cột vẫn được Import.
- Explanation đề xuất: “Thêm calculated column thường tăng dữ liệu được lưu, nên không phải cách giảm RAM. Xóa cột không dùng, giảm cardinality khi vẫn giữ yêu cầu nghiệp vụ và loại bỏ auto date tables không cần thiết có thể giảm kích thước. Chuyển phép tính sang ETL có thể thay chi phí refresh, nhưng nếu vẫn Import cùng cột và giá trị thì không bảo đảm giảm RAM; dùng VertiPaq Analyzer để đo.”

## semantic-1 Q25

- Lý do: tránh lời khuyên rewrite luôn tương đương/nhanh hơn.
- Explanation đề xuất: “FE chiếm nhiều thời gian cùng iterator lồng là tín hiệu để kiểm grain, context và số lần tính lặp. Thử đơn giản hóa hoặc dùng biến và filter phù hợp, nhưng phải giữ kết quả với slicer, subtotal, blank và RLS rồi mới so Server Timings trong cùng điều kiện cache. Tăng Delta partition không tự sửa logic DAX ở FE.”

## semantic-1 Q27

- Lý do: bỏ cam kết refresh luôn rất nhanh, giải thích snapshot thành công.
- Explanation đề xuất: “Framing cập nhật metadata và tham chiếu Delta để các query dùng phiên bản mà lần refresh thành công xác lập, không copy toàn bảng như Import hoặc tự chạy OPTIMIZE. Thay đổi tiếp theo ở nguồn không mặc nhiên đã hiện trong model trước framing tiếp theo. Cần kiểm refresh status và freshness thực tế, không xem đây là SLA vài giây.”

## semantic-1 Q28

- Lý do: RLS tự nó không bắt buộc bỏ SSO; cần yêu cầu governance để fixed identity là lựa chọn có cơ sở.
- Stem đề xuất: “Direct Lake model đang dùng cloud connection SSO. Tổ chức chỉ cho người dùng cuối xem dữ liệu qua semantic-model RLS và không muốn cấp cho họ quyền đọc dữ liệu nguồn trực tiếp. Model phải dùng một identity có quyền nguồn tối thiểu cần thiết. Trong các lựa chọn, hướng cấu hình phù hợp nhất?”
- Explanation đề xuất: “Fixed identity cloud connection với query SSO tắt cho phép model truy cập nguồn bằng identity được quản lý, thay vì yêu cầu mỗi consumer có quyền nguồn. Vẫn phải cấp quyền model đúng, cấu hình và kiểm thử semantic-model RLS/OLS, đồng thời kiểm mọi đường đọc nguồn khác. RLS không mặc nhiên yêu cầu fixed identity trong mọi kiến trúc; gateway hoặc tắt RLS không đáp ứng đề.”

## semantic-2 Q1

- Lý do: bảng Import bất kỳ không mặc nhiên có thể chuyển sang Dual; nguồn và quan hệ chưa rõ.
- Stem đề xuất: “Một composite model có Sales ở DirectQuery và dimension Product từ cùng cơ sở dữ liệu SQL hỗ trợ DirectQuery, với quan hệ regular một-nhiều phù hợp. Product cũng được dùng cùng một fact Import. Nhóm muốn Product dùng cache khi truy vấn phía Import và có thể tham gia query nguồn cùng Sales. Storage mode phù hợp nhất cho Product?”
- Explanation đề xuất: “Dual cho Product cho phép dùng dữ liệu cache hoặc đường DirectQuery theo ngữ cảnh, phù hợp dimension dùng với hai phía khi nguồn và quan hệ hỗ trợ. Import luôn có cache nhưng không cung cấp cùng lựa chọn query nguồn; không phải mọi bảng Import hoặc mọi connector đều chuyển được sang Dual. Direct Lake không phải đáp án cho tình huống nguồn SQL này.”

## semantic-2 Q4

- Lý do: hàm xét distinct values của filter context; VALUES là bảng, scalar coercion có điều kiện.
- Explanation đề xuất: “SELECTEDVALUE trả một giá trị khi filter context có đúng một distinct Year; khi không có hoặc có nhiều giá trị, trả alternate result. Chuỗi Nhiều năm là nhãn do tác giả chọn, không mô tả chính xác mọi tình huống rỗng. VALUES trả bảng một cột và có thể được dùng/coerce trong ngữ cảnh thích hợp; nhiều dòng không thể dùng làm một scalar duy nhất.”

## semantic-2 Q5

- Lý do: context transition cần key và relationship để filter tới đúng customer.
- Explanation đề xuất: “Trong calculated column, SUM trực tiếp không chuyển row context thành filter context. CALCULATE hoặc lời gọi model measure thực hiện context transition; để doanh thu lọc đúng từng khách phải có Customer key duy nhất và active relationship truyền filter phù hợp tới Sales. Both không tự thay context transition, và cần kiểm customer trùng key hoặc thiếu quan hệ trước khi nhận kết quả đúng.”

## semantic-2 Q6

- Lý do: endorsement không tự tạo chất lượng và authorization.
- Explanation đề xuất: “Shared semantic model và live reports giúp dùng chung measure, giảm bản sao và quản lý tập trung. Promoted/certified là tín hiệu endorsement theo quy trình, không tự chứng minh dữ liệu đúng, freshness hay RLS. Cần owner, quyền Build/read, kiểm thử metric và vận hành; tạo một model riêng trong mỗi report dễ phân kỳ định nghĩa.”

## semantic-2 Q7

- Lý do: không SQL RLS không có nghĩa đọc file không cần quyền; docs có khác biệt cần runtime test.
- Explanation đề xuất: “Giữ hai lựa chọn: on OneLake không fallback DirectQuery qua SQL endpoint và hỗ trợ nhiều Fabric item. Quyền dữ liệu phải kiểm theo effective identity, OneLake security và semantic-model RLS/OLS; không dựa SQL endpoint RLS làm lớp bảo vệ cho mọi đường file. Các trang Microsoft mô tả một số tương tác SQL RLS khác nhau, cần test mode/identity/tenant trước khi khẳng định thành công hay lỗi; gateway không phải yêu cầu của Direct Lake.”
