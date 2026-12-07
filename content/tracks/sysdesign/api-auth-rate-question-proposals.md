# Đề sửa explanation API/auth/rate limit — chưa áp dụng

Ngày 2026-12-04. Bảy câu chỉ đề sửa explanation; giữ stem/options/answer/type/
difficulty và ID nguồn. Blueprint chưa được duyệt; không seed hay migration.

## communication Q1

- ID: `s_7582232bcd3ef2dd`.
- Explanation đề xuất: “Idempotency key đại diện một ý định và phải được server ràng buộc theo principal/operation cùng tham số hợp lệ. Receipt và tác dụng nghiệp vụ cần phối hợp nguyên tử trong ranh giới được bảo vệ; request cùng key nhưng payload khác phải bị xử lý theo contract, không âm thầm trả kết quả của ý định khác. Nếu payment provider nằm ngoài DB thì còn cần idempotency/phối hợp ở provider. Tăng timeout hoặc cấm retry không giải quyết đúng khoảng lỗi; GET không phù hợp cho tác dụng tạo thanh toán.”
- Lý do: bổ sung điều kiện chống trừ tiền lặp, không hứa chỉ thêm header là đủ.

## communication Q2

- ID: `s_3a5a57aeb46f8790`.
- Explanation đề xuất: “Trong các lựa chọn, GraphQL cho client yêu cầu tập trường phù hợp từng màn hình nên có lợi khi cần hình dạng dữ liệu linh hoạt. REST cũng có thể hỗ trợ sparse fields, tham số chọn trường hoặc projection mà không bắt buộc tạo endpoint riêng cho mọi màn hình. Lựa chọn cần xét cache, authorization, độ phức tạp query và chi phí resolver; GraphQL không tự bảo đảm nhanh hoặc ít byte hơn cho mọi workload.”
- Lý do: sửa khẳng định sai rằng REST chỉ trả tập trường cố định trừ khi thêm endpoint.

## communication Q3

- ID: `s_fdadfe961ccabd43`.
- Explanation đề xuất: “Với query/index đang dùng, OFFSET lớn thường phải đi qua rồi bỏ các dòng trước trang. Keyset dùng điều kiện trên bộ khóa sắp xếp ổn định và index phù hợp để tránh bỏ số lượng lớn dòng; nếu sort key không duy nhất cần tie-breaker, ví dụ cặp thời gian và id. Keyset không tự cung cấp snapshot khi có insert/update/delete và không chứng minh mọi query nhanh hơn nếu chưa kiểm plan.”
- Lý do: giữ giải pháp đúng hướng, bổ sung điều kiện order/index và giới hạn consistency.

## communication Q5

- ID: `s_de52c05464e50ec4`.
- Explanation đề xuất: “Theo HTTP semantics, PUT, DELETE và các safe method như GET là idempotent về tác dụng dự kiến khi lặp request giống nhau. Response có thể khác nhau, ví dụ DELETE thành công rồi lần sau trả 404 nhưng tài nguyên vẫn không còn. POST không được mặc định định nghĩa là idempotent; ứng dụng vẫn có thể thiết kế operation POST idempotent bằng một contract như idempotency key.”
- Lý do: phân biệt định nghĩa method với contract bổ sung của ứng dụng và với response giống hệt.

## architecture Q3

- ID: `s_723dee419faca663`.
- Explanation đề xuất: “OIDC chuẩn hóa authentication và ID token trên nền OAuth2, nên là phương án cung cấp danh tính phù hợp. App phải validate ID token; issuer cùng subject là định danh ổn định theo spec. Email chỉ được nhận khi scope/claim request và chính sách provider cho phép, có thể qua ID token hoặc UserInfo; không coi email luôn có hoặc tự được xác minh. OAuth2 thuần chuẩn hóa authorization chứ không tự cung cấp cùng contract danh tính.”
- Lý do: bổ sung điều kiện nhận email và định danh đúng, không đổi đáp án OIDC.

## architecture Q4

- ID: `s_3e413de21ce4cb73`.
- Explanation đề xuất: “SPA là public client nên secret nhúng trong JavaScript không giữ được bí mật. Với PKCE đúng cách, token endpoint yêu cầu verifier tương ứng challenge đã gắn với code; bên chỉ lấy được code nhưng không có verifier không đổi được token. PKCE không mã hóa traffic hoặc chống mọi rủi ro XSS/token leak. Cần HTTPS, redirect/issuer/state hoặc nonce theo flow và validation phù hợp; PKCE cũng hữu ích cho web client khác, không phải thay thế client authentication trong mọi trường hợp.”
- Lý do: giới hạn đúng điều PKCE bảo vệ, không biến code interception protection thành bảo đảm toàn bộ flow.

## reliability Q5

- ID: `s_35b8e4551fea9179`.
- Explanation đề xuất: “Bộ đếm fixed window reset ở ranh giới, nên 100 request cuối phút và 100 đầu phút sau đều có thể được chấp nhận. Sliding-window log thực thi quota trên cửa sổ trượt chính xác có thể loại burst ranh giới này. Sliding-window counter nội suy là xấp xỉ và có sai số; không đồng nhất mọi thuật toán gọi là sliding window với cùng một bảo đảm.”
- Lý do: sửa khẳng định mọi sliding window đều khắc phục hoàn toàn theo cùng cách.

Receipt `practice/runtime-evidence/api-auth-rate-question-proposals.json` lưu
old/proposed và hash nguồn. Tổng hiện hành 23 đề xuất, vẫn chỉ hai stem data
Q4/Q20 cần duyệt ID; không có ID nguồn nào thay đổi trong lô này.
