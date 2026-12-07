# Nguồn và giới hạn kiểm A1

Ngày kiểm: 03/12/2026. Các ví dụ/bài tập trong track do tác giả soạn, không chép
đề DELF thật. Đối chiếu nguồn chính thức bằng trình duyệt/tìm kiếm không đồng
nghĩa mọi URL đều đã GET200 đọc được toàn văn.

| Nguồn | Kết quả/phạm vi |
|---|---|
| OQLF: phủ định, déterminants, liaison, t euphonique, cách viết số | Đã đọc nội dung nguồn chính thức qua công cụ web; URL cụ thể nằm trong bài và nhật ký |
| CNRTL aîné/cadet; Le Robert sympas | Đã đối chiếu nghĩa tương đối và hòa hợp số nhiều; URL trong card-review-family-adjectives.json |
| Académie pâte; Larousse carrefour; Le Robert SMS | Đối chiếu phạm vi nghĩa/đọc; URL trong card-review-topics.json |
| France Éducation international DELF A1/A2 | Browser HTTP200 nhưng body ERR-BOT-403; content_verified=false. Xem official-fei-browser.json; chưa xác minh format hiện hành từ response này |

Các URL FEI cần mở thủ công để kiểm nội dung:

- https://www.france-education-international.fr/diplome/delf-tout-public/niveau-a1
- https://www.france-education-international.fr/diplome/delf-tout-public/niveau-a2

Không dùng trang bị chặn làm bằng chứng đã nghe audio hoặc thực hiện bài nói.
Chưa xác minh lượt nghe/ghi âm của người học; TTS và quiz chữ không thay đánh giá
phát âm. Điểm checkpoint/project là điểm nội bộ, không mô phỏng kết quả DELF.

## Đối chiếu thêm ở đợt A2 đầu

- OQLF emploi des auxiliaires avoir et être: mục 24224, phân biệt động từ/cách dùng.
- OQLF accord des verbes occasionnellement pronominaux: mục 22942, COD/COI và vị trí.
- OQLF futur proche: mục 24122, không phân theo độ gần/xa thuần túy.
- OQLF formes de l’impératif: mục 24203, s euphonique có điều kiện.
- Larousse lever/être levé/se lever: https://www.larousse.fr/dictionnaires/francais/lever/46876,
  đối trạng thái với hành động, không gạch Je suis levé vô điều kiện.

Các trang này đã đối nội dung nguồn chính thức qua công cụ web; URL đầy đủ nằm
trong các library tương ứng. Không ghi mọi URL đã kiểm GET200; giới hạn FEI ở trên
vẫn còn. Bài tập là tình huống gốc, không sao chép trích đoạn minh họa của nguồn.

## Đối chiếu thêm ở đợt A2 hai

- Académie DNP1431, penser à lui; OQLF 24277, bổ ngữ gián tiếp.
- OQLF 23513, en: không cấm mọi tham chiếu người; OQLF 22296, pire có giới hạn dùng.
- OQLF 24197, giá trị thời gian imparfait; TV5MONDE grammaire-limparfait, dạng chia.
- FEI /en/document/manuel-candidat-delf-a2: mở lại gặp trang security challenge,
  không đọc được manual trực tiếp. Kết quả tìm kiếm có đoạn nội dung nhưng không
  dùng nó làm bằng chứng đã xác minh toàn bộ định dạng hiện hành hoặc đã nghe audio.

URL đầy đủ của quy tắc nằm trong bài. Bảng phòng A/B/C và log atelier là giả định
gốc, không phải dữ liệu giá thị trường hay một sự kiện đã xác nhận ngoài đời.

## Đợt deck A2 và futur/relative

- CNRTL/TLFi entre, malheureusement, entendu: nghĩa entre vượt quá hai phần tử;
  giữ biến thể malheureusement; đối phát âm entendu. URL trong nhật ký 139 thẻ.
- Le Grand Robert, annexes phonétique: mon/ton/son thường giữ mũi, dénasalisation
  có xuất hiện; không quy biến thể cũ thành lỗi sự thật. URL trong nhật ký.
- TV5MONDE futur simple; Larousse si; OQLF pronom relatif/où: các URL nằm trong
  hai bài chuẩn bị mới. Đã đọc nội dung nguồn chính thức qua công cụ web.

Không ghi mọi tài nguyên đã GET200 và không mở rộng các quy tắc nhập môn thành
luật tuyệt đối của toàn bộ tiếng Pháp. Giới hạn FEI và nghe/nói vẫn giữ nguyên.

## Lượt thẻ cuối

CNRTL jambe phân biệt phạm vi giải phẫu với nghĩa mở rộng thường ngày;
Académie jupe không giới hạn chiều dài ngắn. URL nằm trong nhật ký 144 thẻ.
Các ví dụ về sức khỏe, giá/đợt giảm giá, lương và chỗ ở là luyện ngôn ngữ có
ngữ cảnh; không là hướng dẫn điều trị, quy định nhập cảnh hay dữ liệu thị trường.

## B1 — nguồn đối chiếu đợt nền tảng

- École de la fonction publique du Canada: SC102-1-14-2-2007, formation/emploi
  plus-que-parfait; MIFI, fiche relations logiques condition/hypothèse.
- Kho University of Jyväskylä, grammaire_2011, discours indirect: trường hợp
  thông tin còn đúng và mốc thuật; không quy mọi présent sau a dit thành sai.
- Portail linguistique du Canada, dont; Académie, các chức năng si.
- Đã đối nội dung/đoạn trích nguồn chính thức qua công cụ web. Không ghi mọi
  PDF đã GET200/toàn văn; URL cụ thể nằm trong từng bài.
- Với câu hỏi gián tiếp, mẫu luyện chọn sujet+verbe. Bài không chấm các biến
  thể đảo danh từ; không dựng distractor có thể đúng rồi tuyên bố sai tuyệt đối.

Tình huống/ví dụ là nội dung gốc; nguồn FEI bị chặn và giới hạn nghe/nói vẫn
giữ. Không có đề DELF thật được chép hoặc một lượt thi/ghi âm của người học.

## B1 — nguồn dự án và giới hạn

R1/R2 trỏ hồ sơ A2;N1/D1/D2 là note/báo giá giả định tự soạn ngày24/02/2027,
không báo giá thị trường,đặt chỗ hay thanh toán thật. Các câu hỏi dùng nguồn
khác ghi rõ fictif/autre devis,không trộn chi phí theo người với khoản cố định
trong project. Không có khảo sát người dùng thật hoặc kết quả cải thiện được bịa.

## B2 — chương ngữ pháp

Đã mở và đọc nội dung các nguồn OQLF dưới đây để kiểm dạng,mode và quan hệ thời
gian. Ví dụ và câu hỏi đều tự soạn,không chép câu nguồn. Đây là bằng chứng đọc
qua công cụ web,không gọi là bài test nghe/nói hay kết quả dự án thật.

- [Formes du subjonctif](https://vitrinelinguistique.oqlf.gouv.qc.ca/24237/la-grammaire/le-verbe/conjugaison/formes-du-subjonctif): đuôi,avoir/être,gốc và ii.
- [Động từ dẫn subjonctif](https://vitrinelinguistique.oqlf.gouv.qc.ca/24253/la-grammaire/le-verbe/modes/subjonctif/subjonctif-apres-certains-verbes): mong muốn/cảm xúc.
- [Avant que/après que](https://vitrinelinguistique.oqlf.gouv.qc.ca/21132/la-grammaire/le-verbe/modes/concordance-des-temps/mode-verbal-avec-apres-que-et-avant-que): chuẩn viết và biến thể không bị biến thành hai đáp án cạnh tranh.
- [Subordonnants composés](https://vitrinelinguistique.oqlf.gouv.qc.ca/24238/la-grammaire/le-verbe/modes/subjonctif/subjonctif-ou-indicatif-apres-les-subordonnants-composes): pour que,bien que và quan hệ ý.
- [Giả định với conditionnel](https://vitrinelinguistique.oqlf.gouv.qc.ca/24140/la-grammaire/le-verbe/temps-grammaticaux/conditionnel/conditionnel-dans-les-phrases-hypothetiques): điều kiện quá khứ,hệ quả hiện tại/quá khứ và si hỏi gián tiếp.
- [Concordance](https://vitrinelinguistique.oqlf.gouv.qc.ca/21175/la-grammaire/le-verbe/modes/concordance-des-temps/principes-de-la-correspondance-des-temps): chấp nhận présent/passé subjonctif sau chính quá khứ.
- [Académie: venir](https://www.dictionnaire-academie.fr/conjuguer/A9V0378): đối chiếu dạng venions/viennent.

Không yêu cầu học dạng văn chương của subjonctif để được điểm B2. IPA được đọc
soát thủ công như mẫu phát âm,không có đánh giá phát âm người học. Dữ liệu dự án
ở bài nhượng bộ vẫn là nguồn B1 giả định;chưa thêm kết quả thực hiện mới.

## B2 — nguồn dự án và nhận diện ne explétif

U1/U2/N2/O1 ngày25/02/2027 là nguồn giả định gốc thêm vào hồ sơ B1,không báo
giá thị trường,đặt chỗ hoặc phản hồi người tham gia thật. Khoản giảm A chỉ
được hỏi,chưa chấp thuận;không nguồn nào xác nhận C hoặc lịch nhóm thứ bảy.
C13 là tài liệu giả định riêng của item,có nhãn rõ và không ghi vào fixture.
[OQLF:ne explétif](https://vitrinelinguistique.oqlf.gouv.qc.ca/22467/la-syntaxe/la-negation-et-la-restriction/constructions-avec-un-ne-expletif)
được đối chiếu cho G21;ne sau avant que trong mẫu không tự phủ định việc đặt.
Không cần thêm nguồn về cấu trúc mới cho việc tách bài:mọi phần gốc được giữ.

## Direct URL recheck after replacing the blocked dont reference — 2026-12-06

GET de 36 URL distinct trong path/library/learn; kết quả mới là **35/36 status HTTP 200**. Article `relatives-dont-et-reference-b1.md` đã chuyển từ trang Canada trả403 sang fiche chính thức OQLF về pronom relatif *dont*; GET trả200 và nội dung nêu *dont* chứa sẵn `de`, lỗi lặp với `en`/tính từ sở hữu, cùng cách phân biệt *que/dont*. Bằng chứng: `practice/runtime-evidence/2026-12-06-source-recheck/after-oqlf-repair.json`.

URL Jyväskylä trả 503 nên đã được thay bằng tài liệu grammaire công khai của George Washington University: `https://www2.gwu.edu/~francais/fr06/grammaire/ex/discours-ind.pdf`. Truy cập trực tiếp mới trả 200 `application/pdf`; 36/36 URL hiện dùng trong path/library/learn trả HTTP 200. Nội dung nguồn có phần về câu kể, câu hỏi, mệnh lệnh, lùi thì và trạng từ thời gian. Xem lượt quét URL trong `practice/runtime-evidence/2026-12-06-source-recheck/final-source-links.json` và render hai bài bị cập nhật trong `practice/runtime-evidence/2026-12-06-source-update-render/article-render-results.json`. GET thành công chỉ xác nhận khả dụng, không chứng minh mọi claim. Riêng trang FEI có thể trả status 200 nhưng body vẫn challenge ERR-BOT-403; `content_verified=false` vẫn giữ nguyên.
