# Đề sửa bổ sung khi rà đủ ngân hàng — chưa áp dụng

Ngày 2026-12-04. 15 đề xuất mới, không lặp lại 36 ID đã có đề xuất. Năm stem mới cần duyệt ID: foundations Q1/Q3/Q5, architecture Q2 và reliability Q14. Hai câu cuối là đề thay cho các cặp gần trùng ý. Data Q6 đã có đề sửa INCLUDE/visibility trong lô data, giữ đề cũ. Chưa thay nguồn, chưa seed.

## foundations Q1

- Stem đề xuất: “Người dùng mở một kết nối HTTPS mới bằng TCP thông thường rồi full handshake TLS 1.3, không dùng TCP Fast Open, session resumption hoặc early data. RTT là 200 ms. Bỏ qua DNS và xử lý server, phần handshake trước khi gửi request HTTP xấp xỉ bao nhiêu?”
- Explanation đề xuất: “Theo mô hình TCP mới rồi full TLS 1.3 của đề, TCP tốn khoảng một RTT và TLS thêm một RTT, tổng khoảng 400 ms. Đây không phải giá tối thiểu cho mọi HTTPS: kết nối tái dùng, resumption/early data và HTTP/3 trên QUIC có đường đi khác. Không áp công thức TCP này cho mọi giao thức.”
- Lý do: đề cũ không nêu TCP nhưng khẳng định tối thiểu cho HTTPS nói chung.

## foundations Q3

- Stem đề xuất: “Trong một hệ thống ổn định với cùng ranh giới đo, tốc độ hoàn thành trung bình là 800 request/s và thời gian trung bình một request ở trong hệ là 250 ms. Theo định luật Little, số request trung bình đang ở trong hệ xấp xỉ bao nhiêu?”
- Explanation đề xuất: “L = λW = 800×0,25 = 200 request trung bình trong cùng hệ đo, gồm cả chờ và xử lý. Đây không phải kết luận cần ít nhất 200 thread/worker hoặc không bao giờ xếp hàng: còn phụ thuộc service time, biến động đến, tài nguyên và mô hình async. Không dùng end-to-end latency để suy thẳng số thread đang thực thi.”
- Lý do: câu cũ đồng nhất in-flight trung bình với số worker tối thiểu, sai ranh giới áp dụng.

## foundations Q5

- Stem đề xuất: “Một request fan-out sang 50 service song song. Với request đang xét, các sự kiện chậm của 50 lời gọi độc lập, mỗi lời gọi có xác suất chậm 2%. Xác suất request gặp ít nhất một lời gọi chậm xấp xỉ bao nhiêu?”
- Explanation đề xuất: “Với giả định độc lập đã nêu, xác suất cả 50 lời gọi nhanh là 0,98^50≈0,3642; phần có ít nhất một chậm là khoảng 63,58%, làm tròn 64%. Nếu các sự kiện chậm tương quan, không dùng phép nhân này; chẳng hạn cùng chậm hoàn toàn thì xác suất có thể chỉ 2%.”
- Lý do: dữ kiện marginal riêng không đủ suy xác suất gộp khi thiếu giả định phụ thuộc.

## foundations Q10

- Explanation đề xuất: “DNS khi chưa cache, thiết lập kết nối, bắt tay TLS và xử lý server đều có thể góp vào latency. Với ví dụ TCP/TLS mới, các pha này thường nằm trên critical path; không phải mọi HTTPS đều trả đầy đủ chi phí ấy. DNS/kết nối có thể tái dùng và HTTP/3 dùng QUIC thay TCP. Chọn cả bốn yếu tố theo mô hình request đang học, không suy chúng luôn nối tiếp nguyên vẹn trong mọi giao thức.”
- Lý do: giới hạn mô hình, giữ đáp án nhiều lựa chọn về các thành phần có thể đóng góp.

## foundations Q11

- Explanation đề xuất: “Nếu hai số latency là thời gian trung bình trong cùng ranh giới, tốc độ hoàn thành ổn định đều 1.000/s, Little cho A khoảng 20 và B khoảng 200 request trung bình trong hệ. B gấp 10 lần về in-flight trung bình này; không suy số thread, số core hoặc cận concurrency từng thời điểm cũng gấp 10 lần.”
- Lý do: giữ tỷ số đúng, bổ sung điều kiện đo và phân biệt concurrency với worker count.

## foundations Q13

- Explanation đề xuất: “Giới hạn batch theo kích thước hoặc tối đa 500 ms giúp chặn phần chờ gom lô và phù hợp hơn batch 10 phút với freshness 2 giây. Chưa tự bảo đảm SLO: còn ngân sách queue, xử lý, ghi commit và publish; phải đo end-to-end với tải dự kiến. Kích thước batch, backpressure và retry cũng cần giới hạn.”
- Lý do: 500 ms batching không tự chứng minh toàn pipeline đạt 2 giây.

## foundations Q14

- Explanation đề xuất: “Trong các lựa chọn, cache RAM là hướng đáng đánh giá khi có tập nóng 20 GB và tải đọc lớn; không thể kết luận một DB chắc chắn quá tải chỉ từ 50.000 QPS. Cần benchmark query, index, phần cứng, hit ratio, overhead và freshness. Dung lượng 20 GB payload cũng chưa là toàn bộ RAM cần; shard khi có bottleneck được đo, không chỉ vì con số này.”
- Lý do: bỏ capacity threshold không có bằng chứng, giữ lựa chọn có điều kiện tốt nhất.

## scaling Q5

- Explanation đề xuất: “Least connections là lựa chọn hợp lý hơn round robin trong các phương án khi connection còn mở phản ánh công việc đang xử lý dài/ngắn. Nó chỉ là proxy tải: HTTP/2 multiplexing, keep-alive, CPU cost hoặc queue có thể làm ít connection không đồng nghĩa nhẹ tải. Cần đo và chọn policy phù hợp; IP hash không tự xét tải tức thời.”
- Lý do: giới hạn chỉ báo tải connection, không coi nó luôn bằng số request đang xử lý.

## scaling Q7

- Explanation đề xuất: “Connection draining ngừng routing việc mới và cho in-flight có thời gian hoàn tất, giảm việc cắt ngang khi rút server. Vẫn cần cấu hình drain deadline/idle timeout phù hợp với tải file lớn và chính sách reconnect cho kết nối dài; quá deadline thì request có thể bị cắt. Không bảo đảm mọi request hoàn thành vô hạn trước khi deploy.”
- Lý do: giữ tính năng phù hợp, bỏ bảo đảm tuyệt đối về hoàn tất.

## scaling Q9

- Explanation đề xuất: “Trong các lựa chọn, session phía server cho phép chặn các lần kiểm tra session mới bằng thu hồi key khi mọi server dùng trạng thái hiện hành. Xóa key không tự hủy request đã authorize, token ở hệ khác hoặc local session cache; thao tác nhạy cảm cần contract kiểm quyền/phiên bản phù hợp. JWT dài hạn không có cơ chế thu hồi vẫn có thể hợp lệ đến hạn; đổi mật khẩu cũng không tự xóa mọi phiên.”
- Lý do: tránh hứa thu hồi mọi tác dụng ngay tức thì chỉ bằng DEL key.

## scaling Q11

- Explanation đề xuất: “Xóa key tương ứng sau khi DB commit là lựa chọn thông dụng trong các phương án, nhưng không tự bảo đảm mọi lần đọc sau lấy bản mới. Reader đã đọc bản cũ trước commit có thể nạp lại cache sau invalidation; tùy yêu cầu cần version/fence, phối hợp loader hoặc chính sách freshness. TTL chỉ giới hạn theo contract của entry, không thay giải pháp race.”
- Lý do: phản ví dụ stale-refill đã chạy ở lô cache, giữ ID/đáp án.

## scaling Q14

- Explanation đề xuất: “Write-around tránh nạp mọi key vừa ghi vào cache khi hiếm khi được đọc lại. Nếu key đã có bản cache, ghi thẳng DB mà bỏ qua invalidation có thể để dữ liệu cũ; cần xử lý entry hiện hữu bằng TTL/version/invalidation theo yêu cầu. Lựa chọn write-around ở đây là về chính sách nạp cache, không bảo đảm consistency tự động.”
- Lý do: bổ sung trường hợp key hiện hữu thay vì chỉ xét miss/key mới.

## scaling Q18

- Explanation đề xuất: “Origin shield/tiered cache là lựa chọn phù hợp để nhiều edge chia sẻ một tầng cache trước origin. Để các miss đồng thời chỉ tạo một upstream fetch còn cần request collapsing/coalescing được hỗ trợ và cấu hình đúng; tầng cache đơn thuần không bảo đảm khoảng một request cho mọi đợt. TLS version hoặc HTTP/1.0 không giải quyết fan-out miss này.”
- Lý do: tách cache tầng giữa khỏi bảo đảm gộp concurrent request.

## architecture Q2

- Stem đề xuất: “Bob kết nối lại vào gateway B bằng session mới. Sau đó callback disconnect của session cũ ở gateway A chạy. Presence store đang giữ user_id, session_id và gateway. Cách nào tránh callback cũ xóa nhầm phiên mới?”
- Options đề xuất: ["Xóa presence chỉ theo user_id", "Chỉ xóa bằng điều kiện user_id cùng session_id hoặc generation của phiên cũ", "Tăng TTL cookie trên browser", "Chuyển mọi request sang gateway A"]
- Explanation đề xuất: “Cleanup phải là thao tác có điều kiện nguyên tử theo đúng session/generation mà callback sở hữu. Nếu store hiện giữ session mới thì callback cũ không được xóa nó. Chỉ tra rồi xóa ở hai thao tác riêng vẫn có race. Nhiều thiết bị có thể cần nhiều entry/session; TTL chỉ dọn state chết, không thay kiểm owner. SQL schedule ở lab chat đã minh họa delete theo user xóa nhầm và delete theo session cũ ảnh hưởng 0 dòng.”
- Lý do: thay bài gần trùng scaling Q3 về session local sau LB bằng năng lực phân tích stale cleanup; không chỉ đổi vài chữ cho cùng đề.

## reliability Q14

- Stem đề xuất: “Có 1.000 mẫu latency: 990 mẫu bằng 1 ms và 10 mẫu bằng 1.000 ms. Dùng nearest-rank (hạng ceil(p×N)), p99 của toàn bộ 1.000 mẫu là bao nhiêu?”
- Options đề xuất: ["500,5 ms", "1 ms", "1.000 ms", "Không xác định dù đã có toàn bộ giá trị mẫu"]
- Explanation đề xuất: “Nearest-rank p99 lấy phần tử hạng ceil(0,99×1.000)=990 trong dãy tăng dần; hạng này vẫn là 1 ms. Trung bình không trọng số hai p99 nhóm (1 và 1.000) ra 500,5 ms không phải p99 gộp. Cần histogram hoặc dữ liệu/summary có khả năng gộp phù hợp, và phải thống nhất quy ước quantile.”
- Lý do: câu cũ gần trùng foundations Q4, đều hỏi vì sao cần p99 thay trung bình. Đề mới kiểm tính percentile gộp/không lấy trung bình p99, đã được dạy trong nhận xét observability.
