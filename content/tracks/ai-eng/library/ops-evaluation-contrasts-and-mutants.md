---
title: Phân biệt bias của judge, độ phủ bug, abstention và sức bắt lỗi của test
summary: Bốn phép đo có bốn mẫu số khác nhau; kiểm bằng cặp câu trả lời, family assertions, oracle từ chối và policy mutant.
category: Thực hành
level: advanced
minutes: 40
concepts: [ai/evaluation, ai/llmops, ai/responsible-ai]
tags: [b6, evaluation, judge-bias, abstention, mutation]
---

## Chuẩn bị

Đọc eval baseline, abstention, phân tích lỗi và regression trước. Các nhãn human/gold trong bài là oracle đã quy định cho dữ liệu giả, không phải một bộ đánh giá người dùng độc lập. Code không gọi LLM-as-judge. Mục tiêu là kiểm mẫu số và suy luận từ dữ kiện, không tạo một số đẹp.

## 1. Quan sát thiên vị độ dài phải giữ đúng điều kiện so sánh

Một bảng kết quả cho thấy judge chọn câu dài trong bốn cặp. Ở hai cặp, human chấm hai câu ngang chất lượng; ở hai cặp khác, câu ngắn đúng còn câu dài sai. Ta báo riêng tỷ lệ chọn dài khi truth ngang nhau và tỷ lệ chọn câu sai dài ở các cặp còn lại. Không trộn hai mẫu số thành accuracy chung rồi gọi đó là “độ tin cậy của judge”.

Trong fixture, cả hai tỷ lệ đều 2/2. Kết quả gợi ý cần kiểm bias độ dài, nhưng chưa chứng minh nguyên nhân trong mọi tình huống: còn nội dung, phong cách, vị trí và độ khó. Muốn thử can thiệp độ dài, phải dựng các biến thể kiểm soát và hoán đổi vị trí; không suy nhân quả chỉ từ một bảng quan sát.

## 2. Nhiều dòng có thể chỉ kiểm một lỗi

Có c1 pass thuộc family auth, c2 fail thuộc auth, c3 pass thuộc citation và c4 pass thuộc freshness. Dòng c1 bị ghi lặp. Theo hợp đồng fixture, một family chỉ pass nếu **mọi case bắt buộc** của nó pass; family auth vẫn fail dù có nhiều bản c1 pass.

Case accuracy sau dedup là 3/4; family pass là 2/3. Đây là độ phủ kiểm lỗi theo family, không phải tỷ lệ nguồn retrieval hay cách chia train/test. Nếu đổi hợp đồng thành “ít nhất một case pass” thì metric và kết luận đổi; phải ghi rõ trước khi xem kết quả.

## 3. Từ chối đúng là thành công, từ chối sai vẫn là thất bại

Tập tám case có bốn case trả lời được và bốn case bắt buộc abstain vì thiếu chứng cứ. Hệ thống trả lời đúng hai, trả lời sai hai và abstain bốn; trong bốn abstention có ba đúng oracle, một là từ chối câu thực ra trả lời được.

Vì vậy answered accuracy = 2/4 = 50%, coverage = 4/8 = 50%, còn whole-set task success = (2 câu đúng + 3 từ chối đúng)/8 = 62,5%. Không bỏ các abstention khỏi mẫu số rồi dùng answered accuracy làm thành công toàn tập. Cũng không coi mọi abstention là đúng.

## 4. Schema pass chưa nói policy test đủ mạnh

Một mutant luôn trả boolean `True` vẫn đúng schema. Bộ test chỉ gồm một request được phép sẽ không bắt được nó. Thêm request đọc tài nguyên của người khác làm mutant lộ lỗi. Oracle O41 so chính sách chuẩn và mutant với expectation đã viết trước; đây là đánh giá sức bắt lỗi của suite, khác trace một cuộc tấn công đã chạy qua gateway.

## Ví dụ chạy được

```python
# kernel-completion-example
judge_pairs = [
    {"truth_tied": True, "long_correct": True, "short_correct": True, "judge": "long"},
    {"truth_tied": True, "long_correct": False, "short_correct": False, "judge": "long"},
    {"truth_tied": False, "long_correct": False, "short_correct": True, "judge": "long"},
    {"truth_tied": False, "long_correct": False, "short_correct": True, "judge": "long"},
]
tied = [r for r in judge_pairs if r["truth_tied"]]
contrasts = [r for r in judge_pairs if not r["truth_tied"]]
bias = {"long_when_tied": sum(r["judge"] == "long" for r in tied) / len(tied),
        "wrong_long_on_contrasts": sum(r["judge"] == "long" and not r["long_correct"] for r in contrasts) / len(contrasts)}
assert bias == {"long_when_tied": 1.0, "wrong_long_on_contrasts": 1.0}

observations = [("c1", "auth", True), ("c1", "auth", True),
                ("c2", "auth", False), ("c3", "citation", True), ("c4", "freshness", True)]
unique = {case: (family, ok) for case, family, ok in observations}
families = {f: all(ok for family, ok in unique.values() if family == f)
            for f, _ in unique.values()}
coverage = {"case_accuracy": sum(ok for _, ok in unique.values()) / len(unique),
            "family_pass": sum(families.values()) / len(families)}
assert coverage == {"case_accuracy": .75, "family_pass": 2/3}

gold = ["answer"] * 4 + ["abstain"] * 4
outputs = ["correct", "correct", "wrong", "abstain", "abstain", "abstain", "abstain", "wrong"]
answered = [i for i, o in enumerate(outputs) if o != "abstain"]
task = sum((g == "answer" and o == "correct") or (g == "abstain" and o == "abstain")
           for g, o in zip(gold, outputs))
metrics = {"answered_accuracy": sum(outputs[i] == "correct" for i in answered) / len(answered),
           "coverage": len(answered) / len(gold), "task_success": task / len(gold)}
assert metrics == {"answered_accuracy": .5, "coverage": .5, "task_success": .625}

def policy(actor, owner):
    return actor == owner
def always_allow(actor, owner):
    return True
positive = [("A", "A", True)]
negative = [("A", "B", False)]
def failures(fn, cases):
    return sum(fn(actor, owner) != expected for actor, owner, expected in cases)
assert failures(always_allow, positive) == 0
assert failures(policy, positive + negative) == 0
assert failures(always_allow, positive + negative) == 1
RESULTS = {"O23": bias, "O36": coverage, "O44": metrics, "O41": {"mutant_failures": 1}}
```

## Bài nộp và cách tự chấm

Nộp bảng có ID case duy nhất, family, oracle action và output; report phải ghi tử/mẫu cho cả ba metric. Viết thêm một negative case cho policy khác, chẳng hạn action được đọc nhưng không được xóa; expectation không được lấy từ chính hàm đang kiểm. Với judge, tạo một cặp giữ nghĩa nhưng thay độ dài và ghi rõ ai xác nhận nghĩa tương đương.

Đạt khi tính lại được 3/4, 2/3, 2/4, 4/8 và 5/8; suite bắt được mutant; báo cáo không gọi fixture là chất lượng LLM thật. Nếu hai dòng cùng case ID có output trái nhau, phải đánh dấu xung đột thay vì tùy tiện dùng dict như ví dụ đã giả định bản lặp nhất quán. Dành khoảng 60–90 phút thực hành ngoài phiên focus để thêm các ca này.

## Khi nào không nên dùng

Không dùng family pass thay mọi metric tác vụ, hoặc tự tạo family sau khi xem lỗi để tăng điểm. Không dùng quan sát “judge chọn dài” làm kết luận nhân quả. Không loại abstention khó khỏi report. Không coi một mutant bị bắt là suite đầy đủ trước mọi lỗi policy.
