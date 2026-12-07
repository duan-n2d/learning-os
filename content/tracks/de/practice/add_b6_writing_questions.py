"""Append ten capstone writing tasks with reviewed responses and weighted rubrics."""
from pathlib import Path
import copy,hashlib,json,yaml
from add_b5_writing_questions import build_task
from question_review_state import verified_bank

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
TASKS=[]


def task(level,low,high,scenario,points,register,hints,response,target,novelty,**metadata):
    row=build_task(level,low,high,scenario,points,register,hints,response,target,novelty,
                   stage='B6',source='library/a2-writing-and-messages.md; library/reading-evidence-and-short-texts.md; library/goethe-study-routine-and-practice.md')
    row['question']['answer']+='\nPhạm vi bản sửa/nhiều phần: chấm theo vai và người nhận đã ghi ở từng phần. Nếu trích bản nháp sai để giải thích sửa, không coi lời trích có đánh dấu ấy là khẳng định mới. Mỗi thiếu sót chỉ xử lý ở tiêu chí liên quan, không tự nhân đôi mức trừ vì cùng một dữ kiện xuất hiện trong tin nhắn và nhật ký sửa.'
    row.update(metadata)
    TASKS.append(row)


task(1,20,35,
     'Bạn là Ben và chỉ vừa nhận tin đầu của Tom: Hier sind die Mappe und die Lampe. Sie ist für den Kurs am Montag. Bring sie bitte mit. '
     'Die Mappe = bìa hồ sơ, die Lampe = đèn. Chưa có lời làm rõ sau đó. Gửi SMS dùng du: cảm ơn tin nhắn, hỏi cần mang Mappe hay Lampe và giữ mốc khóa học thứ Hai. Chưa tự chọn một đồ vật.',
     [('Cảm ơn hoặc xác nhận đã nhận tin của Tom.',1),('Hỏi rõ cần mang Mappe hay Lampe, chưa tự quyết định.',1),('Gắn lời hỏi với khóa học thứ Hai.',1)],
     'Dùng du với Tom; SMS có thể chào/kết ngắn, không cần nghi thức thư trang trọng.',
     'Tách lời hỏi khỏi phỏng đoán. Mảnh: Meinst du die Mappe oder die Lampe? (Bạn muốn nói bìa hồ sơ hay đèn?); für den Kurs am Montag (cho khóa học thứ Hai).',
     'Hallo Tom, danke für deine Nachricht. Meinst du die Mappe oder die Lampe für den Kurs am Montag? Bitte schreib mir kurz. Viele Grüße Ben',
     'Viết lời hỏi làm rõ một tham chiếu chưa xác định trong tin đã nhận',
     'W5 hỏi nơi gặp và sách trong một lịch học chung; W11 phản hồi một chỉ dẫn có hai tiền ngữ cùng giống/số. Bài này chuyển kết quả đọc giới hạn S-1 thành hành động hỏi lại, không điền một địa điểm mới vào W5.',
     input_scope='Only the first ambiguous message;no S-2 clarification available to the fictional writer')

task(2,45,65,
     'Gửi thông báo cho nhóm bạn dùng ihr. Dữ kiện giả từ hai thông báo cùng buổi hòa nhạc: thứ Bảy 19 giờ, không bị hủy; Internet không còn vé; có năm vé chỉ mua ở Abendkasse, quầy mở 18 giờ. '
     'Nhóm đang truyền tin sai rằng hết vé online nghĩa là hòa nhạc bị hủy. Sửa thông tin đó, giữ riêng giờ quầy/giờ diễn và kênh mua; không hứa cả nhóm chắc mua được vé.',
     [('Nói hòa nhạc thứ Bảy 19 giờ vẫn diễn ra, sửa tin bị hủy.',1),('Phân biệt Internet hết vé với năm vé chỉ mua tại quầy buổi tối.',1),('Nêu quầy mở 18 giờ và không hứa chắc mua được vé.',1)],
     'Viết cho nhóm bạn, dùng ihr/euch nếu trực tiếp xưng hô; không đổi thành thư gửi văn phòng bằng Sie.',
     'Theo thứ tự: sự kiện → hai kênh vé → giờ quầy và giới hạn chưa biết. Abendkasse là quầy vé buổi tối, không phải một kênh online khác.',
     'Hallo zusammen, das Konzert am Samstag findet um 19 Uhr statt. Im Internet gibt es keine Karten mehr. An der Abendkasse liegen noch fünf Karten. Sie öffnet um 18 Uhr. Die Karten gibt es nur dort. Ich weiß nicht, ob wir Karten bekommen. Viele Grüße An',
     'Viết thông báo sửa một suy luận sai về phạm vi kênh bán, không tự đổi dữ kiện sự kiện',
     'W9 nhận một lịch mới đã được xác nhận rồi ghi lại ba trường. W12 không có lịch thay thế: cần sửa suy luận online→hủy/hết mọi kênh, giữ hai thông báo tương thích và mức chắc chắn.')

task(2,50,80,
     'Viết tin nhắn cho nhóm học dùng ihr. Nhóm có mười người; sáu đã trả lời khảo sát, trong đó bốn muốn học sáng và hai muốn tối; bốn người khác chưa trả lời. '
     'Lịch học tiếp theo chưa chốt; thứ Sáu nhóm sẽ bàn kế hoạch. Báo lại các số đúng phạm vi và nhờ những người chưa trả lời nêu mong muốn. Không gán im lặng thành chọn tối hoặc nói đã chốt học sáng.',
     [('Giữ đúng mười thành viên/sáu trả lời, trong sáu có bốn chọn sáng và hai chọn tối.',1),('Giữ bốn người chưa trả lời là chưa biết mong muốn, có lời nhờ họ phản hồi.',1),('Nêu lịch chưa chốt và thứ Sáu sẽ bàn kế hoạch, không tự biến thành lịch học đã xác nhận.',1)],
     'Giao tiếp với nhóm bạn bằng ihr/euch; có thể mở Hallo zusammen.',
     'Viết ba lớp thông tin: nhóm đã trả lời, nhóm chưa trả lời, việc sẽ bàn. Mảnh: Wenn ihr noch nicht geantwortet habt, ... (Nếu các bạn chưa trả lời, ...); der Termin steht noch nicht fest (lịch chưa chốt).',
     'Hallo zusammen, sechs von zehn Personen haben geantwortet. Vier möchten am Vormittag lernen, zwei am Abend. Vier Personen haben noch nicht geantwortet. Der nächste Kurstermin steht noch nicht fest. Am Freitag sprechen wir über die Planung. Wenn ihr noch nicht geantwortet habt, schreibt uns bitte eure Wünsche. Viele Grüße An',
     'Viết bản thông tin nhóm có đủ phản hồi/thiếu phản hồi và lời nhờ phản hồi, giữ quyết định chung còn mở',
     'W8 là trạng thái một sản phẩm và nhờ một đồng nghiệp đọc. W13 là giao tiếp cả nhóm về dữ liệu phản hồi, không biến một nhóm con thành quyết định của tất cả hoặc thay tên người trong một lời nhờ đọc.')

task(2,45,65,
     'Bạn là An: bạn học tiếng Đức và dạy tiếng Việt. Mara dạy tiếng Đức và học tiếng Việt. Viết cho Mara bằng du: giới thiệu đúng hai hoạt động của mỗi người, đề nghị luyện hai ngôn ngữ cùng nhau và hỏi Mara có muốn tham gia không. '
     'Chưa biết hai bạn có rảnh hay đã có quan hệ thầy–trò; chưa có lịch đã thống nhất.',
     [('Giữ đúng An học Đức/dạy Việt và Mara dạy Đức/học Việt.',1),('Đưa ra đề nghị luyện cùng hai ngôn ngữ như một đề nghị mới.',1),('Hỏi ý muốn/khả năng tham gia của Mara, không nói hai người đã chốt hoặc đang dạy nhau.',1)],
     'Dùng du/dein với Mara; lời đề nghị là câu hỏi hoặc ý định, không phải thông báo thay quyết định của người nhận.',
     'Ghép người với hoạt động/ngôn ngữ trước khi viết lời đề nghị. Mảnh: Möchtest du zusammen mit mir lernen? (Bạn có muốn học cùng tôi không?); Schreib mir bitte, ob ... (Hãy viết cho tôi biết liệu ...).',
     'Hallo Mara, ich lerne Deutsch und unterrichte Vietnamesisch. Du unterrichtest Deutsch und lernst Vietnamesisch. Möchtest du zusammen mit mir lernen? Wir können abwechselnd Deutsch und Vietnamesisch üben. Ich weiß noch nicht, ob du Zeit hast. Schreib mir bitte, ob du mitmachen möchtest. Viele Grüße An',
     'Đề nghị một hoạt động học hợp tác dựa vai học/dạy mà chưa tự lập quan hệ hoặc lịch',
     'W5 đã có ý định học chung rồi hỏi logistics. W14 phải tạo một đề nghị mới, giữ bốn cặp hoạt động/ngôn ngữ và hỏi sự đồng ý; không coi khớp ngôn ngữ tự là quan hệ thầy–trò.')

task(2,50,75,
     'Viết cho cô giáo Frau Klein bằng Sie về kế hoạch làm bài. Một người học kể từng học mười từ mỗi ngày, nhưng đó không phải quy định lớp. '
     'Nhiệm vụ của lớp tuần này: chọn ba từ, viết một câu mới cho mỗi từ, mang ba câu vào thứ Sáu. Phân biệt hai nguồn, nêu bạn sẽ làm đúng nhiệm vụ và thêm một bước tự kiểm trước khi nộp. Không hứa chắc đạt điểm tối đa.',
     [('Phân biệt lời kể mười từ mỗi ngày với nhiệm vụ đang được giao.',1),('Nêu ba từ/mỗi từ một câu mới và mang ba câu vào thứ Sáu.',1),('Nêu một bước tự kiểm cụ thể trước khi nộp, không hứa kết quả chưa đo.',1)],
     'Giữ mức lịch sự với Frau Klein; nếu trực tiếp xưng hô thì dùng Sie. Một đoạn báo kế hoạch không bắt buộc phải chứa đại từ Sie.',
     'Bước tự kiểm có thể là đọc lại động từ hoặc so ba câu với ba từ đã chọn. Không cần thêm một thì hoặc một dạng câu chưa học chỉ để bài trông khó.',
     'Hallo Frau Klein, ich habe den Bericht über zehn Wörter am Tag gelesen. Das ist keine Regel für unseren Kurs. Ich wähle für unsere Aufgabe drei Wörter und schreibe zu jedem Wort einen neuen Satz. Die drei Sätze bringe ich am Freitag mit. Vorher lese ich alles noch einmal und prüfe die Verben. Viele Grüße An',
     'Viết kế hoạch tự học có căn cứ và bước tự kiểm, tách trải nghiệm cá nhân khỏi nhiệm vụ lớp',
     'W6 hỏi thông tin khóa học chưa biết. W15 đã có nhiệm vụ rõ, cần nêu kế hoạch thực hiện và kiểm lại của mình, không hỏi lại giá hoặc giờ học dưới một tên mới.')

task(3,75,110,
     'Dùng hai phần có nhãn rõ. Hai thông báo cùng văn phòng, cùng ngày không có thứ tự ưu tiên, cùng nói buổi gặp thứ Sáu 16–17 giờ và mang sách, nhưng một ghi phòng 3, một ghi phòng 5. '
     'Phần A: email ngắn bằng Sie tới văn phòng, dẫn hai số phòng và hỏi phòng đúng. Phần B: nhắn nhóm bạn bằng ihr, giữ giờ/mang sách, báo phòng còn cần xác nhận và bạn đang hỏi văn phòng. Không chọn email hoặc thông báo là luôn mới hơn; không báo hủy buổi gặp.',
     [('A dẫn đúng hai số phòng 3/5 đang khác nhau.',.5),('A có lời hỏi văn phòng xác nhận phòng, chưa tự chọn một phòng.',.5),('B giữ thứ Sáu 16–17 giờ và mang sách.',.5),('B nói phòng chưa rõ và đang hỏi văn phòng.',.5),('Không bịa thứ tự ưu tiên nguồn hoặc hủy buổi gặp.',.5),('Tách rõ hai phần cho hai người nhận, giữ nhất quán cùng bộ dữ kiện.',.5)],
     'A dùng Sie với văn phòng; B dùng ihr/euch với nhóm bạn. Khác đại từ giữa hai phần là đúng theo hai người nhận, không phải tự động là lỗi register.',
     'Đánh dấu A/B. Mảnh: Welcher Raum ist richtig? (Phòng nào đúng?); die Uhrzeit ist ... (giờ là ...). Hỏi lại đúng trường chưa rõ, không xóa mọi thông tin đã trùng khớp.',
     'A: Sehr geehrte Damen und Herren, im Aushang steht Raum 3, in Ihrer E-Mail Raum 5. Beide Nachrichten nennen Freitag von 16 bis 17 Uhr. Welcher Raum ist richtig? Bitte bestätigen Sie den Raum. Vielen Dank. Mit freundlichen Grüßen An\n\nB: Hallo zusammen, wir treffen uns am Freitag von 16 bis 17 Uhr. Bringt bitte euer Kursbuch mit. Der Raum ist noch nicht klar. Ich frage im Kursbüro nach und schreibe euch, wenn ich eine Antwort habe. Viele Grüße An',
     'Tạo hai thông điệp cho hai đối tượng từ một xung đột chưa phân giải, giữ thông tin chắc và phần chờ riêng',
     'W7 so giờ phản hồi với giờ người viết có thể đến, W9 nhận lịch mới đã xác nhận. W16 không biết nguồn nào đúng và phải giao tiếp hai đối tượng; không được đổi một giờ trong email W7 thành số phòng rồi coi là tác vụ mới.',
     output_parts=2)

task(3,70,100,
     'Đóng vai Tom sau khi đã làm rõ với Ben: bìa hồ sơ die Mappe cần cho khóa học thứ Hai, đèn die Lampe ở lại chỗ hiện tại. Tin đầu nhờ đặt Mappe cạnh Lampe rồi dùng sie để nói vật cần mang; Ben đã phải hỏi lại. '
     'Phần A: viết lại tin cho Ben bằng du, gọi rõ đồ vật cần đặt/mang và đồ vật ở lại, giữ thứ Hai. Phần B: 2–3 câu tiếng Đức giải thích bạn đã sửa gì để người đọc không phải đoán. Không nói mọi đại từ đều bị cấm hoặc tin đầu chắc sai ngữ pháp chỉ vì chưa rõ tham chiếu.',
     [('A giữ việc đặt Mappe cạnh Lampe.',.5),('A nêu Mappe dành cho khóa học thứ Hai và cần mang theo.',.5),('A giữ Lampe ở lại, không đổi thành mang cả hai.',.5),('A xác định rõ đối tượng bằng danh từ hoặc đại từ đã có tiền ngữ rõ.',.5),('B giải thích một sửa đổi cụ thể về cách gọi đồ vật và lý do giúp rõ nghĩa.',.5),('B không bịa luật cấm mọi đại từ hoặc đồng nhất mọi câu chưa rõ với sai ngữ pháp.',.5)],
     'Tin nhắn A gửi Ben bằng du; phần B là lời tự giải thích của người viết, có thể dùng ich. Giữ rõ ranh giới hai phần.',
     'Có thể nhắc lại Mappe/Lampe ở các điểm dễ nhầm; không phải xóa mọi sie/du/ich. Mảnh: Ich habe die Namen wiederholt (Tôi đã nhắc lại các tên gọi); nicht klar (chưa rõ).',
     'A: Hallo Ben, lege die Mappe bitte neben die Lampe. Die Mappe brauchst du am Montag für den Kurs. Bring bitte nur die Mappe mit. Die Lampe bleibt hier. Danke!\n\nB: Ich habe die Namen wiederholt, weil das Wort „sie“ in der ersten Nachricht nicht klar ist. Jetzt steht in meiner Nachricht, was du am Montag mitbringen sollst. Ich schreibe noch einmal die Mappe und die Lampe, so ist meine Bitte klar.',
     'Sửa tính rõ của một chỉ dẫn và giải thích lựa chọn diễn đạt trong hai phần sản phẩm',
     'W11 chỉ hỏi lại khi chưa có lời làm rõ. W17 đã có lời làm rõ, phải biên tập chỉ dẫn và giải thích cách sửa; khác cả W9 đổi dữ kiện lịch và việc trả lời lại câu đọc S.',
     output_parts=2)

task(3,65,100,
     'Đóng vai Herr Haas, viết hai tin riêng bằng Sie. Bạn rao cho thuê phòng A; Frau Mertens hỏi xem, bạn có thể cho xem thứ Sáu 14–16 giờ nhưng chưa có giờ đã thống nhất. '
     'Đồng thời bạn muốn thuê phòng B từ Frau Lang cho con gái, chưa biết B còn trống. Tin A gửi Frau Mertens: giữ vai bạn cho thuê A, nêu khoảng xem và hỏi cô chọn giờ. Tin B gửi Frau Lang: giữ vai bạn muốn thuê B cho con gái, hỏi còn trống và khi nào có thể xem. Không chuyển giờ xem A sang B hoặc nói B đã thuê xong.',
     [('A giữ Haas là người cho thuê A và Mertens là người hỏi xem.',.5),('A nêu thứ Sáu 14–16 giờ và hỏi giờ người nhận chọn, chưa coi đã chốt.',.5),('B giữ mong muốn thuê B từ Lang cho con gái.',.5),('B hỏi tình trạng còn trống.',.5),('B hỏi thời điểm có thể xem, không tự đưa giờ A sang B.',.5),('Tách rõ hai người nhận/hai phòng và không biến ý định thuê B thành việc đã xong.',.5)],
     'Cả hai tin dùng Sie/Ihr với hai người nhận khác nhau; chữ ich trong hai tin đều là Haas. Chấp nhận chào/kết ngắn nhưng lịch sự.',
     'Ghi vai trước mỗi tin: A — ich vermiete; B — ich möchte ... mieten. Giữ dữ kiện của mỗi phòng ở đúng phần; không cần thêm giá hoặc điều khoản chưa có.',
     'A: Guten Tag, Frau Mertens, ich vermiete Zimmer A. Sie können das Zimmer am Freitag zwischen 14 und 16 Uhr besichtigen. Wann haben Sie Zeit? Bitte schreiben Sie mir. Mit freundlichen Grüßen Haas\n\nB: Guten Tag, Frau Lang, ich möchte Zimmer B für meine Tochter mieten. Ist das Zimmer noch frei? Wann können wir es besichtigen? Bitte schreiben Sie mir. Vielen Dank. Mit freundlichen Grüßen Haas',
     'Viết hai phía giao tiếp khi cùng một người cho thuê một phòng và muốn thuê phòng khác',
     'W3 là khiếu nại một phòng khách sạn; W6 hỏi một khóa học. W18 phải giữ vai mieten/vermieten, đối tượng và trạng thái chưa chốt ở hai tin, không chỉ thay tên dịch vụ trong một thư hỏi.',
     output_parts=2)

task(3,70,100,
     'Bạn đóng vai Lan, nhắn Ida và Paul bằng ihr để đề xuất buổi ôn thứ Ba. Ida cần nơi yên tĩnh; Paul cần luyện nói thành tiếng. Chưa biết phòng học thứ Ba còn trống. '
     'Bạn chỉ biết thư viện cấm gọi điện, chưa biết quy định học thành tiếng. Nêu hai nhu cầu, đề xuất một buổi gồm phần đọc yên tĩnh và phần luyện nói tách nhau, nói bạn sẽ hỏi phòng học và hỏi hai bạn có đồng ý không. Chưa coi địa điểm hoặc phương án đã chốt; không tự ghi thư viện cấm mọi học thành tiếng.',
     [('Giữ nhu cầu yên tĩnh của Ida.',.5),('Giữ nhu cầu nói thành tiếng của Paul.',.5),('Đề xuất hai phần đọc yên tĩnh/luyện nói tách nhau, dưới dạng đề nghị mới.',.5),('Giữ phòng học thứ Ba còn chưa biết và có bước hỏi/kiểm tra.',.5),('Hỏi ý kiến hai người, không tự báo đã thống nhất.',.5),('Không mở rộng quy định cấm điện thoại thành cấm mọi học thành tiếng.',.5)],
     'Gửi cả Ida và Paul bằng ihr/euch; có thể nói ich khi Lan nhận việc hỏi phòng. Giữ đề xuất khác với một quyết định chung.',
     'Tách việc biết, việc chưa biết và việc đề nghị. Mảnh: Mein Vorschlag ... (Đề xuất của tôi ...); zuerst ... danach ... (trước tiên ... sau đó ...). Có thể đổi thứ tự hai phần nếu vẫn tách rõ và chưa gán sự đồng ý cho người khác.',
     'Hallo Ida und Paul, Ida braucht einen ruhigen Lernort. Paul muss beim Lernen laut sprechen. Wir wissen noch nicht, ob der Kursraum am Dienstag frei ist. Ich frage im Kursbüro nach. Mein Vorschlag: Zuerst lesen wir leise, danach sprechen wir Deutsch. Passt das für euch? In der Bibliothek darf man nicht telefonieren. Ob man dort laut lernen darf, wissen wir noch nicht. Bitte schreibt mir eure Meinung. Viele Grüße Lan',
     'Đề xuất phương án thương lượng đáp hai nhu cầu bằng các giai đoạn, giữ điều kiện và sự đồng ý còn mở',
     'W1 xin đổi một ngày gặp, W5 hỏi logistics một buổi học đã định. W19 phải tổng hợp hai nhu cầu và tạo phương án chưa chốt, đồng thời giữ phạm vi quy định; không thay một ngày hoặc một người trong thư mời cũ.')

task(3,90,130,
     'Bài sửa hồ sơ Lan, tái dùng dữ kiện W8 ở B5: Lan và đồng nghiệp Jonas dùng du; Lan đã chuẩn bị văn bản nhưng chưa gửi Frau Klein, muốn Jonas đọc trước khi gửi và trả lời chậm nhất thứ Tư 12 giờ. '
     'Bản nháp cần sửa: Hallo Jonas, ich habe den Text schon an Frau Klein geschickt. Sie können ihn danach lesen. Bitte antworte am Donnerstag. Viele Grüße Lan. '
     'Phần A: viết tin đúng dữ kiện cho Jonas. Phần B: ba ghi chú ngắn bằng tiếng Đức về những sửa đổi thực sự trong A: trạng thái/thứ tự đọc-gửi, xưng hô, hạn trả lời. Chỉ đánh dấu dữ kiện sai khi trích bản nháp, không thêm ngày gửi hoặc kết quả Jonas đã đồng ý.',
     [('A nói đã chuẩn bị nhưng chưa gửi Frau Klein.',.5),('A nhờ Jonas đọc trước khi gửi, chưa nói đã đồng ý giúp.',.5),('A dùng du và hạn thứ Tư 12 giờ.',.5),('B giải thích việc sửa trạng thái/thứ tự bằng dữ kiện thực.',.5),('B giải thích đổi xưng hô theo quan hệ du với Jonas.',.5),('B giải thích sửa hạn từ thứ Năm sang thứ Tư 12 giờ.',.5)],
     'A dùng du/dir với Jonas; B là nhật ký sửa của Lan, có thể dùng ich và trích Sie/Donnerstag như dữ liệu cũ đã đánh dấu. Không phạt trích dẫn ấy như lỗi của tin mới.',
     'Viết A trước, rồi so A với bản nháp để viết đúng ba ghi chú. Mảnh: Ich habe ... geändert (Tôi đã sửa ...); vorher ... jetzt ... (trước đó ... bây giờ ...). Ghi chú phải giải thích thay đổi thật, không chỉ chép lại yêu cầu đề.',
     'A: Hallo Jonas, ich habe den Text vorbereitet, aber noch nicht an Frau Klein geschickt. Kannst du ihn bitte vorher lesen? Bitte antworte bis Mittwoch um 12 Uhr. Vielen Dank für deine Hilfe! Viele Grüße Lan\n\nB: 1. Ich habe die Information über das Senden geändert: Der Text ist fertig, aber noch nicht geschickt. Jonas soll ihn zuerst lesen, danach schicke ich ihn an Frau Klein. 2. Jonas und ich benutzen du. Deshalb schreibe ich jetzt du und nicht Sie. 3. Die Antwort brauche ich bis Mittwoch um zwölf Uhr, nicht erst am Donnerstag.',
     'Viết lại sản phẩm B5 và lưu ba sửa đổi có căn cứ về dữ kiện, quan hệ giao tiếp và hạn',
     'W8 tạo tin đầu từ dữ kiện cho sẵn. W20 thêm một bản nháp sai, yêu cầu bản sửa và ba giải thích đối chiếu cụ thể. Đây là vòng biên tập của B6 tái dùng dữ kiện B5, không thay người nhận hoặc giờ để sinh thêm một tin nhờ đọc.',
     output_parts=2,reuses_b5_writing_row=8)


def main():
    from apply_b5_path import clean
    receipt=E/'b6-writing-question-additions.json'
    assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==320
    after=copy.deepcopy(before);qs=after['questions/writing.yaml']['questions'];rows=[];files=[]
    existing={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in TASKS:
        q={k:clean(v) if isinstance(v,str) else v for k,v in entry['question'].items()}
        stem=' '.join(q['stem'].casefold().split());assert stem not in existing;existing.add(stem)
        response=clean(entry['practice_response']);words=len(response.split())
        assert entry['word_min']<=words<=entry['word_max'],(len(rows)+11,words,entry['word_min'],entry['word_max'])
        sid='s_'+hashlib.sha1(('de\0writing\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        row=dict(domain='writing',index=len(qs),row=len(qs)+1,id=sid,question=q,
                 **{k:v for k,v in entry.items() if k not in ['question','practice_response']},practice_response=response)
        rows.append(row);qs.append(q)
    assert len(rows)==10 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[1,4,5]
    for name,doc in after.items():
        path=R/name;text=path.read_text(encoding='utf-8');sha=hashlib.sha256(path.read_bytes()).hexdigest()
        if doc!=before[name]:path.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=path.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=320,questions_after=330,
             questions_added=10,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],
             added_difficulty=[1,4,5],new_essays=10,full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Added10 B6 essay tasks;320 prior rows/IDs retained;330 questions/20 essays.')


if __name__=='__main__':
    main()
