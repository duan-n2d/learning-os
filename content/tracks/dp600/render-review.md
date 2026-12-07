# dp600 — kiểm render nội dung hiện có

Ngày 2026-12-04. Lượt này sửa lỗi trình bày được đo trên app, không thay blueprint đang chờ duyệt và không sinh bài/câu mới.

## Lỗi trước sửa và thay đổi

Bốn nhãn cạnh bị chồng node hoặc bị cắt ở viewBox trong lakehouse-vs-warehouse, dataflow-pipeline-notebook, direct-lake-fallback và deployment-pipelines-git. Đã chuyển nguyên ý nhãn vào note ở bước đang giải thích cạnh đó, kèm tên hai đầu cạnh. Giữ nguyên node, hướng cạnh, body và ID.

Bài pyspark-essentials và xmla-external-tools bị tràn ngang trang trên mobile do code/URI nội tuyến dài. Đã chuyển chúng sang khối code. Biểu thức notebookutils trước/sau có cùng Python AST; URI XMLA được giữ nguyên từng ký tự, kiểm cả DOM hiển thị. Code block có thể cuộn ngang bên trong, không đẩy cả trang ra ngoài viewport.

Lần chạy đầu có **78 lượt phát hiện hình học**, lặp theo bước/chế độ. Đây không phải 78 lỗi nguyên nhân độc lập. Bằng chứng lỗi giữ ở `practice/runtime-evidence/initial-all-diagrams/render-results.json`.

## Độ phủ đạt sau sửa

| Hạng mục | Độ phủ |
|---|---:|
| Learn | 8 bài / 57 step |
| Toàn bộ step × desktop/mobile/dark | 171 trạng thái duy nhất |
| Motion bình thường | 8 bài |
| Library × desktop/mobile/dark | 22 bài / 66 lượt |
| ID thẻ đã đối chiếu | 291; thay đổi 0 |
| ID câu đã đối chiếu | 148; thay đổi 0 |

Đã kiểm đúng tập mọi lesson/bước/chế độ, hash nguồn, số node/cạnh theo show, chữ trong hộp, node/nhãn chồng nhau, viewBox, tràn ngang trang, lỗi JavaScript và chấm chuyển động. Bằng chứng cuối đều khớp source hiện hành.

Nội dung API lấy từ YAML/Markdown qua browser route interception; dùng React/CSS/SVG thật tại `127.0.0.1:4182`. Các PUT progress chỉ được trả bằng fixture, không ghi D1. Library chỉ có GET. Không gọi API AI hoặc nền tảng dữ liệu thật.

Các file nguồn sửa trong lô:

- `learn/dataflow-pipeline-notebook.yaml`.
- `learn/deployment-pipelines-git.yaml`.
- `learn/direct-lake-fallback.yaml`.
- `learn/lakehouse-vs-warehouse.yaml`.
- `library/pyspark-essentials.md`.
- `library/xmla-external-tools.md`.

## Bằng chứng

- `practice/runtime-evidence/current-render-check.json`: kiểm đối chiếu nguồn và độ phủ.
- `practice/runtime-evidence/final-all-diagrams/render-results.json`: mọi bước ở cả ba chế độ.
- `practice/runtime-evidence/final-library-render-xmla/article-render-results.json`: toàn bộ library.
- `practice/runtime-evidence/presentation-amendment.json`: bản nguồn/hash trước và sau sửa.
- `practice/runtime-evidence/render-validate.log` và `render-content-check.log` trong track dp600: validate/content:check toàn repo exit 0.

DP-600 còn có `diagram-geometry-amendments.json`, `xmla-inline-wrap-amendment.json` và `reflowed-article-mobile/check.json`. Đã xem contact sheet desktop deployment-pipelines-git cùng ảnh mobile hai đoạn code được sửa.

Hai lượt render library chưa đạt được giữ riêng: initial-library-render dừng tại PySpark mobile; final-library-render dừng tại XMLA mobile. Cả hai đã ghi terminal/failed, không coi trạng thái running cũ là một tiến trình còn chạy. Lượt đầy đủ cuối dùng final-library-render-xmla.

## Giới hạn và phần còn thiếu

Render đạt không chứng minh kiến thức đúng, lab chạy được trên Fabric/Kafka thật, câu hỏi hết trùng ý hoặc người học qua bậc. Chưa nghiệm thu toàn track. Kế hoạch theo bậc, câu hỏi cần bổ sung và các mốc học vẫn chờ bước blueprint/track point; các số kiểm kê ban đầu giữ để đối chiếu, không bị ghi đè.

Không seed/deploy. Code ứng dụng không đổi. Chỉ helper kiểm render dùng chung có thêm tùy chọn `--all-dark-steps`, để kiểm mọi bước dark thay vì chỉ bước cuối; mặc định cũ giữ nguyên.
