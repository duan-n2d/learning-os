# Rà nghiệm thu AI Engineering — 07/12/2026

## Thẻ và lịch sử

- Chín cặp trùng ý trong `card-semantic-review-summary.md` được xử lý theo cùng chính sách retirement của 23 thẻ legacy: giữ thẻ canonical, gỡ bản dư khỏi YAML, đánh dấu bản dư `suspended=1` bằng migration 0021. Không xóa ID, `card_state`, `review_log` hoặc gộp FSRS.
- Ba thẻ được chuyển sang deck phù hợp và ghim ID cũ. Front về encoder được làm rõ thành `Query/document embedding compatibility` nhưng giữ ID `s_69eb1ea6625ec22c`.
- So sánh ID nguồn trước/sau: 324 → 315 thẻ học; đúng chín ID retirement bị gỡ, không phát sinh ID mới; ba ID chỉ đổi deck. Mười deck có 25–49 thẻ, front chuẩn hóa không trùng.
- Fixture SQLite kiểm chín retirement, ba move, 44 hàng lịch sử và migration lặp lại an toàn. Test lịch sử của migration 0018 vẫn đạt.

## Câu hỏi hiện hành

- Đọc lại 351 bản ghi nguồn theo `practice/check_question_migration_2026_12_07.py`: 241 câu giữ nguyên từ lượt review từng bank, 109 câu thay đã duyệt khớp chính xác snapshot đề, một câu GraphRAG khôi phục đúng ID công bố. [Ledger 351 câu](practice/runtime-evidence/question-id-migration-2026-12-07/acceptance-ledger.json) lưu bank, số thứ tự, ID, loại, độ khó, provenance và hash payload cho từng câu.
- Mọi câu có đáp án nằm trong lựa chọn hợp lệ, không trùng lựa chọn chuẩn hóa, lời giải dài ít nhất 30 ký tự, không trùng stem chuẩn hóa hoặc ID. Phân bố: mức 1/2/3 = 92/171/88; 341 single, 7 multi, 2 text, 1 essay. 317 binding scope thay câu được kiểm.
- 29 cặp trùng ý cùng bank được ghi trong review trước đều có câu thay trong 109 thay đổi. Trong 36 nhóm xuyên bank đã phân xử, 32 nhóm có câu thay; bốn nhóm còn lại được giữ vì kiểm các quyết định khác nhau. Bốn cặp stem có Jaccard từ 0,45 trở lên được đọc lại: false negative/false positive, precision/recall ở định nghĩa và ví dụ số, hai truy vấn SQL về EXISTS/NULL. Chúng có oracle khác nhau.

## Kiểm thực thi và giao diện

- `seed.mjs --check`, `content-report.mjs --check`, typecheck, build và 73/73 Worker tests đạt. Validator toàn repo vẫn cảnh báo hai ID câu hỏi trùng legacy ở track khác; AI bank không có ID lặp.
- 7/7 offline practice tests đạt. Checksum fixture được chuẩn hóa line ending để cùng dữ liệu chạy được trên checkout Windows/Linux. Các ví dụ Python/SQLite/HTTP/Pydantic trong bài giảng đạt, gồm Pydantic 2.14.4 chạy trong thư mục tạm.
- MCP thực qua stdio và streamable HTTP loopback đạt 13/13 mỗi transport. Neo4j thực đạt 20/20 phép kiểm trên instance riêng, gồm bảy khối Cypher mới của bài giảng. Receipt: [MCP](practice/runtime-evidence/acceptance-2026-12-07/mcp-real.json), [Cypher](practice/runtime-evidence/acceptance-2026-12-07/cypher-real.json).
- Render app thật bằng Chrome: 30/30 bài learn, 442 trạng thái desktop/mobile/dark, 0 lỗi hình học, 0 lỗi trang; 30/30 kiểm chuyển động đạt. [Receipt toàn bộ trạng thái](practice/runtime-evidence/acceptance-2026-12-07/render-results.json) có hash source YAML từng bài.

## Phạm vi bằng chứng

Các kiểm tra dùng fixture và engine local; chúng không đo chất lượng mô hình trên dữ liệu người học thật, chi phí GraphRAG indexing production, hoặc render Safari/iOS. Rà trùng ý dùng các nhóm ứng viên đã phân xử, ledger thay câu và đối chiếu nguồn hiện hành; không suy từ một phép so từ vựng rằng mọi cặp có thể có đều đã được đọc thủ công.
