# Review fr theo bậc

## A1: phần đã đọc và sửa

Đã rà sâu tám library gốc và tám learn tương ứng, bổ sung năm library A1.
Đợt biên soạn và kiểm phần viết/render A1 đã hoàn tất; chưa phải đánh giá người
học đạt đủ bốn kỹ năng. Giữ slug,
ID lesson và node/edge diagram. Các thay đổi chính:

| Bài | Vấn đề cũ | Sửa và thực hành bổ sung |
|---|---|---|
| articles-definis-indefinis-partitifs | Mọi danh từ cần mạo từ; sau aimer luôn xác định; mọi phủ định đổi de | Phân biệt ma/deux/zero article; un café/du café/le café; phạm vi phủ định, đối chiếu, être và ne… que; sáu tình huống có giải thích |
| genre-et-nombre | Mọi -eu/-al cùng quy tắc; số nhiều chỉ nghe qua mạo từ; giống ngữ pháp suy giới tính | Pneus/bals/festivals, animal/animaux; personne/victime; bel/belle, vị trí tính từ theo nghĩa; bài hòa hợp có đáp án |
| etre-avoir-aller-faire | Tần suất không nguồn; mọi nghề có mạo từ bị gạch sai | Chọn vai être/avoir/aller/faire, tuổi/vị trí/hiện diện; nghề có mô tả; sửa ngôi và câu đúng cần giữ |
| verbes-er | 90% không nguồn; mọi -er dùng avoir; nghe được số từ ils; nous luôn giữ gốc | Mẫu parler, mangeons/commençons, arriver/rester dùng être ở cách dùng cơ bản; homophone il parle/ils parlent; lời phân công và bài sửa |
| negation | Moi non plus sau câu hỏi khẳng định; jamais = pas encore; si cho mọi câu hỏi phủ định | Chọn nghĩa và phạm vi, personne làm chủ ngữ, hai cách đáp si/non, bài điền có đáp án |
| questions | Đảo ngữ luôn lịch sự nhất; thêm t chỉ từ chữ nguyên âm; không xét mục đích hỏi | Cấu trúc riêng, est-il/prend-elle/convainc-t-il; nguyên nhân khác mục đích; hỏi giờ/nơi/người và sửa mẫu |
| prepositions-de-lieu | Dans bắt buộc không gian kín; mơ hồ nước nguyên âm/số nhiều; địa danh tuyệt đối | Dans le parc, aux États-Unis ưu tiên số nhiều, giới từ theo tên, vị trí và thông tin chưa biết; không ép y khi chưa học |
| prononciation-liaison-nasales | Vin/vain bị coi hai âm khác; mọi chủ ngữ danh từ cấm liaison; CaReFuL và r là luật | Sửa đồng âm, liaison tùy chọn danh từ số nhiều, enchaînement, biến thể âm mũi; phân biệt /z/ liaison với /s/ của sont; luyện có bản thu |

Nguồn đặc biệt về phủ định, liaison và t euphonique đã đối OQLF; không sao chép
bài nguồn, các tình huống và lời giải là ví dụ gốc. Library phát âm được viết lại
để bỏ mẹo quá tuyệt đối và nêu rõ TTS trình duyệt không là bản thu/điểm phát âm.

Tám learn sửa cùng các điểm trên, giữ hình nhưng sửa narrative/key/check. Bỏ
distractor Une voiture petite vốn có thể đúng theo ngữ cảnh; kiểm cấu trúc thay
cho “cách lịch sự nhất”; câu hỏi nước có phạm vi rõ. Render A1 hiện hành đạt:
8 learn/124 trạng thái, motion cả tám, 0 geometry issue/page error; 13 library/39
trạng thái desktop/mobile/dark không tràn. Có source hash để phát hiện evidence cũ.

## ID và kiểm chứng chấm text

88 dòng gốc chỉ có 87 ID câu hỏi. Gộp hai dòng Hier, nous ___ au cinéma. cùng ID,
không migration, giữ đáp án và thống nhất difficulty 2. So tập ID giữ đủ 623 thẻ,
31 lesson, 15 library và 12 learn gốc. Trong 87 ID câu gốc, giữ 85 và thay đúng hai
đã được duyệt; không có thay ID ngoài phê duyệt. Bảng actual old→new nằm trong
question-review-decisions.md và approved-question-migrations.json. Vocabulary số 70 bỏ biến thể thiếu
gạch nối, giữ stem/ID. Năm text explanation nêu chính sách chính tả.

Probe chạy chính hàm normalize trong worker, không tự viết bản mô phỏng: bảy case
đạt, accent được giữ, dấu nháy giữa từ không tự đồng nhất. AI prompt yêu cầu dấu
phụ nhưng chưa gọi AI. Không ghi đây là kiểm end-to-end của chấm bằng mô hình.

## Bổ sung bài giảng và thực hành A1

| Bài mới | Giải thích chính | Thực hành có lời giải/bằng chứng |
|---|---|---|
| Présent -ir/-re | Finir không đại diện mọi -ir; attendre khác prendre; peux + nguyên mẫu | Sáu câu chọn dạng, lời nhắn theo tình huống và lý do sửa |
| Possessifs/démonstratifs | Ngôi người sở hữu khác giống vật; mon amie, cet hôtel; leur xét ngữ cảnh | Sáu tình huống, không suy giống người sở hữu từ sa |
| Số/ngày/giờ | Đọc 12/24 giờ, demie, số ghép; avant là trước hạn | Notice gốc thứ bảy 20/02/2027, 10–12 giờ, ngày/hạn/phòng và thông tin chưa biết |
| Lab đăng ký | Mục đích, người nhận, hỏi điều chưa biết; sửa dữ kiện trước lỗi dạng | Form + email 50–70 từ, model 56 từ, năm lỗi minh họa, rubric 4×2 và log v1/v2 |
| Consigne/tự đánh giá | Chọn đúng đầu ra; đúng/sai/chưa biết khác nhau; ôn không phải điểm lần đầu | Ví dụ form prénom/nom/ville, thông báo và rubric; không bịa format DELF đã xác minh |

Đã đọc toàn bộ trường của 340 thẻ gốc trong 11 deck ưu tiên A1; mỗi thẻ có bản
ghi giữ/sửa (card-review-base/family-adjectives/topics.json). Sửa IPA quinze,
dix-sept, SMS; làm rõ aîné/cadet, personne, libre/gratuit, carrefour, menu/pâtes,
nghĩa/vùng của tên bữa ăn. Giữ toàn bộ front; gắn A1/A2 theo nhiệm vụ học, không
tự gọi đó là phân loại từ vựng CEFR chính thức. 50 thẻ mới chia hai deck 25 thẻ,
tập trung cấu trúc và phát âm, có IPA/ví dụ kèm dịch. Quá khứ trên thẻ A1 được ghi
đọc trước A2, không là điều kiện qua mốc A1.

Đã review 87 ID câu gốc, sửa đáp án/distractor/rubric và phân loại bậc; thêm 40
quiz và một essay A1. Bốn form A1 có 66 ID không giao nhau, difficulty 33/26/7;
ba checkpoint 12 câu/15 phút đạt 9/12, gate 30 câu/40 phút đạt 21/30. Project đạt
6/8, không tiêu chí 0, đủ form/độ dài/log; không dùng quiz bù bài viết thiếu.
App chưa lọc bậc: chọn form theo assessment-map.md, không gọi mock ngẫu nhiên là
form A1. Điểm nội bộ không là điểm DELF/CEFR.

check_a1_structure.py đã kiểm hash hiện hành của toàn bộ evidence A1, form và
tham chiếu, checklist/path, 340 nhật ký thẻ, 56 từ model, ngày/thời lượng notice.
Audit ID độc lập giữ mọi ID ngoài đúng hai replacement đã duyệt; exact-normalized
front/stem trùng bằng 0. Chưa dùng kết quả này để khẳng định không còn trùng ý ở
283 thẻ hoặc phần A2/B1/B2 chưa review.

## Còn phải làm

Curriculum B2. A1/A2/B1 đã có nội dung,form/path/project ở các đợt cuối báo cáo.
Lượt review từng thẻ gốc
đã hoàn tất ở cuối báo cáo; các con số còn thiếu trong từng đợt là lịch sử đợt đó.
Hai bài chuẩn bị futur simple/relative đã được bổ sung ở đợt deck dưới đây. Library/learn A2 gốc đã review xong ở đợt hai. Việc nghe
nguồn thật và ghi âm của người học chưa được thực hiện/thẩm định ở đợt này.
FEI trả HTTP200 nhưng body ERR-BOT-403 nên không tính là đọc được tài liệu; nguồn
và giới hạn ghi trong source-audit.md. Không seed/deploy.

## A2 — đợt đầu: nền tảng kể lại và hướng dẫn

**A2 chưa hoàn tất.** Giữ slug/ID gốc, sửa ba library và hai learn; thêm một
library và một path lesson về động từ phản thân trước phần ứng dụng liên quan.
Không thêm thẻ/câu hoặc thay stem ở đợt này.

| Bài | Vấn đề trước review | Sửa và thực hành |
|---|---|---|
| passe-compose | Xếp hạng “quan trọng nhất” không nguồn; danh sách 17 bị hiểu là đầy đủ; être/phản thân bị quy hòa hợp quá rộng; gạch Je suis levé dù có thể là trạng thái đúng | Chọn trợ động từ theo cách dùng, courir/nager dùng avoir; Nora est sortie/a sorti les carnets; phân biệt avoir/COD/phản thân; sáu câu có lời giải và log bốn câu |
| futur-proche | Gán độ chắc chắn; futur simple chỉ trang trọng/viết; gần/xa thành ranh giới; nguyên mẫu phủ định bị gạch mọi trường hợp | Dự định khác kết quả; năm sau vẫn có thể dùng vais; venir de Lyon khác venir d’envoyer; ba trạng thái cùng nhiệm vụ, năm câu tự kiểm |
| imperatif | Khái quát bỏ s và y/en quá rộng; đại từ moi/toi bị coi luôn như nhau; câu hỏi có chủ ngữ bị coi lỗi | Bảng tu/nous/vous và être/avoir/savoir; Vas-y khác Va en acheter; khẳng định/phủ định và Donne-m’en; sáu câu có lời giải, hướng dẫn bốn bước |
| verbes-pronominaux-a2, mới | Chưa có bài chuẩn bị cho cấu trúc đã dùng trong PC và một số thẻ | Nous nous préparons, allons nous préparer; reflexive/reciprocal/fixed nghĩa; s’est lavée/s’est lavé les mains/se sont parlé; sáu câu có lời giải và ba câu đầu ra |
| learn passe-compose-lesson | Chuyển động mặc định être; hòa hợp với être không giới hạn; nhận định câu sai thiếu ngữ cảnh | Bảy bước theo nghĩa; đối sortir nội/ngoại động; bốn check có một đáp án rõ, không dùng câu có thể đúng nghĩa khác làm bằng chứng tuyệt đối |
| learn futur-proche-en-train-de | Khẳng định phủ định nguyên mẫu luôn sai; sắp như điều kiện bắt buộc; chưa tách trạng thái với kết quả | Bảy bước dự định/đang/vừa; ba check, bỏ distractor phủ định dễ mơ hồ; không suy người nhận đã đọc thư |

23 mục bài tập library đã được giải và rà thủ công trong bài; đây không là kết
quả một bộ chấm ngữ pháp tự động. Bảy check của learn được review đáp án/distractor;
script chỉ kiểm cấu trúc bốn lựa chọn, index và các tham chiếu, không tự xác minh
chân lý ngôn ngữ bằng cách đối một đáp án tự soạn.

Lượt render đầu có **18 lỗi chồng nhãn** en ce moment với node trong futur proche.
Đã chuyển cụm sang chú thích bước và chạy lại cả hai bài: báo cáo final-first-diagrams
đạt **30 trạng thái, 0 geometry issue, 0 page error, motion 2/2**. Báo cáo first-diagrams
thất bại được giữ để truy vết; không dùng nó làm chứng nhận đạt. Bốn library đạt
12 trạng thái desktop/mobile/dark. check_a2_first_batch.py đối hash file hiện hành.

Audit giữ nguyên mọi ID ngoài đúng hai câu đã được duyệt ở đợt trước. validate
và content:check đều exit 0; chưa seed/deploy. Bài học mới không gọi AI, gửi thư
thật hoặc dùng nhật ký giả định làm bằng chứng buổi học đã diễn ra trong thực tế.

## A2 — đợt hai: đại từ, so sánh và lời nhắn theo nguồn

Giữ mọi slug/ID gốc; không thêm câu hỏi/thẻ ở đợt này. Đã review nốt bốn library
và hai learn A2 gốc, thêm một library/lesson chuẩn bị imparfait.

| Bài | Vấn đề trước review | Sửa và bằng chứng thực hành |
|---|---|---|
| pronoms-cod-coi | COI bị giới hạn à/người; mọi à + người thành lui; mọi đại từ trước động từ chia | Vai theo mẫu động từ, penser à elle khác lui répondre; vị trí hiện tại/quá khứ/nguyên mẫu/impératif; sáu tình huống có giải thích |
| y-et-en | Người/vật thành luật tuyệt đối; nhìn mọi de đều chọn en; lượng dễ bị bỏ | Nơi đến/nguồn, les carnets de Nora khác lượng bất định; en có thể chỉ lượng người; sáu câu có đáp án, giữ số hai/ba |
| comparatif | Pire bị xếp tần suất không nguồn; métro/taxi và khí hậu khái quát; thiếu phạm vi | Tính từ/trạng từ/lượng, meilleur/mieux và giới hạn so sánh nhất; bảng ba phòng giả định, nhóm 10/ngân sách 25€ chỉ C phù hợp; sáu câu tự kiểm |
| delf-a2-strategie | 60–80 thành khung thi chung; quota từ nối; hỏi lại luôn không trừ điểm; lịch tám tuần dễ bị hiểu cam kết | Tách consigne và điểm nội bộ, loại bằng chứng cho bốn kỹ năng, lịch có phản hồi; bốn nhận định tự kiểm, không khẳng định đã xác minh format FEI bị chặn |
| imparfait-et-recits-a2, mới | Thẻ/câu và mẫu viết dùng imparfait nhưng thiếu bài chuẩn bị | Nous stem/être, étudiions/mangions, trạng thái/thói quen và cách nhìn trọn sự kiện; sáu câu có lời giải, không suy mưa dừng khi người đến |
| learn pronoms-cod-coi | Luôn trước động từ chia; à + người tự thành lui; hòa hợp coi luôn không nghe được | Bảy bước và bốn check; vai/động từ/vị trí/tham chiếu; sửa nhãn sơ đồ thành hiện tại và ví dụ parler à có giới hạn |
| learn ecrire-message-delf-a2 | Khung năm phần áp mọi đề; mẫu ngắn dưới 60; kết À bientôt bị xem sai chung; hiện tại kể chuyện bị coi sai vô điều kiện | Đề và log giả định liên quan atelier A1, mẫu gốc 68 từ, dịch, kiểm nghĩa trước dạng; ba check nêu rõ quan hệ/thì cần dùng; liên kết bài imparfait trước |

Có **28 mục bài tập library** ở đợt này (6+6+6+4+6), được giải và rà thủ công;
bảy check learn được rà đáp án/distractor. Script không là bộ chấm ngữ pháp tự
động: nó kiểm độ dài mẫu và tự tính lại bảng phòng để xác nhận điều kiện nghiệm
thu số, cùng cấu trúc/evidence. Không dùng đáp án tác giả tự soạn làm bằng chứng
một mô hình đã hiểu tiếng Pháp hoặc người học đã đạt A2.

Render cuối: toàn bộ **12 learn/186 trạng thái/motion 12 bài**, **22 library/66
trạng thái** đạt. check_current_render.py đối tập file đầy đủ và hash từng nguồn.
Với learn viết, dùng final-writing-diagram thay bản trước khi thêm liên kết
imparfait; với futur proche dùng bản sửa lỗi nhãn, không dùng lượt thất bại.
Không mất ID ngoài hai câu đã duyệt ở đợt trước. validate/content:check đều 0,
không seed/deploy. A2 còn 283 thẻ gốc, bài chuẩn bị futur simple/relative clauses
và form/project/checkpoint; B1/B2 vẫn còn trong kế hoạch.

## A2 — review 139 thẻ và hoàn tất bốn bài chuẩn bị

Đọc mọi trường của bốn deck (26 grammar, 35 adverbes, 42 verbes-2, 36 phrases),
sửa 52 thẻ, giữ toàn bộ front. Nhật ký mỗi thẻ ghi trường thay, trước/sau, lý do;
thẻ giữ nguyên cũng có hàng review. check_card_review.py đối log với file thật,
không tự suy IPA/ngữ nghĩa đúng chỉ từ việc schema đạt.

| Nhóm | Điểm được sửa/làm rõ |
|---|---|
| Grammar | COD/COI theo cấu trúc, lượng en, futur proche, ngoại lệ être của imparfait; phạm vi so sánh/phủ định/si; relative qui/que theo vai; thứ tự đại từ theo loại câu |
| Adverbes | Phân nhiệm vụ souvent/parfois và déjà/pas encore; seulement không tự có nghĩa còn; entre không giới hạn hai; depuis theo mốc quy chiếu, pendant không khóa vào quá khứ |
| Verbes-2 | Suis của suivre khác être; plaire/pleuvoir cùng plu nhưng khác nghĩa/vai; falloir có nhiều thì; descendre chọn trợ động từ theo cách dùng; se laver les mains không hòa hợp máy móc; assieds/assois đều được công nhận |
| Phrases | Sửa IPA entendu thiếu âm/âm tiết; thêm IPA còn thiếu; giữ biến thể malheureusement có nguồn; chọn cách đọc giữ âm mũi mon/ton thường dùng nhưng không gạch biến thể cũ; register và mẫu conditionnel có giới hạn |

Các cặp nhiệm vụ chồng được xử lý trong semantic-review.md. Không dùng việc mọi
front khác nhau để kết luận không có trùng ý. Deck connecteurs chưa review nên
những chồng lấn với adverbes còn được ghi chờ xử lý trong cùng lượt tiếp theo,
không tuyên bố hết trùng toàn track.

Hai bài chuẩn bị mới đều có sáu mục tự kiểm có lời giải:

- Futur simple/si: sáu đuôi và gốc thường dùng, phân biệt futur proche theo cách
  trình bày, si điều kiện khác si câu hỏi gián tiếp, lời hứa chưa là kết quả.
- Relative qui/que/où: khôi phục hai câu, vai chủ ngữ/COD/nơi-thời gian, không
  chia người/vật, không lặp đại từ, hòa hợp và tham chiếu mơ hồ.

Thêm đúng hai lesson 25 phút, xếp bài COD/COI trước relative và impératif có đại
từ; giữ toàn bộ ID lesson gốc. A2 hiện 21 lesson, còn bốn checkpoint + project
để đạt 26 lesson theo blueprint. Form A2 chưa được tạo.

Toàn bộ file hiện hành được đối evidence: 24 library/72 trạng thái, 12 learn/
186 trạng thái/motion 12 bài đạt. Không thay thêm ID câu hoặc thẻ; hai migration
câu hỏi đã được duyệt ở đợt trước là ngoại lệ duy nhất. Không seed/deploy.

## Hoàn tất lượt review 20 deck gốc

Đã đọc từng trường của 144 thẻ cuối, sửa 51 và giữ 93 thẻ; không đổi front.
Nhật ký card-review-final-topics.json có cả hàng giữ nguyên và hàng sửa.

| Deck | Đã đọc | Sửa tiêu biểu |
|---|---:|---|
| fr-sante | 31 | Jambe thường ngày/giải phẫu khác phạm vi; pied dịch rõ bàn chân; ví dụ thuốc không đưa liều vô định; guérir diễn đạt hy vọng thay hứa kết quả |
| fr-travail | 28 | Đủ IPA hai dạng nghề/sinh viên và l’élève; l’e-mail; lịch lương gắn hợp đồng giả định; không tự tạo tên đại học thực |
| fr-vetements | 32 | Jupe không bắt buộc ngắn; ví dụ mùa hè/soldes có ngữ cảnh; liaison en espèces; essaie/essaye; rouge số nhiều vẫn rouges |
| fr-voyage | 28 | Vacances số nhiều trong nghĩa kỳ nghỉ; visa không nêu quy định nhập cảnh vô định; double không tự là hai giường; inclus có phạm vi, complet có nhiều nghĩa |
| fr-connecteurs | 25 | Car/lorsque không bị khóa vào văn viết/trang trọng; pourtant theo kỳ vọng, après theo vai; ensuite/chuỗi ba bước khác nhiệm vụ; pour que đọc B2 sau subjonctif |

Tổng **623/623 thẻ gốc** có đúng một hàng review, đối được front, ID seed và
mọi trường được ghi đã sửa. 50 thẻ A1 mới được kiểm riêng, toàn track 673 thẻ.
check_card_review.py kiểm đủ tập thẻ ở 20 deck gốc, không chỉ đếm 623 hàng hoặc
suy từ exact-front 0. Đây vẫn là log review thủ công, không bộ chấm IPA tự động.

Semantic-review.md bổ sung cách xử lý các chồng lấn với connecteurs; không còn
deck gốc chưa đọc trong lượt này. Không xóa thẻ gốc để làm đẹp thống kê; các từ
khác nhau/cùng nghĩa hoặc một cấu trúc có phát âm riêng vẫn phải phục vụ nhiệm
vụ học cụ thể, không được sao chép một câu hỏi chỉ đổi bối cảnh.

A2 còn form 78 câu, bốn checkpoint và mini-project nối A1; chưa tuyên bố đã đạt
bậc hoặc đã kiểm nghe/nói. B1/B2 vẫn cần bài giảng và mốc riêng. Không seed/deploy.

## Hoàn tất mốc nội dung A2

Đã thêm 28 quiz theo khoảng trống sau khi đối bank gốc: 17 grammar, 3 vocabulary,
8 comprehension; thêm hai essay cho cùng mini-project. Không sửa thêm stem gốc.
50 câu có trước đợt này tái dùng trong form, sáu câu giữ bank nhưng không dùng
để lấp quota A2. Năm form có 78 ID riêng, không giao nhau hoặc với 66 ID A1.

| Form | Dễ/trung bình/khó | Qua mốc |
|---|---|---|
| FR-A2-PAST | 2/8/2 | 9/12, 15 phút |
| FR-A2-STRUCTURES | 1/8/3 | 9/12, 15 phút |
| FR-A2-SKILLS | 3/7/2 | 9/12, 15 phút |
| FR-A2-REVIEW | 4/6/2 | 9/12, 15 phút |
| FR-A2-GATE | 6/18/6 | 21/30, 45 phút |

Tổng 16/47/15 là ước lượng độ khó của người biên soạn, không số đo CEFR/DELF.
Câu mới kiểm nghĩa/cách dùng thay vì chỉ thay danh từ trong một mẫu cũ: sortir
hai cách dùng, đại từ theo động từ, hai loại si, giữ lượng với nguyên mẫu, hủy
khác hoàn tiền, người trả lời khác người có mặt, chuyển chuyến có ràng buộc và
áp đúng một quy tắc cho trước. Phần nguồn đọc mới có tiếng Pháp, kèm gloss cần
thiết; thời khóa biểu/quy tắc đều là dữ liệu gốc giả định.

Project A2 dùng notice/form/đăng ký A1 và log riêng của buổi 20/02/2027. Người
học viết cho Léa để kể lại, cho Nora để đổi lịch, mỗi bài 60–80 từ. Hai mẫu gốc
62/63 từ có dịch; log tách 12 đăng ký/10 có mặt/8 trả lời/6 muốn buổi hai và lịch
Nora/Léa/phòng chưa xác nhận. Rubric bốn nhóm chấm riêng mỗi bài, ≥6/8, không
nhóm 0; đủ bảng bốn dữ kiện/hai điều chưa biết, nháp/sửa và hai quyết định.
Không lấy một bài hoặc điểm quiz cao bù đầu ra còn thiếu.

Thêm bốn checkpoint và một project; A2 đủ 26 lesson/650 phút focus, thực hành
dự kiến 35 giờ tách riêng. Sửa guide A2 cũ để có đầu ra và nguồn cụ thể, bỏ quota
từ nối/khuôn thư hoặc cam kết tám tuần. Bảng remedial gắn loại lỗi với lesson.
Gate 45 phút nằm trong thời gian thực hành, buổi focus cuối dùng checkpoint/review.

check_a2_structure.py kiểm 78 ID/độ khó/domain gate/không giao A1, bảy checkpoint,
thứ tự chuẩn bị, hai essay, số từ, lịch thứ bảy/thứ ba/thứ năm, muộn 10 phút,
viết 45 phút, đề nghị 90 phút và bốn case biên rubric (đủ tổng nhưng có 0 vẫn
không qua). Đây là kiểm tác giả bằng fixture, không một người học đã thi đạt.
Toàn track có 26 library/78 trạng thái và 12 learn/186 trạng thái/motion đạt,
source hash được đối. Cả 623 ID thẻ và 31 ID lesson gốc giữ; chỉ hai ID câu
được duyệt trước là ngoại lệ. Chưa seed/deploy; B1/B2 và các track sau còn thiếu.

Lab A2 được tách thành hai bài: đề/nguồn 898 từ và mẫu/rubric 780 từ (đếm
nhóm chữ khoảng trắng để kiểm độ dài biên soạn). Không nhân đôi log; bài mẫu
trỏ về nguồn gốc và chỉ xem sau lượt tự làm. Evidence final-project-library
thay lượt project-library trước khi tách; toàn bộ hash hiện hành được kiểm lại.

## B1 — đợt nền tảng

Đã soạn năm bài gốc, mỗi bài 400–900 nhóm chữ theo phép đếm khoảng trắng và sáu
mục tự kiểm có giải thích. Các ví dụ bám log A2 hoặc ghi ngữ cảnh giả định riêng;
không tạo một khảo sát mới để khẳng định toàn nhóm muốn gì.

| Bài | Năng lực và giới hạn được dạy | Thực hành |
|---|---|---|
| Plus-que-parfait/antériorité | Avoir/être ở imparfait + phân từ; cùng việc có thể kể theo thứ tự hoặc nhìn từ mốc sau; trước không tự là nguyên nhân | Trục 9:50/10:10, hai cách kể, phủ định và hòa hợp có điều kiện |
| Conditionnel/si | Gốc futur + đuôi imparfait; đề nghị/giả định khác kết quả; si điều kiện khác hỏi gián tiếp | Sáu ngôi, một điều kiện và một lời hỏi Nora; không bảo đảm lịch đã chốt |
| Discours indirect | Ngôi, ngày và quan hệ trước/cùng/sau; futur du passé không tự là nghi ngờ; không đổi mọi thì như máy | Bảng lời gốc/người thuật/ngày tuyệt đối; 22/02 + demain giữ 23/02 khi thuật 24/02 |
| Dont/tham chiếu | Parler de/besoin de, bổ ngữ tính từ/danh từ; không lặp en/son; que/COD khác dont | Khôi phục câu gốc, bỏ lặp vai, kiểm hòa hợp và tách câu khi mơ hồ |
| Connectors/đề xuất | Quan hệ ý và giới hạn claim; 6/8 người trả lời không thành ý kiến cả 10 người có mặt | Đoạn 70–100 từ chuẩn bị, bảng nguồn/diễn giải/đề nghị/điều cần hỏi |

Deck fr-b1-temps-discours có 25 thẻ mới, không chuyển thẻ gốc sang deck khác để
tránh đổi ID. Mỗi thẻ có IPA và ví dụ dịch; conditionnel từ cụm A2 được mở thành
dạng/ý đầy đủ, từ mốc ngày thành điểm nhìn của người thuật. Hai learn mới bảy
bước tách thời gian/giả định và người/ngày/vai/mức cam kết, có sáu check tổng.

Kiểm render mới đạt 30 trạng thái sơ đồ, motion 2/2, không geometry issue/page
error; năm library đạt 15 trạng thái. Sau điều chỉnh cách trình bày câu hỏi
gián tiếp, bài ấy được render lại ba trạng thái; tổng hợp dùng bốn bài không
đổi và bản cuối riêng, không dùng hash cũ. Toàn track: 14 learn/216 trạng thái/
motion 14 bài, 31 library/93 trạng thái, đủ từng viewport/bước và hash hiện hành.

check_b1_foundations.py kiểm độ dài/đủ sáu mục, cấu trúc bước thay đổi, tham chiếu
node/edge, thẻ/IPA/ví dụ và lịch giả định. Nó không là bộ chấm ngữ pháp tự động
hay kết quả một người học. validate/content:check đều exit 0. Chưa thêm bank B1,
form 54 câu, path 13 lesson/checkpoint hoặc project đề xuất ≥160 từ; bậc B1 vẫn
chưa hoàn tất. A1/A2 và các ID gốc giữ, không seed/deploy.

## Hoàn thiện nội dung/mốc B1

Đã thêm54 quiz và một essay,không đổi stem gốc. Ba form FR-B1-GRAMMAR,
FR-B1-PROPOSAL,FR-B1-GATE có12/12/30 ID riêng,không giao A1/A2;difficulty
1/6/5,1/6/5,3/15/12,tổng5/27/22. Checkpoint9/12 trong15 phút;gate21/30
trong50 phút,10 câu mỗi domain grammar/vocabulary/comprehension. Chọn ID theo
assessment-map.md;app chưa tự lọc bậc và không dùng mock random thay form này.

Các câu kiểm góc nhìn thời gian/giả định,lời thuật có nguồn,vai dont/COD và
quan hệ ý;phần đọc gồm ngân sách nhiều khoản,nguồn trích nguyên văn,hai bảng
hỏi khác chỉ báo,thời lượng cộng sai,giới hạn thông tin và phản hồi một phản
biện. Đây là câu tự soạn,không chép đề thi. Review ngữ nghĩa/distractor bằng tay;
script chỉ bổ sung kiểm cấu trúc,ID,coverage và phép tính,không tự chứng minh
độ khó hoặc năng lực ngôn ngữ người học.

Deck mở từ25 lên40 thẻ bằng15 từ/cụm cần cho dự án:devis,budget,contrainte,
créneau,capacité,frais,estimation,confirmation,avis,besoin,hypothèse,objectif,
priorité,bilan,sous réserve de. Có IPA/ví dụ dịch,không chuyển thẻ gốc đổi ID.

Hai library dự án (858/900 từ) giữ nguồn và lời giải ở hai bài. B1 tái dùng
log/nhắn A2,thêm noteN1 và báo giáD1/D2 giả định. Mẫu174 từ không gán6/8 người
trả lời thành cả nhóm;A có12 chỗ và tổng30+6+4=40€,B30€ nhưng8<10 chỗ.
Agenda10+30+30+15+5=90 phút;phòng/lịch những người khác chưa được tự xác nhận.
Bài có bảng claim,so hai lựa chọn,rubric4×2≥6/8 không nhóm0,nháp/sửa và hai
quyết định. B2 sẽ dùng chính hồ sơ này cho lập luận có phản biện.

Path B1 gồm13 lesson/325 phút focus +khoảng25 giờ thực hành dự kiến,hai
checkpoint,project trước checkpoint cuối. Toàn path60 lesson/9 chapter,cả9
đều kết thúc checkpoint. Track đổi tên A1–B1 sau khi đủ nội dung;B2 chưa quảng bá.

check_b1_structure.py đã đối54 ID/form,không giao bậc trước,domain/difficulty,
thứ tự chuẩn bị,essay/độ dài,mã nguồn liên kết,chi phí/số chỗ/lịch/agenda và
biên rubric. Một agenda lỗi95 phút và khoản in theo người cũng được tính lại.
Render toàn bộ33 library/99 trạng thái và14 learn/216 trạng thái/motion14 bài
đạt với hash và viewport/bước hiện hành. validate/content:check đều0;giữ mọi
ID gốc ngoài đúng hai câu đã duyệt. Không AI grading,gửi thư,trả tiền,seed/deploy;
nghe/nói của người học chưa đánh giá,B2 và các track sau còn thiếu.

## B2 — đã hoàn tất chương ngữ pháp, chưa chốt cả bậc

Đã thêm năm library,30 thẻ,một learn,12 quiz và7 path lesson kết thúc checkpoint.
Review từng bài/trường/distractor cùng lỗi đã sửa ghi ở
[grammar-review](practice/runtime-evidence/b2/grammar-review.md). Nội dung có
30 tự kiểm kèm đáp án,ví dụ gốc/dịch và bài áp dụng cho cùng đề xuất B1.
Không chỉ viết lại lời giới thiệu hoặc thêm từ nối để coi là bài nâng cao.

Hiện toàn track743 thẻ/225 câu/67 lesson/38 library/15 learn. Kiểm mọi nguồn
render hiện hành đạt231 trạng thái learn và114 trạng thái library,motion15 bài.
ID so baseline:giữ623 thẻ/31 lesson,85/87 câu và đúng hai thay thế đã duyệt.
Không trùng front/stem chuẩn hóa;phần tương đương ý đã đọc thủ công trong phạm
vi đợt mới,không gọi exact-match là chứng minh mọi paraphrase đều khác.

B2 còn42 quiz,một essay,project/checkpoint thứ hai/gate và6 lesson. Track vẫn
ghi A1–B1 khi bậc B2 chưa đủ. Không seed/deploy hoặc đánh giá nghe/nói người học.

## Hoàn tất nội dung B2 và xử lý độ dài toàn fr

B2 thêm chương lập luận sáu lesson,42quiz/một essay sau chương ngữ pháp;đủ
13lesson/325phút,54quiz3/24/27 và project. Bốn library bổ sung được tách theo
nhiệm vụ:thể loại thư(891từ),nguồn/đề(809),mẫu/dịch(751),rubric/sửa(803).
Deck B2 đủ45 thẻ. Hai learn14bước/tám kiểm tra có render/motion nguồn hiện tại.

Đã đọc lại các stem/options/explanation,sửa cụm giải thích lẫn ngôn ngữ và
chuẩn hóa cách đặt dấu cách ở câu mới. Mẫu293từ so A46€/B30€/C34€,trả lời ý
Bruno và giữ giới hạn6/8 phản hồi. C chỉ đạt tiền/chỗ,còn lịch/phòng;xin A
giảm thuê còn≤30€ chưa là được giảm. Các biên6điểm có nhóm0 hoặc8điểm thiếu
hồ sơ đều không qua. Không có lượt AI grading/người học thi thật.

Rà toàn thư viện phát hiện19 bài A1/A2 vượt900 nhóm từ. Đã tách tại ranh giới
section,giữ nguyên mọi ký tự nội dung gốc sau chuẩn hóa xuống dòng. Checker
ghép phần đầu/cuối và header khôi phục đúng hash nguồn trước tách cho19/19
bài;không chứng minh ngữ pháp bằng hash,mà chứng minh không cắt bài/ví dụ.
Mỗi ID bài gốc giữ lại,thêm19 ID tiếp nối,40 liên kết path,không thêm phiên.
61 bài hiện490–900 nhóm từ. Chi tiết trong library-split-map/check.json.

Bổ sung préparer/participer/aider/demander/chercher vào fr-verbs-1 để đủ25
thẻ,có ngôi hiện tại,IPA,ví dụ/dịch;PC vẫn đánh dấu A2. Không đổi20 front gốc.
Giữ đủ623 ID thẻ/31lesson/15library/12learn baseline,85/87câu và đúng hai
thay thế đã duyệt. Không có thay ID trái phép hoặc front/stem trùng chuẩn hóa.

Toàn track24deck/763thẻ/268câu/73lesson/61library/16learn;mọi chapter có
checkpoint,bốn project nối A1→A2→B1→B2. Nghe/nói người học chưa đánh giá,
không suy điểm DELF/CEFR từ fixture. Không seed/deploy;tiếp zh→de.
