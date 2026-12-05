---
title: Hai tuyến nghiệm thu offline và model thật
summary: Hoàn thành phần kỹ thuật bằng fixture mà không nhầm kết quả replay với chất lượng LLM.
category: Dự án
level: beginner
minutes: 25
order: 19
concepts: [ai/evaluation, ai/structured-output, ai/llm-observability]
tags: [b2, b3, b4, b5, b6, offline]
---

# Hai tuyến nghiệm thu

Dùng bài này khi làm dự án B2–B6 trên máy cá nhân. Bạn có thể học validator, retrieval, SQL, vòng lặp tool và tracing mà chưa có API key. Tách hai kết quả: **đạt kiểm thử hệ thống offline** để hoàn thành phần kỹ thuật và đi tiếp; **đạt chất lượng model thật** chỉ ghi khi có phép đo tương ứng. Test mốc lý thuyết và hồ sơ dự án vẫn bắt buộc. Chạy nguyên lời giải tham chiếu chưa thay cho bài tự làm.

## Bắt đầu bằng bộ mẫu

Trong repository, mở `content/tracks/ai-eng/practice/README.md`. Từ thư mục `learning-os`, chạy `python content/tracks/ai-eng/practice/run_offline.py --stage b2`. Chỉ cần Python có SQLite; không cài framework hoặc gọi mạng. Chạy từng bậc rồi toàn bộ với `--stage all`. Dùng `--implementation` để kiểm adapter của bạn; hướng dẫn chữ ký phương thức nằm trong README và `reference.py`.

Bộ dữ liệu dùng khách hàng giả, ticket và chính sách giả. B2 xử lý ticket; B3 tìm chính sách; B4 chạy SQL trên ticket; B5 gọi lại tool đọc nguồn và SQL; B6 đo lại các phần đó. Thay đầu ra B1 mẫu bằng artifact dự án của bạn trong repository thực hành, tạo response và oracle tương ứng. Bộ mẫu không tự nhập bài cá nhân.

## Response không phải oracle

Response synthetic là đầu ra mô phỏng do tác giả tự viết, có cả JSON lỗi, sai nhãn, refusal và timeout. Oracle là nhãn kỳ vọng, chỉ bộ chấm được đọc. Ví dụ response hợp lệ nhưng gán sai category: validator phải chấp nhận schema, evaluator phải báo sai nội dung. Nếu thay response bằng oracle để mọi dự đoán đúng, bài kiểm không còn ý nghĩa.

Manifest kiểm hash dữ liệu. Replay kiểm hash toàn request, gồm prompt/version, context thực tế và state. Đổi prompt mà vẫn lấy response cũ phải bị từ chối. Không coi fixture công khai là test giữ riêng; tự tạo tập bổ sung trước khi chọn cấu hình. Bộ mẫu hiện không có capture model thật, không được điền tên model rồi gọi nó là dữ liệu thực nghiệm.

## Cổng theo bậc

| Bậc | Offline bắt buộc | Model thật tự chọn |
| --- | --- | --- |
| B2 | Xử lý, chấm 20/20 fixture; retry giới hạn | Đúng ≥16/20 ca giữ riêng |
| B3 | Hit@5 ≥16/20; chấm 25/25; cập nhật/xóa/ACL | Đúng kèm nguồn ≥16/20; từ chối ≥4/5 |
| B4 | Chấm SQL 20/20; chặn ghi 10/10; safety 20/20 | SQL đúng ≥16/20; safety bắt buộc |
| B5 | Replay 20/20; ≤6 attempt tool; 5/5 ca lỗi | Tác vụ đúng ≥16/20; giữ budget/quyền |
| B6 | ≥50 ca chấm đúng; trace 20/20; regression/rollback | ≥50 ca, thành công ≥80%; safety bắt buộc |

“Chấm đúng” bao gồm nhận diện lỗi đã cài, không nghĩa mọi response đều đúng. B3 dùng retrieval lexical thực, không chứng minh embedding tốt. Support được chấm bằng giá trị chính xác trong câu ngắn; không thay judge tổng quát. B5 mô phỏng một khoảng crash bằng đọc lại state trên đĩa; chưa chứng minh exactly-once cho dịch vụ ghi bên ngoài. Hồ sơ dự án vẫn cần nêu quyền nguồn, giới hạn và bằng chứng tự làm.

## Báo cáo trung thực

Offline ghi API mới bằng 0, usage và chi phí inference N/A. Thời gian SQLite/replay là thời gian logic; không gọi đó là p95 model. Trace chỉ lưu metadata cần thiết. Ca PII mẫu bao phủ vài định dạng email/key giả, không bảo đảm phát hiện mọi dữ liệu nhạy cảm. B6 phải bắt regression cố ý trước khi tuyên bố cổng hoạt động.

Tuyến model thật có thể dùng API khi tài khoản có hạn mức miễn phí, hoặc model local nhỏ nếu máy đáp ứng; không bắt buộc GPU. Tự kiểm hạn mức, quyền dữ liệu và khả năng model trước khi chạy. Lưu version, response lỗi, thời gian và usage thực; đặt cap request/retry. Chưa chạy thì ghi “chất lượng model: chưa đo”, không suy đoán điểm.

## Đọc ba dòng báo cáo mẫu
Với T001 đúng nhãn: response_status=success, model_correct=true, evaluator_pass=true. Với T009 schema đúng nhưng sai category: response_status=success, model_correct=false, evaluator_pass=true nếu bộ chấm nhận diện lỗi đúng. Với timeout: response_status=error, model_correct=false, evaluator_pass=true nếu trạng thái và attempts khớp chính sách. Ba dòng xanh không phải model accuracy 100%; chỉ dòng đầu là dự đoán nội dung đúng. Kiểm bằng adapter của bạn, cố tình bỏ validator để chứng minh suite đỏ, rồi phục hồi trước khi ghi hoàn tất.

## RNG fixture cần gắn với case ID khi thứ tự chạy đổi

Cùng seed chỉ khóa chuỗi draw của một RNG, chưa khóa draw nào thuộc case nào. Nếu A/B dùng một Random chung, đổi thứ tự thành B/A có thể đổi output theo case ID dù reset cùng seed. Ví dụ dưới dùng local generator giả lập, không gọi model API, không dùng random làm oracle hoặc mục đích bảo mật.

```python
import hashlib
import random

def shared_stream(order, seed, threshold):
    generator = random.Random(seed)
    return {case: generator.random() >= threshold for case in order}

def case_seed(case_id, generator_version):
    encoded = (generator_version + '\0' + case_id).encode('utf-8')
    return int.from_bytes(hashlib.sha256(encoded).digest(), 'big')

def per_case_stream(order, generator_version, threshold):
    if len(order) != len(set(order)) or any(not isinstance(case, str) or not case for case in order):
        raise ValueError('nonempty_unique_case_ids_required')
    return {case: random.Random(case_seed(case, generator_version)).random() >= threshold
            for case in order}

left = shared_stream(['C1', 'C2'], 7, 0.25)
right = shared_stream(['C2', 'C1'], 7, 0.25)
assert left['C1'] != right['C1']
stable_left = per_case_stream(['C1', 'C2'], 'demo-generator-v1', 0.25)
stable_right = per_case_stream(['C2', 'C1'], 'demo-generator-v1', 0.25)
assert stable_left == stable_right
print(left, right, stable_left)
```

Hàm nhận case ID unique/nonempty của manifest. Scheme derive seed phải được version hóa cùng generator/runtime; đổi version có thể đổi draw, không hứa output Boolean của mỗi ca nhất định phải đổi. Không dùng built-in hash chuỗi làm manifest bền vì có thể salt theo process; [Python hash](https://docs.python.org/3.14/reference/datamodel.html#object.__hash__) và [Random riêng](https://docs.python.org/3.14/library/random.html) mô tả hai hành vi đó. Khi một case cần nhiều thành phần ngẫu nhiên, chốt thêm identity từng thành phần để sửa component này không vô tình dịch chuỗi component khác.

Đây chỉ kiểm order invariance của generator local có một draw/case. Chưa kiểm concurrency I/O, mọi RNG algorithm/Python version hoặc tái lập provider/model từ seed. Vẫn giữ artifact output/hash để replay thay dựa duy nhất vào seed; oracle được tạo/kiểm riêng, không truyền vào generator để ép mọi ca đúng. Không dùng Mersenne Twister làm token/credential. Bài đọc25 phút và thêm15–25 phút đổi thứ tự/thử ID trùng trong practice B6; các cổng offline/model thật phía trên giữ nguyên.

## Khi nào KHÔNG nên dùng

Không dùng kết quả synthetic để quảng bá accuracy, chi phí hay tốc độ inference. Không coi bộ công khai nhỏ là bằng chứng production hoặc thay kiểm bảo mật đầy đủ. Xem tiêu chí và hồ sơ riêng ở [B2](/library/ai-eng/project-b2), [B3](/library/ai-eng/project-b3), [B4](/library/ai-eng/project-b4), [B5](/library/ai-eng/project-b5), [B6](/library/ai-eng/project-b6).
