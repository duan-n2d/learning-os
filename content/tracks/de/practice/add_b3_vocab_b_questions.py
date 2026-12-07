"""Append distinct contextual vocabulary tasks, retaining the whole prior bank."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
from add_b1_questions import item
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
V=[]
POSITIONS=[1,3,0,2,2,0,3,1,0,2,1,3,3,1,2,0,2,3,0,1]

def task(level,stem,correct,wrong,why,lesson,target,source,novelty):
    choices=list(wrong);answer=POSITIONS[len(V)];choices.insert(answer,correct)
    V.append(item(level,stem,choices,answer,why,lesson,target,source,novelty))

task(2,'Phiếu giới thiệu: Ich bin Ingenieur. Ich arbeite bei einer Firma. Heute arbeite ich im Büro. Chọn ba nhãn đúng theo thứ tự thông tin.',
     'Nghề / đơn vị làm việc / nơi làm hôm nay.',
     ['Nơi làm hôm nay / nghề / đơn vị làm việc.','Ba câu đều chỉ tên nghề.','Tên khách hàng / giá dịch vụ / lịch nghỉ.'],
     'Ingenieur là kỹ sư, một nghề. Bei einer Firma nêu đơn vị làm việc; im Büro nêu nơi diễn ra công việc hôm nay. Không đổi tổ chức thành một nghề hoặc suy rằng làm ở văn phòng nghĩa là sở hữu văn phòng.',
     'vocab-work-school','Tách Beruf, đơn vị và địa điểm trong giới thiệu công việc','library/work-health-and-appointments.md','G49 hỏi Wohnort; đây là ba vai thông tin công việc, không lặp hỏi nơi sống.')
task(2,'Bạn và Lea cùng làm việc; Lea là nữ. Chọn cụm gọi Lea theo đúng quan hệ đồng nghiệp nữ, không phải nghề cụ thể của cô ấy.',
     'meine Kollegin',['mein Kollege','meine Mutter','meine Tochter'],
     'Die Kollegin là đồng nghiệp nữ; der Kollege là đồng nghiệp nam. Mutter là mẹ, Tochter là con gái. Kollegin nêu quan hệ trong công việc, chưa cho biết Lea là kỹ sư hay giáo viên.',
     'vocab-work-school','Nhận diện vai đồng nghiệp nữ bằng Kollegin','library/work-health-and-appointments.md','V14/V29/V45 kiểm quan hệ gia đình; câu này bổ sung quan hệ ở nơi làm việc, không thay tên người trong cùng sơ đồ gia đình.')
task(2,'Bạn muốn sắp xếp một cuộc hẹn, không phải tự sửa máy sưởi. Trong mẫu einen Termin vereinbaren, vereinbaren đang nói hành động nào?',
     'Thỏa thuận/sắp xếp lịch hẹn.',['Sửa thiết bị ngay bằng tay.','Thanh toán tiền thuê.','Tự xác nhận thiết bị đã hoạt động lại.'],
     'Einen Termin vereinbaren là sắp xếp/thỏa thuận một cuộc hẹn. Die Reparatur là việc sửa chữa, khác hành động sắp lịch cho việc ấy. Xin sắp lịch chưa đồng nghĩa đã sửa xong hoặc đã có giờ cụ thể.',
     'vocab-work-school','Phân biệt hành động sắp lịch với thực hiện sửa chữa','library/work-health-and-appointments.md','V62 chọn nội dung sự cố; câu này kiểm động từ chỉ hành động tiếp theo, không hỏi lại thiết bị/phòng.')
task(2,'Bạn muốn người kia nói lại cùng lời một lần nữa. Không chỉ giảm tốc độ nói ở phần tiếp theo. Chọn lời nhờ đúng mục đích chính.',
     'Können Sie das bitte wiederholen?',
     ['Sprechen Sie bitte langsam.','Wie viel kostet das?','Wo muss ich aussteigen?'],
     'Wiederholen là nhắc/lặp lại: Ông/bà nhắc lại giúp được không? Langsam yêu cầu chậm, không tự bảo đảm phần vừa bỏ lỡ được nói lại. Hai câu kia hỏi giá hoặc trạm xuống. Khi luyện, xác định điều chưa hiểu rồi chọn lời nhờ cụ thể.',
     'vocab-city-travel','Chọn yêu cầu nhắc lại, khác chỉ yêu cầu nói chậm','library/city-transport-and-directions.md','Các câu chỉ đường cũ hỏi tuyến/mốc; câu này luyện cách khắc phục thông tin bỏ lỡ, không thêm một tuyến đổi tên.')
task(2,'Tại quầy, khách nói Ich habe eine Reservierung auf den Namen Tran. Câu này cung cấp thông tin chính nào?',
     'Khách trình bày đã có đặt chỗ dưới tên Tran.',
     ['Khách hỏi giá phòng mới, chưa nói có đặt chỗ.','Khách nói tên khách sạn là Tran.','Khách nói mọi người họ Tran được ở miễn phí.'],
     'Ich habe eine Reservierung nói tôi có đặt chỗ; auf den Namen Tran cung cấp tên để tra cứu. Đây là lời khách khai trong tình huống, không phải công cụ kiểm hệ thống thật. Nó khác Ich möchte reservieren (tôi muốn đặt). Không suy quyền lợi từ họ tên.',
     'vocab-travel-hotel','Nhận chức năng trình đặt chỗ và trường tên tra cứu','library/hotel-booking-and-confirmation.md','V63 kiểm còn phòng, V70 kiểm loại phòng/số người; câu này nói cách trình thông tin khi tới quầy, không hỏi lại tình trạng còn phòng.')
task(2,'Lan nói Am liebsten höre ich Musik. Câu này nói sở thích ở mức nào, trong phạm vi lời Lan vừa nêu?',
     'Nghe nhạc là hoạt động Lan thích nhất.',
     ['Lan không bao giờ nghe nhạc.','Lan chỉ có khả năng nghe nhạc nhưng không thích.','Lan đã nhận một lời mời nghe nhạc lúc 18 giờ.'],
     'Am liebsten là thích nhất; câu dịch: Tôi thích nhất là nghe nhạc. Nó không cung cấp giờ rảnh hoặc một lời đồng ý tham gia. Không tự chuyển sở thích thành lịch đã xác nhận.',
     'vocab-weather-hobbies','Hiểu mức sở thích am liebsten, khác năng lực/lịch hẹn','library/weather-hobbies-and-descriptions.md','G67 kiểm điền dạng lieber trong so sánh hai đồ uống; câu này kiểm nghĩa của mức thích nhất và giới hạn suy luận, không kiểm lại cùng ô trống.')
task(2,'Bạn cần ghi hai nhãn hoạt động: đạp xe và chơi ghi-ta. Chọn cặp cụm động từ đúng theo thứ tự.',
     'Rad fahren / Gitarre spielen',
     ['Rad spielen / Gitarre fahren','Rad hören / Gitarre gehen','Rad schwimmen / Gitarre lesen'],
     'Đạp xe là Rad fahren; chơi ghi-ta là Gitarre spielen. Không dịch một động từ chơi cho mọi hoạt động. Musik hören là nghe nhạc, không thay cho việc tự chơi nhạc cụ. Câu kiểm cụm từ, chưa yêu cầu chia thì quá khứ.',
     'vocab-weather-hobbies','Chọn collocation động từ với phương tiện và nhạc cụ','library/weather-hobbies-and-descriptions.md','R47 chọn buổi theo lịch; câu này kiểm cách gọi hai hoạt động bằng cụm từ, không chọn lại buổi ghi-ta.')
task(2,'Phiếu chỉ ghi Nam geht schwimmen. Chọn kết luận giữ đúng thông tin câu này, không tự thêm đánh giá kỹ năng.',
     'Nam đi bơi; riêng câu này chưa cho biết bơi giỏi hay không.',
     ['Nam chắc chắn là vận động viên bơi giỏi.','Nam chắc chắn không biết bơi.','Nam thích bơi nhất trong mọi hoạt động.'],
     'Schwimmen gehen nói đi bơi. Muốn nêu năng lực có thể dùng können; muốn nêu thích nhất dùng am liebsten. Việc đi tới hoạt động không tự định lượng trình độ hoặc xếp hạng sở thích. Cũng không được đảo thành khẳng định không biết bơi.',
     'vocab-weather-hobbies','Tách việc đi bơi khỏi suy luận về trình độ và sở thích','library/weather-hobbies-and-descriptions.md','V51 đối chiếu kann với will trong một lời khai đủ hai vế; đây là giới hạn thông tin của cụm hoạt động, không lặp lời khai ấy.')
task(2,'Nhãn tiếng Việt là trời đang mưa. Chọn cụm Đức đã học thể hiện một câu hoàn chỉnh thay vì ghép Es với danh từ Regen.',
     'Es regnet.',['Es Regen.','Die Sonne scheint.','Es schneit.'],
     'Es regnet nghĩa là trời mưa. Der Regen là danh từ mưa, nên Es Regen không phải câu mẫu có động từ. Die Sonne scheint là trời nắng; Es schneit là tuyết rơi. Học cả cụm để không giữ đúng chủ đề mà đổi mất hiện tượng.',
     'vocab-weather-hobbies','Nhận cụm hiện tượng regnet khác danh từ Regen và hiện tượng khác','library/weather-hobbies-and-descriptions.md','R14–R16 hỏi nơi/nhiệt độ từ dự báo; câu mới kiểm cách gọi hiện tượng, không suy thời tiết từ mùa như hai stem còn chờ.')
task(2,'Dự báo giả chỉ nói Der Himmel ist bewölkt. Không có dòng nhiệt độ hoặc gió. Chọn phần đã được nói rõ.',
     'Bầu trời nhiều mây; chưa có số đo nhiệt độ trong dòng ấy.',
     ['Nhiệt độ chắc chắn 0 độ.','Chắc chắn không có gió.','Trời đang có nắng và không mây.'],
     'Bewölkt mô tả nhiều mây. Nó không phải một số nhiệt độ hoặc khẳng định gió bằng không. Không lấy một đặc điểm để tự điền những cột chưa có dữ liệu; lời giải chỉ giữ đặc điểm của Himmel đã được nêu.',
     'vocab-weather-hobbies','Đọc bewölkt theo đặc điểm bầu trời, không gán nhiệt độ/gió','library/weather-hobbies-and-descriptions.md','V78 phối hợp ba điều kiện đã có; câu này phân biệt loại thông tin của một tính từ với các trường hoàn toàn chưa nêu.')
task(2,'Hai ghi chú dùng schwer: Der Koffer ist schwer. Die Aufgabe ist schwer. Aufgabe = nhiệm vụ. Chọn nghĩa theo đúng hai ngữ cảnh.',
     'Vali nặng; nhiệm vụ khó.',
     ['Vali khó hiểu; nhiệm vụ nặng cân.','Vali nhẹ; nhiệm vụ dễ.','Cả hai chắc chắn nói về giá đắt.'],
     'Schwer có thể là nặng theo trọng lượng với Koffer hoặc khó theo độ khó với Aufgabe. Danh từ đi cùng giúp chọn nghĩa. Không áp một bản dịch nặng cân cho mọi lần gặp schwer; câu không cho số kilôgam hay giá.',
     'vocab-adjectives','Chọn nghĩa đa nghĩa của schwer theo danh từ','library/weather-hobbies-and-descriptions.md','V27 hỏi đối lập groß/klein; câu này chọn nghĩa theo hai trường ngữ cảnh, không thêm một cặp trái nghĩa cùng kiểu.')
task(2,'Áo đúng cỡ nhưng đang bẩn. Bạn chỉ cần diễn tả tình trạng sạch/bẩn, không phải độ vừa. Chọn câu phù hợp.',
     'Die Jacke ist schmutzig.',
     ['Die Jacke ist sauber.','Die Jacke ist zu klein.','Die Jacke ist zu groß.'],
     'Schmutzig là bẩn; sauber là sạch. Zu klein/zu groß nêu độ vừa không phù hợp, trái dữ kiện áo đúng cỡ. Việc một áo bẩn không tự cho biết đắt/rẻ hoặc người bán có dịch vụ giặt.',
     'vocab-adjectives','Chọn thuộc tính tình trạng schmutzig, tách khỏi độ vừa','library/weather-hobbies-and-descriptions.md','V58 mô tả áo quá nhỏ và tăng cỡ; câu này giữ cỡ phù hợp, chỉ đổi thuộc tính được cần nói.')
task(2,'Bạn mô tả xe buýt đang đông người bằng cặp từ đã học voll/leer. Chọn câu giữ đúng tình trạng đó.',
     'Der Bus ist voll.',
     ['Der Bus ist leer.','Der Bus ist sauber.','Der Bus ist schmutzig.'],
     'Voll trong ngữ cảnh xe đông là đầy/đông; leer là rỗng/vắng. Sauber/schmutzig nói sạch/bẩn, không trả lời lượng người. Câu không cho số chỗ chính xác hoặc nói xe có được nhận thêm khách thật hay không.',
     'vocab-adjectives','Phân biệt mật độ người voll/leer với sạch/bẩn','library/weather-hobbies-and-descriptions.md','Chưa có câu bank kiểm voll/leer; đây là thuộc tính mới, không lặp nghĩa phương tiện hoặc thao tác lên/xuống xe.')
task(2,'Lan cần yên tĩnh để học; âm lượng hiện tại vượt mức phù hợp với việc học. Chọn câu nêu rõ ý quá mức, không chỉ cường độ lớn.',
     'Die Musik ist zu laut.',
     ['Die Musik ist sehr laut.','Die Musik ist leise.','Die Musik ist nicht laut.'],
     'Zu laut là to quá so với nhu cầu. Sehr laut chỉ nói rất to, chưa nêu rõ vượt mức phù hợp. Leise/nicht laut không giữ tình trạng đã cho. Không dùng câu này làm quy tắc về một ngưỡng âm lượng chung cho mọi người.',
     'vocab-adjectives','Dùng zu thay sehr khi cần nghĩa vượt nhu cầu','library/weather-hobbies-and-descriptions.md','V7 cũ kiểm đối lập leise/laut; ở đây cả sehr laut và zu laut đều nói to, khác biệt nằm ở mức so với nhu cầu.')
task(2,'Người hỏi Wann kann ich die Wohnung besichtigen? đang muốn làm gì trước mắt? Chưa có lời nhận thuê hoặc hợp đồng trong dữ kiện.',
     'Xin thời điểm để đi xem căn hộ.',
     ['Thông báo đã ký hợp đồng thuê.','Xin người cho thuê sửa máy sưởi.','Yêu cầu đổi giá điện thành miễn phí.'],
     'Besichtigen trong bài là đi xem căn hộ; Wann hỏi khi nào có thể làm việc đó. Không xem lời xin lịch xem nhà là nhận thuê. G63 đã luyện khung câu hỏi; ở đây cần hiểu mục đích thực tế của động từ.',
     'vocab-home','Hiểu hành động besichtigen khác nhận thuê/sửa chữa','library/home-and-service-requests.md','G63 kiểm modal/chủ ngữ trong khung; câu này kiểm nghĩa và phạm vi cam kết của hành động, không hỏi lại dạng chia.')
task(2,'Quảng cáo giả chưa nói có thang máy. Bạn cần hỏi đúng mục còn thiếu, không tự ghi có hoặc không. Chọn câu hỏi phù hợp.',
     'Gibt es einen Aufzug?',
     ['Die Wohnung hat einen Aufzug.','Wie hoch ist die Miete?','Wann kann ich die Wohnung besichtigen?'],
     'Aufzug là thang máy; Gibt es einen Aufzug? hỏi có hay không. Câu trần thuật Die Wohnung hat einen Aufzug tự thêm dữ kiện; hỏi Miete hỏi tiền thuê, besichtigen hỏi lịch xem. Việc quảng cáo không nhắc chưa đủ để kết luận không có.',
     'vocab-home','Chọn lời hỏi tiện ích Aufzug chưa được nêu','library/home-and-service-requests.md','R10 lấy tiện ích đã có trong quảng cáo; câu này tạo lời hỏi đúng về tiện ích chưa ghi, không chọn lại tủ lạnh/ban công từ danh sách cũ.')

task(3,'Thực đơn giả: Suppe 5,20 euro/phần; Flasche Wasser 2,00 euro/chai. Bạn gọi một súp và một chai nước. Hóa đơn ghi hai súp, một chai nước, tổng 12,40. Bạn trả 15 euro. Chọn yêu cầu đối chiếu giữ đúng món/lượng/tổng và tiền thừa sau khi sửa, chỉ tính các khoản đã nêu.',
     'Nhờ sửa hai súp thành một: tổng 7,20 euro; tiền thừa 7,80 euro.',
     ['Giữ hai súp, đổi nước thành miễn phí: tổng 10,40; thừa 4,60.','Giữ tổng 12,40 vì hóa đơn đã in; thừa 2,60 dù sai lượng.','Sửa thành một súp nhưng bỏ luôn nước: tổng 5,20; thừa 9,80.'],
     'Yêu cầu là một súp và một chai nước: 5,20+2,00=7,20. Hóa đơn hai súp cộng nước đúng bằng12,40 nhưng sai lượng so với lời gọi. Sửa lượng không xóa nước; tiền thừa từ15 là7,80. Đây là đối chiếu bảng giả, chưa xác nhận quầy đã thực hiện yêu cầu sửa.',
     'vocab-food-home','Đối chiếu hóa đơn với yêu cầu, sửa đúng lượng rồi tính tổng/tiền thừa','library/food-shopping-dialogues.md','V55 kiểm đơn vị chai/ly; V72 sửa lời nhắc món và chờ nhà bếp. Câu mới kiểm một chứng từ tính tiền có phép tính đúng nhưng sai lượng gốc, không chỉ đổi giá trong cùng tác vụ.')
task(3,'Nhu cầu giả: cần thang máy và cần giá đã bao gồm điện. Tin A: Aufzug vorhanden; Strom nicht enthalten. Tin B: Strom enthalten; chưa nói Aufzug. Tin C: Aufzug vorhanden; Strom enthalten. Vorhanden = có. Hiện chỉ xin xem nhà, chưa nhận thuê. Chọn tin đáp ứng rõ cả hai tiêu chí cùng lời nhắn đúng bước.',
     'C: Wann kann ich die Wohnung besichtigen? Chưa tuyên bố đã nhận thuê.',
     ['A vì Strom nicht enthalten nghĩa là đã tính điện trong giá.','B vì không nhắc Aufzug nghĩa là chắc chắn có thang máy.','C: Tôi đã ký thuê căn hộ chỉ vì đã thấy hai dữ kiện.'],
     'C ghi rõ cả thang máy và điện trong giá. A loại điện khỏi giá; B chưa cho biết thang máy. Lời xin lịch besichtigen giữ bước xem nhà, không tự biến việc đọc tin thành ký hợp đồng. C chỉ phù hợp hai tiêu chí đã cho; không kết luận phù hợp mọi yêu cầu thuê thật.',
     'vocab-home','Phối hợp tiện ích, phạm vi giá và giới hạn hành động xem nhà','library/home-and-service-requests.md','V74 tính tổng chưa biết điện; câu này không tính ngân sách mà phân biệt thiếu dữ kiện với không bao gồm, rồi giữ đúng bước giao tiếp trước cam kết.')
task(3,'Yêu cầu giả: một Einzelzimmer cho một người, Anreise 4/9, Abreise 6/9 (ngày/tháng). Phản hồi: Die Reservierung ist bestätigt: Doppelzimmer, zwei Personen, Anreise 4/9, Abreise 6/9. Chọn việc ghi nhận phù hợp; chưa được sửa loại phòng hoặc số người.',
     'Phản hồi có xác nhận nhưng sai loại phòng và số người; nhờ sửa và xác nhận lại đúng yêu cầu.',
     ['Ghi toàn bộ yêu cầu đã đúng vì thấy bestätigt, bỏ qua các trường khác.','Ghi sai ngày đến và rời, còn loại phòng/số người đúng.','Ghi chưa có bất kỳ lời xác nhận nào vì bestätigt có nghĩa là kiểm tra.'],
     'Bestätigt là được xác nhận, khác prüfe das là kiểm tra. Nhưng phạm vi được xác nhận trong lời phản hồi là phòng đôi/hai người, không khớp phòng đơn/một người; hai ngày lại khớp. Cần giữ cả trạng thái và đối chiếu đối tượng của xác nhận, không phủ nhận từ bestätigt hoặc chấp nhận sai trường.',
     'vocab-travel-hotel','Đọc xác nhận theo đúng đối tượng/trường, phát hiện hai sai khác mà không đổi ngày đúng','library/hotel-booking-and-confirmation.md','V63 và bài hotel phân biệt chờ với xác nhận; tác vụ này đã có từ xác nhận rõ nhưng nội dung xác nhận lệch nhu cầu, không hỏi lại đã trả lời hay chưa.')
task(3,'Bảng giả: Zug A, Abfahrt 10:00, Ankunft 11:00; Zug B, Abfahrt 11:05. Cập nhật chỉ cho Zug A: Ankunft zwölf Minuten später (đến chậm 12 phút). Không có cập nhật cho B. Chọn cách đọc lại bảng, không tự dời B theo A.',
     'A đến 11:12; B vẫn khởi hành 11:05 theo bảng, nên A tới sau giờ B chạy 7 phút.',
     ['A đến 11:00; B tự dời thành 11:17, nên mọi giờ đều khớp.','A đến 11:12; B chắc chắn chờ đến 11:12 vì cùng hành trình.','Đổi Abfahrt của A thành 11:12 và giữ Ankunft 11:00.'],
     'Cập nhật gắn vào Ankunft của A:11:00+12phút=11:12. B không nhận cập nhật nên Abfahrt vẫn11:05; A tới muộn hơn7phút theo mô hình. Không thay cột khởi hành của A hoặc tự hứa B chờ. Ngoài đời cần thông tin vận hành mới; bài chỉ tính dữ kiện giả đã nêu.',
     'vocab-city-travel','Gắn cập nhật chậm đúng phương tiện/cột, giữ mốc độc lập và so thứ tự','library/city-transport-and-directions.md','V66 kiểm nghĩa abfahren; V67 chọn cột Gleis. Câu này cập nhật Ankunft một chuyến và đối chiếu Abfahrt chuyến khác, không lặp thao tác đổi xe V75 hoặc lịch đi/về V77.')

def main():
    from apply_b5_path import clean
    receipt=E/'b3-vocab-b-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==199
    after=copy.deepcopy(before);qs=after['questions/vocabulary.yaml']['questions'];rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in V:
        q={k:clean(v) if isinstance(v,str) else [clean(x) for x in v] if k=='options' else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert len(q['options'])==len(set(q['options']))==4
        sid='s_'+hashlib.sha1(('de\0vocabulary\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        row=dict(domain='vocabulary',index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'});row['primary_stage']='B3';rows.append(row);qs.append(q)
    assert len(V)==20 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[0,16,4]
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=199,questions_after=219,questions_added=20,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_vocabulary=20,added_difficulty=[0,16,4],full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added20 tasks;199 prior rows preserved;219 current questions.')
if __name__=='__main__':main()
