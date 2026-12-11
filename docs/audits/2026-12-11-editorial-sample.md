# Rà mẫu sư phạm 10 lộ trình

Đã đọc bài đầu, một bài giữa và bài cuối trong `path.yaml` của mỗi track có path; với System Design đã đọc metadata, mục tiêu và câu tự kiểm của 30 bài tương tác. Đây là **rà mẫu**, chưa phải duyệt từng câu của 1.823 câu hỏi hay kiểm định kết quả học tập. Bảng độ phủ toàn bộ nằm trong [báo cáo cấu trúc](2026-12-11-curriculum-coverage.md).

| Track | Mẫu đã đối chiếu | Kết quả và việc tiếp theo |
| --- | --- | --- |
| AI Engineering | CSV/JSON, prompt injection, mốc Graph tùy chọn | Guide có bài chạy và tự kiểm. Cần thực hiện bài như người học trên môi trường sạch, xác nhận kết quả lab và lỗi ở mốc cuối. 351 câu đã gắn concept nhưng liên kết đúng nghĩa vẫn cần duyệt mẫu. |
| Data Engineering | Checkout, Airflow DAG, mốc dữ liệu tới kết quả | Có yêu cầu chạy lab và ghi bằng chứng. 280 câu chưa gắn concept, nên làm sai chưa dẫn chắc tới đúng bài; gắn dần theo những câu thực sự đánh giá cùng khái niệm. |
| Databricks DE | Exam overview, OPTIMIZE/VACUUM, Delta Sharing | Guide dựa nguồn chính thức. 8/19 bài chưa có domain câu hỏi tương ứng; cần bài thực hành hoặc câu tình huống trước khi coi là đã đo. |
| Đức | Kỳ thi, nhà ở, email A2 | Có nhiệm vụ viết thực tế. Bài đầu chưa có domain kiểm tra; cần đánh giá riêng đọc/viết/nói, không suy năng lực nói từ trắc nghiệm. |
| DP-600 | Exam guide, DAX CALCULATE, thi thử cuối | Có nguồn Microsoft và câu hỏi vận dụng. 3/29 bài chưa nối domain kiểm tra; cần xác minh tỷ trọng và nội dung chứng chỉ theo tài liệu hiện hành khi biên tập. |
| IELTS | Cấu trúc đề, từ vựng chủ đề, portfolio cuối | Có nhiệm vụ viết và đầu ra cuối. 1/54 bài chưa nối domain kiểm tra; cần rubric Writing/Speaking và bài sửa nhiều lượt, không suy band chính thức từ điểm AI. |
| Pháp | Phát âm A1, nhu cầu A2, mốc B2 | Các mẫu có thực hành và nguồn liên quan. Phát âm đã có nghe và tự ghi âm, nhưng chưa có người chấm hay đánh giá âm vị đáng tin cậy; giữ rubric tự đánh giá tách khỏi mastery. |
| Kafka | Partition, schema compatibility, portfolio CDC→S3 | Trước đợt này 12 câu nằm chung một domain; đã gắn từng câu vào sáu chặng và bỏ liên kết CDC/exactly-once quá rộng. 12 câu cho 11 bài vẫn mỏng; ưu tiên thêm tình huống lỗi và bài lab có đầu ra kiểm chứng. |
| System Design | Request lifecycle, các bài giữa, thiết kế hệ thống hoàn chỉnh | 30 bài tương tác có mục tiêu/câu tự kiểm nhưng chưa có path; đã tạo 9 chặng, 31 bài gồm portfolio phản biện. Cần người dạy xem các bản thiết kế theo rubric thực tế; 106 câu tình huống chưa gắn concept. |
| Trung | Pinyin/HSK, lượng từ, lịch thi | Có bài đặt câu và luyện phát âm. Chỉ 4/101 câu gắn concept; bài cuối thiên về kế hoạch học, nên thêm nhiệm vụ nói/viết hoặc sản phẩm đầu ra để xác minh áp dụng. |

## Quy tắc biên tập tiếp theo

Chỉ gắn câu hỏi vào concept khi câu thực sự kiểm tra concept đó. Với Writing, Speaking và bài kỹ thuật, giữ bản làm và rubric từng lần; điểm tự đánh giá không tạo trạng thái thành thạo tự động. Mỗi bổ sung nội dung cần một bài làm mẫu, đáp án hoặc tiêu chí chấm, đường sửa lỗi và kiểm tra trên giao diện trước khi seed D1.
