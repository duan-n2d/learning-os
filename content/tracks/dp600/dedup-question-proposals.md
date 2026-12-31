# Bảy đề xử lý trùng ý — chưa áp dụng

Bốn câu chưa có proposal trước đây; ba câu thay thế bản proposal cũ, **không cộng thành hai đề sửa cho cùng ID nguồn**. Giữ type/difficulty. Tất cả cần duyệt trước đổi stem/ID. DAX/model RLS dựa tài liệu Microsoft, chưa chạy engine DAX/Fabric; các reference data không thay thế runtime đó.

## prepare-2 Q23

- Lý do: lặp prepare-2 Q15 ở thao tác chọn OPTIMIZE; thay bằng bất biến dữ liệu khi compaction.
- Stem đề xuất: “Bảng Delta trước compaction có 12 dòng, mỗi dòng Amount lần lượt từ 1 đến 12; SUM(Amount)=78. Sau compaction chỉ còn một active data file, không có thao tác nghiệp vụ nào thêm/sửa/xóa dòng. Tổng Amount phải giữ bằng bao nhiêu?”
- Answer đề xuất: ["78"]
- Explanation đề xuất: “Compaction thay layout/file count, không thay các dòng logic của cùng snapshot nghiệp vụ. Tổng phải giữ 78 và row count giữ 12; file count 1 không phải tổng Amount hoặc số dòng. Lab delta-rs đã kiểm 12 active files thành 1 với total 78 không đổi; đây không phải benchmark Fabric/V-Order.”

## maintain-2 Q18

- Lý do: câu điền Certified chỉ lặp mapping reviewer→Certified của maintain-1 Q6; thay bằng đọc kết quả quyền nhiều vùng.
- Stem đề xuất: “Một SQL row-filter policy đã cấu hình đúng phép tồn tại trong bảng mapping UserRegion. User A được phép EU và APAC. Ba dòng fact có (Region, Amount): (EU,100), (APAC,50), (US,30). Mỗi dòng fact tính một lần. Tổng Amount user A được xem là bao nhiêu?”
- Answer đề xuất: ["150"]
- Explanation đề xuất: “Policy cho phép hai vùng nên giữ dòng EU và APAC, tổng 100+50=150; US không được phép. Predicate tồn tại không nhân dòng fact khi mapping có dòng thừa. Reference SQL kiểm total150 và trường hợp naïve JOIN mapping trùng làm total250; không nhận đây là test Fabric T-SQL/Entra.”

## maintain-2 Q9

- Lý do: câu generic Semantic Link Labs trùng thao tác BPA trong maintain-1 Q16; giới hạn sang metadata inventory bằng Python.
- Stem đề xuất: “Nhóm vận hành cần notebook Python đọc metadata relationships của nhiều semantic model được cấp quyền và xuất inventory để review, không phải chạy bộ rule BPA. Vai trò phù hợp của Semantic Link Labs trong tình huống này là gì?”
- Explanation đề xuất: “Khả năng đọc/quản trị metadata và thao tác TOM bằng Python trong lựa chọn đúng phù hợp nhiệm vụ inventory. Không đồng nhất mọi thao tác Labs với BPA: BPA là kiểm rule chất lượng, còn ở đây cần quan hệ/model metadata. Identity và endpoint/model support vẫn phải kiểm; chưa có notebook Fabric chạy thật. Eventstream hoặc nạp CSV không thực hiện nhiệm vụ metadata này.”

## semantic-1 Q31

- Lý do: câu điền SELECTEDMEASURE lặp keyword đã có trong semantic-1 Q17; thay bằng phân biệt BLANK và zero theo strict comparison.
- Stem đề xuất: “Một measure Revenue trả BLANK() vì ngữ cảnh hiện tại chưa có doanh thu. Measure Flag = IF([Revenue] == 0, 1, 0) dùng toán tử so sánh nghiêm ngặt ==. Flag trả số nào?”
- Answer đề xuất: ["0"]
- Explanation đề xuất: “Theo DAX operator reference, == không coi BLANK là bằng số0 nên điều kiện false và Flag=0. Với phép = thông thường, BLANK có thể được coi như0 trong comparison. Phải phân biệt không có dữ liệu với doanh thu thực bằng0 trước khi chọn cách hiển thị; kết luận này dựa tài liệu, chưa được DAX engine chạy trong reviewer lab.”

## semantic-1 Q14

- Thay thế: bản classic-date clarification trong modeling-context-question-proposals.md Q14. Bản đó vẫn lặp kiến thức date prerequisites của semantic-1 Q9; giữ Q9 làm bài chẩn đoán date table.
- Stem đề xuất: “Trong filter Color=Blue, [Sales]=7; nếu bỏ filter Color thì [Sales]=27. Xét measure M = VAR r = [Sales] RETURN CALCULATE(r, REMOVEFILTERS('Product'[Color])). Chọn HAI khẳng định đúng về scalar variable r và kết quả M.”
- Options đề xuất: ["r luôn được tính lại mỗi khi CALCULATE thay filter", "r giữ giá trị7 trong context nơi biến được định nghĩa", "M trả7 vì CALCULATE nhận scalar đã tính, không phải gọi lại measure Sales", "VAR ghi giá trị27 trở lại bảng Sales"]
- Answer đề xuất: [1, 2]
- Explanation đề xuất: “VAR lưu kết quả tại context định nghĩa. r đã là scalar7 trước các filter trong RETURN, nên CALCULATE(r,...) không tính lại Sales ở context đã bỏ Color; M vẫn7. Muốn tính lại measure trong context mới phải truyền biểu thức/measure phù hợp thay vì scalar cũ. Đây là lỗi context của biến, khác câu Q13 chọn VAR để tránh lặp phép tính. Dựa DAX VAR/best-practice docs; chưa có DAX engine test.”

## maintain-1 Q19

- Thay thế: bản on-OneLake/fixed-identity clarification trong security-lifecycle-question-proposals.md Q19. Bản đó gần trùng semantic-1 Q28 sau sửa; giữ Q28 cho kiến trúc consumer không raw access.
- Stem đề xuất: “Consumer có quyền read-only trên semantic model, không có quyền Write. Người này đồng thời thuộc hai model RLS role: một role cho EU, role kia cho APAC, không có role khác hoặc restriction nguồn bổ sung. Quy tắc nào mô tả quyền dòng từ hai role này?”
- Options đề xuất: ["Chỉ lấy giao EU và APAC nên không thấy vùng nào", "Quyền model RLS cộng dồn: được thấy dữ liệu EU hoặc APAC", "Model tự chọn một role ngẫu nhiên mỗi lần query", "Gán hai role tự biến consumer thành workspace Admin"]
- Answer đề xuất: 1
- Explanation đề xuất: “Model RLS roles là additive theo Microsoft: với các giả thiết đã nêu, user nhận tập dòng EU hợp APAC. Không lấy giao hai role, chọn ngẫu nhiên hay cấp writer quyền. Đây là model RLS, không áp quy tắc này tùy tiện cho tổ hợp OneLake role hoặc intersection giữa hai lớp bảo mật. Cần real Viewer/identity test khi triển khai; reviewer chưa chạy model Fabric.”

## semantic-2 Q7

- Thay thế: bản explanation-only trong storage-refresh-question-proposals.md Q7; source cũ lặp multi-source/no-fallback của semantic-1 Q4.
- Stem đề xuất: “ETL ghi hai bảng Delta Orders và Lines bằng các commit riêng. Reviewer đọc trực tiếp Delta sau commit Orders, trước commit Lines, thấy hai tổng150 và100 trong khi batch hoàn tất phải là150 và150. Hai bảng sẽ làm nguồn cho semantic model. Chọn HAI nhận định phù hợp về publication của batch.”
- Options đề xuất: ["Chọn Direct Lake on OneLake tự biến hai Delta commit thành một transaction nhiều bảng", "ACID trên từng Delta table không tự chứng minh publication nguyên tử của cả batch", "Cần thiết kế publish gate cùng reader/framing protocol và kiểm batch đã hoàn tất trước công bố snapshot mong muốn", "Chạy VACUUM RETAIN 0 HOURS sẽ bảo đảm model chỉ thấy batch nhất quán"]
- Answer đề xuất: [1, 2]
- Explanation đề xuất: “Hai commit riêng có thể tạo trạng thái trung gian giữa các bảng; chọn mode không tự biến ETL thành transaction liên bảng. Cần giao thức publish/read hoặc orchestration phù hợp, kiểm mọi đường đọc và auto-update/framing behavior, không chỉ một marker không ai dùng. Lab Delta cục bộ đã quan sát150/100→150/150, chưa chạy semantic-model framing. VACUUM không giải quyết batch atomicity và retention0 có thể phá history.”
