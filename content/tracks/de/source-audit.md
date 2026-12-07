# Nguồn đối chiếu — đợt nền tảng tiếng Đức

Ngày đối chiếu: 2026-12-03. Chỉ ghi phạm vi thực sự đã đọc/kiểm; chưa xác
minh blueprint Goethe A1/A2 hiện hành cho toàn track. Bài học và bài tập tự
biên soạn, không sao chép đề thi hay bài tập của nguồn.

| Nguồn | Đã dùng để kiểm | Giới hạn |
|---|---|---|
| [Goethe: LAUTE(R) BITTE!](https://www.goethe.de/resources/files/pdf354/gi_lauter_bitte-v2.pdf), phần ICH- UND ACH-LAUTE, trang in 152 | Nhóm /ç/, /x/, hậu tố -chen và ngoại lệ chs trong sechs; tài liệu dành cho người Việt học Đức. | Đã mở PDF và đọc phần liên quan, không tuyên bố đã đọc cả 200 trang hoặc đã nghe mọi bài audio kèm tài liệu. |
| [Duden: Die Aussprache von r](https://www.duden.de/sprachwissen/sprachratgeber/Die-Aussprache-von-%E2%80%9Er%E2%80%9C) | r có nhiều biến thể, gồm đầu lưỡi và lưỡi gà; không cấm r rung đầu lưỡi hoặc ép mọi r thành một âm Việt. | Không dùng bài này để chứng minh phát âm của người học đã đạt. |
| [Rat für deutsche Rechtschreibung: bộ quy tắc](https://www.rechtschreibrat.com/regeln-und-woerterverzeichnis/) và [quy tắc 2024, §25/27](https://www.rechtschreibrat.com/DOX/RfdR_Amtliches-Regelwerk_2024.pdf) | Phạm vi ß/ss, biến thể ss ở Thụy Sĩ/Liechtenstein, sp/st theo đầu gốc từ. | Không suy rằng một tổ chức thi loại mọi biến thể chính tả chuẩn. |
| [IDS: Formenbestand](https://grammis.ids-mannheim.de/systematische-grammatik/1275) | Lời yêu cầu có dạng riêng như lies/sei/öffne; không tạo mọi mệnh lệnh bằng xóa -st. | Chỉ dùng các trường hợp nhập môn, không đưa toàn bộ mô hình ngữ pháp nghiên cứu vào A1. |
| [IDS: Imperativparadigma und Aufforderungsformen](https://grammis.ids-mannheim.de/systematische-grammatik/290) | Phân biệt dạng lời yêu cầu cho du/ihr với Sie và đề nghị cùng làm bằng wir. | Bài dùng “lời yêu cầu” theo chức năng; không khẳng định tất cả là cùng một loại hình thái Imperativ. |
| [IDS: Wortstellung](https://grammis.ids-mannheim.de/systematische-grammatik/748) và [bài nhập môn mô hình ô câu](https://grammis.ids-mannheim.de/progr%40mm/6860) | V2 theo thành phần, khung động từ và khả năng có Nachfeld sau khung phải. | Không biến mô hình nhập môn thành luật mọi chủ ngữ phải liền sau động từ hoặc mọi từ cuối phải là động từ. |
| [Duden: Polizei](https://www.duden.de/rechtschreibung/Polizei) | Dạng số nhiều phụ thuộc nghĩa; có Polizeien khi nói nhiều cơ quan. | Bài nhập môn chỉ cần tránh cấm tuyệt đối số nhiều; không luyện nghĩa chuyên biệt làm trọng tâm. |
| [Duden: Geschwister](https://www.duden.de/rechtschreibung/Geschwister) | Nghĩa anh chị em nói chung dùng số nhiều, còn nghĩa một người có dạng số ít chuyên biệt/vùng. | Không bắt người mới dùng dạng số ít hiếm. |
| [Duden: Oma](https://www.duden.de/rechtschreibung/Oma) | Omas là phản ví dụ cho “đuôi số nhiều -s chỉ dùng với từ mượn”. | Không suy chỉ cần nhìn nguồn gốc là chọn được mọi số nhiều. |

## Mẫu âm thanh đã chạy thật

`practice/check_audio_reference.py` lấy URL audio từ chính HTML trang Duden,
không đoán URL. Kiểm HTTP rồi cho Chrome phát tới sự kiện ended:

- [Tür](https://www.duden.de/rechtschreibung/Tuer): nguyên âm ü.
- [Buch](https://www.duden.de/rechtschreibung/Buch): mẫu /x/.
- [ich](https://www.duden.de/rechtschreibung/ich): mẫu /ç/.
- [sechs](https://www.duden.de/rechtschreibung/sechs): chs, tránh áp hai mẫu ch vào mọi trường hợp.

Kết quả có thời lượng, currentTime, ended, trạng thái HTTP và hash audio ở
`practice/runtime-evidence/audio-reference-check.json`. Không lưu/đưa file âm
thanh của Duden vào nội dung phân phối. Đây là kiểm kỹ thuật bốn mẫu nguồn,
không phải thi nghe, so khớp bản thu của học viên hoặc chứng minh hiểu lời nói.

Các bảng chia/câu mẫu được review thủ công; script kiểm bảo toàn và dữ kiện
mẫu không phải công cụ xác nhận mọi câu tự do đều tự nhiên. IPA của toàn bộ
681 thẻ chưa được rà và chưa được coi là đã đối chiếu nguồn.

## Đợt cách, đại từ, giới từ và phủ định

Đối chiếu ngày 2026-12-03. Các câu bài tập là ví dụ tự biên soạn theo mẫu,
không sao chép bài tập hoặc đáp án của tài liệu nguồn.

| Nguồn đã mở/đọc phần liên quan | Dùng để kiểm | Giới hạn |
|---|---|---|
| [IDS: Wechselpräpositionen](https://grammis.ids-mannheim.de/progr%40mm/6858) | Phân biệt nơi diễn ra chuyển động với đích đến; Dativ không có nghĩa bắt buộc đứng yên. | Áp dụng cho nghĩa không gian của giới từ hai chiều, không mọi giới từ. |
| [IDS: Personalpronomen](https://grammis.ids-mannheim.de/progr%40mm/6855) | Bảng Nom./Akk./Dat., nhất là wir→uns, ihr→euch và các dạng xưng hô. | Không coi bảng hình thái đủ để xác định mọi quy chiếu trong văn bản dài. |
| [IDS: Pronominale Abfolgen](https://grammis.ids-mannheim.de/systematische-grammatik/762) | Akkusativ trước Dativ là thứ tự trung tính của hai đại từ, có điều kiện và ngoại lệ khi nhấn. | Không dạy mọi thứ tự khác là sai tuyệt đối. |
| [IDS: Präposition](https://grammis.ids-mannheim.de/systematische-grammatik/210) | Giới từ chi phối cách; bis có thể đi cùng cụm giới từ khác, như bis zum... | Mẫu bis zum Bahnhof của bài là tự tạo theo cấu trúc, không trích nguyên bài tập nguồn. |
| [IDS: Sonderfälle](https://grammis.ids-mannheim.de/progr%40mm/6736) | Phản thân có thể Akkusativ hoặc Dativ, phân biệt rửa người và rửa tay. | Phần mở rộng sau bảng cách; chưa yêu cầu người mới tự tạo mọi động từ phản thân. |
| [IDS: Negationsausdrücke](https://grammis.ids-mannheim.de/systematische-grammatik/1071) | Phủ định có trọng tâm/đối chiếu, không suy chỉ từ nhãn danh từ. | Ví dụ đối chiếu Student/Lehrer trong bài do tác giả tự biên soạn theo nguyên tắc; không tuyên bố nguồn có đúng nguyên câu đó. |
| [Hueber: Satzbau — Regeln und Tendenzen](https://legacy.hueber.de/media/36/Akademie_Deutsch_Satzbau_Regeln_und_Tendenzen.pdf), trang 4 | Vị trí nicht thường trong trường giữa, trước phần động từ/bổ ngữ nhất định, không luôn là từ cuối. | Đọc phần liên quan, không sao chép bảng/bài tập có bản quyền vào bài học. |
| [IDS: Mehrfachnegation](https://grammis.ids-mannheim.de/fragen/127) | Hai phủ định có thể có nghĩa khác; không thêm phủ định thứ hai chỉ để nhấn. | Không coi mọi biến thể vùng, khẩu ngữ hoặc phép nói giảm đều một nghĩa. |
| [Duden: Ja! Nein! Doch!](https://www.duden.de/sprachwissen/sprachratgeber/Ja-Nein-Doch-Antworten-auf-Entscheidungsfragen) | Doch là lời đáp rõ khi phản bác phủ định, còn cách hiểu ja/nein phụ thuộc câu hỏi. | Bài luyện chọn đáp án có dữ kiện rõ; không chấm mọi lời đáp ja trong giao tiếp là sai ngữ pháp. |

Nguồn hỗ trợ phạm vi quy tắc, không thay việc đọc từng câu. Các bảng mạo từ,
đại từ, mẫu người nhận/vật và thông tin hồ sơ giả được review thủ công;
script chỉ kiểm dữ kiện, nguồn hiện hành, bảo toàn và hành vi giao diện.

Đã kiểm thêm markup phát âm ở [Nachbar](https://www.duden.de/rechtschreibung/Nachbar)
và [Nachbarin](https://www.duden.de/rechtschreibung/Nachbarin): nguyên âm a
đầu mang dấu short-stress. Đối chiếu với [hướng dẫn ký hiệu của Duden](https://www.duden.de/hilfe/aussprache),
giữ phiên âm nguyên âm đầu ngắn đang có; không suy nó dài chỉ vì từ nach
đứng riêng. Fragment HTML và hash trang được lưu ở nachbar-reference.json.
Đây là xác minh độ dài tại hai mục từ, không phải chép phiên âm của audio
hoặc chứng minh đã kiểm đủ mọi phiên âm trong hai deck.

## Đợt modal, động từ tách, Perfekt và Präteritum

Đối chiếu 2026-12-03, ưu tiên nguồn ngôn ngữ học/nhà xuất bản trực tiếp.

| Nguồn đã đọc phần liên quan | Điều được đối chiếu | Giới hạn |
|---|---|---|
| [GfdS: möchten và mögen](https://gfds.de/unterschied-zwischen-moechten-und-moegen/) | möcht- là Konjunktiv II của mögen, ich möchte có e, mochte/möchte khác nhau; không tự tạo möchtete. | Bài không dạy toàn bộ sắc thái hay lịch sử từ; cách dùng thực tế có vùng giao nhau, không chia nghĩa bằng một mẹo tuyệt đối. |
| [IDS: Modalverben im Verbalkomplex](https://grammis.ids-mannheim.de/kontrastive-grammatik/3363) | Modal kết hợp nguyên mẫu không zu trong mẫu đang học; möcht- dùng như dạng muốn lịch sự. | Không đưa mọi nghĩa suy đoán/epistemic nâng cao vào A1/A2. |
| [IDS: Partizip II](https://grammis.ids-mannheim.de/systematische-grammatik/1283) | ge theo cấu tạo/trọng âm; động từ có gốc không nhận ge có thể vẫn không ge khi thêm tiền tố tách. | Câu ví dụ/bảng trong khóa là biên soạn riêng, không chép bảng nghiên cứu hoặc tuyên bố một quy tắc ghép chữ xử lý mọi từ. |
| [Duden: ausprobieren](https://www.duden.de/rechtschreibung/ausprobieren) | Dạng hữu hạn tách nhưng Partizip II là ausprobiert. | Đây là một phản ví dụ cụ thể cho “mọi động từ tách đều chèn ge”, không thay thế việc tra từ mới. |
| [IDS: haben oder sein?](https://grammis.ids-mannheim.de/kontrastive-grammatik/4186) | Trợ động từ phụ thuộc cả cú pháp/nghĩa, các mẫu có tân ngữ Akkusativ dùng haben. | Không tự suy mọi chuyển động hoặc mọi thay đổi đều dùng sein, không đoán nếu chưa biết mẫu. |
| [GfdS: Perfekt với haben/sein](https://gfds.de/reiten-perfekt-von/) | Một động từ chuyển động có thể đổi trợ động từ theo cấu trúc; còn có biến thể vùng. | Ví dụ chiếc xe buýt trong khóa là mẫu tự tạo theo quy tắc, không tuyên bố nguồn có đúng nguyên câu đó. |
| [IDS: Präteritum/Präsensperfekt](https://grammis.ids-mannheim.de/kontrastive-grammatik/4206) | Nói/viết, vùng và phong cách là xu hướng, không có hiệu lực tuyệt đối cho mọi người/tình huống. | Không gán một hình thức duy nhất là chuẩn giao tiếp hay chuẩn thi chỉ từ xu hướng mô tả. |

Các distractor về trọng tâm sau thời gian/Nachfeld đã được rà thủ công;
giữ mục tiêu câu viết trung tính nhưng không chấm mọi cách nhấn/bổ sung là
sai. Không dùng một phép kiểm dạng chuỗi để chứng minh tính tự nhiên của
mọi câu. Outline Goethe hiện hành vẫn là phần chưa hoàn tất, nên các bài
đã bỏ khẳng định không có nguồn rằng kỳ thi chỉ đòi một thì hay miễn viết
một nhóm dạng nhất định.
# Đối chiếu thêm — câu phức, tính từ, viết và quy định Goethe

Ngày kiểm: 03/12/2026. Các claim được giới hạn theo mẫu học, không áp mọi
biến thể hội thoại hoặc mọi danh ngữ vào một mẹo cơ bản.

| Nguồn chính | Phần đã đối chiếu và thay đổi |
|---|---|
| https://grammis.ids-mannheim.de/systematische-grammatik/748 ; https://grammis.ids-mannheim.de/vggf/2286 | Khung phải/Nachfeld, V2 câu trần thuật và mẫu lời yêu cầu; bỏ “động từ chia luôn là từ cuối tuyệt đối”. |
| https://grammis.ids-mannheim.de/fragen/133 | weil + V2 trong hội thoại có chức năng theo ngữ cảnh; bài học luyện mẫu viết trung tính. |
| https://grammis.ids-mannheim.de/kontrastive-grammatik/3627 ; https://grammis.ids-mannheim.de/progr@mm/6751 ; https://grammis.ids-mannheim.de/progr@mm/6752 | Đuôi theo mạo từ, cách, giống/số; không đoán -en, đối chiếu Dativ không mạo từ. |
| https://gfds.de/anreden-grussformeln-schlusssaetze-in-briefen-und-e-mails/ | Sau lời chào có dấu phẩy và các ngoại lệ chữ hoa; lời kết riêng dòng không có dấu câu thông thường. |
| https://www.goethe.de/pro/relaunch/prf/de/Durchfuehrungsbestimmungen_A1_Start_Deutsch_1.pdf | Bản 01/09/2025, §1.4/§6.3: thời lượng, thang điểm tổng và điều kiện A1. Dùng bản Đức khi các bản ngôn ngữ khác khác nhau. |
| https://www.goethe.de/pro/relaunch/prf/de/Durchfuehrungsbestimmungen_A2.pdf | Cùng bản, §1.4/§6.3: thời lượng A2 và ngưỡng phần viết tổng hợp/nói. Không áp điều kiện mô-đun B1. |
| https://bfu.goethe.de/a2_mod_2MX5/schreiben.php | Hai loại nhiệm vụ, số từ, thời gian và tiêu chí viết; không chép đề thật vào bài luyện. |

Hai PDF và trang mẫu viết GET 200; ghi hash trong
practice/runtime-evidence/final-library-url-check.json. Trang luyện pa1.html
và pa2.html đọc được qua công cụ web nhưng GET/Chrome trực tiếp trả 403;
đưa vào danh sách cần kiểm thủ công trong final-lecture-review.md. Chưa
coi là đã kiểm toàn bộ URL ngoài track hoặc đã đánh giá năng lực nghe/nói.

# Đối chiếu thẻ nền tảng

Ngày 03/12/2026: mười mục từ Duden được GET 200; metadata IPA/trọng âm và
SHA nằm trong foundation-card-source-check.json. Sửa Hallo sang một biến
thể có nguồn, sửa trọng âm Vietnam; giới hạn nghĩa số nhiều Geschwister
và nghĩa tình trạng hôn nhân ledig. Các URL và phân loại sửa/giữ ở
foundation-cards-review.md, bản trước/sau từng thẻ ở foundation-card-review.json.
Hai audio nguồn đã chạy đến hết, không dùng để khẳng định kiểm âm học
từng phone hoặc năng lực người học. Không lấy một biến thể làm cách đọc
duy nhất cho mọi vùng hay mọi ngữ điệu biểu cảm.

# Đối chiếu toàn ngân hàng câu hỏi

Đã đọc125 câu;40 sửa field được lưu đầy đủ trong bank-stable-field-review.json,
10 stem riêng còn chờ duyệt ở pending-bank-stem-replacements.json. Đối chiếu
Präsens kể quá khứ với https://grammis.ids-mannheim.de/progr@mm/5267 và
Plusquamperfekt với https://grammis.ids-mannheim.de/fragen/6706;đối chiếu
giới từ hai chiều và Ja/Nein/Doch bằng các nguồn đã ghi dưới đây. Nghĩa
Gleis/Bahnsteig dùng hai mục Duden tương ứng;rubric viết nội bộ được phân
biệt với mẫu chính thức https://bfu.goethe.de/a2_mod_2MX5/schreiben.php .
Không gán thang nội bộ10 điểm thành điểm chứng chỉ;không suy lịch đóng
cửa phòng khám hay hoạt động grillen thành dữ kiện mà đoạn đọc không nêu.


# Đối chiếu thẻ số đếm, nhà ở và thành phố

Review 109 thẻ, sửa 10. Mười ba URL dưới đây GET 200; metadata/hash ở places-card-source-check.json. Giữ cả biến thể Dusche dài được Duden ghi nhận; phân biệt Post_Unternehmen với der Post (bài đăng), Gleis với Bahnsteig. Audio tausend/Dusche chạy hết nhưng không thay thế kiểm âm học. Bảng trước/sau và phân loại sửa sự thật/làm rõ nằm ở places-cards-review.md.

- https://www.duden.de/rechtschreibung/Bahnsteig
- https://www.duden.de/rechtschreibung/Balkon
- https://www.duden.de/rechtschreibung/Dusche
- https://www.duden.de/rechtschreibung/Gleis
- https://www.duden.de/rechtschreibung/Kreuzung
- https://www.duden.de/rechtschreibung/Polizei
- https://www.duden.de/rechtschreibung/Post_Unternehmen
- https://www.duden.de/rechtschreibung/Vermieter
- https://www.duden.de/rechtschreibung/eins_Zahl
- https://www.duden.de/rechtschreibung/erste
- https://www.duden.de/rechtschreibung/tausend
- https://www.duden.de/rechtschreibung/viertel
- https://www.duden.de/sprachwissen/sprachratgeber/Ein-eins-unbestimmter-Artikel-oder-Zahlwort

# Đối chiếu thẻ ăn uống, mua sắm và du lịch

Review104 thẻ,sửa9. Không xem Wasser cũ là dạng sai; giới hạn Salz theo nghĩa,không phủ định WLANs. Giữ biến thể Kaffee/WLAN/Übernachtung theo nguồn. Mười trang GET200,metadata/hash tại daily-card-source-check.json;audio2mẫu chạy hết. Không chấm phát âm hoặc xác minh yêu cầu nhập cảnh từ ví dụ Visum. Bảng trước/sau ở daily-cards-review.md.

- https://www.duden.de/rechtschreibung/Butter
- https://www.duden.de/rechtschreibung/Ferien
- https://www.duden.de/rechtschreibung/Kaffee
- https://www.duden.de/rechtschreibung/Pullover
- https://www.duden.de/rechtschreibung/Rock_Kleidungsstueck
- https://www.duden.de/rechtschreibung/Salz
- https://www.duden.de/rechtschreibung/Uebernachtung
- https://www.duden.de/rechtschreibung/Visum
- https://www.duden.de/rechtschreibung/WLAN
- https://www.duden.de/rechtschreibung/Wasser

# Đối chiếu thời tiết, sức khỏe, sở thích và công việc

121 thẻ đã review;9 sửa giữ ID,một lỗi front Grad chưa áp dụng. Nguồn về giống/số Grad, số nhiều hiếm Fieber và trợ động từ schwimmen ghi tại life-cards-review.md. 11 URL200;IDS dùng Chrome với TLS mặc định sau lỗi kho chứng chỉ Python. Không coi trang từ điển là kiểm âm học mọi IPA hoặc các ví dụ thuốc là hướng dẫn điều trị.

- https://grammis.ids-mannheim.de/fragen/86
- https://www.duden.de/rechtschreibung/Ausflug
- https://www.duden.de/rechtschreibung/Fieber
- https://www.duden.de/rechtschreibung/Fitnessstudio
- https://www.duden.de/rechtschreibung/Grad
- https://www.duden.de/rechtschreibung/Grippe
- https://www.duden.de/rechtschreibung/Husten
- https://www.duden.de/rechtschreibung/Lebenslauf
- https://www.duden.de/rechtschreibung/Unterricht
- https://www.duden.de/rechtschreibung/gern
- https://www.duden.de/rechtschreibung/schwimmen

# Đối chiếu thẻ động từ

109thẻ đã review;28sửa/bổ sung và một description. Các điểm cần nguồn: ge- với vorbereiten/anprobieren, fahren theo cách dùng, möchten, werden động từ chính, và trợ động từ tư thế theo vùng. 15URL200; wollen404 ở URL chung đã thay bằng mục từ đúng nghĩa. IPA18câu là hướng dẫn tự biên soạn, không kết quả kiểm âm học. Chi tiết tại action-cards-review.md.

- https://www.duden.de/rechtschreibung/abholen
- https://www.duden.de/rechtschreibung/anprobieren
- https://www.duden.de/rechtschreibung/duerfen
- https://www.duden.de/rechtschreibung/fahren
- https://www.duden.de/rechtschreibung/fliegen
- https://www.duden.de/rechtschreibung/helfen
- https://www.duden.de/rechtschreibung/koennen
- https://www.duden.de/rechtschreibung/moegen
- https://www.duden.de/rechtschreibung/muessen
- https://www.duden.de/rechtschreibung/sollen
- https://www.duden.de/rechtschreibung/vorbereiten
- https://www.duden.de/rechtschreibung/werden_Vollverb
- https://www.duden.de/rechtschreibung/wiederholen_wiederholt
- https://www.duden.de/rechtschreibung/wollen_moechten_wuenschen
- https://www.duden.de/sprachwissen/sprachratgeber/Perfektbildung-mit-haben-oder-sein

# Đối chiếu cấu trúc và giao tiếp A2

173thẻ đã review;99sửa/bổ sung. 12nguồn200;4IDS dùng Chrome với TLS mặc định sau lỗi kho chứng chỉ Python. URLtrotzdem404 được thay bằng bài Duden về từ loại. Audio deshalb/zwischen chạy hết;38IPA mới vẫn là hướng dẫn tự biên soạn. Các phạm vi câu chính/Nebensatz, cách sau giới từ, PartizipII và kết thư được nêu rõ ở structure-cards-review.md. Không tuyên bố kiểm âm học hoặc nghiệm thu cảtrack.

- https://gfds.de/anreden-grussformeln-schlusssaetze-in-briefen-und-e-mails/
- https://grammis.ids-mannheim.de/progr%40mm/6858
- https://grammis.ids-mannheim.de/systematische-grammatik/1275
- https://grammis.ids-mannheim.de/systematische-grammatik/1283
- https://grammis.ids-mannheim.de/systematische-grammatik/210
- https://www.duden.de/rechtschreibung/deshalb
- https://www.duden.de/rechtschreibung/seit_von_da_an_spaeter_als
- https://www.duden.de/rechtschreibung/zwischen_innerhalb_inmitten_binnen
- https://www.duden.de/sprachwissen/fuer-lernende/wortarten-tipps-und-tricks
- https://www.duden.de/sprachwissen/sprachratgeber/Funktionen-von-als
- https://www.duden.de/sprachwissen/sprachratgeber/Perfektbildung-mit-haben-oder-sein
- https://www.schule-bw.de/faecher-und-schularten/sprachen-und-literatur/deutsch/sprache/grammatik/wortarten/nomen.htm

# Bổ sung số và giờ cho bậc nền tảng

Hai mục từ https://www.duden.de/rechtschreibung/sechzehn và https://www.duden.de/rechtschreibung/siebzehn đã trả200; metadata/hash nằm trong numbers-stage-check.json. Bài mới giải thích dạng16/17 và đối chiếu các chục, nhưng không giả nhận đã kiểm âm học mọi mẫu câu. Tám phép tính giờ bằng datetime kiểm mốc/thời lượng/đến sớm, không đánh giá nghe/nói. Bảng sáu bậc là thiết kế nội bộ, không đồng nhất với chứng nhận CEFR hay hứa đạtA2 sau30ngày.

# Bài thực hành đời sống bậc 3

Sáu bài mới dùng dữ kiện,giá,lịch và hội thoại tự biên soạn. Không gán chúng thành báo giá,lịch vận tải,quy định thuê nhà hoặc hướng dẫn điều trị thực. Các quy tắc Akk./Dat.,modal,tách động từ và phủ định tái dùng nền ngữ pháp đã review;phần chưa dạy chỉ nhận diện theo mẫu,không yêu cầu tự sinh Perfekt/Nebensatz/đuôi tính từ. Các điểm dễ suy quá mức (thông tin chưa ghi,đang kiểm tra/chưa xác nhận,giờ bắt đầu không phải giờ kết thúc,Gleis/Bahnsteig) đều có đối chiếu. B3-path-check.json lưu22phép tính tham chiếu;đó không phải kiểm âm học hoặc chấm ngôn ngữ tự do.

# Bậc 4: mẫu quá khứ và tham chiếu thời gian

Lô này không sửa bài library/learn hoặc thêm nguồn ngoài. Guide/checkpoint tái dùng bài Perfekt,Präteritum,mệnh đề phụ và đuôi tính từ đã review. Wusste được dạy trong câu chính trước khi dùng với ob;mẫu modal quá khứ có thực hành trước bài kiểm. Bảng lỡ tàu là tình huống giả nối tiếp kế hoạch bậc3;datetime xác nhận10:50 muộn5phút so với tàu đã rời10:45. Không suy hoặc thêm giờ chuyến tiếp. Chấm sản phẩm vẫn là tự kiểm theo rubric,không kết luận đã kiểm ngôn ngữ tự do bằng máy.

# Bậc 5: đọc bằng bằng chứng và chuyển người nhận

Ba văn bản đọc và hai thông báo mốc là tình huống giả nguyên gốc, có bản dịch và căn cứ trả lời; không dùng quy định của tổ chức thật hoặc tái tạo đề thi. Phiếu mốc khác dữ kiện bài đọc, không sao chép mười câu kiểm của library. Phần viết tái dùng bài hiện có; hai mẫu chuyển chuyện Lan sang tin nhắn/email, tách nguyên nhân lỡ tàu khỏi lý do bận lịch mới. Script đếm 30/49 từ theo khoảng trắng và kiểm timeline/rubric; không tự nhận đã chấm ngôn ngữ tự do. Không thêm URL ngoài cần xác minh trong lô này. Giữ Grad/10 stem chưa được duyệt.

# Bậc 6: phiếu nội bộ và phản hồi mới

Phiếu tích hợp 30 câu và phản hồi Mai/bà Becker là nội dung giả nguyên gốc, không tái tạo đề Goethe. Không bổ sung quy định kỳ thi mới; các guide giữ việc phân biệt bài nội bộ với nguồn chính thức. Đã làm rõ giờ mở văn phòng thứBa để câu hỏi lịch thứTư không suy từ phát biểu lịch chung. Datetime xác nhận90phút đọc và phép tính21/30=70%; đó không phải kiểm năng lực giao tiếp. Dự án cập nhật sản phẩm bậc5 khi có bằng chứng mới, không tạo lỗi giả hoặc nhân bản một bài giảng viết. Không thêm URL ngoài trong lô này.

# Ánh xạ ngân hàng và lịch tháng

125 câu được đọc từ nguồn hiện tại và gắn bậc sở hữu chính; các đoạn reading giữ sau kiến thức bậc4, không suy câu difficulty1 là phù hợp đầu khóa. Bảng thiếu là phép chiếu cộng thêm giữ nhãn cũ, không chứng minh nhãn đã hiệu chỉnh hoặc câu mới đã được tạo. Không sửa stem/back/deck; không thêm nguồn ngoài.

Lịch tháng dựa trên ngân sách kiểm bằng số học và tham chiếu trực tiếp worker/month.ts,src/screens/Month.tsx,scripts/seed.mjs: bốn learn khác sáu path lesson; chỉ số words là thẻ đã ôn; mastery là điều kiện lịch ôn; mock cao nhất lấy toàn lịch sử. MonthScreen render GET fixture kiểm hiển thị, không kiểm phép tổng hợp SQL với database hoặc kết quả học thật. Các sai khác UI còn tồn tại được nêu trong month-review.md/code-review-proposals.md, không giấu bằng nhãn passed của render.

# Review difficulty theo yêu cầu tác vụ

Đối chiếu125 nhãn với mục tiêu/căn cứ đã review; bốn câu vốn mức3 chỉ yêu cầu chọn dạng/nhận diện nghĩa quen thuộc nên đã hạ nhãn có lý do. Không đổi stem, đáp án, type hoặc ID; không nâng câu khác lên3 để bù tỷ lệ.10 stem chờ quyết định được giữ nguyên hoàn toàn trong lô này, không dùng qua mốc mới. Chuỗi kiểm so sánh nguyên bản →hai stem đã duyệt →40 sửa trường ngoài ID →bốn difficulty, giữ receipt cũ và kiểm các hash trước/sau riêng.

Worker-core và375 lượt render đã chạy lại trên SHA ngân hàng mới; probe essay không gọi model thật. Phân bố mới54/70/1 và số câu đủ điều kiện theo đề xuất50/65/0 không phải kết quả tâm trắc; chỉ kết luận chưa đủ tác vụ khó. Không có nguồn ngoài hoặc ví dụ ngôn ngữ mới cần xác minh trong lô này.

# Nguồn đầu vào và tác vụ của13 câu bậc1

Nguồn đều đã có trong track: phát âm/chữ, bảng Präsens, giới thiệu/khung câu, số/giờ và deck chào hỏi/gia đình. Không đưa Perfekt,cách hoặc mệnh đề phụ chưa dạy vào câu mới. Mã0408 và phiếu tên là dữ kiện giả,không liên hệ người thật; câu nhận diện chữ/số không được gọi là đo nghe/phát âm. Các quy tắc Sie/sie dựa ngữ cảnh đã có trong bài,không suy từ chữ hoa hoặc tuổi người nhận.

G50 đã thay các distractor có thể thành câu hỏi nhắc lại hoặc trật tự đánh dấu bằng lỗi/chức năng rõ ràng trước nghiệm thu; giữ stem/ID và125 câu cũ. Ledger ghi các lần sửa nháp,hash sau cuối khớp grader/render hiện tại. Bốn lựa chọn và lời giải từng câu được review về điều kiện đề bài và nhiễu. Nhận diện cùng kiến thức trong bài học/cuối khóa là ôn theo nhiệm vụ; không tự khẳng định đã chứng minh không trùng ý toàn track. Không có URL ngoài mới trong lô này.

# Nguồn và điều kiện của17 câu bậc2

Chỉ dùng cách/đại từ/tiền tố/modal/phủ định đã học. G56 tham chiếu đúng bước learn có Kinder→Kindern và ngoại lệ-n/-s; G58 giới hạn thứ tự trung tính khi hai đại từ không nhấn; G59 giữ hai hướng hành động và cách xưng Sie; G60 dùng quy định giả không bắt buộc/bắt buộc/bị cấm. V54 chỉ kết luận từ noch nicht/nicht mehr/nie,không tự bảo đảm ai sẽ tới. Không có quy định tổ chức thật hoặc URL ngoài mới.

Các câu được gán bậc2 sau cả cases và verbs; không tự dùng câu có modal làm mốc chapter cases trước khi dạy modal.17 ID mới không giao với138 ID trước lô; toàn bộ138 câu trước đó giữ nguyên mọi trường. Đã bỏ câu dẫn không liên quan khỏi lời giải mới V52,ghi refinement trong receipt và chạy lại grader/render/validate trên SHA cuối. Soát render nguồn chỉ được chốt khi tiến trình terminal và hash trùng nguồn hiện tại; không dùng receipt của lần render trước làm bằng chứng cho nguồn mới.

Ba nhãn khó mới là đánh giá yêu cầu phối hợp dữ kiện,không phải kết quả tâm trắc. Các câu thành phần/tích hợp được phân biệt mục tiêu trong báo cáo; không kết luận không trùng ý toàn track khi ba nhóm cũ còn chờ stem. Renderer/bộ chấm vẫn dùng fixture/stub đã ghi rõ,không kiểm Worker/D1/provider sống. Các file library/learn không bị sửa trong lô này.

# Nguồn và đối chiếu20 câu bậc3-core

Chỉ dùng nguồn số/giờ,cách,đại từ,modal,tiền tố,nghề/sức khỏe,sở thích và sáu bài tình huống đã có. G63 dùng khung Wann+modal; G65 dùng Wem theo gehören; G66 số nhiều và seit gestern ở hiện tại; G69 phân biệt chuyển động bên trong/nơi đi vào/zu cố định; G70 kết hợp hai nhóm người nhận với sở hữu và động từ tách. Không đưa quy tắc đuôi tính từ hay thì mới vào điều kiện bậc3.

Ba đoạn đọc giả không sao chép tin đăng hoặc quy định ngoài đời,không thêm URL ngoài. Câu cùng đoạn dùng chung nguồn nhưng đo mục tiêu khác nhau. Reference checker đọc bảng áo bằng regex rồi áp điều kiện màu/cỡ/tiền; kiểm giao khoảng giờ và15phút vượt cuối lịch. Không diễn giải nguồn không ghi giá thành miễn phí hoặc cho phép thử thành đã mua. Các phép kiểm dữ kiện không phải bộ hiểu ngôn ngữ độc lập; semantic review từng câu nằm trong receipt và bảng báo cáo,ba nhóm cũ vẫn chờ stem.

Chuỗi kiểm nguồn175 câu và ảnh mới được đối chiếu sau khi renderer terminal; các checker pha138/155 dùng snapshot và runtime giữ riêng,không lấy ảnh mới ghi đè bằng chứng cũ. Các file library/learn không đổi trong lô này; không tự nhận đã chạy lại toàn sơ đồ chỉ vì đã chạy bank render. Không seed/deploy.
# Bổ sung nguồn và giới hạn — B3 vocabulary A

24 tác vụ mới tái dùng bài thực hành bậc3 và deck từ vựng hiện có; receipt ghi nguồn/bài ôn và mục tiêu từng câu. Giá/lịch/bảng cỡ/quy tắc là dữ kiện giả định của bài, không phải khẳng định về dịch vụ hoặc hợp đồng thật. Không thêm URL ngoài. Mô hình số học/lịch đọc trực tiếp stem, không thay thẩm định ngôn ngữ hoặc độ khó thực nghiệm.

175 câu trước lô giữ nguyên nội dung/ID,24 ID bổ sung. Kiểm nghiệm UI dùng fixture,worker-core dùng grade/normalize thật trong VM; không gọi AI/D1 sống. Registry và bản chụp pha ngăn sử dụng nhầm bằng chứng lịch sử cho nguồn hiện tại. Báo cáo chi tiết: [b3-vocab-a-question-additions.md](b3-vocab-a-question-additions.md). Không seed/deploy; các ngoại lệ stem/front chưa được duyệt vẫn giữ nguyên.

# Bổ sung nguồn và giới hạn — B5 reading

Tám văn bản G–N tự biên soạn,mỗi văn bản bốn mục tiêu,không lấy một đề thi thật làm mẫu sao chép. Quy trình,tuổi,lịch,giới hạn và yêu cầu tư liệu chỉ là dữ kiện giả trong bài. Không chuyển thành quy định pháp luật/an toàn chung,nội quy dịch vụ thật hoặc lời khẳng định về quyền dùng mọi ảnh Internet. Không thêm URL ngoài. [Báo cáo](b5-reading-question-additions.md) ghi toàn văn,bản dịch,32 ID,mục tiêu và lý do khác tác vụ gần nhất.

Đã bổ sung nhận diện câu quan hệ die ở bài chuẩn bị trước khi dùng đoạn J,cùng các cụm annehmen/frei werden/als Entwurf gespeichert. Bài cũ được giữ bằng phép thêm nội dung có receipt và hash,trừ metadata thời lượng12→16phút; ID/slug và đáp án cũ không đổi. Bản sửa render lại ba chế độ; bằng chứng lịch sử vẫn giữ nguyên và được đối chiếu qua phiên bản trước của receipt. Không sửa code app hoặc field schema câu hỏi.

32 câu mới giữ258 câu trước ở mọi trường/ID. Mô hình tham chiếu kiểm phạm vi quy trình,khoảng tuổi,oder/und,cập nhật theo công đoạn,giới hạn điều chưa nêu và bài nộp hai phần; không giả làm bộ phân tích tiếng Đức độc lập. Runtime580 lượt chính,870 lượt React với HTTP fixture;10 essay stub không đánh giá AI thật. Nguồn render14 learn/40 library hiện tại được đối chiếu sau bản sửa; không có nhóm đoạn dài trùng nguyên văn,không suy ra mọi trùng ý đã hết. Không seed/deploy; mười đề xuất stem và front Grad còn treo.

# Bổ sung nguồn và giới hạn — B5 writing

Bảy nhiệm vụ viết tự do dùng bài library a2-writing-and-messages và learn schreiben-a2-vorlagen về mục đích,du/Sie,lời nhờ,lời chào/kết và tự sửa. Vorbereitet/geschickt và quá khứ đã học ở bậc trước. Tình huống/ngày giờ/tên đều giả định; không gửi thư,tin thật hoặc thêm URL ngoài. Đề mới chỉ ra trường đã biết/chưa biết,phản hồi sai cần sửa hoặc lịch đã cập nhật,không chỉ đổi tên/giờ của ba đề essay cũ. Mảnh gợi ý có dịch Việt,không ép khớp toàn bài mẫu.

Receipt giữ251 câu trước ở mọi trường/ID và ghi7 ID thêm. Canonical checker mở rộng riêng schema essay trong writing,rubric chuỗi,không có options; helper vẫn kiểm nguyên chuỗi nguồn trước/đã duyệt/sửa trường/difficulty/các lô thêm. Mẫu nhập theo ID là dữ liệu kiểm textarea và việc truyền rubric,không phải API chấm bài học sinh. Ba đề/rubric cũ không sửa. Bằng chứng pha258 giữ riêng cùng các pha trước.

Runtime516 lượt chính,10 essay chuyển đúng stem/rubric/response tới stub8/10,774 lượt React với phản hồi fixture; không D1/provider sống hoặc AI thật. Kiểm rubric cộng điểm,độ dài/checklist và đối chiếu thủ công mẫu nhập không tự chứng minh mô hình chấm tiếng Đức đúng. Không seed/deploy. Xem [báo cáo từng đề](b5-writing-question-additions.md); bậc5 còn32 reading,các đề xuất stem/front vẫn treo.

# Bổ sung nguồn và giới hạn — B4 vocabulary/reading

19 tác vụ mới dùng ngữ pháp/từ đã học đến bậc4. Đã đối chiếu angerufen,vorgestern,geblieben trong hai bài Perfekt; vorbereitet/anprobiert ở deck động từ tách; verloren/gefunden/wusste ở deck động từ; gốc konnte/wollte trong Präteritum; so sánh và weil/wenn/ob/wann/dass trong các bài bậc4. Source chính trong receipt đi kèm nguồn bổ sung ở checker,không xem việc file tồn tại là bằng chứng đã dạy đủ. Các từ cần chú giải trong văn bản được ghi ngay tại đề; không đòi bài chiến lược đọc bậc5 làm điều kiện ẩn.

Ba đoạn D/E/F là văn bản tự viết,giá/lịch/quy định địa điểm đều giả định. Không thêm URL ngoài hoặc tái tạo đề thi thật. Bản dịch đối chiếu ở [báo cáo](b4-context-question-additions.md) ghi mỗi đoạn một lần; các câu chia sẻ nguồn có mục tiêu riêng,không đếm thành nhiều văn bản. Lời trích của Emil làm rõ người nói; siebzehn tránh mơ hồ5/17giờ; trường khả năng của V109 ghi rõ chưa báo kết quả,không kết luận phổ quát về konnte.

Receipt giữ232 câu trước ở mọi trường/ID và ghi19 ID thêm. Runtime pha251:502 lượt chấm chính,753 lượt render dùng worker-core/React thật với HTTP fixture,không D1/provider sống; essay stub,không chấm chất lượng AI thật. Catalog kiểm19 ngữ cảnh đọc và đủ thành viên từng nhóm,không tự chứng minh mọi trùng ý đã hết. Ba nhóm cũ còn chờ thay stem,mười đề xuất ID và front Grad chưa áp dụng. Không seed/deploy; chưa nghiệm thu toàn track hoặc người học đã đạt bậc.

# Bổ sung nguồn và giới hạn — B4 grammar

Mười tác vụ dùng các bài Perfekt, mệnh đề phụ, đuôi tính từ và chọn thì đã review, cùng quy tắc Dativ số nhiều ở cases-patterns-and-practice. Không thêm URL ngoài hoặc yêu cầu ngữ pháp bậc sau. Đã đọc và đối chiếu mẫu cụ thể: telefoniert; in einer kleinen Stadt; dass das; hai nghĩa/cấu trúc fahren; eingekauft/ausprobiert/bezahlt; weil đầu câu; giữ từ hỏi W hoặc ob; gute Bücher/den guten Büchern; musste/hatte kết hợp bin aufgestanden. Danh sách đáp án kiểm script là ghi nhận review thủ công,không giả làm bộ phân tích ngôn ngữ độc lập hoặc đo difficulty bằng người học.

Receipt bảo vệ222 câu trước ở mọi trường và ID,ghi10 ID bổ sung. Có một chỉnh khoảng trắng trong explanation G74 của lô đang biên soạn, ghi trước/sau; stem/ID không đổi. Bằng chứng cuối chờ render hoàn tất rồi so hash nguồn sau sửa,không dùng kết quả của bản trước để nhận bản sau. Runtime464 lượt chấm chính và696 lượt render dùng worker-core/React thật với phản hồi fixture,essay stub; không tích hợp D1/provider sống hoặc gọi AI. Xem [báo cáo từng câu](b4-grammar-question-additions.md). Không seed/deploy; chưa nghiệm thu toàn bậc hoặc các nhóm trùng ý cũ đang treo.

# Bổ sung nguồn và giới hạn — B3 vocabulary C

Ba tác vụ mới dùng đoạn cơ thể/lịch hẹn, sở thích/năng lực và thẻ Ferien/Urlaub đã dạy trước mốc. Schulferien có chú giải. Không thêm URL ngoài. Lời khai cơ thể là dữ kiện luyện ngôn ngữ,không chẩn đoán hoặc hướng dẫn điều trị. Mô hình đối chiếu đọc các trường từ stem: chỉ mục1 có seit gestern; hai thứ tự đọc/nghe nhạc đều tương thích khi đạp xe thích nhất; lịch nghỉ bố/mẹ có hợp14 ngày nhưng giao rỗng. Mô hình không tự thẩm định mọi sắc thái tiếng Đức hoặc độ khó thực nghiệm.

Receipt bảo vệ219 câu/ID trước lô và ghi ba ID thêm. Runtime pha222 giữ riêng:444 lượt chấm chính,666 lượt render,không ghi D1/AI sống. Kiểm bằng chứng sơ đồ/library xác nhận hash nguồn hiện tại khớp; không tạo sơ đồ mới hoặc lấy kiểm câu hỏi làm kiểm sơ đồ. Không seed/deploy. Vocabulary bậc3 đạt mục tiêu số lượng nhưng ba stemV13/V20/V38 vẫn treo; V28 không đếm lại vì thuộc bậc1. Xem [báo cáo từng tác vụ](b3-vocab-c-question-additions.md).

# Bổ sung nguồn và giới hạn — B3 vocabulary B

20 tác vụ tái dùng các bài bậc3 hiện có, không thêm URL ngoài. Nghĩa từ được đối chiếu trực tiếp với đoạn nguồn: Ingenieur/bei einer Firma/im Büro; Kollegin; vereinbaren; wiederholen; auf den Namen; am liebsten; cụm Rad fahren/Gitarre spielen; schwimmen gehen; regnet/bewölkt; schwer theo hai ngữ cảnh; schmutzig/voll/zu; besichtigen/Aufzug. Vorhanden được chú giải tại câu. Không yêu cầu Perfekt hoặc Nebensatz chưa dạy.

Mô hình tham chiếu kiểm dữ kiện trong stem:12,40 trên hóa đơn tương ứng hai súp nhưng yêu cầu chỉ một, sửa thành7,20 và thừa7,80 từ15; chỉ tinC ghi đủ thang máy/điện trong giá; xác nhận có sai phòng/số người nhưng đúng ngày; cập nhật A đến11:12 không tự dời B khởi hành11:05. Đây là giá/lịch giả, không cung cấp thông tin vận hành/đặt chỗ thật. Mô hình và render không chứng minh độ khó thực nghiệm hoặc chất lượng phát âm/nghe/nói.

Receipt ghi20 ID mới, bảo vệ199 câu trước ở mọi trường. Runtime pha219 và bằng chứng lịch sử giữ riêng; không có ghi D1,seed/deploy. Xem [báo cáo từng tác vụ](b3-vocab-b-question-additions.md). Ba nhóm trùng ý cũ vẫn chưa được áp dụng thay stem; không tuyên bố đạt yêu cầu không trùng toàn track.

