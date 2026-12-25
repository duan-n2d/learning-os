# Kết quả first pass 324 thẻ hiện hành

Đã đọc, review và sửa từng thẻ của 10 deck qua bảy lô, có ví dụ đích kèm dịch Việt.
Đây là hoàn tất **lượt review từng thẻ**, không phải nghiệm thu toàn track hoặc giải quyết
toàn bộ trùng ý/migration. Các thẻ dùng lại kiến thức B3 được review ở lô B3 theo deck thực tế,
không di chuyển thẻ chỉ để khớp tên bậc.

| Lô | Số thẻ | Lượt render / mặt | Báo cáo |
|---|---:|---:|---|
| B1 | 50 | 150 / 300 | [B1](b1-card-review.md) |
| B2 | 30 | 90 / 180 | [B2](b2-card-review.md) |
| B3 | 79 | 237 / 474 | [B3](b3-card-review.md) |
| B4 | 50 | 150 / 300 | [B4](b4-card-review.md) |
| B5 | 46 | 138 / 276 | [B5](b5-card-review.md) |
| B6 | 44 | 132 / 264 | [B6](b6-card-review.md) |
| Graph tùy chọn | 25 | 75 / 150 | [Graph](optional-card-review.md) |
| Tổng | **324** | **972 / 1.944** | 30 lượt danh sách deck |

## Bằng chứng cho phạm vi hoàn tất

`python content/tracks/ai-eng/practice/check_card_first_pass.py`
tạo [audit first pass](practice/runtime-evidence/card-first-pass-audit.json):

- 324 identity hiện hành được review đúng một lần, không bỏ sót/đếm lại giữa lô;
  mỗi identity có đúng ba lượt desktop/mobile/dark khớp front/back/example, không overflow ngang.
- Kiểm hash source 88 file, report, config, native receipt/helper, check/UI logs, final bindings,
  screenshot và manifest/audit bất biến từng phase. B1 dùng format final binding cũ không có tên
  file immutable, nhưng hai file phục hồi vẫn phải khớp chính xác hash gốc; không bỏ kiểm hay
  viết lại receipt cũ để phù hợp format mới.
- Giữ 324 ID thẻ và 350 ID câu của curriculum trước các lô card-review;
  các field ngoài back/example giữ nguyên. Đây **không chứng minh** ID curriculum mới đã khớp
  corpus production gốc trước 23 trường hợp migration; việc đó vẫn mở.
- Runner mỗi lô chạy validate và content:check exit 0, lưu log/hash.
  Thực hành gồm Python/HTTP/SQLite, PostgreSQL/pgvector, Neo4j, MCP hai transport,
  OpenTelemetry SDK và RDFLib/SPARQL theo phạm vi ở từng báo cáo.
  Những ca toán/latency/giá/nhãn judge giả không được gọi là benchmark model/provider.

## Phần còn lại để nghiệm thu

| Việc | Trạng thái và bằng chứng |
|---|---|
| 23 trường hợp migration thẻ gốc | Chưa giải quyết; [map](card-migration-map.md). Cần đối chiếu từng nội dung và quyết định giữ ID/nội dung/SRS, không tự seed để hợp thức hóa. |
| Trùng ý | Chưa nghiệm thu. B3 ghi 2 nhóm, B6 ghi 3 nhóm; có Recall@k lặp mục tiêu rõ. Đây là các nhóm đã chỉ ra, chưa phải audit toàn bộ cặp trong track. |
| Front | B3 có 2 đề xuất, graph tùy chọn thêm 1; chưa đổi ID hoặc áp phê duyệt. |
| Stem câu hỏi | First pass 350 câu đã có, còn 4 đề xuất stem được ghi riêng: LLM Q8, agents Q4/Q13, LLMOps Q13. Chưa tự áp. |
| UI | [Chat bubble](card-render-ui-notes.md) còn che một phần preview ôn ở một số vị trí cuộn mobile; kiểm overflow/text không thay kiểm mọi vị trí điều khiển. |
| Phạm vi thực hành | Chưa có live model/embedding/strict decoding/OAuth hoặc GraphRAG extraction/Leiden/report benchmark; từng receipt nêu giới hạn. |
| Metadata curriculum | Deck agent còn description nhắc graph; việc sửa metadata/acceptance cần đối chiếu path sau audit, không đổi ID/deck âm thầm. |

Các receipt lịch sử chưa seed/deploy mô tả đúng lô tại thời điểm đó. Bản phát hành riêng
50 sửa thẻ LLM/RAG ở commit `3297399` đã deploy, nhưng curriculum 324 thẻ hiện hành chưa được
nạp toàn bộ. Không stage, seed hoặc deploy các lô review mới trong lượt tổng hợp này.
