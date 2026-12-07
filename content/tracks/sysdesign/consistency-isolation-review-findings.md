# Review CAP, isolation và dự phòng/failover

Ngày 2026-12-04. Đã đọc đủ `cap-consistency` (8 step/4 check),
`transactions-isolation` (9/4), `redundancy-failover` (7/3): **24 step, 11 check**.
Đối chiếu data Q18–Q24, reliability Q1–Q3 và các thẻ liên quan được lưu trong
receipt. Chỉ ghi phát hiện/đề sửa; chưa đổi nguồn, stem hoặc ID. Blueprint và
quyết định thẻ trùng vẫn chờ duyệt.

## CAP/consistency: từng bước

| Step | Review và điều cần bổ sung |
|---|---|
| 1. Hai replica | Ví dụ truyền cập nhật hợp để nhập môn; mạng khỏe không tự bảo đảm replica đã apply trước lần read. Nêu thứ tự ACK/replication/read |
| 2. Partition | Giữ tình huống mất liên lạc; sơ đồ vẫn ghi x=2 trong khi body chuyển x=3 nên cần thống nhất khi sửa nội dung |
| 3. CP | Giới hạn vào tính đúng theo đặc tả nhất quán, không hứa sản phẩm không có mọi lỗi dữ liệu. Có thể trì hoãn/từ chối thao tác không an toàn; không nhất thiết từ chối toàn bộ phía thiểu số cho mọi API |
| 4. AP | Phân biệt phản hồi hợp lệ theo đặc tả với trả một HTTP error. Không gắn AP vĩnh viễn cho tên sản phẩm hoặc suy eventual read mặc định chứng minh toàn bộ dịch vụ CAP-available |
| 5. CAP thật sự | Giữ việc không chọn hai thuộc tính mọi lúc. Định nghĩa C là linearizability, khác C của ACID; A trong mô hình lý thuyết khác tỷ lệ uptime 99,9% |
| 6. PACELC | Giữ câu hỏi đánh đổi khi không partition. “Chờ nhiều replica thì nhất quán hơn” không phải một protocol đầy đủ, cũng không bảo đảm latency tăng theo cùng một công thức cho mọi triển khai |
| 7. Strong/eventual | Linearizable phải tôn trọng thứ tự thời gian thực của thao tác đã hoàn tất, không đơn thuần giá trị có timestamp lớn nhất. Eventual cần điều kiện truyền/repair có tiến triển và cách giải quyết xung đột |
| 8. Quorum | R+W>N chứng minh giao tập trên cùng N replica cố định. Chưa chứng minh chọn phiên bản nào, xử lý partial/concurrent write, membership change hoặc linearizability |

[Gilbert–Lynch CAP](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer6.pdf)
định nghĩa mô hình read/write và availability ở node không lỗi. Không lấy việc
trả lỗi nhanh làm bằng chứng giữ A. [Bài PACELC của Daniel Abadi](https://dbmsmusings.blogspot.com/2010/04/problems-with-cap-and-yahoos-little.html)
đặt thêm câu hỏi latency/consistency khi không partition; không phải bảo đảm chỉ
cần tăng số ACK là có một mức consistency cụ thể.

[DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)
phân biệt API/loại index và các lựa chọn đọc. Bài nên nêu chế độ/thao tác khi dùng
ví dụ sản phẩm, thay cho nhãn “DynamoDB mặc định là AP” không kèm failure model.
Chưa chạy DynamoDB/etcd/Cassandra hoặc gây network partition thật trong đợt này.

## Quorum: phần đã kiểm và phần chưa được chứng minh

`practice/check_quorum_recovery_assumptions.py` liệt kê mọi tập read/write cho
N=1…7: **140 cấu hình R/W**, kiểm min giao tập bằng `max(0,R+W−N)`.
Đây là kiểm toán học trên tập hữu hạn nhỏ, không phải chứng minh protocol phân tán.

Fixture tiếp theo dùng ba SQLite in-memory riêng như ba register của protocol
reviewer. N=3, R=2, W=2; read chỉ lấy tag cao nhất trong các phản hồi, không có
commit barrier/read repair:

1. A/B/C đều chứa tag=1, value=old.
2. Một write tag=2/value=new mới tới A, chưa đạt W=2 và còn in-flight.
3. Read thứ nhất hỏi A/B, trả new/tag=2 và kết thúc.
4. Read thứ hai bắt đầu sau đó, hỏi B/C, trả old/tag=1.
5. Sau cả hai read, write mới tới B và hoàn tất. Không cần node nào chết để có lịch này.

R+W>N vẫn đúng, nhưng hai read đi lùi; không thể đặt write new vào một thứ tự
linearizable giải thích cả hai read. Điều này bác suy luận **chỉ từ giao tập**,
không bác một protocol có quy tắc commit/repair phù hợp. Với write đã hoàn tất
trên A/B và không có ghi tiếp, cả ba read quorum đều thấy tag=2 khi chọn max tag.

Thử lại cùng lịch nhưng repair B lên tag=2 trước khi trả read A/B: read B/C tiếp
theo cũng trả tag=2. Chỉ chứng minh lịch này không đi lùi; không chứng minh thêm
repair đơn giản là đủ cho mọi lỗi/ghi đồng thời. [Cassandra read repair](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/read_repair.html)
thảo luận monotonic quorum reads và ảnh hưởng cấu hình repair. Fixture không mô
phỏng đầy đủ Cassandra và không được dùng như báo cáo lỗi của Cassandra mặc định.

## Transaction/isolation: từng bước

| Step | Review và điều cần bổ sung |
|---|---|
| 1. Gom thao tác | Giữ atomic transaction trong một ranh giới DB; không suy transaction tự rollback hiệu ứng HTTP/email ngoài ranh giới đó |
| 2. Log và durability | Cần điều kiện commit/sync, thiết bị và failure model. WAL/undo khác vai trò; không hứa máy/đĩa nào chết cũng không mất dữ liệu |
| 3. C và I | DB chỉ giữ các ràng buộc được thực thi; bất biến nghiệp vụ chưa mã hóa vẫn có thể bị phá. C của ACID không phải linearizability của CAP |
| 4. Dirty read | Giữ định nghĩa dữ liệu chưa commit. Phân biệt chuẩn cho phép với engine thực sự cho đọc kiểu đó |
| 5. Non-repeatable/phantom | Giữ ví dụ; phantom còn gồm dòng mất/đổi tập khớp predicate. Cần ghi hai lần query trong cùng transaction |
| 6. Bốn mức | Giữ bảng tối thiểu chuẩn SQL nhưng tách hành vi engine. Serializable là tương đương một thứ tự chạy tuần tự, không tự đồng nghĩa thứ tự thời gian thực của mọi thao tác |
| 7. MVCC | Cần sửa “mỗi transaction một snapshot” và “chỉ cùng dòng mới xung đột”. Snapshot có thể theo statement, còn lock/constraint/DDL và kiểm serialization có thể gây chờ/xung đột khác |
| 8. Write skew | Giữ ví dụ hai bác sĩ; khóa phải bảo vệ đúng bất biến, không chỉ khóa hai dòng ghi rời rạc. Phải đọc lại/kiểm tra trong transaction được retry |
| 9. Chọn mức | Nêu workload, invariant và lỗi có thể retry; không coi higher isolation luôn chậm hơn theo một thứ tự cố định. SSI vẫn có lock/kiểm dependency, không phải không có mọi loại khóa |

[PostgreSQL isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
phân biệt statement snapshot ở Read Committed, hành vi Repeatable Read và
serialization anomalies. PostgreSQL không cho dirty read chỉ vì yêu cầu mức
Read Uncommitted; Repeatable Read còn chặn phantom. Không lấy bảng chuẩn tối
thiểu làm bảng hành vi giống hệt cho PostgreSQL, InnoDB và mọi MVCC engine.

## SQL thật: DuckDB 2.0.1

`practice/check_duckdb_isolation.py` dùng ba connection chung một database
in-memory. Hai transaction được mở đồng thời và câu SQL được xen kẽ theo lịch
xác định; không giả lập kết quả bằng dictionary hoặc mock.

| Trường hợp | Quan sát thực | Giới hạn |
|---|---|---|
| Một writer sửa 10→20 chưa commit; reader mở transaction | Reader thấy 10, writer commit rồi reader vẫn thấy 10; transaction mới thấy 20 | Kiểm snapshot/không dirty read của DuckDB, không phải PG Read Committed |
| Hai bác sĩ, mỗi transaction đọc count=2, tắt một dòng khác nhau | Cả hai COMMIT; hàng cuối `(1,false),(2,false)`, không còn người trực | Write skew thực ở default isolation của DuckDB |
| Hai transaction cùng sửa id=1 | Transaction thứ hai nhận `TransactionException: Conflict on update!`; rollback rồi commit bên thứ nhất | Có write-write conflict trên cùng hàng, không suy khác hàng là an toàn nghiệp vụ |
| Cùng logic nghỉ trực nhưng chạy lần lượt bằng ứng dụng | Lần đầu thấy 2, lần sau thấy 1; còn một người trực | Đây là lịch do ứng dụng xếp tuần tự, không thử mode SERIALIZABLE hoặc chứng minh giải pháp phân tán |

[DuckDB transaction management](https://duckdb.org/docs/2.0/sql/statements/transactions)
mô tả snapshot isolation; [concurrency](https://duckdb.org/docs/2.0/connect/concurrency)
mô tả optimistic write conflicts. Kết quả trên do engine thật thực thi, không
phải kết quả PostgreSQL suy ra từ tài liệu. Ba connection đều đã đóng; không
tạo database dự án, không kiểm durability/mất điện.

## Redundancy/failover: từng bước

| Step | Review và điều cần bổ sung |
|---|---|
| 1. SPOF | Giữ ví dụ, bổ sung LB, DNS, identity, control plane và shared storage có thể vẫn là dependency chung |
| 2. Sẵn sàng song song | Công thức đúng dưới độc lập và chuyển dịch vụ hoàn hảo. Khác rack/zone không tự chứng minh độc lập trước lỗi phần mềm, quyền truy cập hay rollout chung |
| 3. Health check | Không phản hồi là nghi ngờ lỗi từ điểm quan sát, không chứng minh Primary chết. Cần phân biệt process sống, dữ liệu hợp lệ và phục vụ nghiệp vụ |
| 4. Promote/RTO | Body đang gọi thời gian đo được là RTO. RTO là mục tiêu tối đa chấp nhận; đo recovery time rồi so với mục tiêu. Reroute còn có connection/DNS/client retry |
| 5. Lag/RPO | RPO là mục tiêu recovery-point tính theo thời gian; tách khỏi lag quan sát và số giao dịch thực bị thiếu. Sync chỉ giảm exposure trong failure model/cấu hình phù hợp |
| 6. Split-brain | Số node lẻ giúp chọn cấu hình quorum hiệu quả, không tự ngăn split-brain. Majority intersection có ở cả số chẵn; cần protocol, epoch/lease và fencing thực thi |
| 7. Active-active | Giữ trade-off, không hứa failover mượt cho mọi workload. Phân biệt nhiều frontend hoạt động với nhiều writer cùng dữ liệu; diễn tập phải có tiêu chí đọc/ghi và phục hồi dữ liệu |

[AWS recovery objectives](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-availability-and-recovery-objectives.html)
định nghĩa RTO/RPO là mục tiêu do tổ chức đặt. Ví dụ trong fixture là số học giả
định, không diễn tập failover đo được: sự cố t=120, recovery point=105, phục vụ
lại t=195. Recovery-point age=15 giây vượt RPO=10; recovery time=75 giây vượt
RTO=60. Không đổi tên số đo thành mục tiêu sau khi đã thấy kết quả.

Fixture xác suất dùng Fraction: mỗi thành phần 99,9%, cặp độc lập lý tưởng có
availability 99,9999%; nếu lỗi trùng hoàn toàn thì chỉ 99,9%. Thêm LB 99,9%
độc lập nối tiếp cặp lý tưởng cho 99,8999001%. Đây là mô hình xác suất giả định,
không phải số đo uptime hay bằng chứng rằng các zone của nhà cung cấp độc lập.

## Kiểm câu hỏi và thẻ

- Bốn check CAP: giữ ý không “chọn hai mọi lúc”, bổ sung định nghĩa; check quorum
  phải thu hẹp về giao tập thay vì bảo đảm latest read từ một bất đẳng thức.
- Bốn check transaction: giữ non-repeatable/write skew; điều kiện Read Committed
  theo engine và durability cần nói rõ như review từng bước.
- Ba check failover: công thức độc lập/split-brain hợp lý; async có thể tăng
  exposure nhưng không suy RPO mục tiêu tự lớn hơn 0 trong mọi tổ chức.
- Data Q18/Q19: hướng phân loại đúng trong mô hình đề; bỏ việc coi majority-refusal
  là định nghĩa duy nhất của CP. Q20 cần stem về giao tập và số replica đọc,
  tránh hứa “luôn mới nhất”/“nhanh nhất” khi chưa có protocol hoặc benchmark.
- Data Q21/Q22/Q23: giữ đáp án atomicity/phantom/write skew; nguồn Q22 đã phân biệt
  chuẩn SQL với PostgreSQL, không sửa lại thành khẳng định engine giống nhau.
- Data Q24: Saga hợp đề nhưng compensation không phải rollback transaction đã
  commit. Cần retry/idempotency và chấp nhận bất biến trong giai đoạn trung gian;
  không coi chung DB tự động là kiến trúc sai. [Azure Saga](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga)
  nêu giới hạn compensation và thiếu isolation xuyên service. Chưa chạy Saga thật.
- Reliability Q1/Q2: giữ đáp án cùng giả định; Q3 nhận diện RPO đúng, chỉ đề sửa
  explanation để cả RTO lẫn RPO đều là mục tiêu.

Đề sửa cụ thể ở [consistency-question-proposals.md](consistency-question-proposals.md).
Bốn đề xuất mới chưa áp dụng; chỉ data Q20 đề nghị đổi stem/ID. Cộng các lô trước
có **11 đề xuất**, hai stem Q4/Q20 cần quyết định ID. Mọi ID nguồn vẫn giữ nguyên.

Thẻ cùng chủ đề được lưu trong `practice/runtime-evidence/consistency-card-review.json`;
không sửa front/back/example/tags. Bốn nhóm front trùng trong track vẫn chưa xử lý.
Ledger tăng lên **17/30 learn, 134/233 step** đã review/ghi phát hiện; chưa nghiệm
thu kỹ thuật hoặc hoàn tất track. Không seed/deploy lô này.

`npm run validate` và `npm run content:check` đều exit 0; return code thực và hash
log ở `practice/runtime-evidence/consistency-review-validation.json`. Hai fixture
mới đều đạt, nguồn khớp hash đã review. Validate không kiểm hết tính đúng kiến
thức hoặc trùng ý; không dùng kết quả đó để coi các phát hiện đã được sửa.
