---
title: State ngoài context chưa chắc bền — và đặt chỗ ngân sách trước dispatch
summary: Đọc acknowledgement qua một lần mở kết nối mới và kiểm reservation đồng thời bằng SQLite transaction, không suy durability từ RAM hay chi phí từ số tool.
category: Thực hành
level: intermediate
minutes: 40
concepts: [ai/agents, ai/llmops, ai/evaluation]
tags: [b5, durability, reservation, concurrency]
---

## Chuẩn bị và hợp đồng của lab

Đọc bài state/recovery, idempotency và ngân sách agent. Cần biết transaction và `commit`; chưa cần dịch vụ cloud. Bài dùng SQLite trong thư mục tạm do chính chương trình tạo, cùng tiến trình Python con. Không trỏ lab vào database cá nhân.

Hai oracle trả lời hai vấn đề khác nhau. A26 hỏi **ack nào có thể đọc lại sau khi mở tiến trình mới**. A49 hỏi **request nào được đặt chỗ đồng thời trong quota**. Một checkpoint lưu đúng không tự giải quyết oversubscription; một bộ đếm quota nguyên tử cũng không chứng minh output nghiệp vụ đã bền.

## 1. Bên ngoài context có thể chỉ là RAM

Agent ghi `step=2` vào dictionary của server. State không còn nằm trong message gửi model, nhưng vẫn mất khi process chết. Tương tự, SQLite đã chạy `INSERT` trong transaction chưa commit không có nghĩa một process đọc mới sẽ thấy hàng ấy.

Fixture lưu một hàng đã commit, rồi thêm hàng thứ hai chưa commit. Process con chỉ đọc thấy hàng đầu. Đóng connection của transaction chưa commit làm rollback; mở process khác vẫn chỉ thấy hàng đầu. Đây là bằng chứng về transaction/process trong lab, **không phải** kiểm mất điện, hỏng đĩa, replicated storage hoặc mọi cấu hình filesystem.

Khi xem trace thực tế, phải phân biệt `request accepted`, `write started`, `transaction committed` và `read-back confirmed`. Đừng đổi tên log `saved=true` thành bằng chứng commit nếu writer tự phát log đó trước acknowledgement của storage.

## 2. Reservation phải đứng trước dispatch

Ngân sách giả định là 10 đơn vị và tối đa hai request đang giữ chỗ. Hai request đồng thời đều xin 6. Nếu cả hai đọc số dư 10 rồi tự trừ, tổng reservation có thể thành 12. Lab dùng `BEGIN IMMEDIATE` để serialize quyết định đọc–kiểm–ghi; chỉ một request 6 được nhận. Tiếp theo request 4 được nhận, tổng giữ chỗ đúng 10.

Request 6 hoàn tất với mức dùng đã xác nhận là 4: được trả lại 2 đơn vị. Request 4 timeout nhưng chưa biết provider đã thực thi/chốt phí chưa: **vẫn giữ reservation 4**. Không coi timeout là miễn phí. Sau đó số dư được phép đặt thêm là 2, không phải 6.

Đơn vị ở đây là quota của fixture, không phải giá token/model hiện hành. Muốn hạn chế tiền thật phải có hợp đồng estimate/billing, xử lý usage chưa biết và đối soát riêng. Nếu provider có thể vượt mức đặt chỗ thì thuật toán này không tự bảo đảm trần hóa đơn.

## Ví dụ chạy được

Python stdlib đủ chạy. Thứ tự tên thread thắng không cố định, nhưng số request được nhận và invariant phải cố định. Script không tạo Windows service hoặc ghi vào D1.

```python
# kernel-completion-example
import concurrent.futures
from contextlib import closing
import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory(prefix="agent-kernel-") as folder:
    path = Path(folder) / "state.sqlite"
    writer = sqlite3.connect(path)
    writer.execute("CREATE TABLE steps(n INTEGER PRIMARY KEY)")
    writer.execute("INSERT INTO steps VALUES(1)")
    writer.commit()
    writer.execute("INSERT INTO steps VALUES(2)")
    reader = "import sqlite3,json,sys; d=sqlite3.connect(sys.argv[1]); print(json.dumps(d.execute('SELECT n FROM steps ORDER BY n').fetchall()))"
    observed = json.loads(subprocess.check_output([sys.executable, "-c", reader, str(path)], text=True))
    assert observed == [[1]]
    writer.close()  # Uncommitted step 2 is rolled back.
    restarted = json.loads(subprocess.check_output([sys.executable, "-c", reader, str(path)], text=True))
    assert restarted == [[1]]

    quota = Path(folder) / "quota.sqlite"
    db = sqlite3.connect(quota)
    db.execute("CREATE TABLE reservations(id TEXT PRIMARY KEY, held INTEGER NOT NULL, charged INTEGER NOT NULL DEFAULT 0)")
    db.commit(); db.close()
    def reserve(name, amount):
        with closing(sqlite3.connect(quota, timeout=10)) as conn, conn:
            conn.execute("BEGIN IMMEDIATE")
            held, charged, slots = conn.execute("SELECT coalesce(sum(held),0),coalesce(sum(charged),0),sum(held>0) FROM reservations").fetchone()
            if amount <= 0 or held + charged + amount > 10 or (slots or 0) >= 2:
                conn.rollback(); return False
            conn.execute("INSERT INTO reservations(id,held) VALUES (?,?)", (name, amount))
            return True
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        accepted = list(pool.map(lambda name: reserve(name, 6), ["A", "B"]))
    assert sum(accepted) == 1
    assert reserve("C", 4) is True
    with closing(sqlite3.connect(quota)) as conn, conn:
        winner = conn.execute("SELECT id FROM reservations WHERE held=6").fetchone()[0]
        conn.execute("UPDATE reservations SET held=0,charged=4 WHERE id=?", (winner,))
        # C has unknown billing after timeout; retain its held=4.
    assert reserve("D", 3) is False
    assert reserve("E", 2) is True
    with closing(sqlite3.connect(quota)) as conn, conn:
        held, charged = conn.execute("SELECT sum(held),sum(charged) FROM reservations").fetchone()
    assert (held, charged) == (6, 4)
RESULTS = {"A26": {"fresh_process": observed, "after_restart": restarted},
           "A49": {"concurrent_accepts": sum(accepted), "held": held, "charged": charged}}
```

## Nếu kẹt và điều kiện đạt

Nếu SQLite báo busy, xem connection có còn transaction chưa kết thúc không; không sửa bằng việc bỏ transaction. Nếu cả hai request 6 đều được nhận, ghi lại thứ tự đọc/ghi và kiểm rằng điều kiện xét quota nằm **trong cùng transaction** với insert. Tăng timeout không sửa được lỗi đọc–kiểm–ghi tách rời.

Thử đổi `commit` của bước 1 thành rollback: process con không được thấy hàng 1. Với reservation, thử request âm, 0 và một request vượt 10; tất cả phải bị từ chối mà không thêm hàng. Giữ kết quả một lần chạy đồng thời và một trace timeout chưa biết phí.

Đạt khi giải thích được vì sao A26 không kết luận mất điện an toàn, vì sao tên thread thắng được phép khác, và vì sao timeout C không hoàn lại 4. Dành thêm khoảng 60–90 phút ngoài phiên hướng dẫn để thêm oracle lỗi/khôi phục; không đếm phần đó vào cùng 25 phút focus.

## Khi nào không nên dùng

Không dùng SQLite local này làm lock phân tán giữa nhiều máy hoặc làm bộ đo usage Cloudflare. Không gộp “đã nhận request” với “đã thực thi đúng một lần”. Không phát lại một hành động có tác dụng ngoài chỉ vì checkpoint thiếu; trước hết phải đối soát trạng thái tác dụng và idempotency theo hợp đồng nghiệp vụ.
