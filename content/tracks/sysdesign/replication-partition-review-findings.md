# Review replication, sharding và consistent hashing

Ngày 2026-12-04. Đã đọc đủ `replication` (8 step/3 check), `sharding` (7/3)
và `consistent-hashing` (8/3): **23 step, 9 check**. Đối chiếu Q9–Q17 của
`questions/data.yaml` và các thẻ có tag replication/sharding/consistent-hashing
trong `sd-data-storage`. Đây là review ghi phát hiện; chưa sửa nguồn hoặc ID,
chưa nghiệm thu bậc và chưa lập blueprint khi kiểm kê còn chờ duyệt.

## Replication: review từng bước

| Step | Kết luận | Phần cần làm rõ khi sửa |
|---|---|---|
| 1. Một database là điểm chết | Giữ ví dụ | Replication không thay backup: thao tác xóa nhầm có thể được sao chép. Khả năng chịu lỗi cần biết các bản sao có chung nguồn điện/vùng lưu trữ hay không |
| 2. Leader/follower/log | Giữ mô hình single-leader | “Bản sao giống leader” cần giới hạn ở phần log đã replay, cùng cấu hình/history. Không suy follower nhận log là mọi read đã thấy thay đổi |
| 3. Follower gánh đọc | Cần bỏ quan hệ tuyến tính | Follower vẫn phải apply ghi, và read có thể tranh CPU/I/O hoặc bị hủy do recovery conflict. Không bảo đảm thêm N follower tăng N lần throughput |
| 4. Async | Cần điều kiện | Leader trả OK theo durability cục bộ đã cấu hình. Lag có thể tăng rất lớn khi nghẽn/mất kết nối, không chỉ “một chút”. Failover có thể thiếu ghi đã ACK, không phải mọi lần leader chết đều mất ghi |
| 5. Read-your-writes | Thiếu điều kiện bảo đảm | Lag nhỏ hoặc ghim leader trong thời gian cố định chỉ là biện pháp giảm rủi ro. Muốn hợp đồng rõ phải biết replica đã apply đến write token, hoặc tiếp tục đọc đúng primary còn giữ ghi đó |
| 6. Sync/semisync | Cần tách thuật ngữ sản phẩm | ACK đã nhận, ghi durable và apply cho read là các mốc khác nhau. Chờ một/tập follower tùy cấu hình, không phải mọi follower chậm luôn chặn. Semisync có thể fallback async khi timeout |
| 7. Failover | Thiếu điều kiện an toàn | “Follower mới nhất” chỉ trong tập quan sát được; không đủ thay election/fencing, history phù hợp, client reroute và điều kiện chọn replica đủ dữ liệu |
| 8. Split-brain/timeouts | Giữ rủi ro, sửa câu tuyệt đối | Trong mạng lỗi, timeout chỉ là nghi ngờ, không chứng minh node đã chết. Fencing cần nơi nhận write thực sự từ chối epoch cũ; bầu leader mới không tự chặn process cũ |

[PostgreSQL standby replication](https://www.postgresql.org/docs/current/warm-standby.html)
phân biệt các mốc chờ đồng bộ; `remote_apply` gắn với thay đổi đã được replay và
nhìn thấy khi truy vấn. Không tự mở rộng điều kiện đó sang mọi replica chưa được
chọn chờ. Bài cần đặt tên rõ chế độ, replica được đọc và durability giả định.

[MySQL semisynchronous replication](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html)
mô tả ACK sau nhận/ghi relay log, khác việc thực thi transaction trên replica;
có cơ chế trở về async khi chờ hết thời gian. Vì vậy thẻ semisync đang hứa mọi
ghi được xác nhận luôn có trên hai máy phải nêu chế độ thực tế và ranh giới ACK.
Chưa chạy PostgreSQL/MySQL trong đợt này; các tài liệu là đối chiếu kỹ thuật.

## Fixture replication đã chạy

`practice/check_replication_contracts.py` thực thi SQL trên ba connection SQLite
in-memory riêng: primary, follower và storage có epoch guard. Đây là protocol
reviewer lập lịch trực tiếp, không phải replication engine hoặc mạng phân tán.

1. Primary commit avatar-v1/version=1 cùng log. Follower vẫn avatar-old/version=0.
2. Cho thời gian logic bằng 30 giây, cửa sổ ghim là 5 giây; chọn follower sau hết
   cửa sổ trả bản cũ. Không sleep hoặc đo độ trễ replication thật.
3. Copy log position=1 vào bảng log follower nhưng chưa UPDATE profile: receipt=1,
   applied version=0. Sau apply mới đọc được v1. SQLite in-memory không chứng minh
   receipt đã fsync xuống đĩa.
4. Router mẫu chỉ đọc follower khi applied version đủ token; trước đó chọn primary
   đang giữ v1. Đây là ví dụ barrier trên cùng history, chưa giải quyết token qua
   timeline/epoch khác hoặc read snapshot đã mở từ trước.
5. Primary commit v2 rồi promote follower chỉ có v1. Bản mới thiếu ghi đã ACK;
   primary cũ vẫn còn v2. Không gọi đó là dữ liệu đã bị xóa vĩnh viễn ở mọi nơi.
   Khi đòi token=2, router trả unavailable thay vì hứa read-your-writes từ v1.
6. Storage nâng epoch từ 1 lên 2; UPDATE của owner epoch=2 ảnh hưởng 1 dòng,
   UPDATE với epoch=1 ảnh hưởng 0 dòng, value vẫn new-owner. Kiểm guard SQL thực;
   chưa kiểm consensus cấp token, election hoặc enforcement ở nhiều storage node.

Ba connection đã đóng. Có ghi fixture SQLite; **không ghi D1/database dự án**.

## Sharding: review từng bước

| Step | Kết luận | Phần cần làm rõ khi sửa |
|---|---|---|
| 1. Replication không đủ | Giữ mô hình full replica | Partition dữ liệu khác nhân bản một partition. Giới hạn vào single-leader đang xét; không suy mọi hệ replication đều có topology đó |
| 2. Shard key/router | Giữ | Shard là đơn vị phân chia logic, không bắt buộc một database process/máy riêng cho mỗi shard. Router cần cùng phiên bản metadata và quy trình đổi quyền sở hữu |
| 3. Hash phân bố đều | Khẳng định tải đều quá rộng | Hash tốt có thể rải nhiều key, nhưng không tách lưu lượng của một key nóng hoặc hàng lớn bất thường. Range có thể cần fan-out nhưng không phải mọi range luôn chạm mọi shard |
| 4. Range/timestamp | Giữ đánh đổi | Sự kiện timestamp tăng dần dồn vào khoảng cuối; late event/backfill/update dữ liệu cũ có thể ghi vào khoảng khác |
| 5. Hot shard/salting | Thiếu điều kiện correctness | Salting hợp khi có thể chia dữ liệu/write thành nhiều subkey. Không tự tách atomic update của cùng số dư/tồn kho; cần cách tìm dữ liệu, gộp và tránh retry ghi trùng |
| 6. Cross-shard | Cần bỏ tuyệt đối | Thiếu shard key có thể fan-out, nhưng secondary index/lookup directory/replicated dimension có thể định tuyến khác. Latency có router, queue, merge và network, không bằng đúng thời gian shard chậm nhất |
| 7. Resharding | Giữ vấn đề mod, cần định lượng | 3→4 làm 75% key đổi đích trong không gian hash đều với nhãn node giữ nguyên. Không dùng “gần toàn bộ” cho mọi cách đổi N. Đổi map không tự copy dữ liệu, chuyển write hoặc rollback migration |

[DynamoDB write sharding](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-sharding.html)
trình bày suffix ngẫu nhiên/tính toán để phân tán write và cái giá truy vấn/gộp.
Đây là ví dụ thiết kế theo access pattern, không phải phép biến đổi an toàn tự
động cho mọi key nghiệp vụ. Đợt này không gọi DynamoDB hoặc chạy resharding thật.

## Consistent hashing: review từng bước

| Step | Kết luận | Phần cần làm rõ khi sửa |
|---|---|---|
| 1. Mod N | Giữ rủi ro remapping | Đa số với N→N+1 khi N≥2 trong mô hình hash đều; không hứa mọi lần thay N có cùng tỷ lệ |
| 2. Vòng token | Giữ | Phải thống nhất hash, encoding, token/vnode, xử lý collision và membership version, không chỉ tên node |
| 3. Chủ sở hữu theo chiều quy ước | Giữ | Nêu khoảng `(token trước, token hiện tại]` với quy ước successor, xử lý wrap-around và token trùng. Client dùng metadata cũ có thể ra node khác |
| 4. Thêm node | Cần sửa N và kỳ vọng | Nếu N là số node trước khi thêm, kỳ vọng dưới mô hình token đồng xác suất là K/(N+1), không phải đúng K/N cho mọi vòng. Phần di chuyển thực phụ thuộc khoảng token mới chiếm |
| 5. Bớt node | Cần phân biệt ownership/availability | Primary key mapping chuyển về successor trong mô hình một token, không bảo đảm giá trị còn đọc được. Cần replica/recovery/migration cho dữ liệu thật |
| 6. Phân bố lệch | Giữ | Có thể có một khoảng rất lớn. Thêm node vì vậy cũng có thể đổi chủ một phần lớn key, dù monotonic mapping vẫn đúng |
| 7. Vnode | Cần bỏ cam kết | Giảm biến thiên trong mô hình phù hợp, không bảo đảm cân bằng workload hoặc loại hot key. Node chết có nhiều mảnh nhưng tập láng giềng và capacity còn phụ thuộc vị trí token |
| 8. Replica/ví dụ sản phẩm | Cần chọn máy vật lý khác nhau | RF bản sao không phải cứ lấy RF token tiếp theo: nhiều token có thể cùng máy. Đổi tên biến RF để tránh trùng N số node. Không đồng nhất ownership với consistency của read/write |

[Cassandra Dynamo architecture](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)
phân biệt token với host và chọn replica trên máy vật lý khác nhau, có thể bỏ qua
vnode trùng host. [Redis Cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)
dùng 16.384 hash slot cố định với phân bổ slot cho node. Giữ hai ví dụ nhưng không
dạy Redis Cluster như một vòng token identical với Cassandra.

Sơ đồ hiện tại đã đạt kiểm hình học. Khi sửa nội dung nên gắn token số cụ thể và
phân biệt mũi tên thứ tự trên vòng với mũi tên chuyển dữ liệu. Render đạt không
chứng minh mô tả ownership/migration đã đủ chính xác.

## Fixture ánh xạ đã chạy

## Cập nhật source-only ngày 2026-12-07

Đã áp dụng các giới hạn kỹ thuật được nêu ở trên vào `learn/replication.yaml`,
`learn/sharding.yaml` và `learn/consistent-hashing.yaml`. Làm rõ mốc ACK/apply,
read-your-writes, follower lag, fencing, hot-key salting, fan-out/merge, quy trình
reshard, kỳ vọng remap khi thêm token và giới hạn của virtual node. Không đổi stem
hay ID câu hỏi. Cần chạy lại validate, fixture, render và đối chiếu nguồn sau khi
có runtime; batch này chưa được nghiệm thu.

`practice/check_partition_mapping.py` dùng tập điểm xác định và SHA-256 ổn định.
Không gọi Redis/Cassandra hoặc tạo dữ liệu trên một cluster.

| Trường hợp | Kết quả | Điều kết quả chứng minh |
|---|---|---|
| Mod 3→4 trên đủ 12 residue của chu kỳ | 9/12 = 75% đổi node | Định lượng mô hình nhãn 0…N−1 giữ nguyên |
| Mod 4→5 trên 20 residue | 16/20 = 80% | Khác với chuyển riêng 1/5 key sang node mới |
| Mod 2→4 trên 4 residue | 2/4 = 50% | Không phải mọi đổi N đều làm đa số key đổi chủ |
| Vòng 1.024 điểm, A=0/B=256/C=512/D=768, thêm E=128 | 128 key `(0,128]` từ B sang E, các key khác giữ nguyên | Locality/monotonicity; không khẳng định tỷ lệ luôn đúng 1/5 |
| Bỏ C khỏi vòng trên | 256 key cũ của C chuyển về D, phần khác giữ nguyên | Thay đổi ownership một-token, không kiểm recovery dữ liệu |
| Vòng lệch A=100/B=200/C=300, thêm D=900 | 600/1.024 = 58,59375% key đổi chủ | Có vòng mà thêm một node đổi chủ hơn nửa key |
| 20.000 key, 4 máy, 1 so với 64 vnode | max/mean từ 1,2518 xuống 1,0614 | Có cải thiện trên đúng fixture này; không phải guarantee cho mọi hash/workload |
| Thêm 80.000 request cùng một key | Tất cả request đó vẫn cùng một owner | Nhiều vnode không chia một hot key thành nhiều owner |
| Token A10/A20/A30/B40/C50, RF=3 | Lấy ba token cho A/A/A; bỏ trùng host cho A/B/C | Token khác nhau không đồng nghĩa ba máy chịu lỗi độc lập |
| Đổi map A/B/C/D→thêm E trên dictionary lưu theo owner cũ | 128 lookup thiếu value trước copy; sau copy đủ mọi key | Mapping đơn thuần không phải migration; chưa kiểm write đồng thời hoặc rollback |

Kỳ vọng K/(N+1) dùng giả định node/token có tính đối xứng, hash/key phù hợp và N
đếm trước khi thêm. Không lấy một vòng bố trí cố định để suy kỳ vọng này. Fixture
không benchmark cân bằng tải hoặc đo hit rate của cache thật.

## Chín check và chín câu ngân hàng

| Mục | Review |
|---|---|
| Replication check 1 | Giữ đáp án scale đọc/chịu lỗi trong mô hình full single-leader replica; không hứa throughput tuyến tính |
| Replication check 2 | Follower lag là nguyên nhân hợp lý trong lựa chọn; nêu điều kiện đọc primary hoặc barrier khi nói bảo đảm |
| Replication check 3 | Async có cửa sổ mất ghi đã ACK, nhưng “rủi ro lớn nhất” cần fault model. Không có replication không phải một chế độ failover tới follower |
| Sharding check 1 | Giữ hướng dung lượng/ghi, thêm điều kiện phân bố và bottleneck không nằm ở shared coordinator |
| Sharding check 2 | Giữ cho insert timestamp tăng dần; không suy mọi late event vào khoảng cuối |
| Sharding check 3 | Giữ đáp án “đa số” cho mod 4→5 trong mô hình hash đều; có thể minh họa 80% |
| Hash check 1 | N đang mơ hồ trước/sau thêm; đề cho N node trước thêm nên nên đổi option thành kỳ vọng K/(N+1) cùng giả định |
| Hash check 2 | Vnode là hướng giảm lệch, không bảo đảm chia đều request hoặc key nóng |
| Hash check 3 | Giữ quy tắc successor, bổ sung metadata/token giống nhau mới tính cùng kết quả |
| Data Q9 | Đáp án single leader hợp lý. Không hứa chuyển multi-leader tự tăng write throughput; conflict/coordination vẫn cần xét |
| Data Q10 | Ghim leader thời gian ngắn chỉ giảm khả năng stale nếu lag có bound; đề sửa option/why cụ thể để giữ stem/ID |
| Data Q11 | Giữ rủi ro phân kỳ/fencing, không khẳng định log cũ sẽ tự merge |
| Data Q12 | Giữ hot shard tháng hiện tại với event tương ứng; điều kiện late event/backfill nên ở explanation |
| Data Q13 | Giữ hướng chia workload key nóng, thêm ranh giới salting không tự bảo toàn atomic update |
| Data Q14 | Phương án đúng hợp lý; why đang đồng nhất mọi JOIN với broadcast tất cả shard. Có thể targeted lookup khi biết customer_id |
| Data Q15 | Đổi mod dễ gây miss nếu không migrate/prewarm; stem chưa nêu cache state, không hứa hit rate luôn giảm bất kể triển khai |
| Data Q16 | Vnode giảm tập trung vào một successor trong thiết kế thích hợp; bổ sung capacity và replica placement |
| Data Q17 | “Một phần nhỏ” không là invariant. Thay bằng tính chỉ các key có owner mới bị remap và yêu cầu cùng token/membership configuration |

Đề thay cụ thể cho Q10/Q14/Q15/Q17 ở
[replication-question-proposals.md](replication-question-proposals.md); đều giữ
stem/ID và chưa áp dụng. Q3/Q4/Q6 của lô trước vẫn giữ trạng thái chờ.

## Thẻ và trạng thái

Các thẻ cùng tag đã đọc được gắn hash trong receipt: giữ mọi front/ID. Cần đồng
bộ các điều kiện trên vào back của Leader-follower, Read-your-writes, Sync/async,
Semi-synchronous, Hash sharding, Scatter-gather, Mod N, Consistent hashing và
Vnode. Những thẻ còn lại giữ ý chính nhưng bổ sung giới hạn như bảng review;
chưa sửa back/example/tags và chưa quyết định xóa thẻ trùng.

Bằng chứng: `practice/runtime-evidence/partition-mapping-check.json` và
`replication-contract-check.json`. Ledger tích lũy **14/30 learn, 110/233 step**
đã review/ghi phát hiện, chưa nghiệm thu. Không seed/deploy lô review này.

`npm run validate` và `npm run content:check` đều exit 0. Receipt
`practice/runtime-evidence/partition-review-validation.json` lưu return code thực
và hash hai log. Kiểm kê lại vẫn có 211 thẻ/106 câu, bốn nhóm front trùng chưa xử
lý; validate đạt không đồng nghĩa đã hết trùng ý hoặc nghiệm thu toàn track.
