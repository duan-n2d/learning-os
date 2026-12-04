---
title: Attention và context ở mức trực giác
summary: Phân biệt attention bên trong model với truy hồi tài liệu bên ngoài bằng một ví dụ Python nhỏ.
category: Khái niệm
level: beginner
minutes: 20
order: 20
concepts:
- ai/structured-output
- ai/embeddings
- ai/evaluation
tags:
- b2
---

# Attention và context ở mức trực giác

Dùng bài này để hiểu mô hình nhận thông tin trong context và vì sao việc gửi tài liệu không tương đương huấn luyện lại. Bạn không cần tự viết Transformer hoặc chứng minh đạo hàm. Mục tiêu là theo dõi một ví dụ số nhỏ, phân biệt biểu diễn với dữ kiện và biết giới hạn nào phải đo trong ứng dụng. Các mô hình khác nhau có chi tiết kiến trúc và hợp đồng dịch vụ khác nhau.

## Token và tham số
Tokenizer biến văn bản thành đơn vị token theo bộ quy tắc của nó. Token không luôn trùng một từ hoặc một chữ tiếng Việt. Model parameters là các giá trị đã học; context là thông tin được cung cấp trong lần suy luận. Gửi tài liệu vào request không tự ghi nó vào trọng số. Nếu dịch vụ lưu hội thoại hoặc state, cần hiểu cơ chế đó thay vì khẳng định mọi API đều có cùng cách quản lý lịch sử.

## Query, key và value
Trong mô tả trực giác, query tìm vị trí thông tin phù hợp, key giúp tính mức phù hợp và value là thông tin được tổng hợp. Các từ này chỉ vector trong phép tính, không phải API key hay truy vấn SQL. Attention tạo tổng có trọng số của value. Với cơ chế nhân quả, mask ngăn một vị trí sử dụng token tương lai trong chuỗi đang sinh. Nó không phải bộ lọc bảo mật cho tài liệu độc.

## Ví dụ tính tay
Giả sử value là ba số 2, 4, 8 và trọng số tương ứng 0.2, 0.3, 0.5. Kết quả là 0.2×2 + 0.3×4 + 0.5×8 = 5.6. Các trọng số cộng thành một. Đây chỉ là một phép minh họa một chiều, không mô tả toàn bộ nhiều head và nhiều layer. “Combine evidence with weights.” (Gộp thông tin theo trọng số.) giúp nhớ phép toán nhưng không có nghĩa trọng số là độ tin cậy sự thật.

## Hai nghĩa của query: attention và truy hồi tài liệu

Trong ứng dụng trả lời chính sách hoàn tiền, có hai bước dễ bị gọi chung là “query”. Retriever nhận câu hỏi “T001 có được hoàn tiền?” rồi tìm chunk chính sách trong kho tài liệu. Sau khi ứng dụng đưa các chunk vào context, các lớp attention của model mới xử lý biểu diễn token theo kiến trúc của nó. Việc hai bước cùng dùng vector không biến chúng thành một bước.

| Cần phân biệt | Query trong attention | Query của retriever |
|---|---|---|
| Vai trò | So với key để tạo trọng số gộp value trong phép attention | Đại diện nhu cầu tìm kiếm, chẳng hạn vector do embedding encoder tạo từ câu hỏi |
| Đối tượng được so | Key tương ứng các vị trí được phép attention theo kiến trúc/mask | Vector hoặc dữ liệu chỉ mục của các chunk được phép truy cập |
| Đầu ra ở ví dụ này | Một biểu diễn tổng hợp, chưa phải câu trả lời hay ID tài liệu | ID và điểm các chunk được chọn, dùng để lấy nội dung đưa vào context |
| Điều không tự bảo đảm | Trọng số lớn không chứng minh nguồn đúng | Gần về vector không chứng minh đúng phiên bản hoặc có quyền đọc |

Ví dụ Python dưới dùng cùng độ dài vector để tính tay dễ, nhưng đặt hai query khác nhau nhằm chỉ rõ vai trò. Các vector là số tác giả tự chọn, không lấy từ model hay encoder thật. Không được chuyển query nội bộ của model sang index ngoài chỉ vì cả hai cùng có hai chiều.

```python
import math

def dot(a, b):
    if len(a) != len(b):
        raise ValueError('dimension_mismatch')
    return sum(x * y for x, y in zip(a, b))

# Mot query attention, hai key va hai value vo huong de minh hoa.
q_attention = [1.0, 0.0]
keys = [[1.0, 0.0], [0.0, 1.0]]
values = [2.0, 6.0]
scores = [dot(q_attention, key) for key in keys]
# Softmax: chuyen diem thanh trong so; tru max de on dinh so hoc.
exps = [math.exp(score - max(scores)) for score in scores]
weights = [value / sum(exps) for value in exps]
mixed_value = sum(w * value for w, value in zip(weights, values))
assert scores == [1.0, 0.0]
assert math.isclose(sum(weights), 1.0)
assert math.isclose(mixed_value, 3.0757656854799804)

# Retriever do choi: tra ID chunk, khong goi attention o tren.
q_retrieval = [0.0, 1.0]
corpus = {'refund-v1': [1.0, 0.0], 'refund-v2': [0.0, 1.0]}
best_id = max(corpus, key=lambda doc_id: dot(q_retrieval, corpus[doc_id]))
assert best_id == 'refund-v2'
print(round(mixed_value, 3), best_id)  # 3.076 refund-v2
```

Phép attention đồ chơi ở đây dùng điểm dot product chưa scale, một query, value vô hướng và không mask. Nó minh họa phép gộp, không phải bản cài đặt đầy đủ scaled dot-product attention, multi-head hay một Transformer. Chỉ cần theo dõi query/key tạo trọng số và trọng số gộp value; chưa cần học phép đạo hàm hoặc huấn luyện từ đầu. Phần mô tả cơ chế gốc có trong [Attention Is All You Need, mục 3.2](https://arxiv.org/abs/1706.03762).

Tự kiểm: đổi riêng `q_retrieval` thành `[1.0, 0.0]`. ID chọn đổi sang refund-v1 nhưng `mixed_value` không đổi, vì bạn chưa thay input phép attention. Đổi riêng `q_attention` thành `[0.0, 1.0]`: kết quả gộp xấp xỉ 4.924, không làm thay ID retriever khi query retriever giữ nguyên. Trong hệ RAG thật, đổi chunk được chọn có thể làm context và đầu ra model đổi; tính độc lập ở đây chỉ thuộc hai phép tính đã tách trong fixture.

Không lấy hai chiều giống nhau làm bằng chứng hai không gian vector tương thích. Cũng không dùng ví dụ này để kết luận retriever đạt relevance tốt hoặc model trả lời đúng: cần nhãn nguồn và eval ứng dụng ở các bài sau. Trọng số attention không phải điểm similarity của kho vector và không thay kiểm quyền truy cập ở backend.

## Embedding và sinh token
Embedding biểu diễn đối tượng bằng vector để tính quan hệ theo mục tiêu của model. Hai vector gần nhau không chứng minh hai tài liệu có cùng quyền truy cập hoặc cùng phiên bản. Khi sinh token, model tính điểm ứng viên và dùng quy tắc chọn/lấy mẫu. Xác suất chuỗi cao không chứng minh câu trả lời đúng. Thay sampling có thể đổi độ đa dạng nhưng không thay việc cần nguồn và đánh giá.

## Bài thực hành
Tính lại tổng khi value cuối đổi từ 8 thành 0. Viết hai câu giải thích sự khác nhau giữa context và tham số, rồi liệt kê thông tin ứng dụng phải gửi hoặc lấy lại cho request tiếp theo. Chạy hai prompt có cùng câu hỏi nhưng context khác, ghi đầu ra và điều kiện đo. Không cần đoán trọng số attention từ văn phong câu trả lời; bạn chỉ quan sát hành vi của hệ thống.

## Theo dõi câu hỏi trong ứng dụng
Câu “T001 có được hoàn tiền?” được tokenizer thành các ID; ví dụ ID không do bạn tự đoán từ số ký tự. Model dùng biểu diễn và context chính sách để sinh token trả lời. Với ví dụ value ở trên, thay 8 bằng 0 cho tổng 0.4+1.2=1.6. Sự thay đổi chỉ minh họa tổng có trọng số, không mô phỏng một Transformer đã huấn luyện. Muốn kiểm trên ứng dụng, giữ câu hỏi, thay source 7 ngày thành 14 ngày rồi chấm output theo nguồn/version, không đoán attention từ câu trả lời. Phép tính vector và similarity tiếp theo ở [retrieval mẫu](/library/ai-eng/retrieval-worked-example).

## Khi nào KHÔNG nên dùng
Không dùng hình ảnh attention như bằng chứng model đã hiểu đúng nguồn hoặc như giải thích nhân quả đầy đủ cho quyết định. Không coi context dài là giải pháp mặc định cho mọi bài RAG. Học [hợp đồng đầu ra và eval](/library/ai-eng/structured-contracts-eval) để đưa trực giác này vào một phép kiểm ứng dụng cụ thể.
