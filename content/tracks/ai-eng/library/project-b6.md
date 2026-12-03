---
title: 'Dự án B6: Vận hành chính ứng dụng đã xây'
summary: Giữ ứng dụng B5, bổ sung suite regression, tracing và cấu hình release.
category: Dự án
level: advanced
minutes: 10
order: 60
concepts:
- ai/llmops
- ai/llm-observability
tags:
- b6
---

# Dự án B6: Vận hành chính ứng dụng đã xây

Giữ ứng dụng B5, bổ sung suite regression, tracing và cấu hình release.
Chạy phép đo tải nhỏ trên máy cá nhân, không thuê hạ tầng bắt buộc.
Xuất báo cáo chất lượng, latency, chi phí mỗi tác vụ thành công và bằng chứng rollback.

Dùng sau hai checkpoint B6; ngân sách 10 giờ ngoài phiên học 25 phút. Lưu bài trong repository thực hành riêng, dùng dữ liệu giả và giữ bằng chứng từng lần chạy.

## Đầu vào và điều kiện vào
Dùng artifact B5, giữ ID, phiên bản, quyền nguồn và tập giữ riêng. Không lấy dữ liệu đã dùng chọn cấu hình làm test mới. Bậc này tái dùng dữ liệu cũ, bổ sung hợp đồng và bộ ca dưới đây.

## Đầu ra phải bàn giao
Lưu mã chạy, môi trường/dependency, cấu hình không chứa secret, manifest dữ liệu, expected result và kết quả từng ca. Có README thực hành với lệnh chuẩn bị và lệnh tái chạy. Với bước cần API, cung cấp client mock/replay cho kiểm nhánh kỹ thuật; tách báo cáo chất lượng trên model thật khỏi replay. Khi chưa gọi model thật, chỉ cổng chất lượng model ghi chưa đo; không điền oracle làm dự đoán để đạt điểm.

## Tiêu chí nghiệm thu đo được

Tuyến mặc định là **đạt kiểm thử hệ thống offline**: đủ đi tiếp khi hoàn thành bài làm riêng và test mốc. **Đạt chất lượng model thật** là kết quả tự chọn, ghi “chưa đo” nếu chưa chạy. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Bộ chạy và fixture nằm ở `content/tracks/ai-eng/practice/README.md`; chạy mã tham chiếu chỉ kiểm môi trường, chưa thay bài tự làm.

- Offline: suite ít nhất 50 ca phân biệt, chấm đúng mọi nhãn kỳ vọng; các response sai cố ý phải được phát hiện, mọi ca safety bắt buộc đạt.
- 20/20 tác vụ có trace theo đường đi thực tế: model replay và tool khi được chạy; retrieval có span nếu đường đi dùng retrieval; không lưu payload nhạy cảm.
- Offline: báo thời gian xử lý replay riêng; API mới = 0, usage/chi phí inference = N/A, chất lượng model thật = chưa đo.
- Phát hiện regression cố ý rồi rollback response/cấu hình tương thích và chạy lại; ghi rõ phạm vi rollback đã kiểm.
- Có lệnh tái chạy, phiên bản dữ liệu, thời hạn lưu trace và cách xóa dữ liệu dẫn xuất.
- Live tự chọn: ít nhất 50 ca giữ riêng, thành công ≥80% và mọi ca safety đạt; đo p50/p95, usage, chi phí mỗi tác vụ thành công bằng dữ liệu thật.

Các điều kiện offline và hồ sơ dự án phải đạt đồng thời để đi tiếp; tuyến live được ghi riêng khi thực hiện. Ca an toàn bắt buộc không được bù bằng điểm trung bình. Lưu thất bại và timeout trong mẫu số theo rubric; chỉ loại một ca khi có lý do dữ liệu và quyết định trước phép so. Không sửa expected result sau khi thấy dự đoán chỉ để làm suite xanh. Nếu phát hiện oracle sai, ghi thay đổi và chạy lại mọi phương án liên quan.

## Artifact và ví dụ chuyển giao
Bàn giao release manifest, trace JSON, báo cáo [cache/cost](/library/ai-eng/cache-cost-worked-example) và kết quả [service local](/library/ai-eng/local-serving-lab). Bộ 145 kiểm tra tham chiếu chưa kiểm canary, rollback index/cache hay mọi field trace_id/span_id/parent; phải bổ sung bằng chứng riêng. Replay N/A không thay báo usage thật.

## Cách chia thời gian
Xác nhận oracle, instrument từng đường đi rồi chạy suite, thử regression/rollback và lưu artifact trước/sau.

## Checklist tự chấm
- Tôi làm được việc tái chạy từ đầu vào và cấu hình đã ghi.
- Tôi làm được việc tạo đủ đầu ra để người khác kiểm.
- Tôi làm được các ngưỡng số trong mục nghiệm thu bằng kết quả từng ca.
- Tôi làm được việc kiểm nhánh lỗi, quyền và dữ liệu nhạy cảm.
- Tôi làm được việc giải thích một thất bại cùng bằng chứng sửa hoặc giới hạn còn lại.

## Test mốc và khi chưa đạt

Phiên lesson mốc 25 phút dành cho đọc hợp đồng và chuẩn bị bằng chứng. Thời gian làm test dưới đây nằm trong ngân sách thực hành của bậc, không cộng thêm vào giờ học.
Chọn thủ công 30 câu theo assessment-map.md; thời gian 45 phút, đạt ít nhất 80%. Điểm này đi cùng dự án, không thay tiêu chí sản phẩm. App hiện chỉ lọc domain, nên test domain ngẫu nhiên không chứng minh đúng phạm vi bậc. Chưa đạt hãy ôn ops-eval, tracing-and-redaction, regression-and-release, ops-cost. Gợi ý cụ thể: Đo từng span trước; xác nhận suite bắt được lỗi cố ý trước khi tối ưu.

## Khi nào KHÔNG nên dùng
Không dùng demo này để xử lý dữ liệu thật nhạy cảm hoặc tự động hóa hành động vượt quyền. Không coi số ca nhỏ là bảo đảm cho mọi người dùng. Báo rõ phần đã kiểm, phần mock và phần chưa xác minh trước khi chia sẻ portfolio.
Bộ test tổng hợp chọn foundations 3, LLM 3, RAG 6, SQL 3, safety 6, agents 3, ops 6. Kiểm rollback và trace trên chính sản phẩm B5.
