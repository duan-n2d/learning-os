---
title: Đọc query plan và giữ tenant trước tổng hợp
summary: Dùng SQLite thật để phân biệt tìm theo tenant với tìm cả khoảng thời gian, rồi kiểm báo cáo không trộn dữ liệu tenant khác.
category: Thực hành
level: intermediate
minutes: 40
order: 47
concepts:
- ai/text-to-sql
- ai/evaluation
- security/access-control
tags:
- b4
- worked-example
---

# Một hàng tổng không nói DB đã đọc bao nhiêu dữ liệu

Đầu vào: SELECT, WHERE, SUM, binding và grain từ [lab ticket](/library/ai-eng/sqlite-ticket-lab); biết tuple/list/vòng lặp Python. Đọc thêm [hợp đồng kết quả](/library/ai-eng/sql-result-contracts) nếu chưa phân biệt query chạy được với query đúng. Bài này chỉ dùng Python chuẩn và SQLite trong bộ nhớ, không gọi model hoặc database công việc.

Chia hai phiên học 25 phút: đọc plan, rồi kiểm tenant trước SUM. Tổng đọc ước lượng 40 phút nằm trong 50 phút này; không cộng lần nữa. Chạy/sửa fixture và ghi bằng chứng cần riêng khoảng 45–65 phút thực hành. Hai block Python độc lập.

## SEARCH dùng index chưa đủ để kết luận lọc hiệu quả

Tạo 20.000 dòng giả: hai tenant, mỗi tenant 100 ngày, mỗi ngày 100 dòng, amount luôn 1. Thời gian lưu TEXT có cùng định dạng UTC YYYY-MM-DDTHH:MM:SSZ, cùng collation; không có offset hỗn hợp, timestamp thiếu hoặc định dạng tự do. Với hợp đồng đó, thứ tự text phù hợp phép lọc thời gian của fixture. Không áp dụng mẹo so TEXT này cho dữ liệu bất kỳ.

Index thường đặt trên hai cột (tenant, created_at), không có expression index cho substr. Query A lọc tenant và substr(created_at,1,10)=ngày. Query B vẫn lọc tenant nhưng dùng khoảng nửa mở: created_at >= đầu ngày và created_at < đầu ngày kế tiếp. Cả hai lấy alpha ngày 2026-02-02, SUM=100.

Ở engine local SQLite 3.50.4 của đợt kiểm, plan A dùng SEARCH theo tenant, còn plan B dùng SEARCH theo tenant **và khoảng created_at**. A có thể xem cả 10.000 dòng alpha rồi kiểm ngày; B giới hạn khoảng index phù hợp 100 dòng. “Có SEARCH” không có nghĩa mọi predicate đã thành điều kiện index; “một hàng output” không có nghĩa chỉ xử lý một hàng input. Chỉ thêm LIMIT 1 sau aggregate không giải quyết phần công việc trước SUM.

```python
import sqlite3
from contextlib import closing
from datetime import date, timedelta

with closing(sqlite3.connect(':memory:', cached_statements=0)) as db:
    db.execute('''CREATE TABLE sales(
        tenant TEXT COLLATE BINARY NOT NULL,
        created_at TEXT COLLATE BINARY NOT NULL,
        amount INTEGER NOT NULL)''')
    rows = [
        (tenant, (date(2026,1,1)+timedelta(days=d)).isoformat()
         + f'T00:{slot//60:02}:{slot%60:02}Z', 1)
        for tenant in ('alpha','beta')
        for d in range(100) for slot in range(100)]
    db.executemany('INSERT INTO sales VALUES(?,?,?)', rows)
    db.execute('CREATE INDEX sales_tenant_time ON sales(tenant,created_at)')
    prefix_sql = '''SELECT SUM(amount) FROM sales
        WHERE tenant=? AND substr(created_at,1,10)=?'''
    range_sql = '''SELECT SUM(amount) FROM sales
        WHERE tenant=? AND created_at>=? AND created_at<?'''
    prefix_params = ('alpha','2026-02-02')
    range_params = ('alpha','2026-02-02T00:00:00Z','2026-02-03T00:00:00Z')

    def measured(sql, params):
        calls = 0
        def progress():
            nonlocal calls
            calls += 1
            return 0
        db.set_progress_handler(progress, 1)
        try:
            result = db.execute(sql, params).fetchall()
        finally:
            db.set_progress_handler(None, 0)
        return result, calls

    prefix_result, prefix_steps = measured(prefix_sql, prefix_params)
    range_result, range_steps = measured(range_sql, range_params)
    assert prefix_result == range_result == [(100,)]
    print('SQLite', sqlite3.sqlite_version)
    print('prefix plan', db.execute('EXPLAIN QUERY PLAN '+prefix_sql, prefix_params).fetchall())
    print('range plan', db.execute('EXPLAIN QUERY PLAN '+range_sql, range_params).fetchall())
    print('VM progress callbacks', prefix_steps, range_steps)
```

Progress callback interval 1 đếm các lần SQLite gọi hook theo virtual-machine work của lần SELECT được bọc; không phải số hàng đọc, bytes I/O, milliseconds hoặc benchmark production. Hook có overhead nên không lấy wall-clock có hook so với production. Ở lượt kiểm local, số callback là 60.220 và 527; số cụ thể không phải điều kiện học phải thuộc lòng, có thể đổi theo engine/plan.

Xem [EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html): output dành cho debug, format có thể đổi. Ghi phiên bản và đọc predicate index thực tế; không viết parser production lệ thuộc nguyên chuỗi plan ví dụ. Xem [SQLite optimizer](https://www.sqlite.org/optoverview.html) về equality/range trên index nhiều cột. Nếu index khác, có expression index hoặc phân bố dữ liệu khác, cần đo lại thay vì kết luận mọi hàm trên cột đều luôn chậm.

Lab tắt prepared-statement cache của Python bằng cached_statements=0 để lần đọc EXPLAIN sau thay DDL được chuẩn bị lại. Trong môi trường kiểm, dùng lại nguyên EXPLAIN đã cache sau DROP INDEX từng vẫn in plan index cũ; chuẩn bị statement mới cho plan SCAN. Không coi plan cũ là bằng chứng index đã xóa vẫn tồn tại.

Tự sửa: bỏ index rồi đọc lại plan; thêm dòng ngay đầu ngày kế tiếp để kiểm cận cuối không bị lấy; đổi tenant thành beta để kết quả vẫn riêng từng tenant. Khi chuyển sang ngày địa phương/DST, tính hai mốc UTC theo lịch vùng đúng trước; không cộng cứng 24 giờ hoặc chỉ cắt mười ký tự của timestamp có offset hỗn hợp.

## Gắn nhãn tenant sau SUM không hoàn tác dữ liệu đã trộn

Fixture nhỏ: alpha có hai dòng amount 10/20 trong ngày, beta có một dòng 900, alpha có một dòng 7 ngay đầu ngày kế tiếp. Báo cáo của alpha phải là 30, beta là 900; dòng 7 nằm ngoài khoảng. Query bỏ tenant trả 930. Đổi nhãn kết quả thành alpha hoặc kiểm “người này được xem alpha” sau đó không làm 930 trở lại 30.

Ở đây endpoint chỉ nhận lựa chọn báo cáo đã định nghĩa, **không nhận SQL tự do từ model**. Backend dùng template cố định, bind tenant từ policy khớp subject đã xác thực và bind hai mốc thời gian do backend định nghĩa. Không vá SQL tùy ý bằng cách nối thêm WHERE tenant ở cuối: subquery, UNION, aggregate và alias có thể làm cách vá sai hoặc vô hiệu.

Subject truyền vào helper dưới là điểm nối mô phỏng middleware xác thực, không phải một trường mà người gọi tùy ý gửi để tự trở thành ana/ben. Dictionary policy chỉ giả lập kho quyền do server kiểm soát. Không dùng đoạn code này làm dịch vụ auth hoàn chỉnh.

```python
import sqlite3
from contextlib import closing

start, end = '2026-02-02T00:00:00Z', '2026-02-03T00:00:00Z'
policies = {
    'ana': {'active': True, 'tenant': 'alpha'},
    'ben': {'active': True, 'tenant': 'beta'},
    'gia': {'active': True, 'tenant': 'gamma'},
    'old': {'active': False, 'tenant': 'alpha'},
}
report_sql = '''SELECT COALESCE(SUM(amount),0) FROM sales
    WHERE tenant=? AND created_at>=? AND created_at<?'''

def tenant_total(db, verified_subject, requested_tenant):
    policy = policies.get(verified_subject)
    if (policy is None or policy['active'] is not True
            or requested_tenant != policy['tenant']):
        raise PermissionError('Report scope denied')
    return db.execute(report_sql, (policy['tenant'], start, end)).fetchone()[0]

with closing(sqlite3.connect(':memory:')) as db:
    db.executescript('''CREATE TABLE sales(
        tenant TEXT COLLATE BINARY NOT NULL,
        created_at TEXT COLLATE BINARY NOT NULL,amount INTEGER NOT NULL);
        INSERT INTO sales VALUES
        ('alpha','2026-02-02T00:00:00Z',10),
        ('alpha','2026-02-02T23:59:59Z',20),
        ('beta','2026-02-02T12:00:00Z',900),
        ('alpha','2026-02-03T00:00:00Z',7);''')
    unsafe_total = db.execute('''SELECT SUM(amount) FROM sales
        WHERE created_at>=? AND created_at<?''', (start,end)).fetchone()[0]
    assert unsafe_total == 930
    assert tenant_total(db, 'ana', 'alpha') == 30
    assert tenant_total(db, 'ben', 'beta') == 900
    assert tenant_total(db, 'gia', 'gamma') == 0
    traced = []
    db.set_trace_callback(traced.append)
    try:
        try:
            tenant_total(db, 'ana', 'beta')
        except PermissionError:
            pass
        else:
            raise AssertionError('Cross-tenant request accepted')
    finally:
        db.set_trace_callback(None)
    assert traced == []  # Denied before any SQL statement.
    print('aggregate_scope_checked')
```

COALESCE(...,0) là hợp đồng báo cáo này cho tập không có dòng; không thay mọi NULL nghiệp vụ bằng 0. amount không NULL và cùng đơn vị tiền giả định. Nếu có nhiều tiền tệ, quyền cấp theo object, ủy quyền hoặc người dùng được xem nhiều tenant, cần thiết kế policy/query riêng trước, không mở rộng helper bằng cách tin danh sách model đưa.

Đây là thứ tự **logic**: chỉ các hàng thuộc phạm vi được phép mới đóng góp vào SUM. Không khẳng định optimizer vật lý phải chạy các bước theo đúng thứ tự câu chữ. Policy check trước SQL và filter trong template xử lý hai câu khác nhau: ai được yêu cầu báo cáo nào, và những dòng nào được cộng. Chưa kiểm middleware thật, thu hồi quyền giữa transaction, RLS của engine khác, runner SQL tự do hoặc cache. Những rào chắn đó cần kiểm riêng ở [SQL minimum](/library/ai-eng/sql-minimum) và chương an toàn.

## Tự kiểm và bằng chứng nộp

Nộp: (1) DDL/index, hai SQL và parameter; (2) result đúng 100 cùng plan/version; (3) số callback và giải thích vì sao không phải số hàng; (4) alpha=30/beta=900/gamma=0; (5) request ana→beta bị từ chối trước SQL; (6) sửa amount beta mà tổng alpha không đổi; (7) cận đầu được lấy, cận cuối bị loại. Dự kiến 45–65 phút thực hành riêng.

Nếu hai query ra tổng khác, kiểm định dạng/timezone/cận trước khi tối ưu. Nếu callback không giảm, xem index terms và phân bố dữ liệu, không sửa expected để ép “nhanh hơn”. Nếu alpha nhận 930, kiểm input của SUM và nguồn tenant thay vì chỉ sửa nhãn UI. Không gọi hai lab này là chứng minh hệ thống production đã an toàn hoặc đạt SLA.
