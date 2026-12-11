"""Append B4 lexical interpretation and three original reading contexts."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
from add_b1_questions import item
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';T=[]
POSITIONS=[0,2,1,3,1,0,2,3,0,2,1,3,0,2,1,3,2,0,1]
PASSAGES={
'D': 'Am Samstag sind Emil und Nora nach Bonn gefahren. Emil hat die Fahrkarten gekauft. Nora hat zwei Flaschen Wasser mitgebracht. Im Museum haben sie keine Fotos gemacht, weil das dort nicht erlaubt war. Nora hat später vor dem Museum ein Foto gemacht. Emil hat gesagt: „Mir hat der Ausflug gut gefallen.“',
'E': 'Ich suche ein ruhiges Zimmer zum Lernen. Gestern habe ich drei Zimmer besichtigt. Zimmer A ist groß, aber die Musik aus dem Café ist zu laut. Zimmer B ist kleiner als A und ruhig; es kostet 450 Euro im Monat. Zimmer C ist so groß wie B und kostet 420 Euro; dort ist es aber nicht ruhig. Ich habe höchstens 460 Euro pro Monat und brauche Ruhe. Wenn Zimmer B noch frei ist, möchte ich es nehmen. Ich weiß aber noch nicht, ob es frei ist. Ich habe noch nicht Ja gesagt.',
'F': 'Hallo Ben, ich habe dir gestern eine E-Mail geschrieben, aber ich habe deine Antwort noch nicht bekommen. Ich möchte wissen, ob du am Freitag kommen kannst. Wenn du Zeit hast, bring bitte dein Deutschbuch mit. Ich weiß noch nicht, wann Lea ankommt. Sie hat nur gesagt, dass sie am Freitag bis siebzehn Uhr arbeiten muss. Bitte antworte mir bis Donnerstag um achtzehn Uhr. Viele Grüße, Tom',
}
GLOSSES={'D':'Ausflug = chuyến đi chơi; nicht erlaubt = không được phép.',
         'E':'Ruhe = sự yên tĩnh; höchstens = tối đa; zum Lernen = để học.',
         'F':'Deutschbuch = sách tiếng Đức.'}

def task(domain,level,stem,correct,wrong,why,lesson,target,source,novelty,group=None):
    answer=POSITIONS[len(T)];options=list(wrong);options.insert(answer,correct)
    entry=item(level,stem,options,answer,why,lesson,target,source,novelty)
    entry['domain']=domain
    if group:entry['passage_group']=group
    T.append(entry)

def vocab(level,stem,correct,wrong,why,lesson,target,source,novelty):
    task('vocabulary',level,stem,correct,wrong,why,lesson,target,source,novelty)

def reading(group,level,prompt,correct,wrong,why,lesson,target,source,novelty):
    stem=f'Đoạn giả {group}:\n{PASSAGES[group]}\nChú giải: {GLOSSES[group]}\n\n{prompt}'
    task('reading',level,stem,correct,wrong,why,lesson,target,source,novelty,group)

vocab(1,'Trong câu Ich habe Lea angerufen, angerufen chỉ hành động nào đã được thực hiện?',
      'Đã gọi điện cho Lea.',['Đã đi bộ tới nhà Lea.','Đã mua đồ cho Lea.','Đã đọc tên Lea.'],
      'Anrufen là gọi điện; angerufen là Partizip II trong câu Tôi đã gọi điện cho Lea. Câu chưa cho biết Lea có nhấc máy hoặc đồng ý điều gì không. Không đổi hành động gọi thành gặp trực tiếp hoặc một kết quả chưa nêu.',
      'perfekt','Nhận nghĩa hành động angerufen ở dạng đã học trong Perfekt','library/perfekt-auxiliary-and-practice.md','G35 yêu cầu dạng anrufen trong lời nhờ, G11 kiểm khung tách. Câu này nhận nghĩa ở Partizip II, chưa có câu vocabulary riêng kiểm hành động quá khứ này.')
vocab(1,'Theo dòng thời gian hôm nay = ngày 10 tháng Năm, gestern = ngày 9. Cụm vorgestern nói về ngày nào?',
      'Ngày 8 tháng Năm.',['Ngày 9 tháng Năm.','Ngày 10 tháng Năm.','Ngày 11 tháng Năm.'],
      'Vorgestern là hôm kia, lùi hai ngày từ hôm nay; gestern chỉ lùi một ngày. Với ngày gốc10 tháng Năm, vorgestern là ngày8. Không dùng lịch hiện tại của người làm bài thay mốc hôm nay giả đã cho.',
      'perfekt','Phân biệt mốc vorgestern và gestern theo ngày gốc của câu kể','library/perfekt-auxiliary-and-practice.md','Các câu số/giờ bậc1 đọc dạng số hoặc lịch trong ngày. Đây là từ chỉ ngày tương đối dùng khi kể quá khứ, không phải đổi chữ số trong cùng bài đọc giờ.')
vocab(2,'Nhật ký: Lea hat eine Jacke anprobiert. Tom hat eine Software ausprobiert. Software = phần mềm. Chọn cặp hành động giữ đúng người, đối tượng và nghĩa hai động từ.',
      'Lea đã mặc thử áo khoác; Tom đã thử phần mềm.',
      ['Lea đã thử phần mềm; Tom đã mặc thử áo khoác.','Cả hai đều đã mua áo khoác.','Lea đã giặt áo khoác; Tom đã trả tiền phần mềm.'],
      'Anprobieren là mặc/thử đồ để xem có vừa; ausprobieren là thử dùng/thử nghiệm trong câu về phần mềm. Hai câu dùng Perfekt đã học. Thử không tự đồng nghĩa mua hoặc thanh toán, và không hoán đổi người chỉ vì hai phân từ gần hình thức.',
      'perfekt','Đọc anprobiert/ausprobiert theo loại đối tượng trong nhật ký','decks/de-separable-verbs.yaml','G76 kiểm vị trí ge- của ausprobiert; V57 hỏi nơi thử đồ. Câu mới phân biệt nghĩa hai động từ gần hình thức qua áo/phần mềm, không kiểm lại cùng quy tắc tạo phân từ.')
vocab(2,'Bản ghi chỉ nói Ich habe das Essen vorbereitet. Chuẩn bị = vorbereiten. Người đọc ghi thêm Bữa ăn đã được phục vụ và mọi người đã ăn xong. Chọn cách sửa giữ đúng phạm vi hành động đã báo.',
      'Chỉ giữ đã chuẩn bị bữa ăn; chưa có dữ kiện phục vụ hoặc ăn xong.',
      ['Giữ toàn bộ vì chuẩn bị luôn có nghĩa là ăn xong.','Đổi thành chưa chuẩn bị gì vì không thấy câu về ăn.','Đổi thành chỉ gọi điện đặt món vì đó là cùng nghĩa.'],
      'Vorbereitet nêu việc đã chuẩn bị. Phục vụ và ăn xong là những hành động khác, không có trong lời báo. Việc chưa nêu ăn xong cũng không phủ nhận hành động chuẩn bị đã được nói rõ. Đây là báo cáo giả, không đánh giá chất lượng món ăn.',
      'perfekt','Giữ ranh giới giữa chuẩn bị và hoàn thành các bước sau','decks/de-separable-verbs.yaml','V72 kiểm sửa yêu cầu món và chờ nhà bếp; câu này là một việc chuẩn bị đã thực hiện, không lấy bước ấy làm bằng chứng các hành động sau cũng hoàn tất.')
vocab(2,'Người học nói Ich habe die Frage noch nicht verstanden. Họ chưa nói có muốn trả lời hay không. Chọn bản ghi giữ đúng điều đã nói.',
      'Người học chưa hiểu câu hỏi; chưa biết họ có muốn trả lời không.',
      ['Người học đã hiểu rõ và chắc chắn từ chối trả lời.','Người học không bao giờ hiểu bất cứ câu hỏi nào.','Người học đã trả lời xong nên không cần hiểu nữa.'],
      'Noch nicht verstanden là đến lúc nói vẫn chưa hiểu. Câu không phải tôi không muốn trả lời, cũng không khái quát thành không bao giờ hiểu mọi câu. Cần giữ tân ngữ die Frage và trạng thái chưa hiểu hiện tại, không gán thái độ từ chối.',
      'perfekt','Tách chưa hiểu một câu hỏi khỏi thái độ không muốn trả lời','library/perfekt-auxiliary-and-practice.md','V54 phân biệt còn/chưa/không còn ở sự hiện diện; câu này kiểm trạng thái hiểu một đối tượng cụ thể với việc tự gán ý muốn, không lặp ba người có mặt.')
vocab(2,'Nhật ký: Wir sind am Sonntag zu Hause geblieben. Chọn cách hiểu giữ đúng bleiben trong câu Perfekt này.',
      'Chủ nhật chúng tôi đã ở lại nhà.',
      ['Chủ nhật chúng tôi đã rời nhà để đến một nơi khác.','Chủ nhật chúng tôi đã mời tất cả mọi người đến nhà.','Chủ nhật chúng tôi đã mua một ngôi nhà.'],
      'Bleiben là ở lại; geblieben là Partizip II với sein ở mẫu này. Zu Hause nêu nơi ở lại. Câu không nêu việc mời khách hoặc mua nhà, cũng không đồng nghĩa đi từ nhà tới nơi khác. Không suy thêm mọi ngày khác đều ở nhà.',
      'perfekt','Đọc nghĩa ở lại của geblieben, không hoán đổi với hành trình đi','library/perfekt.md','V16 chỉ hỏi nguyên mẫu aufstehen; các câu hành trình bậc3 kiểm khởi hành/đến/xuống xe. Câu này nêu việc ở lại ở dạng quá khứ, không thêm một chặng di chuyển đổi tên.')
vocab(2,'Hai câu: Ich habe den Schlüssel verloren. Lea hat ihn gefunden. Chọn bản ghi giữ đúng mất/tìm thấy và không thêm việc trả lại.',
      'Tôi đã đánh mất chìa khóa; Lea đã tìm thấy nó, chưa nói đã trả cho tôi.',
      ['Lea đã đánh mất chìa khóa còn tôi tìm thấy nó.','Tôi đã tìm thấy chìa khóa và Lea chắc chắn đã trả lại.','Cả hai câu chỉ nói hai người định mua chìa khóa mới.'],
      'Verloren từ verlieren là đánh mất; gefunden từ finden là tìm thấy. Ihn quy chiếu der Schlüssel. Tìm thấy chưa phải trả lại, nên không tự ghi một bước giao chìa khóa đã xong. Hai hành động có người thực hiện khác nhau.',
      'perfekt','Phân biệt verloren/gefunden và theo dõi cùng đối tượng qua ihn','decks/de-verbs-50.yaml','R39–R42 có chìa khóa để sắp xếp sửa nhà nhưng không kiểm verlieren/finden. Câu này đối chiếu hai hành động trái hướng và đại từ quy chiếu, không hỏi lại nơi đặt chìa khóa.')
vocab(3,'Phiếu luyện có ba trường quá khứ: Kiến thức: Lan wusste die Antwort nicht. Khả năng/cơ hội, chưa báo kết quả thực hiện: Lan konnte die Lehrerin anrufen. Ý muốn: Lan wollte die Lehrerin nicht anrufen. Chọn tóm tắt giữ đúng phạm vi ba trường.',
      'Lan không biết câu trả lời; có thể gọi cô giáo nhưng không muốn gọi; chưa được ghi đã thực hiện cuộc gọi.',
      ['Lan biết câu trả lời nhưng không thể gọi cô giáo, dù rất muốn gọi.','Lan không biết câu trả lời và đã gọi xong vì konnte luôn báo hành động hoàn tất.','Lan không muốn gọi nên chắc chắn không biết gọi điện bằng cách nào.'],
      'Wusste...nicht phủ định việc biết thông tin. Trong trường khả năng/cơ hội đã giới hạn rõ, konnte chưa báo kết quả thực hiện; wollte...nicht nêu không muốn. Với cách dùng đã quy định trong phiếu, muốn ghi cuộc gọi đã thực hiện cần dữ kiện riêng như hat angerufen. Không lấy riêng bài này làm quy tắc cho mọi cách dùng konnte, cũng không tự ghi Lan thiếu kỹ năng dùng điện thoại.',
      'praeteritum','Giữ riêng wissen/können/wollen ở quá khứ và giới hạn suy luận về hành động đã thực hiện','library/praeteritum-sein-haben-modal.md','V51 đối chiếu kann/will ở hiện tại. Câu mới thêm trường tri thức wusste, đọc ba gốc Präteritum và tách khả năng quá khứ khỏi sự kiện hoàn tất; không chỉ đổi tên người trong cặp cũ.')
vocab(3,'Phiếu hai áo riêng biệt: Die blaue Jacke habe ich anprobiert, aber nicht gekauft. Die weiße Jacke habe ich gekauft, aber noch nicht anprobiert. Chọn bản ghi đủ bốn trường thử/mua theo đúng từng áo.',
      'Áo xanh: đã thử, không mua; áo trắng: đã mua, chưa thử.',
      ['Áo xanh: đã mua, chưa thử; áo trắng: đã thử, không mua.','Cả hai áo đều đã thử và mua vì mỗi câu đều có habe ich.','Cả hai áo đều chưa thử và chưa mua vì mỗi câu đều có một từ phủ định.'],
      'Ở câu áo xanh, nicht phủ định gekauft, không xóa anprobiert. Ở câu áo trắng, noch nicht phủ định anprobiert, không xóa gekauft. Đuôi blaue/weiße đứng sau die theo mẫu đã học. Không gom một từ phủ định thành phủ định mọi hành động của cả hai áo.',
      'perfekt','Theo dõi hai đối tượng và phạm vi phủ định từng hành động trong bốn trường quá khứ','library/perfekt-auxiliary-and-practice.md','R45 phân biệt được phép thử với đã mua, chưa nêu việc nào thực hiện. Câu này có hai lịch sử đối lập được báo rõ; phải đọc phạm vi phủ định theo từng áo, không xem hành động thử là bằng chứng mua.')

reading('D',1,'Ai đã mua vé theo đoạn này?',
        'Emil.',['Nora.','Cả hai chắc chắn mỗi người đã mua hai vé.','Nhân viên bảo tàng.'],
        'Emil hat die Fahrkarten gekauft nghĩa là Emil đã mua vé. Nora được gắn với việc mang hai chai nước, không phải mua vé. Đoạn không cho số vé từng người mua, nên không tự thêm hai vé mỗi người.',
        'perfekt','Gán hành động đã thực hiện cho đúng chủ thể trong hai dòng Perfekt','library/perfekt.md','R2 hỏi một hành động quá khứ của Julia; câu này kiểm chủ thể mua vé giữa hai người có các hành động được phân công khác nhau, không sao chép đoạn hoặc sự việc cũ.')
reading('D',2,'Theo quan hệ weil trong đoạn, tại sao hai người không chụp ảnh bên trong bảo tàng?',
        'Vì việc đó không được phép ở bên trong nơi này theo tình huống giả.',
        ['Vì Nora không mang nước.','Vì họ chắc chắn không thích chụp ảnh ở bất kỳ đâu.','Vì Emil không mua vé.'],
        'Weil das dort nicht erlaubt war nêu lý do: vì việc đó không được phép ở đó. Dort ở câu này quy chiếu im Museum. Đây là quy định giả của văn bản, không khẳng định mọi bảo tàng thật đều cấm ảnh hoặc hai người không thích chụp ảnh.',
        'subordinate-clauses','Đọc nguyên nhân với weil và phạm vi nơi chốn của lời cấm giả','library/subordinate-clauses.md','R11 hỏi lý do hủy họp từ thông báo có weil; câu mới cần giữ nơi áp dụng của lý do khi phần sau có ảnh ngoài bảo tàng, không thay tên người trong cùng sự kiện họp.')
reading('D',2,'Nora đã chụp một bức ảnh ở đâu và khi nào so với phần không chụp ảnh trong bảo tàng?',
        'Sau đó, ở phía trước/bên ngoài bảo tàng.',
        ['Trước đó, ngay bên trong bảo tàng.','Tại quầy mua vé trước lúc tới Bonn.','Đoạn nói Nora không chụp ảnh ở bất kỳ đâu.'],
        'Später vor dem Museum là sau đó ở trước bảo tàng; vor dem Museum ở đây là vị trí, còn später mới là mốc sau đó. Không đọc vor thành trước đó về thời gian trong cụm địa điểm này, cũng không mở rộng keine Fotos im Museum thành không ảnh ở mọi nơi.',
        'perfekt','Phân biệt vor chỉ nơi chốn với später chỉ trình tự trong câu kể','library/perfekt-auxiliary-and-practice.md','Chưa có câu reading kiểm hai loại mốc vor dem Museum/später. Câu này không hỏi lại lý do bị cấm của câu trước; nó xác định vị trí và trình tự của một việc đã làm.')
reading('D',3,'Có thể ghi rằng cả Emil và Nora đều đã nói thích chuyến đi không? Chọn kết luận giữ đúng người có lời đánh giá.',
        'Chỉ có lời Emil nói thích chuyến đi; chưa có lời đánh giá của Nora.',
        ['Có, vì cả hai cùng đến Bonn thì chắc chắn đều nói thích.','Không ai nói gì về chuyến đi vì gefallen chỉ nghĩa là đã mua.','Chỉ Nora nói thích, còn Emil nói không thích.'],
        'Sau Emil hat gesagt là lời trích Mir hat der Ausflug gut gefallen (Tôi đã thích chuyến đi). Mir ở trong lời trích thuộc người nói Emil. Nora có hành động chụp ảnh nhưng đoạn không thuật lời đánh giá của cô. Không lấy cùng tham gia hoặc chụp ảnh làm bằng chứng cả hai đã nói cùng một ý.',
        'perfekt','Giới hạn lời đánh giá được trích ở đúng người nói, không suy ý kiến cả nhóm','library/perfekt-auxiliary-and-practice.md','R45 kiểm lời cho phép chưa chứng minh hành động mua. Câu này có lời đánh giá rõ của một người nhưng không được gán lời đó cho người khác; đối tượng suy luận là người phát ngôn, không trạng thái mua.')

reading('E',1,'Người viết báo đã đi xem bao nhiêu phòng trong ngày hôm qua?',
        'Ba phòng.',['Một phòng.','Hai phòng.','Chưa xem phòng nào vì vẫn chưa nói đồng ý.'],
        'Gestern habe ich drei Zimmer besichtigt báo đã xem ba phòng. Chưa nói đồng ý thuê là trạng thái khác, không phủ nhận việc đi xem đã thực hiện. Không đếm chỉ B vì B là phòng được cân nhắc ở đoạn cuối.',
        'perfekt','Tách số đối tượng đã xem khỏi số đối tượng được cân nhắc chọn','library/perfekt.md','R7 cũ lấy số phòng trong một căn hộ; ở đây ba Zimmer là ba đối tượng đã đi xem, không phải ba phòng cấu thành một căn hộ được rao.')
reading('E',2,'Giữ đúng hai quan hệ so sánh, C so với B và B so với A có kích thước thế nào?',
        'C lớn bằng B; B nhỏ hơn A.',
        ['C lớn hơn B; B lớn bằng A.','C nhỏ hơn B; B lớn hơn A.','C lớn bằng A vì có giá thấp hơn.'],
        'So groß wie B là lớn bằng B; kleiner als A là nhỏ hơn A. Giá420/450 không xác định kích thước, và thứ tự tên A/B/C cũng không tạo quan hệ lớn nhỏ. Hai cấu trúc so bằng và so hơn được đọc theo từng cặp.',
        'adjective-endings','Phối hợp so groß wie và kleiner als, không suy kích thước từ giá','library/adjective-comparison-and-practice.md','V27 chỉ hỏi cặp trái nghĩa groß/klein. Đây là hai quan hệ giữa ba đối tượng trong văn bản, không kiểm lại nghĩa một tính từ hoặc chỉ chọn ô đuôi.')
reading('E',3,'Với nhu cầu yên tĩnh và giới hạn tiền, có thể ghi người viết đã chọn và được giữ phòng B chắc chắn chưa?',
        'B phù hợp các tiêu chí đã nêu, nhưng còn chờ biết có trống không; chưa có lời đồng ý nhận thuê.',
        ['Đã giữ chắc B vì câu Wenn B còn trống tự xác nhận B đang trống.','Phải chọn C vì rẻ hơn, dù không yên tĩnh.','B chắc chắn vượt giới hạn vì450 lớn hơn460.'],
        'B yên tĩnh và450≤460, còn A/C trái nhu cầu yên tĩnh. Nhưng Wenn...noch frei ist là điều kiện; người viết nói rõ chưa biết ob es frei ist và chưa nói Ja. Phù hợp giá/nhu cầu không biến điều kiện còn trống hoặc việc nhận thuê thành sự thật đã xác nhận.',
        'subordinate-clauses','Đối chiếu tiêu chí rồi giữ điều kiện wenn và trạng thái chưa biết ob, không biến ý muốn thành nhận thuê','library/clause-meaning-and-practice.md','V96 chọn tin đủ tiện ích và xin lịch xem; đoạn này thêm điều kiện chưa được biết đúng/sai cùng giá/so sánh và lời chưa đồng ý. Không tạo một quảng cáo đổi số tiền để hỏi cùng tiện ích.')

reading('F',2,'Trong thư này, hai điều Tom chưa biết liên quan tới Ben và Lea là gì?',
        'Ben có thể đến thứ Sáu không; Lea sẽ đến lúc nào.',
        ['Ben đến lúc nào; Lea có thể mua sách không.','Ben đã trả lời chưa và Lea muốn mua áo nào; cả hai đã được xác nhận.','Cả Ben và Lea đều chắc chắn đến lúc18giờ thứ Năm.'],
        'Ob du am Freitag kommen kannst hỏi có/không về khả năng của Ben. Wann Lea ankommt hỏi thời điểm Lea đến. Hai phần nêu hai loại điều chưa biết, không cung cấp sẵn một giờ đến chung. Chưa có phản hồi của Ben trong lời báo.',
        'subordinate-clauses','Đọc hai trường thông tin chưa biết của hai người qua ob và wann','library/clause-meaning-and-practice.md','G78 chuyển hình thức hai câu hỏi cùng một chuyến tàu. Câu này đọc thư đã có khung đúng, cần phân công thông tin cho hai người và không tự điền câu trả lời; không làm lại phép chuyển khung.')
reading('F',2,'Trong lời nhờ bring bitte dein Deutschbuch mit gửi bằng du, ai được nhờ mang và sách thuộc người nào?',
        'Ben được nhờ mang sách tiếng Đức của Ben.',
        ['Tom được nhờ mang sách của Lea.','Lea được nhờ mang sách của Tom.','Ben được nhờ mang sách của Tom vì Tom viết thư.'],
        'Thư mở Hallo Ben và người nhận được xưng du/dein. Vì vậy dein Deutschbuch là sách của Ben, không phải của người viết Tom. Điều kiện Wenn du Zeit hast vẫn thuộc lời nhờ; câu không tự chứng minh Ben đã nhận lời hoặc đã mang sách tới.',
        'subordinate-clauses','Giải quy chiếu du/dein theo vai người nhận, không gán sở hữu cho người viết','library/clause-meaning-and-practice.md','R13/R24 hỏi vật phải mang theo; câu này đã cho vật, kiểm người nhận và chủ sở hữu của dein trong thư. G70 yêu cầu tự viết euer/Ihre khác register; đây là giải quy chiếu trong đoạn có hai người thứ ba.')
reading('F',2,'Chỉ từ lời Lea được thuật lại, đã đủ dữ kiện ghi Lea tới chỗ gặp đúng17giờ thứ Sáu chưa?',
        'Chưa; lời báo chỉ nói Lea phải làm việc đến17giờ, chưa nói giờ cô ấy đến.',
        ['Đủ; mọi câu có bis fünf Uhr đều là giờ đến nơi.','Đủ;17giờ là hạn trả lời thư của Ben.','Đủ; Lea đã nói đến đúng18giờ thứ Năm.'],
        'Dass sie am Freitag bis siebzehn Uhr arbeiten muss là phải làm việc đến17giờ thứ Sáu. Mốc ấy gắn với arbeiten, không với ankommen; Tom còn nói chưa biết wann Lea ankommt. Hạn18giờ thứ Năm gắn với lời nhờ Ben trả lời, không phải lời Lea báo đến. Không tự gộp ba loại mốc của hai người.',
        'subordinate-clauses','Gắn mốc bis vào đúng hoạt động/người, phân biệt kết thúc làm việc với giờ đến chưa biết','library/subordinate-clauses.md','V77 tính cuộc hẹn và thời gian đi/về đã cho, V98 cập nhật Ankunft một chuyến tàu. Câu này không tính một thời lượng; cần giữ đúng hoạt động mà mốc thời gian bổ nghĩa trong lời gián tiếp.')

def main():
    from apply_b5_path import clean
    receipt=E/'b4-context-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==232
    after=copy.deepcopy(before);rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in T:
        domain=entry['domain'];qs=after['questions/'+domain+'.yaml']['questions']
        q={k:clean(v) if isinstance(v,str) else [clean(x) for x in v] if k=='options' else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert len(q['options'])==len(set(q['options']))==4
        sid='s_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        row=dict(index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'});row['primary_stage']='B4';rows.append(row);qs.append(q)
    assert len(rows)==19 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[4,11,4]
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=232,questions_after=251,questions_added=19,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_vocabulary=9,new_reading=10,new_passages=PASSAGES,passage_glosses=GLOSSES,added_difficulty=[4,11,4],full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added9 vocabulary and10 reading tasks;232 prior rows/IDs retained;251 questions.')
if __name__=='__main__':main()
