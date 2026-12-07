# Databricks — kiểm render nội dung hiện có

Ngày 2026-12-04. Đợt này kiểm hiển thị thực tế bằng Chrome và app React tại
`127.0.0.1:4182`. Nội dung API được cấp từ YAML/Markdown hiện hành qua interceptor;
không đọc/ghi D1 production, không seed hoặc deploy. Blueprint chứng chỉ vẫn chờ
người dùng chốt Associate/Professional.

## Lỗi phát hiện và sửa

`auto-loader-ingestion`, bước 3: một biểu thức nội tuyến dài làm **cả trang tràn
ngang** ở desktop và mobile. SVG vẫn có node/cạnh đúng, không có nhãn vượt hộp.
Đây là lỗi phần giải thích, không phải tọa độ sơ đồ.

Đã tách chuỗi thành các đoạn ngắn theo đúng thứ tự:
`spark.readStream` → `.format("cloudFiles")` →
`.option("cloudFiles.format", "json")` → `.load(path)` → ghi bằng `writeStream`.
Không thay method/đối số hoặc khẳng định kỹ thuật. Chỉ đổi `steps[2].body` trong
một learn; các trường khác được so sánh YAML giữ nguyên. Không sửa src/CSS, domain,
blueprint, câu hỏi hoặc thẻ.

Receipt có văn bản và hash trước/sau tại
`practice/runtime-evidence/auto-loader-inline-wrap-amendment.json`. Mốc kiểm kê
gốc vẫn giữ hash cũ; script kiểm kê chỉ chấp nhận đúng bản sửa được ghi này,
không bỏ qua mọi hash lệch. ID thẻ/câu/lesson thay đổi: **0**.

## Độ phủ thực tế

| Learn | Step | Desktop | Mobile | Dark |
|---|---:|---:|---:|---:|
| delta-transaction-log | 9 | 9 | 9 | 9 |
| auto-loader-ingestion | 8 | 8 | 8 | 8 |
| lakeflow-pipelines-expectations | 7 | 7 | 7 | 7 |
| unity-catalog-governance | 7 | 7 | 7 | 7 |
| asset-bundles-cicd | 7 | 7 | 7 | 7 |
| **Tổng** | **38** | **38** | **38** | **38** |

Renderer chung kiểm toàn bộ bước desktop/mobile và bước cuối dark: 81 lượt.
Kiểm bổ sung toàn bộ dark: 38 lượt. Sau loại 5 lượt cuối dark bị lặp, có **114
trạng thái duy nhất**, không phải 119 trạng thái độc lập. Đã đối chiếu đúng tập
lesson/bước/chế độ, hash nguồn, node/cạnh theo `show`, nhãn trong hộp, node/nhãn
chồng nhau, viewBox và tràn ngang trang. Cả 114 trạng thái đạt.

Năm bài đều kiểm chuyển động chấm chạy ở chế độ motion bình thường, đạt 5/5.
Mobile cho phép kéo ngang **bên trong khung sơ đồ** để giữ chữ đọc được; đó khác
với tràn ngang toàn trang. Renderer lưu cả ảnh khung ban đầu và kéo sang phải.

Toàn bộ **12 library × 3 chế độ = 36 lượt** render đạt, không lỗi JavaScript hoặc
tràn ngang trang. Library không sửa trong đợt này. Kiểm hash chứng minh bằng chứng
đó còn khớp nguồn hiện hành; không suy từ HTTP 200 rằng bài đã đúng kỹ thuật.

Đã xem trực tiếp ảnh toàn trang mobile bước 3 sau sửa và contact sheet tám bước
Auto Loader. Nội dung code đã xuống dòng, trang không tràn ngang. Các ảnh sơ đồ
khác được đo bằng DOM/SVG; không tuyên bố đã xem bằng mắt từng ảnh.

## Bằng chứng và giới hạn

- Lỗi trước sửa: `practice/runtime-evidence/initial-all-diagrams/render-results.json`
  ghi `passed=false` và hai trạng thái tràn trang; giữ nguyên bằng chứng lỗi.
- Lần chạy cuối: `final-all-diagrams/render-results.json` và
  `final-dark-steps/render-results.json` trong cùng thư mục runtime-evidence.
- Library: `initial-library-render/article-render-results.json`.
- Đối chiếu hợp nhất: `current-render-check.json`; chạy lại bằng
  `python content/tracks/databricks-de/practice/check_render_evidence.py`.
- Ảnh đã xem: `final-dark-steps/mobile-auto-loader-step3.png` và
  `final-all-diagrams/sheets/mobile-auto-loader-ingestion.png`.

Render đạt không chứng minh các kiến thức, check hoặc thực hành đều đúng. Chưa
chạy Auto Loader/Unity Catalog/Jobs trên Databricks, chưa kiểm chất lượng toàn bộ
ngân hàng, chưa nghiệm thu track. Các phát hiện kỹ thuật ở
`initial-review-findings.md` còn cần review/sửa theo bậc sau khi chốt mục tiêu.
