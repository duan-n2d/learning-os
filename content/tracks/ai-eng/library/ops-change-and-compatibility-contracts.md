---
title: Tính diff chỉ mục, chọn gói rollback và biết giới hạn của model alias
summary: Từ manifest cụ thể suy ra thao tác cần làm; từ ma trận tương thích chọn gói có thể chạy dưới ACL/delete hiện hành; không coi tên latest là version bất biến.
category: Thực hành
level: advanced
minutes: 40
concepts: [ai/llmops, ai/rag, ai/evaluation]
tags: [b6, index-diff, rollback, reproducibility]
---

## Đầu vào và phạm vi

Đọc vòng đời tài liệu, tombstone/replay, regression/release và tracing trước. Bạn cần biết dictionary/set Python. Không gọi model hoặc dịch vụ index trong bài: đây là oracle lập kế hoạch trên dữ liệu giả, không đo chất lượng retriever hay latency production.

Ba đầu ra phải tách riêng: O11 là tập add/update/delete theo manifest; O28 là gói rollback thỏa ma trận và policy hiện hành; O42 là mức tuyên bố có căn cứ từ version đã quan sát. Một file có đủ tên version chưa chứng minh ba việc này đều đúng.

## 1. Diff trên khóa chunk đã được hợp đồng hóa

Manifest cũ chứa c1/h1, c2/h2 và c3/h3. Manifest mới đầy đủ chứa c2/h2-new, c3/h3 và c4/h4. Khóa chunk trong fixture là ID logic bền; hash mô tả nội dung. Vì vậy cần xóa c1, cập nhật c2, thêm c4 và giữ c3. Nếu hệ thống của bạn dùng hash nội dung làm chính ID thì thay nội dung thường trở thành delete/add; không được lấy expected của fixture này áp sang hợp đồng ID khác.

Manifest mới mang source version 8, cũ version 7. Một manifest version 6 đến muộn không có quyền đưa c1 trở lại. Hai manifest cùng version nhưng khác payload là xung đột, phải dừng để điều tra; không chọn ngẫu nhiên cái đến sau. Version bằng nhau và payload giống hệt là no-op.

Khác bài tombstone ordering, ở đây ta bắt đầu từ hai **snapshot đầy đủ** hợp lệ và tính operation set ở cấp chunk. Không xóa chunk “vắng” chỉ từ một trang API phân trang chưa tải hết.

## 2. Rollback là bài toán tương thích có ràng buộc hiện tại

Giả sử runtime chỉ đọc schema s2 và embedding 1.024 chiều. Policy hiện hành yêu cầu ACL revision 4 và đã xóa dữ liệu tới delete sequence 9. Gói old-fast có schema đúng nhưng chỉ ghi nhận delete sequence 6: rollback gói này có thể hồi sinh dữ liệu bị xóa. Gói new-schema lại dùng schema s3, chưa được runtime hỗ trợ.

Gói safe có s2, 1.024 chiều, ACL 4 và delete sequence 9 nên qua **những điều kiện fixture đã đặt**. Nó vẫn cần regression/khôi phục thử trước phát hành; ma trận không chứng minh câu trả lời đúng hay mọi dependency ngoài manifest đều tương thích. Chữ “safe” là ID ví dụ, không phải kết luận bảo mật tổng quát.

## 3. Alias và reproducibility

Request ghi `model=latest`, response không có immutable revision. Ta có thể lưu alias, thời điểm, provider và artifact hash để truy vết lần chạy. Không được tự điền một revision đoán từ tên alias, cũng không gọi đó là model đã pin chính xác.

Ngay cả khi provider trả revision bất biến và bạn ghi seed, version code/index/dataset, output LLM vẫn có thể không lặp từng byte. Bài phân biệt “biết revision đã dùng” với “chứng minh output xác định”; oracle không cấp mức tuyên bố thứ hai.

## Ví dụ chạy được

```python
# kernel-completion-example
old = {"c1": "h1", "c2": "h2", "c3": "h3"}
new = {"c2": "h2-new", "c3": "h3", "c4": "h4"}
def index_diff(before, after, before_version, after_version):
    if after_version < before_version:
        return {"add": [], "update": [], "delete": []}
    if after_version == before_version and before != after:
        raise ValueError("same-version conflict")
    return {"add": sorted(set(after) - set(before)),
            "update": sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
            "delete": sorted(set(before) - set(after))}
diff = index_diff(old, new, 7, 8)
assert diff == {"add": ["c4"], "update": ["c2"], "delete": ["c1"]}
assert index_diff(new, old, 8, 7) == {"add": [], "update": [], "delete": []}
try:
    index_diff(old, new, 7, 7)
    raise AssertionError("must reject conflicting snapshots")
except ValueError:
    pass

bundles = [
    {"id": "old-fast", "schema": "s2", "dims": 1024, "acl": 4, "delete_seq": 6},
    {"id": "new-schema", "schema": "s3", "dims": 1024, "acl": 4, "delete_seq": 9},
    {"id": "wrong-dims", "schema": "s2", "dims": 768, "acl": 4, "delete_seq": 9},
    {"id": "safe", "schema": "s2", "dims": 1024, "acl": 4, "delete_seq": 9},
]
eligible = [b["id"] for b in bundles if b["schema"] == "s2" and b["dims"] == 1024
            and b["acl"] == 4 and b["delete_seq"] >= 9]
assert eligible == ["safe"]

def version_claim(requested_alias, observed_revision):
    return "revision-observed; not bitwise-proof" if observed_revision else "alias-only; exact revision unknown"
alias_claim = version_claim("latest", None)
assert alias_claim == "alias-only; exact revision unknown"
assert version_claim("latest", "immutable-fixture-r4").startswith("revision-observed")
RESULTS = {"O11": diff, "O28": eligible, "O42": alias_claim}
```

## Thực hành có đầu ra

1. Giữ version 8 nhưng đổi hash c4, xác nhận conflict. Sau đó mô tả cách đảm bảo snapshot đã tải đủ trước khi tính delete.
2. Thêm một gói có delete sequence 9 nhưng ACL 3: oracle phải loại. Ghi lý do theo từng điều kiện, không chỉ “version cũ”.
3. Tạo manifest gồm hash code/prompt/index/dataset, alias yêu cầu và revision quan sát hoặc `unknown`. Viết đúng một câu mô tả phần có thể truy vết và một câu về phần chưa chứng minh.

Đạt khi xuất đúng ba operation set, chọn đúng gói và không tự khẳng định tái lập từng byte. Thêm khoảng 60 phút thực hành đối soát manifest ngoài phiên 25 phút; chưa bao gồm chạy migration hoặc phục hồi cloud thật.

## Khi nào không nên dùng

Không tính delete từ delta log như thể nó là snapshot đầy đủ. Không hạ ACL/delete watermark để làm gói rollback “tương thích”. Không gán immutable revision khi provider không cung cấp. Cần kiểm lại constraint và contract khi thay runtime, không coi ma trận mẫu là một chuẩn chung.
