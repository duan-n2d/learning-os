# Data Engineering — thực hành đã kiểm chứng

Các fixture được tự tạo; không chứa dữ liệu khách hàng thật. Bậc 1 chỉ cần Python
3.11+ và thư viện chuẩn. Chạy tại thư mục `learning-os`:

```sh
python content/tracks/data-eng/practice/b1_lab.py
python -W error::ResourceWarning content/tracks/data-eng/practice/test_b1.py
```

Lab dùng SQLite in-memory và một HTTP server loopback trên cổng ngẫu nhiên trong
test. Không cần Docker, Spark, LLM, tài khoản cloud, seed hay dữ liệu D1. HTTP
server được dừng sau test, database đóng khi kết thúc. Các lỗi cố ý trong fixture
là dữ liệu kiểm thử, không phải dấu hiệu bài lab bị hỏng.

| Kiểm chứng | Kết quả kỳ vọng |
|---|---|
| Nạp lần đầu | 12 dòng = 5 insert + 1 duplicate + 6 rejected |
| Replay cùng dữ liệu | 0 insert + 6 duplicate + 6 rejected; 5 order lưu |
| Lỗi sau hai insert | Rollback: không order hoặc checkpoint mới |
| Cùng ID, khác nội dung | conflicting_id, giữ amount cũ |
| Tổng paid | 17000 đơn vị nhỏ nhất |
| Join sai với touchpoint | 32000; sửa bằng EXISTS về 17000 |
| NOT IN chứa NULL / NOT EXISTS | 0 / 2 order |
| RANGE mặc định của C001 | 15000, 15000 |
| ROWS với tie-break của C001 | 10000, 15000 |
| HTTP phân trang | [1,2,3], dừng ở cursor null |
| HTTP retry | 429 Retry-After 0 được retry hữu hạn; 400 không retry |
| Response lỗi | Từ chối JSON sai, shape sai, quá byte, cursor lặp và quá trang |

Test SQL/Python trích code fence có nhãn `lab:` trực tiếp từ bốn bài library B1.
Nó không chạy một bản SQL được sao lại khác với bài người học đọc. Hai query sai
được giữ có chủ đích để kiểm chứng fanout và NULL. Năm test method chứa nhiều ca
biên và kiểm đối soát; không diễn giải “5 test” thành chỉ có 5 dòng dữ liệu.

## Render sơ đồ

Phần này tùy chọn cho người học, dùng khi sửa YAML. Cần Playwright, PyYAML, Pillow,
Chrome và app đang chạy cục bộ. Runner tái dùng engine audit đã có của `ai-eng`
qua import, không chép lại mã kiểm tra:

```sh
python content/tracks/data-eng/practice/check_render.py --base-url http://127.0.0.1:4182 --only b1-commit-boundary,b1-join-fanout --out content/tracks/data-eng/practice/runtime-evidence/b1
```

API được chặn trong browser và trả current YAML; đây là render React/CSS/SVG thật,
không phải end-to-end với Worker/D1. Runner đo mọi step desktop/mobile, final dark,
đối chiếu node/edge và kiểm dot chuyển động. Không suy kết quả hai sơ đồ B1 thành
đã review năm sơ đồ cũ hoặc mọi bài giảng của track.

## Phạm vi còn lại

B1 chưa chạy Spark, dbt, Airflow, Kafka, Flink, table format hoặc dịch vụ cloud.
Những bài đó cần kiểm bằng engine tương ứng ở các bậc sau; không thay bằng một
mô phỏng SQLite rồi gọi là kiểm chứng production semantics.

## Bậc 2: grain, SCD2 và engine lưu trữ thật

`python content/tracks/data-eng/practice/b2_model.py` và `test_b2_model.py` chỉ
cần thư viện chuẩn. Chúng gọi lại loader B1 rồi thêm `b2-model.json`, không nạp dữ
liệu D1. Kết quả: 5 order, 6 dòng fact, 4 phiên bản dimension, paid 17000, phí paid
1000; test biên T, gap/overlap, lệch tổng và lỗi giữa build mart.

Phần file/table format cần môi trường Python riêng (đã chạy với Python 3.14):

```sh
python -m venv .venv-data
# Kích hoạt venv theo shell đang dùng, rồi:
python -m pip install -r content/tracks/data-eng/practice/requirements-b2.txt
python content/tracks/data-eng/practice/b2_storage.py --out content/tracks/data-eng/practice/runtime-evidence/b2/storage-results.json
```

Giữ venv ngoài repository hoặc tự ignore trong checkout cá nhân. Lần kiểm chứng
này cài package vào thư mục tạm ngoài repo, không thay dependency app. JSON evidence
lưu phiên bản engine; lock các dependency transitive riêng nếu cần tái tạo bit-for-bit.
Parquet/Avro/ORC đọc lại từng record; DuckDB trả paid17000; Delta và Iceberg đọc
old5/current6 sau append O099. Cột optional Iceberg có 6 NULL. Probe Delta chỉ rõ
chuỗi số có thể cast; chuỗi không chuyển được phải lỗi và không commit.

PyIceberg dùng FsspecFileIO cho local warehouse để đường `file:///C:/...` trên
Windows được xử lý đúng. Catalog nằm trong context manager để nhả SQLite handle
trước khi TemporaryDirectory dọn dữ liệu. Các lệnh này không gọi VACUUM, expire
snapshot hoặc cloud. Một thư mục tạm của lần thử lỗi Windows có thể còn trong
TEMP; nó chỉ chứa fixture tự tạo, không thuộc app hay dữ liệu người dùng.

## Bậc 3: trigger CDC, HTTP, MERGE và framework

```sh
python content/tracks/data-eng/practice/b3_cdc.py
python content/tracks/data-eng/practice/test_b3_cdc.py
# Hai test sau cần requests hoặc duckdb tương ứng:
python content/tracks/data-eng/practice/test_b3_api.py
python content/tracks/data-eng/practice/test_b3_merge.py
```

8 test CDC dùng stdlib và giữ baseline B2 trong cùng SQLite: mirror order mới
paid19000 nhưng line mart cũ không được tự gọi là current. 6 test API chạy snippet
thực trong bài qua HTTP loopback; 3 test MERGE chạy SQL bài Debezium bằng DuckDB.
Không coi chúng là đã chạy PostgreSQL/Debezium/Kafka Connect.

Cho dbt/dlt, tạo venv riêng rồi cài requirements-b3-tools.txt. Đã kiểm với Python
3.12 trong WSL, không chia sẻ venv Airflow vì dependency/constraint khác nhau.
Runner tự tạo project/data trong thư mục tạm, seed từ dữ liệu B1/B3 và không sửa
file bài làm của bạn. `dbt_b3` là template; b3_dbt.py sinh seed CSV để giữ cùng
fixture thay vì chép thêm bản dữ liệu riêng.

```sh
python content/tracks/data-eng/practice/b3_dbt.py --out content/tracks/data-eng/practice/runtime-evidence/b3/dbt-results.json
python content/tracks/data-eng/practice/b3_dlt.py --out content/tracks/data-eng/practice/runtime-evidence/b3/dlt-results.json
```

Dlt Iceberg cần PyArrow và PyIceberg SQL catalog extras, đã khai báo trong file
requirements. DuckDB SQL destination và Iceberg upsert có hành vi khác với source
key trùng; runner dedup source Iceberg theo source_seq trước, kiểm từng field sau
đọc lại. Không xóa pending package trên production để làm test qua. Lỗi schema cố
ý của lab nằm trong pipeline/temp storage riêng và kiểm đích đã commit không đổi.

Airflow yêu cầu POSIX; trên máy này dùng WSL Ubuntu và venv riêng. Cài đúng
requirements-b3-airflow.txt cùng constraint Apache tương ứng Python3.12. Đặt
AIRFLOW_HOME vào thư mục lab riêng và AIRFLOW__CORE__DAGS_FOLDER tới thư mục
practice này; AIRFLOW__CORE__LOAD_EXAMPLES=False. Chạy `airflow db migrate` chỉ
trong metadata lab trước, sau đó:

```sh
python content/tracks/data-eng/practice/airflow_b3_dag.py --out content/tracks/data-eng/practice/runtime-evidence/b3/airflow-results.json
python content/tracks/data-eng/practice/airflow_b3_dag.py --quality-failure --out content/tracks/data-eng/practice/runtime-evidence/b3/airflow-quality-failure.json
```

Nhánh đầu phải success với capture thử2 lần. Nhánh quality-failure chủ động làm
DAG failed, validate một lần, publish upstream_failed/0 lần: report passed nghĩa
là test bắt được lỗi mong đợi, không phải job dữ liệu thành công. Không cấu hình
scheduler daemon, service Windows hoặc triển khai worker production. Runtime,
metadata và package cache kiểm chứng ở ngoài repository. Các sơ đồ B3 ở evidence
b3 có current YAML hashes, mọi step desktop/mobile, final dark và motion checks.

## Bậc 4: Spark, PostgreSQL và privacy

b4_spark.py cần requirements-b4-spark.txt và Java21 tương thích; đã kiểm trên
WSL Python3.12, Spark4.3.0. Windows native khởi tạo JVM được nhưng đọc file lỗi
Hadoop NativeIO, nên dùng WSL cho bài này. Đặt JAVA_HOME tới JRE/JDK21 và
PYSPARK_PYTHON tới Python của venv. Không cần cloud hoặc winutils tải ngoài.

```sh
python content/tracks/data-eng/practice/b4_spark.py --out /tmp/spark-results.json
python content/tracks/data-eng/practice/b4_privacy.py --out /tmp/privacy-results.json
python content/tracks/data-eng/practice/b4_postgres.py --runtime /path/to/postgres/files --out /tmp/postgres-results.json
```

Privacy dùng PyArrow/PyIceberg SQL extras/fsspec từ labB2, SQLite stdlib. Script
đọc SQL view trực tiếp trong bài PII, kiểm preference và logical DELETE không
xóa retained snapshot/file. Không claim physical purge hay legal compliance.

PostgreSQL runner dùng Linux/WSL, tài khoản OS thường. Runtime layout là bộ
package Ubuntu đã giải nén, có usr/lib/postgresql/16/bin và usr/share/postgresql/16.
Trên máy kiểm dùng apt download postgresql-16 postgresql-client-16 libpq5 libldap2,
rồi dpkg-deb --extract từng package vào thư mục cache riêng (không apt install,
không postinstall, không service). PostgreSQL16.15; nếu bản phân phối/phiên bản
khác, chuẩn bị runtime phù hợp thay vì mặc định layout giống hệt. Runner đặt
LD_LIBRARY_PATH cho libpq, initdb bằng share tương ứng, tắt TCP và stop bằng
pg_ctl trong finally. Trust chỉ ở Unix socket private0700 để thử authorization;
không dùng cấu hình trust đó cho production. Không đụng cluster đang có.

b4/runtime-evidence gồm hash script/article, runtime outputs, URL status và tổng
render8diagram/118states current-source hashes. Sources22/23GET200,EUR-Lex202 được
ghi nguyên trạng. Native Windows Spark failure không bị đổi nhãn thành đạt.

## Bậc 5: service, HTTP, eval, trace và cost

```sh
python -W error::ResourceWarning content/tracks/data-eng/practice/run_b5.py --out /tmp/b5/service-results.json
```

Python stdlib, dùng lại reference.py của ai-eng cho lexical/redactor fixture;
checkout cả repo. Không gọi model/provider, không seed/deploy. 24contractcases
có oracle riêng, 7engine-denials,work/rowlimit,cache/policy/revocation,HTTPloopback,
retrievalACL và canarytrace. Output JSON,dashboard.html,cost-report.md cùng thư
mục. Token lab không là IdP production; memory cache/threadedloopback fixture
không được trình bày là concurrency/security service production.

Provider charge0 vì không gọi provider; local compute chưa tính tiền. Scenario
20requests0.036USD dùng giá/token giả định, không là hóa đơn/bảng giá hiện hành.
Dashboard HTML đã xem/kiểm desktop/mobile,sourcehash trong dashboard-render.json.
B5 không thêm sơ đồ;8learn hiện tại có118states,current-source hashes tại B4.
