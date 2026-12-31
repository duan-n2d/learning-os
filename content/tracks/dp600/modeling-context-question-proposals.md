# 14 đề sửa modeling/context — chưa áp dụng

Ngày 2026-12-04. Giữ file domain/type/difficulty và số câu. Ba stem semantic-1 Q11/Q14/Q30 cần duyệt ID; Q11/Q14 đổi options, Q30 đổi answer theo đề mới. Các câu khác chỉ sửa explanation, riêng prepare-3 Q18 sửa hai options để bỏ khẳng định folding tuyệt đối. Receipt lưu old/proposed đầy đủ; không seed hoặc migration.

## prepare-3 Q2

- Explanation đề xuất: “Dùng where Timestamp > ago(1h) và Level == Error rồi summarize count() by bin(Timestamp, 5m) để đếm theo bucket năm phút. Câu SELECT là SQL, không phải KQL đang yêu cầu; điều kiện Timestamp < ago(1h) lấy dữ liệu cũ hơn cửa sổ cần xét; biểu thức summarize bin(...) by count() không diễn tả phép đếm nhóm đúng. Không dùng số thứ tự distractor trong explanation để tránh nhầm khi hiển thị/đảo lựa chọn.”
- Lý do: explanation nguồn gán nhầm loại lỗi cho các phương án; giữ đáp án đúng.

## prepare-3 Q10

- Explanation đề xuất: “Table.TransformColumns với Text.Trim và phép đổi hoa/thường thích hợp giúp chuẩn hóa Region theo business rule. Chọn culture và quy tắc mã/nhãn rõ; Text.Proper không mặc định đúng cho acronym hoặc identifier cần phân biệt hoa thường. Remove Duplicates/Group By không sửa giá trị chuỗi, còn Pivot thay hình dạng bảng. Cần kiểm null/error trước chuẩn hóa.”
- Lý do: thêm ranh giới normalization thay vì coi mọi đổi case đều an toàn.

## prepare-3 Q12

- Explanation đề xuất: “EVALUATE SUMMARIZECOLUMNS với tên cột Product[Category] và biểu thức SUM(Sales[Amount]) là dạng DAX query trong các lựa chọn. Table.Group là Power Query M, SELECT ... GROUP BY là SQL, còn phép pipe summarize thuộc KQL. Để số liệu theo Category đúng vẫn cần quan hệ/model/filter context phù hợp; không chỉ có cú pháp DAX là đủ.”
- Lý do: sửa việc explanation nguồn đánh nhầm số lựa chọn/ngôn ngữ, không đổi stem/ID.

## prepare-3 Q15

- Explanation đề xuất: “Trong các lựa chọn, Replace phù hợp nếu mỗi lần refresh tạo full snapshot mong muốn của bảng đích; Append sẽ tiếp tục thêm output và có thể lặp. Nếu output chỉ là incremental subset thì Replace toàn bảng có thể làm mất lịch sử; phải chọn policy/range/upsert đúng destination. Kiểm chất lượng trước publish và xử lý refresh rỗng/lỗi theo contract, không coi Replace tự bảo đảm mọi dữ liệu đúng hoặc atomic qua nhiều bảng.”
- Lý do: phân biệt full snapshot với incremental input và an toàn publish.

## prepare-3 Q16

- Explanation đề xuất: “Sinh date dimension tường minh bằng T-SQL, Spark hoặc M rồi nạp vào Warehouse là lựa chọn phù hợp. Phải duy trì phạm vi theo thời gian phát sinh và kỳ cần báo cáo, không hiểu một lần là không bao giờ mở rộng/cập nhật. Auto date/time tạo bảng ẩn trong semantic model, không tạo date dimension Warehouse được quản lý chung. Kiểm unique/no-null/ngày liên tục và quy tắc lịch theo kỹ thuật time intelligence sử dụng.”
- Lý do: làm rõ lifecycle date dimension thay cho one-off vô hạn.

## prepare-3 Q18

- Options đề xuất: ["Phần biến đổi không được offload xuống nguồn được thực thi bởi Power Query engine", "Toàn bộ query tự chuyển sang DirectQuery", "Nguồn dữ liệu bị xóa", "Có thể đưa lọc/chọn cột foldable lên trước nếu bảo toàn ý nghĩa nghiệp vụ"]
- Explanation đề xuất: “Power Query thực thi phần biến đổi không được đẩy xuống nguồn; query có thể full, partial hoặc no folding. Không coi chuỗi step là luật mọi bước sau một điểm đều local trong mọi connector/optimized plan; indicator có thể inconclusive và cần plan/diagnostics/source query. Đưa filter/projection lên sớm chỉ khi giữ đúng logic, không tự đổi mode thành DirectQuery hoặc xóa nguồn.”
- Lý do: giữ đáp án [0,3], bỏ khẳng định tuyệt đối về mọi bước sau ranh giới folding.

## prepare-3 Q22

- Explanation đề xuất: “USERPRINCIPALNAME() trả UPN của người dùng hiện hành trong ngữ cảnh đánh giá và thường dùng đối chiếu bảng quyền cho RLS. UPN không phải lúc nào cũng bằng địa chỉ email hiển thị, có thể đổi và có biểu diễn đặc biệt với guest/B2B. Phải kiểm identity mapping ở client/service và role thật; tên hàm đúng không chứng minh RLS đã chặn mọi đường đọc dữ liệu.”
- Lý do: bỏ đồng nhất UPN/email và lời hứa identity bất biến.

## semantic-1 Q7

- Explanation đề xuất: “Conformed Product dimension có khóa unique và quan hệ một-nhiều tới từng fact cho phép lọc chung theo Product mà không nối trực tiếp hai bảng fact. Vẫn cần kiểm grain của Sales/Budget và measure phù hợp khi hiển thị cấp chi tiết hơn budget. Gộp hai fact chỉ đúng nếu có thiết kế grain/semantics tương thích; Both giữa facts không tự sửa mô hình. Không cần khóa Product unique ở phía nhiều của Budget.”
- Lý do: giữ thiết kế phù hợp nhưng không hứa conformed dimension tự sửa mọi khác grain.

## semantic-1 Q8

- Explanation đề xuất: “Bridge CustomerAccount biểu diễn các cặp khách–tài khoản là thiết kế phù hợp. Hai quan hệ một-nhiều vào bridge chưa tự cho filter đi từ Customer qua bridge tới Account/transaction fact; phải thiết kế đường lọc có kiểm soát hoặc measure filter phù hợp, tránh bật Both mọi nơi. Với joint account, tổng inclusive theo từng khách không nhất thiết cộng được thành tổng portfolio; cần định nghĩa cách đếm/phân bổ và kiểm RLS riêng.”
- Lý do: bổ sung filter path và non-additivity, không chỉ vẽ hai 1:* là đủ.

## semantic-1 Q9

- Explanation đề xuất: “Trong cách dùng cột Date theo classic time intelligence đang học, bảng ngày phải đáp ứng unique/no-null/phạm vi/ngày liên tục và được cấu hình/đánh dấu theo yêu cầu model. Chỉ có ngày giao dịch là dấu hiệu date dimension không đủ chuẩn để bảo đảm tính kỳ đúng; cần bảng lịch riêng và quan hệ đúng. Không mở rộng các điều kiện classic thành mọi calendar-based overload hoặc kết luận mọi measure lỗi chỉ do một thuộc tính Mark.”
- Lý do: giới hạn technique và thêm điều kiện, không đánh đồng mọi time intelligence.

## semantic-1 Q11

- Stem đề xuất: “Trong star schema có quan hệ active một-nhiều Product→Sales, [Revenue] = SUM(Sales[Amount]) và slicer đang chọn màu Blue. Cần thay filter bảng trong CALCULATE([Revenue], FILTER(Sales, RELATED('Product'[Color]) = "Red")) bằng filter cột nhưng giữ nguyên giao với filter hiện có. Lựa chọn nào phù hợp?”
- Options đề xuất: ["Thêm VAR trống", "Đổi CALCULATE thành SUMX", "Dùng CALCULATE([Revenue], KEEPFILTERS('Product'[Color] = \"Red\"))", "Thêm ALL('Sales')"]
- Explanation đề xuất: “Với measure SUM và mô hình đã nêu, visible Sales đang bị lọc Blue nên tìm Red trong tập đó cho tập rỗng. Filter cột Red không KEEPFILTERS có thể ghi đè filter Blue và đổi kết quả. KEEPFILTERS giữ giao trên Color, phù hợp yêu cầu bảo toàn ngữ nghĩa trong tình huống này. Sau khi đúng kết quả mới benchmark; không biến lời khuyên dùng column filter thành thay thế tương đương mọi FILTER/fact/measure/model.”
- Lý do: câu cũ tối ưu bằng cách có thể thay semantics. Stem và option cần duyệt; reference SQL chỉ minh họa tập Blue∩Red khác Red, chưa chạy DAX engine.

## semantic-1 Q13

- Explanation đề xuất: “VAR giúp đặt tên và tái dùng giá trị đã tính trong context tại chỗ khai báo, làm biểu thức dễ đọc/kiểm tra hơn. Biến không tự tái tính theo filter context mới khi đưa vào CALCULATE, và không phải cache chung qua mọi dòng/query. Lợi ích hiệu năng tùy biểu thức/engine/plan, phải đo chứ không hứa mọi VAR đều nhanh hơn.”
- Lý do: giữ lựa chọn hợp lý, giới hạn thời điểm đánh giá và hiệu năng.

## semantic-1 Q14

- Stem đề xuất: “Chọn HAI yêu cầu của bảng Date trong cách dùng cột ngày theo classic time intelligence đang học, không dùng calendar-based time intelligence.”
- Options đề xuất: ["Phải là bảng Direct Lake", "Được đánh dấu Mark as date table theo yêu cầu classic time intelligence", "Cột Date liên tục, mỗi ngày một lần, không thiếu ngày", "Cột Date kiểu text"]
- Explanation đề xuất: “Trong scope classic đã nêu, date table cần ngày duy nhất, không null, liên tục, bao phủ kỳ cần tính và đánh dấu theo yêu cầu model; quan hệ phải đúng cột/key. Không bắt buộc storage mode Direct Lake và cột text không là cột ngày hợp lệ. Calendar-based có metadata/overload và yêu cầu khác nên không áp câu này như quy tắc chung cho mọi kỹ thuật.”
- Lý do: làm rõ classic và bỏ lựa chọn nguồn cho phép chỉ có quan hệ thay Mark nói chung; cần duyệt stem/options/old→new.

## semantic-1 Q30

- Stem đề xuất: “Ba dòng fact chi tiết hóa đơn có phí vận chuyển lặp theo hóa đơn: (O1, L1, 5), (O1, L2, 5), (O2, L1, 2). Phí mỗi hóa đơn chỉ tính một lần. Tổng phí vận chuyển đúng là bao nhiêu?”
- Answer đề xuất: ["7", "7.00", "7,00"]
- Explanation đề xuất: “O1 có phí 5, O2 có phí 2, tổng đúng 7. SUM trên cả ba dòng chi tiết cho 12 vì phí O1 bị lặp. Cần giữ measure ở order grain hoặc phân bổ xuống line theo business rule; chỉ lấy MAX theo order hợp lệ ở fixture vì phí nhất quán trong từng order. Không dùng dedup Amount vì hai hóa đơn khác nhau có thể cùng phí.”
- Lý do: thay câu nhớ tên USERELATIONSHIP gần trùng semantic-1 Q6 bằng kiểm grain/additivity đã có lab. Giữ text/difficulty 2, cần duyệt stem/answer/old→new.
