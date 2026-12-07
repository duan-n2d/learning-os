"""Publish reviewer findings from source-matched arithmetic and real loopback HTTP evidence."""
from pathlib import Path
import hashlib,json,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    sizing=read('scaling-assumption-check.json');http=read('health-detection-http-check.json')
    assert sizing['passed'] and http['passed']
    for proof in [sizing,http]:
        assert all(hashlib.sha256((R/name).read_bytes()).hexdigest()==sha for name,sha in proof['source_sha256'].items())
        assert proof['source_edits']==proof['ids_changed']==proof['real_database_writes']==0
    docs=[yaml.safe_load((R/'learn'/(slug+'.yaml')).read_text(encoding='utf-8'))
          for slug in ['napkin-math','vertical-horizontal','load-balancing']]
    assert sum(len(d['steps']) for d in docs)==23 and sum(len(d['check']) for d in docs)==7
    lines=['# System Design — review sizing, scaling và load balancing','',
           'Ngày 2026-12-04. Đã đọc ba bài hiện có: napkin-math (7 step/2 check), vertical-horizontal (8/2), load-balancing (8/3), cùng các câu liên quan trong foundations/scaling. Chưa sửa các bài/câu này, chưa gán bậc đã hoàn tất. Các phát hiện cần đưa vào lô sửa sau khi blueprint được duyệt.','',
           '## Ước lượng nhanh','',
           '| Chỗ hiện có | Kết quả review | Việc cần sửa |','|---|---|---|',
           '| 200 triệu request/ngày ÷ 10^5 = 2.000 QPS | Phép chia đúng với mẫu số làm tròn. Dùng 86.400 giây cho 2.314,8148 QPS; kết quả làm tròn thấp hơn 13,6% | Ghi cả cách nhẩm lẫn giá trị chính xác và sai số. Không gọi 2.000 là giá trị chính xác |',
           '| Peak “thường 2–5 lần” và chọn 10.000 QPS | Chưa có dữ liệu workload trong bài để khẳng định một peak factor chung. Với giả thiết ×5 và mẫu số chính xác, peak là 11.574,0741 QPS | Ghi ×5 là giả thiết cần đo; tách headroom, peak, burst và trung bình |',
           '| 10 triệu bài ×1 KB/ngày; ảnh 200 KB | Đúng theo đơn vị thập phân: 10 GB text/ngày, 3,65 TB/năm, ba bản là 10,95 TB; ảnh là 2 TB/ngày | Khai báo KB/GB/TB thập phân, 365 ngày và các khoản chưa tính: index, metadata, version, compression. Không lẫn GB/GiB |',
           '| Latency RAM/SSD/mạng | Các tỷ lệ đúng theo số minh họa nhưng không phải số đo hệ đang thiết kế | Giữ nhãn bậc độ lớn, nêu loại thao tác/kích thước dữ liệu/đường mạng. Tránh “mọi thứ trong RAM nhanh hơn đĩa hàng nghìn lần” như mệnh đề không điều kiện |',
           '| 10.000 QPS làm DB quá tải nên cache gần như bắt buộc | QPS chưa nói query, working set, index, contention hoặc máy. Chưa có benchmark trong bài để suy giới hạn chung | Thêm quy trình đo query plan/CPU/IO và tải đại diện; cache là một lựa chọn có điều kiện cùng invalidation/staleness, không phải kết luận tự động từ một số QPS |','',
           '## Scale lên và scale ra','',
           '| Chỗ hiện có | Kết quả review | Việc cần sửa |','|---|---|---|',
           '| Máy đầu tiên “CPU hoặc RAM cạn trước” | Ví dụ bỏ qua IO, mạng, khóa hoặc phụ thuộc bên ngoài | Dạy nhận dạng bottleneck trước khi chọn tài nguyên để tăng |',
           '| Scale up “không đổi code” | Có thể phù hợp khi thiếu RAM/tài nguyên, nhưng thêm CPU không tự làm phần tuần tự chạy song song | Phân biệt nâng cấu hình với bảo đảm tăng throughput. Mô hình giả định 90% tuần tự, tăng tài nguyên phần song song ×4 chỉ nhanh khoảng 1,081 lần |',
           '| Scale out cần LB đứng trước | Đúng cho mẫu dịch vụ HTTP đang vẽ, không bao trùm worker chia việc từ queue hoặc client-side discovery | Ghi rõ phạm vi ví dụ, không dạy LB tập trung như điều kiện định nghĩa mọi scale out |',
           '| Một máy hỏng thì máy còn lại phục vụ | Cần còn đủ capacity, dependency hoạt động, membership nhận biết lỗi và state xử lý được | Dùng ví dụ giả định ba máy ×100 RPS chịu 250 RPS: mất một máy còn 200 RPS, thiếu 50 RPS. Đây là số giả định để chỉ giới hạn, không phải đo tải thật |',
           '| DB scale ngang “replication và sharding, cả hai...” | Hai kỹ thuật giải quyết phần tải khác nhau, không phải lúc nào bắt buộc đồng thời | Tách read scale/replica và partition/write scale; nêu trade-off và trường hợp không cần shard |','',
           '## Load balancing','',
           '| Chỗ hiện có | Kết quả review | Việc cần sửa |','|---|---|---|',
           '| L4 chỉ IP/port, L7 có thể terminate TLS | Phân biệt định tuyến theo HTTP hợp lý, nhưng không được suy chỉ L7 mới terminate TLS: AWS NLB có TLS listener | Tách tiêu chí định tuyến tầng ứng dụng khỏi nơi kết thúc TLS. Giữ ví dụ AWS kèm cấu hình listener cụ thể |',
           '| Least connections như số việc đang chạy | Đếm connection không luôn bằng số request/công việc, đặc biệt khi có keep-alive/multiplexing hoặc request khác chi phí | Nêu đây là heuristic, kiểm cách đếm của sản phẩm, tránh hứa least-connections luôn chọn máy ít việc nhất |',
           '| Hash cùng key “luôn” về cùng server | Membership hoặc tình trạng server thay đổi có thể làm remap; consistent hashing giảm số key bị chuyển, không loại mọi chuyển | Giới hạn theo cấu hình/membership ổn định và chính sách failover, phân biệt hash thường/consistent hash |',
           '| Backend fail check, “người dùng không thấy gì” | Mô hình HTTP thật bên dưới tái hiện lỗi trong cửa sổ trước health probe. Ngay khi phát hiện, capacity hoặc request đang chạy vẫn có thể bị ảnh hưởng | Bỏ lời bảo đảm tuyệt đối; giải thích interval/threshold, retry có điều kiện và draining. Chưa kiểm các cơ chế này trên vendor thật |',
           '| LB chỉ giúp khi server stateless | Stateless làm thay node dễ hơn; LB vẫn có thể phục vụ hệ có state nếu có affinity/ownership/state policy phù hợp | Không đồng nhất điều kiện để scale đơn giản với điều kiện để LB có ích. Nêu hạn chế sticky session khi node chết |','',
           'Nguồn đối chiếu sản phẩm: [AWS NLB listeners](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html) xác nhận TLS offload; [AWS ALB health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) mô tả chu kỳ/ngưỡng và trường hợp tất cả target unhealthy có thể fail open. Đây là hành vi sản phẩm cụ thể, không áp thành quy tắc của mọi LB.','',
           '[NGINX upstream](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) phân biệt least_conn, hash và consistent hash; thêm/bớt server có thể đổi mapping. Không suy một cấu hình mặc định hoặc tính năng của NGINX sang mọi nhà cung cấp.','',
           '## Mô hình HTTP đã chạy thực tế','',
           'Script `practice/check_health_detection_http.py` mở bốn HTTP server trên cổng tự cấp chỉ ở 127.0.0.1: ba backend A/B/C và một balancer round robin. Nó thực hiện request TCP/HTTP thật, không dùng HTTP mock. Backend B được điều khiển trả 503; health probe được kích hoạt theo từng pha để quan sát rõ cửa sổ phát hiện. Đây là mô hình reviewer tối giản, chưa phải chạy NGINX/AWS thật.','',
           '| Pha | Request client | Kết quả |','|---|---:|---|',
           '| Ba backend khỏe | 6 | A/B/C/A/B/C, tất cả 200 |',
           '| B trả lỗi, chưa tới health probe | 3 | Một 503, hai 200 |',
           '| Probe phát hiện và loại B | 6 | Chỉ A/C, tất cả 200 |',
           '| B khỏe lại, chưa probe lại | 4 | Chỉ A/C, tất cả 200 |',
           '| Probe xác nhận B rồi thêm lại | 6 | Có A/B/C, tất cả 200 |','',
           'Tổng 25 request client, 6 request probe trực tiếp và 25 request balancer gửi tiếp backend. Trường total_outer_http_requests=31 trong bằng chứng đếm client+probe, không gồm 25 upstream. Mọi server/thread đã đóng. Không gọi API ngoài hoặc ghi database. Không đo TLS, HTTP/2, sticky session, retry/draining hay khả năng chịu tải.','',
           'Bài học từ ví dụ là giới hạn của lời hứa không lỗi trong mọi thời điểm, không phải một bảo đảm chung rằng sau health check mọi hệ thống chắc hết lỗi.','',
           '## Bằng chứng và phần chưa áp dụng','',
           '- `practice/runtime-evidence/scaling-assumption-check.json`: số học chính xác, đơn vị/giả thiết và hash năm file nguồn.',
           '- `practice/runtime-evidence/health-detection-http-check.json`: từng response của mô hình HTTP, hai lượt probe và giới hạn kiểm chứng.',
           '- Ba learn và hai file ngân hàng giữ nguyên hash so với mốc kiểm kê; không đổi ID hoặc nhãn difficulty.','',
           'Đã kiểm một số câu liên quan khi đọc, chưa review toàn bộ 106 câu. Không lấy kết quả mô hình để đánh dấu một bậc hoặc toàn track hoàn tất. Blueprint và cách sửa bài vẫn chờ duyệt; không seed/deploy.','']
    (R/'scaling-review-findings.md').write_text('\n'.join(lines),encoding='utf-8')
    p=R/'lecture-review-validation.json';d=json.loads(p.read_text(encoding='utf-8'))
    d['scaling_review']=dict(lessons=3,steps=23,checks=7,source_changed=False,ids_changed=0,
                            arithmetic_fixture_passed=True,loopback_http_fixture_passed=True,
                            vendor_lb_verified=False,technical_corrections_applied=False,
                            evidence=['practice/runtime-evidence/scaling-assumption-check.json','practice/runtime-evidence/health-detection-http-check.json'])
    d['technical_review_lessons_with_pending_findings']=5
    d['technical_review_steps_with_pending_findings']=39
    d['full_track_review_complete']=False
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    progress=R/'review-progress.md';text=progress.read_text(encoding='utf-8');marker='## 2026-12-04 — review sizing/scaling/load balancing'
    if marker not in text:
        heading,rest=text.split('\n',1)
        latest='\n\n'+marker+'\n\nĐã đọc thêm ba bài/23 step/7 check, kiểm số học và chạy mô hình HTTP loopback gồm ba backend và một balancer. Có lỗi 503 trước health probe; sau khi loại backend lỗi, các request tiếp theo của mô hình đều 200. Đây là mô hình reviewer, không phải kiểm AWS/NGINX hoặc benchmark production. [Phát hiện và giới hạn đầy đủ](scaling-review-findings.md).\n\nTổng năm bài/39 step có review kỹ thuật ghi phát hiện, chưa sửa kiến thức hoặc nghiệm thu bậc. Nguồn ba bài và ngân hàng giữ nguyên; blueprint và các quyết định ID vẫn chờ duyệt.\n'
        progress.write_text(heading+latest+rest,encoding='utf-8')
    print('Recorded three additional source-matched reviews;real loopback HTTP witness;no curriculum or ID edits.')

if __name__=='__main__':main()
