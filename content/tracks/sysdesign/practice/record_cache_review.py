"""Record three additional reviews with explicit limits on the cache/browser experiments."""
from pathlib import Path
import hashlib,json,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    race=read('cache-invalidation-race-check.json');browser=read('browser-cache-header-check.json')
    assert race['passed'] and browser['passed'] and race['stale_refill_observed']
    assert browser['explicit_conditional_get_verified'] and browser['automatic_no_cache_304_observed'] is False
    for proof in [race,browser]:
        assert all(hashlib.sha256((R/name).read_bytes()).hexdigest()==sha for name,sha in proof['source_sha256'].items())
        assert proof['source_edits']==proof['ids_changed']==proof['project_database_writes']==0
    lines=['# System Design — review stateless, caching và CDN','',
           'Ngày 2026-12-04. Đã đọc toàn bộ stateless (8 step/3 check), caching (9/4), cdn (8/3) và các câu liên quan trong scaling. Chỉ ghi phát hiện và kiểm bằng ví dụ reviewer; chưa sửa kiến thức, check, stem hoặc ID khi blueprint còn chờ duyệt.','',
           '## Stateless và session','',
           '| Chỗ đang dạy | Review và phần cần làm rõ |','|---|---|',
           '| State cục bộ không scale ngang được | Đúng là round robin làm request cần session rơi vào máy không có session. Nhưng không suy mọi hệ có state cục bộ đều không scale được; affinity/ownership có thể là thiết kế có điều kiện |',
           '| Sticky session là giải pháp tạm | Cần trình bày độ lệch tải, mất state và chuyển node. Không gọi mọi affinity là sai; phải đánh giá vòng đời và mục tiêu chịu lỗi của ứng dụng |',
           '| Session store cho thêm/bớt app server tùy ý | Còn phụ thuộc capacity/quyền truy cập/schema session, upload và các state khác của app. Redis/Memcached cũng có chính sách hết hạn/eviction và failure mode cần chọn rõ |',
           '| Xóa session key là thu hồi ngay | Cần mọi request mới xác minh từ nguồn đã cập nhật; local auth cache, replica trễ và request đang xử lý làm lời hứa không điều kiện quá rộng. Chưa chạy hệ xác thực thật trong đợt này |',
           '| JWT payload chỉ mã hóa base64 | Dùng thuật ngữ biểu diễn base64url cho JWS, khác mã hóa bảo mật. Body cần giới hạn dạng JWS; phần why đã nhắc JWE nên phải thống nhất |',
           '| Refresh token lưu server giải quyết thu hồi | Chặn refresh không tự bảo đảm mọi resource server đang xác minh access token offline sẽ biết ngay. Nêu lifetime, cách truyền trạng thái thu hồi và phạm vi của cơ chế |',
           '| Stateless là server không nhớ gì | Nên nói request không phụ thuộc session/state độc quyền của một app instance. Connection pool, cấu hình và cache tạm không tự biến mọi app thành stateful; state nghiệp vụ vẫn tồn tại ở nơi khác |','',
           'Đối chiếu [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html#section-3): JWT có JWS hoặc JWE, nên không đồng nhất mọi JWT với payload đọc được. [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html) mô tả thu hồi và các token liên quan tùy triển khai; không suy rằng chỉ xóa refresh token là bảo đảm thu hồi access token tức thì ở mọi nơi.','',
           '## Caching','',
           '| Chỗ đang dạy | Review và phần cần làm rõ |','|---|---|',
           '| Cache hỏng thì app chỉ chậm hơn | Phụ thuộc app có xử lý lỗi/timeout và DB còn đủ tải. Cache outage có thể làm app lỗi hoặc DB quá tải, không phải bảo đảm graceful degradation |',
           '| Hit ratio 95% thì DB nhận khoảng 5% lần đọc | Phép nhẩm hợp khi xét đúng tập đọc và không thêm truy vấn khác. Tách writes, refresh/revalidate, fan-out query và miss đồng thời |',
           '| Write-through đồng thao tác nên cache luôn mới | Ghi hai hệ độc lập không tự là một transaction nguyên tử; cần định nghĩa thứ tự, lỗi giữa hai lần ghi và các đường đọc/ghi khác. Chưa có test write-through thật ở đây |',
           '| Ghi DB rồi xóa key để lượt đọc sau có bản mới | Là mẫu thường dùng nhưng chưa đủ bảo đảm dưới concurrency: reader cũ có thể nạp lại giá trị cũ sau invalidation. Đã tái hiện bằng SQL/thread bên dưới |',
           '| TTL giới hạn tuổi dữ liệu cũ | TTL của entry không tự bảo đảm độ mới so với mọi cập nhật nghiệp vụ. Reader nạp snapshot cũ sau invalidation vẫn tạo entry còn TTL. Phân biệt hết freshness với thời điểm xóa vật lý |',
           '| RAM đầy thì cache phải loại key; LRU mặc định hợp lý | Cần phân biệt lựa chọn gợi ý với cấu hình thật. Redis có cả noeviction, có thể từ chối ghi mới; chọn theo workload và nhu cầu dữ liệu, không gán một policy cho mọi hệ |',
           '| Jitter và một request nạp lại xử lý stampede | Jitter trải thời điểm giữa nhiều key; một key cực nóng vẫn cần cơ chế coalescing. Khóa trong một process chưa gom được mọi app instance; cần nêu phạm vi |',
           '| Write-back có thể mất dữ liệu chưa flush | Giữ cảnh báo rủi ro này, đồng thời nêu boundary ack/durable log/replication nếu có. Chưa kiểm một hệ write-back để kết luận mọi cấu hình đều mất dữ liệu khi process cache chết |','',
           '[Redis eviction](https://redis.io/docs/latest/develop/reference/eviction/) xác nhận có nhiều chính sách và noeviction có thể từ chối lệnh ghi mới. Bài cần dạy chọn/kiểm cấu hình, không biến LRU thành mặc định sản phẩm được bảo đảm.','',
           '## Race cache-aside đã chạy','',
           '`practice/check_cache_invalidation_race.py` dùng SQLite in-memory riêng, hai thread và dictionary cache. Event đồng bộ buộc lịch sau, không chờ ngẫu nhiên để hy vọng gặp lỗi:','',
           '1. Reader đọc DB được value=old/version=1, rồi tạm dừng trước khi nạp cache.',
           '2. Writer cập nhật SQL thành new/version=2, commit và xóa cache key.',
           '3. Reader tiếp tục nạp snapshot old/version=1 vào cache, gắn TTL 60 giây.',
           '4. Đối chiếu thấy cache=old, DB=new, TTL cache vẫn dương.','',
           'Đây là một phản ví dụ thực thi được với mẫu protocol đơn giản. Không phải Redis thật, không kiểm replica hoặc bảo đảm consistency phân tán. SQLite fixture có CREATE/INSERT/UPDATE trong bộ nhớ và đóng sau chạy; D1/database dự án không bị ghi. Chưa triển khai một protocol sửa race nên không tuyên bố đã giải quyết consistency chỉ bằng thêm một lock.','',
           '## CDN và HTTP cache','',
           '| Chỗ đang dạy | Review và phần cần làm rõ |','|---|---|',
           '| Edge gần nhất và lần đầu luôn miss | Nêu routing theo mạng/chính sách, không hứa PoP gần nhất về địa lý. Edge/shield có thể đã được làm nóng bởi người khác |',
           '| Shield khiến origin chỉ trả một lần mỗi file | Nên mô tả giảm/gom miss theo cache key và thời điểm, không thành một lần trong toàn bộ vòng đời object. TTL, eviction, lỗi và biến thể ảnh hưởng số lần gọi |',
           '| Cache hit là origin không bao giờ thấy | Giới hạn vào fresh hit không revalidate/background refresh. Không áp câu này cho mọi loại hit/refresh mà sản phẩm có thể báo |',
           '| private hoặc no-store cho trang cá nhân | Hai chỉ thị khác nhau: private vẫn có thể lưu ở cache riêng của trình duyệt. Không đồng nghĩa cấm mọi lưu trữ |',
           '| File hash làm bản cũ tự biến mất | URL mới tạo một key khác; URL cũ vẫn có thể được cache/được tham chiếu. Cần chính sách giữ asset cũ và HTML cập nhật đúng, không coi đổi URL là purge tất cả bản cũ |','',
           '[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2) phân biệt private, no-store, no-cache và s-maxage. No-cache yêu cầu xác thực trước khi tái dùng; cache có thể chọn không lưu. S-maxage áp cho shared cache. Đây là điều kiện giao thức, khác với tuyên bố đã kiểm một CDN.','',
           '[CloudFront Origin Shield](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-shield.html) mô tả giảm/gom request đồng thời, có thể xuống còn một request cho object trong tình huống phù hợp; không phải lời hứa origin chỉ được gọi một lần vĩnh viễn. Chưa chạy CloudFront hoặc CDN nhà cung cấp thật trong đợt này.','',
           '## Browser cache đã kiểm thật','',
           '`practice/check_browser_cache_headers.py` chạy Chrome '+browser['browser']+' và origin HTTP loopback. Không dùng route interception vì nó làm sai mục tiêu quan sát cache thật.','',
           '| Tình huống | Quan sát | Phạm vi được chứng minh |','|---|---|---|',
           '| private, max-age=600 | Hai fetch cùng URL trả private-v1 dù origin đã đổi v2; origin chỉ nhận một request | Browser riêng có lưu và tái dùng; chưa kiểm shared cache |',
           '| no-store | Hai fetch lần lượt nhận store-v1/store-v2, origin nhận hai request, không có If-None-Match | Chạy này không tái dùng bản cũ |',
           '| no-cache | Ba fetch đều tới origin trả 200, không tự gửi If-None-Match; lần thứ ba nhận dữ liệu mới | Có liên hệ origin; chưa chứng minh browser lưu rồi tự revalidate bằng 304 |',
           '| Conditional GET chủ động | Fetch riêng gửi If-None-Match đúng phiên bản, origin trả 304 | Kiểm conditional HTTP; không gọi đó là cache hit/revalidation tự động của browser |',
           '| Hai URL hash asset | Đọc old, new rồi old vẫn được old; old URL chỉ tới origin một lần | URL mới không tự xóa entry URL cũ khỏi browser |','',
           'Có 11 fetch của browser, 9 request dữ liệu tới origin; không tính HTML harness/favicon vào số này. Origin server/thread và browser đều đóng. Lần kỳ vọng no-cache tự tạo chuỗi 200/304/200 ban đầu không đạt; quan sát được giữ ở browser-cache-header-no-automatic-validation.json. Không sửa kết quả thành 304 giả hoặc dùng phản hồi mock để đạt.','',
           '## Bằng chứng và trạng thái','',
           '- `practice/runtime-evidence/cache-invalidation-race-check.json`: thứ tự thật của thread/SQL và stale refill.',
           '- `practice/runtime-evidence/browser-cache-header-check.json`: body từng fetch, request/ETag/status ở origin và giới hạn.',
           '- Ba learn và toàn bộ ngân hàng/deck không đổi trong lô này. Không seed/deploy.',
           '- Chưa kiểm auth/JWT hoàn chỉnh, Redis/Memcached thật, CDN/shared cache, hoặc benchmark tải. Không nghiệm thu một bậc chỉ từ hai fixture.','']
    (R/'cache-review-findings.md').write_text('\n'.join(lines),encoding='utf-8')
    batches=[('foundation-review-findings.md',['request-lifecycle','latency-throughput']),
             ('scaling-review-findings.md',['napkin-math','vertical-horizontal','load-balancing']),
             ('cache-review-findings.md',['stateless','caching','cdn'])]
    rows=[]
    for report,slugs in batches:
        assert (R/report).is_file()
        for slug in slugs:
            path=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(path.read_text(encoding='utf-8'))
            rows.append(dict(slug=slug,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),steps=len(doc['steps']),checks=len(doc['check']),
                             review_report=report,findings_recorded=True,technical_corrections_applied=False,accepted_complete=False))
    assert len(rows)==8 and len({row['slug'] for row in rows})==8 and sum(row['steps'] for row in rows)==64
    ledger=dict(scope='Eight current learn lessons read in full with pending findings;not full track or stage acceptance',rows=rows,
                reviewed_lessons=8,reviewed_steps=64,total_learn=30,total_steps=233,full_track_complete=False,seeded=False,deployed=False)
    (E/'technical-lecture-review-ledger.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['cache_review']=dict(lessons=3,steps=25,checks=10,source_changed=False,ids_changed=0,
        sqlite_dictionary_race_verified=True,actual_browser_http_cache_probed=True,automatic_no_cache_304_observed=False,
        vendor_cdn_verified=False,redis_memcached_verified=False,authentication_security_verified=False,technical_corrections_applied=False)
    status['technical_review_lessons_with_pending_findings']=8;status['technical_review_steps_with_pending_findings']=64
    status['technical_review_ledger']='practice/runtime-evidence/technical-lecture-review-ledger.json'
    status['full_track_review_complete']=False
    p.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    progress=R/'review-progress.md';text=progress.read_text(encoding='utf-8');marker='## 2026-12-04 — review stateless/caching/CDN'
    if marker not in text:
        heading,rest=text.split('\n',1)
        latest='\n\n'+marker+'\n\nĐã đọc thêm ba bài/25 step/10 check. Tái hiện stale refill sau invalidation bằng SQLite/thread; kiểm private/no-store/no-cache và URL hash bằng Chrome với HTTP origin cục bộ. No-cache trong lần chạy này trả 200 từ origin, không tự tạo 304; conditional GET được kiểm riêng. [Báo cáo chi tiết và giới hạn](cache-review-findings.md).\n\nTổng **8/30 learn, 64/233 step** có review kỹ thuật và phát hiện còn chờ sửa, không phải tám bài đã nghiệm thu. Nguồn/ID không đổi trong lô này; blueprint và quyết định xử lý trùng vẫn chờ duyệt. Không seed/deploy.\n'
        progress.write_text(heading+latest+rest,encoding='utf-8')
    print('Recorded eight reviewed-with-findings lessons/64steps;no new acceptance or source edits.')

if __name__=='__main__':main()
