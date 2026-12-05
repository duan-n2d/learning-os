# Review 24 đề xuất bổ sung kernel

Chỉ xét nháp batch 10 và các câu gần ý trong bản mô phỏng 350 câu, chưa thay câu nguồn. Các nháp trước giữ báo cáo lịch sử riêng. So sánh từ vựng chỉ dùng tìm ứng viên để đọc, không là chứng nhận không trùng ý toàn track.

|Target|Kết quả phải suy ra|Phân biệt với câu gần ý|
|---|---|---|
|A17|Phân loại provenance bốn message từ transport|A35 kiểm bằng chứng consent, không phân loại nguồn chỉ dẫn|
|A22|Tính tập call khớp principal/action/resource|A43 kiểm repair giữ ý định đã duyệt dù capability rộng hơn|
|A26|Phân biệt commit nhìn thấy ở process mới và transaction bị rollback|SQL34 kiểm thời điểm snapshot của reader còn sống; không kiểm độ bền sau restart|
|A43|Tìm vị trí đầu tiên repair đổi resource|A22 tính tập capability, không có trace repair hoặc invariant ý định|
|A49|Tính ngân sách giữ chỗ sau cạnh tranh, chốt phí và timeout chưa rõ phí|O20 tính điểm hòa vốn cache; không có reservation đồng thời|
|O11|Tính operation set delete/update/insert/no-op giữa hai snapshot|R26 kiểm tombstone và event đến sai thứ tự; G26 kiểm lan stale nhiều hop|
|O13|Tính bitmap cache hit qua principal/policy/source revision|Đã sửa nháp nhận diện rò cache vì trùng Safety33; bản mới có trace năm lượt và contract key cụ thể|
|O17|Dừng tại hash-mismatch trước khi tính metric từ payload sửa|Đã sửa nháp thiếu outputs vì quá gần O50 thiếu dataset/rubric; bản mới đủ file/ID nhưng vi phạm manifest|
|O23|Tách hai mẫu số paired judge theo correctness và độ dài|O3 kiểm position bias; O29 agreement; không dùng chung oracle|
|O28|Chọn bundle qua ma trận schema/dimension/policy/delete sequence|Không chỉ chọn rollback bản cũ; O45 kiểm cache còn release hỏng sau rollback|
|O36|Dedup case rồi tính tỷ lệ family all-pass|O41 bổ sung negative case để bắt mutant; O44 tính accuracy/coverage/abstention|
|O39|Chọn schema log allowlist giá trị và correlation ID do server cấp|Không chỉ che PII bằng regex hoặc khuyên ghi trace đầy đủ|
|O41|Chọn input phân biệt policy chuẩn với mutant luôn true|Khác O36 tổng hợp metric và câu chỉ kiểm JSON/schema|
|O42|Giới hạn tuyên bố tái lập khi alias model không pin revision|O17 kiểm hash payload, không suy ra immutable model revision từ code hash|
|O44|Tính ba metric có mẫu số khác nhau khi abstain|Không đổi tên cùng một accuracy; đúng trên answered set khác task success cả tập|
|G7|Dedup billable attempt, tránh cộng roll-up và giữ phí chưa biết|A49 quyết định admission bằng reservation; G7 đối soát trace/ledger sau dispatch|
|G8|Tính tập node đích theo type, chiều và giới hạn hop|G14 tính multiplicity/DISTINCT trên query cố định hai hop|
|G16|Tính boolean ba giá trị và hàng qua WHERE với null|SQL31 kiểm affinity identity mã; không cùng oracle IN/null|
|G18|Chọn route theo nhiều constraint từng workload|Không chọn graph vì tên công nghệ; số liệu giả, không benchmark sản phẩm|
|G20|Rewire cả đầu nguồn/đích theo provenance từng cạnh|Không chỉ nhận diện entity đồng danh hoặc chọn một ID chuẩn|
|G23|Kiểm lineage bắc cầu đầy đủ trước gate quyền|Safety12 giao tập phép đã đầy đủ; G23 còn phân biệt missing manifest với nguồn gốc|
|G25|Đếm event sau MERGE/constraint/rollback thực tế|Không chỉ nói MERGE idempotent; không tuyên bố exactly-once với side effect ngoài DB|
|G26|Tính closure stale chỉ qua data dependency|O11 là diff một snapshot; audit-reference không lan stale theo contract bài|
|G29|Tính precision/recall tuple cạnh gồm hướng và thời gian sau dedup|SQL35 dùng bag semantics, giữ multiplicity hàng; ở đây metric set cạnh và exact interval|

Đã đọc các ứng viên gần ý và sửa hai nháp O13/O17 trước khi xin duyệt ID. Đây là review phạm vi 24 nháp; việc nghiệm thu không trùng toàn track còn cần hợp nhất với hồ sơ 85 nháp và kiểm ngân hàng sau khi được duyệt áp dụng.
