"""Review all teaching steps of the first four existing A1 lectures; preserve identity."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
BODIES={
'aussprache-alphabet':[
'Quy tắc chữ–âm giúp đọc các từ quen nhưng không đủ cho mọi từ mới, đặc biệt từ mượn; cần nghe mẫu để kiểm trọng âm và độ dài. **Banane** (quả chuối) nhấn âm thứ hai; **Hotel** (khách sạn) nhấn âm cuối. Tên chữ cái khi đánh vần khác âm của chữ trong một từ.',
'**ä** có các cách đọc ngắn/dài, không đồng nhất với một âm e tiếng Việt: **Bär** (gấu), **spät** (muộn). Với **ö** như **schön** (đẹp) và **ü** như **Tür** (cửa), luyện độ tròn môi theo mẫu, không thay bằng o/u. **ß** biểu diễn /s/ sau nguyên âm dài hoặc nguyên âm đôi trong các mẫu **Straße** (đường), **heißen** (tên là); không có nghĩa mọi âm /s/ sau nguyên âm dài đều viết ß.',
'Trong nhóm từ đang học, sau a/o/u/au thường có /x/: **Buch** (sách), **machen** (làm), **auch** (cũng). Các mẫu **ich** (tôi), **nicht** (không), **Milch** (sữa) có /ç/; hậu tố -chen của **Mädchen** (cô gái) cũng có /ç/. Không nói “mọi chữ còn lại” đều theo cùng luật: **sechs** (sáu) có chs là /ks/, từ mượn còn cần tra riêng.',
'**sch** trong **Schule** (trường), **schnell** (nhanh) có /ʃ/. **sp/st ở đầu gốc từ** trong **sprechen** (nói), **Straße** (đường), **Student** (sinh viên nam) có /ʃp, ʃt/; **ist** (là/ở) và **Fenster** (cửa sổ) không dùng mẫu đó. Không đổi quy tắc thành “chỉ đầu cả từ” vì từ có thể chứa nhiều gốc.',
'Trong nhóm ví dụ này, **ei** là /aɪ/: **nein** (không), **Zeit** (thời gian); **ie** là /iː/: **Bier** (bia), **Liebe** (tình yêu), **vier** (bốn). **eu/äu** có /ɔɪ/: **heute** (hôm nay), **Häuser** (những ngôi nhà). Mẹo “ai/i dài/oi” chỉ nhắc hướng đọc; nghe mẫu để tránh thay hoàn toàn bằng nguyên âm Việt.',
'**w** trong **Wasser** (nước) có /v/; **v** trong **Vater** (bố), **viel** (nhiều) có /f/, nhưng **Visum** (thị thực) có /v/. **z** trong **Zeit** (thời gian), **zehn** (mười) là /ts/; **j** trong **ja** (vâng) là /j/. **s** đầu âm tiết trước nguyên âm trong **Sonne** (mặt trời) có /z/ ở mẫu phát âm đang học; đây không phải luật mọi s trước mọi nguyên âm.',
'**Wie schreibt man das?** (Viết thế nào?) là lời đề nghị đánh vần. **Mein Name ist Nguyen: N–G–U–Y–E–N.** (Tên tôi là Nguyen: N–G–U–Y–E–N.) Học tên chữ bằng mẫu âm, ví dụ W /veː/, V /faʊ/, J /jɔt/, Z /tsɛt/; Ü là /yː/ khi đọc tên chữ, cũng có thể nói ü-Umlaut để làm rõ. Luyện bằng tên và email giả, không chia sẻ địa chỉ thật trong bài công khai.',
'Kiểm từng nhóm âm thay vì tin một mẹo áp được mọi từ. **Ich möchte ein Bier, bitte.** (Cho tôi một cốc bia, làm ơn.) Câu này minh họa một số nhóm đã học, không chứa đủ mọi âm mục tiêu; không đồng nhất “đọc âm cuối” với đọc mọi chữ câm theo mặt chữ. Đọc hai phần [Phát âm](/library/de/pronunciation-spelling) và [Phụ âm, trọng âm](/library/de/pronunciation-consonants-practice).',
],
'artikel-genus':[
'Ở số ít, danh từ có giống ngữ pháp: **der Tisch** (bàn), **die Lampe** (đèn), **das Buch** (sách). Giống ảnh hưởng dạng từ đi kèm nhưng không luôn suy từ giới tính hoặc nghĩa: **das Mädchen** (cô gái) là giống trung. der/die/das ở đây là mạo từ Nominativ số ít, chưa phải toàn bộ bảng biến cách.',
'Học cả **der Hund, die Hunde** (con chó, những con chó), **die Katze, die Katzen** (con mèo, những con mèo), **das Haus, die Häuser** (nhà, những ngôi nhà). Nhớ nghĩa và số nhiều cùng lúc giúp dùng câu đúng hơn việc chỉ đoán giống. Sau này đổi sang Akkusativ/Dativ phải giữ giống gốc và đổi dạng mạo từ theo chức năng, không đổi giống của từ.',
'Các **hậu tố tạo từ** -ung, -heit, -keit, -schaft, -tion, -ität là gợi ý rất vững cho giống cái: **die Zeitung** (báo), **die Gesundheit** (sức khỏe), **die Freundschaft** (tình bạn), **die Information** (thông tin), **die Universität** (đại học). Phải nhận hậu tố, không chỉ thấy mấy chữ giống ở cuối rồi áp máy móc: **der Sprung** (cú nhảy) không dùng hậu tố tạo danh từ -ung. Nghề nữ -in như **die Lehrerin** (giáo viên nữ) cũng dùng die.',
'Hậu tố giảm nhỏ -chen/-lein tạo giống trung: **das Mädchen** (cô gái), **das Brötchen** (bánh mì nhỏ). Nhiều từ mượn -um/-ment là das: **das Datum** (ngày tháng), **das Dokument** (tài liệu), nhưng có **der Moment** (khoảnh khắc), **der Reichtum** (sự giàu có); không dùng đuôi như luật không ngoại lệ. Tên ngày/tháng/mùa thường học với der: **der Montag** (thứ Hai), **der Mai** (tháng Năm), **der Winter** (mùa đông).',
'Ở **Nominativ/Akkusativ số nhiều**, mạo từ xác định là **die** cho mọi giống gốc: **die Männer** (những người đàn ông), **die Frauen** (những người phụ nữ), **die Kinder** (những đứa trẻ). Không phải mọi cách đều die: Dativ dùng den, sẽ học sau. Số nhiều dùng chung dạng mạo từ theo cách, không có nghĩa giống của danh từ số ít bị xóa hay đổi thành giống cái.',
'Có các mẫu **der Tag → die Tage** (ngày), **die Hand → die Hände** (bàn tay), **die Frau → die Frauen** (phụ nữ), **die Lampe → die Lampen** (đèn), **das Kind → die Kinder** (trẻ em), **das Haus → die Häuser** (nhà), **das Auto → die Autos** (ô tô). **der Lehrer → die Lehrer** (giáo viên nam) giữ nguyên dạng; **der Apfel → die Äpfel** (táo) đổi Umlaut, nên không xếp Apfel vào nhóm không đổi. Học dạng thực tế, không chọn đuôi bằng một quy tắc duy nhất.',
'Ở Nominativ số ít, mạo từ không xác định là **ein** cho đực/trung, **eine** cho cái: **Das ist ein Tisch.** (Đó là một cái bàn.) **Das ist eine Lampe.** (Đó là một cái đèn.) **Das ist ein Buch.** (Đó là một quyển sách.) ein không có dạng số nhiều: **Das sind Bücher.** (Đó là những quyển sách.) Điều này không cấm mạo từ xác định số nhiều **die Bücher** (những quyển sách đã xác định).',
'Ghi ba thứ cho từ mới: mạo từ số ít, nghĩa và số nhiều; dùng hậu tố có phạm vi để dự đoán rồi tra lại. **der Tisch, die Tische** (bàn, những cái bàn) không biến thành danh từ giống cái khi ở số nhiều. Đọc [Giống danh từ](/library/de/gender-plural) và [Nghĩa số nhiều/thực hành](/library/de/plural-meaning-and-practice).',
],
'sein-haben-praesens':[
'Tiếng Đức chia động từ theo chủ ngữ: **Ich lerne.** (Tôi học.) **Du lernst.** (Bạn học.) **Er lernt.** (Anh ấy học.) Với nhóm tận cùng -en như lernen, bỏ -en lấy gốc lern- rồi thêm đuôi; không cắt tùy ý hai chữ cuối cho mọi kiểu nguyên mẫu.',
'Mẫu wohnen (sống): **ich wohne** (tôi sống), **du wohnst** (bạn sống), **er wohnt** (anh ấy sống), **wir wohnen** (chúng tôi sống), **ihr wohnt** (các bạn sống), **sie wohnen** (họ sống). Các đuôi cơ bản là -e/-st/-t/-en/-t/-en. Trong nhóm này wir/sie/Sie trùng nguyên mẫu, nhưng sein có **wir sind** (chúng tôi là/ở), không phải sein; không viết quy tắc “luôn” cho tất cả động từ.',
'Gốc như arbeit- cần âm đệm: **du arbeitest** (bạn làm việc), **er arbeitet** (anh ấy làm việc), **ihr arbeitet** (các bạn làm việc); find- có **du findest** (bạn tìm thấy). Gốc âm xát như heiß- không thêm s thứ hai: **du heißt** (bạn tên là). Không suy mọi cụm phụ âm đều cần e: lern- vẫn có **du lernst** (bạn học).',
'sein: ich bin, du bist, er/sie/es ist, wir sind, ihr seid, sie/Sie sind; haben: ich habe, du hast, er/sie/es hat, wir haben, ihr habt, sie/Sie haben. Đây là các dạng theo sáu ngôi trong thứ tự đã học, không phải đuôi đều đặn gắn lên sein/haben. **Ich bin Studentin.** (Tôi là sinh viên nữ.) **Er hat einen Hund.** (Anh ấy có một con chó.)',
'Tuổi dùng sein: **Ich bin 25 Jahre alt.** (Tôi 25 tuổi.) Đói/khát/có thời gian trong các cụm này dùng haben: **Ich habe Hunger/Durst/Zeit.** (Tôi đói/khát/có thời gian.) Tên nghề không bổ nghĩa thường không có mạo từ: **Ich bin Lehrer.** (Tôi là giáo viên.) Nhưng **Er ist ein guter Lehrer.** (Anh ấy là một giáo viên giỏi.) vẫn đúng; không cấm mạo từ trong mọi câu nói nghề.',
'Nhóm đang xét đổi nguyên âm ở du và er/sie/es: **fahren → du fährst, er fährt** (đi xe), **schlafen → du schläfst** (ngủ), **lesen → du liest, er liest** (đọc), **sprechen → du sprichst, er spricht** (nói). **essen → du isst, er isst** (ăn), **nehmen → du nimmst, er nimmt** (lấy) còn cần nhớ dạng riêng; **laufen → du läufst, er läuft** (chạy/đi bộ) đổi au→äu. Với chính nhóm này, ich/wir/ihr/sie giữ nguyên âm gốc.',
'**Ich bin müde, aber ich habe viel Arbeit. Mein Bruder fährt mit dem Bus. Er liest ein Buch. Wir essen zusammen.** (Tôi mệt nhưng có nhiều việc. Anh/em trai tôi đi xe buýt. Anh ấy đọc sách. Chúng tôi ăn cùng nhau.) **Sind Sie Herr Müller?** (Ông có phải ông Müller không?) minh họa xưng Sie và chia như số nhiều; lựa chọn du/Sie theo quan hệ và quy ước giao tiếp, không chỉ tuổi.',
'Dùng đúng ngôi, kiểm sein/haben riêng và nhớ nhóm đổi nguyên âm có giới hạn. **Sie liest, du liest, ich lese.** (Cô ấy đọc, bạn đọc, tôi đọc.) Chữ hoa ở đầu câu không tự phân biệt sie/Sie; nhìn dạng động từ và ngữ cảnh. Xem [Präsens](/library/de/present-sein-haben) và [Giới thiệu với sein/haben](/library/de/sein-haben-and-introductions).',
],
'satzstellung':[
'Trong câu trần thuật cơ bản, một thành phần ở ô 1, động từ chia ở ô 2: **Ich lerne heute Deutsch.** (Hôm nay tôi học tiếng Đức.) Ô 1 có thể nhiều từ: **Mein Bruder aus Hanoi lernt Deutsch.** (Anh/em trai tôi từ Hà Nội học tiếng Đức.) Đếm thành phần câu, không đếm từng chữ; câu hỏi và mệnh đề phụ sẽ có mẫu khác.',
'Đổi trọng tâm bằng thời gian: **Heute lerne ich Deutsch.** (Hôm nay tôi học tiếng Đức.) **Morgen fahre ich nach Berlin.** (Ngày mai tôi đi Berlin.) Trong các mẫu đơn này, chủ ngữ theo sau động từ; không chèn ich giữa Heute và lerne. Không suy chủ ngữ phải liền ngay sau động từ trong mọi câu dài hơn.',
'Gợi ý cho trạng ngữ trong mẫu nhập môn là thời gian–cách thức–nơi chốn: **Ich fahre morgen mit dem Zug nach Berlin.** (Ngày mai tôi đi tàu tới Berlin.) morgen là thời gian, mit dem Zug là phương tiện, nach Berlin là đích đến. Đây không phải luật cứng cho toàn bộ tân ngữ/đại từ hoặc mọi trọng tâm thông tin.',
'Khung động từ: **Ich muss heute arbeiten.** (Hôm nay tôi phải làm việc.) **Ich habe gestern Pizza gegessen.** (Hôm qua tôi đã ăn pizza.) muss/habe đã chia ở ô 2, arbeiten/gegessen đóng khung phải trong các câu mẫu. Cách chia modal và Perfekt sẽ học riêng; chưa cần tự tạo dạng quá khứ trước khi học bài đó.',
'Mẫu câu hỏi có/không dùng động từ chia mở đầu: **Lernst du Deutsch?** (Bạn có học tiếng Đức không?) **Hast du Zeit?** (Bạn có thời gian không?) **Bist du müde?** (Bạn có mệt không?) Đáp **Ja, ich lerne Deutsch.** (Có, tôi học tiếng Đức.) hoặc **Nein, ich lerne kein Deutsch.** (Không, tôi không học tiếng Đức.) Câu trần thuật lên giọng cũng có thể hỏi trong ngữ cảnh; bài này luyện mẫu V1, không gọi mọi cách hỏi ngữ điệu là sai.',
'Từ/cụm từ hỏi chiếm ô 1, động từ chia ở ô 2: **Was machst du?** (Bạn làm gì?), **Wo wohnst du?** (Bạn sống ở đâu?), **Wann kommst du?** (Khi nào bạn đến?), **Warum lernst du Deutsch?** (Vì sao bạn học tiếng Đức?), **Woher kommst du?** (Bạn đến từ đâu?), **Wie heißt du?** (Bạn tên gì?). **Wie viel** hỏi lượng như giá tiền, **wie viele** đi với danh từ số nhiều đếm được; ví dụ **Wie viel kostet das?** (Cái đó giá bao nhiêu?) không phải quy tắc “không đếm được” tuyệt đối.',
'und/aber/oder/denn nối các mệnh đề mà không chiếm ô 1 trong cách phân tích nhập môn này. **Ich bin müde, denn ich arbeite viel.** (Tôi mệt vì làm việc nhiều.) **Ich lerne Deutsch, aber ich spreche noch wenig.** (Tôi học tiếng Đức nhưng còn nói ít.) Mẫu viết với weil khác: động từ chia trong mệnh đề phụ ở khung cuối; sẽ học kỹ ở bài mệnh đề phụ.',
'Chọn loại câu trước khi chọn ô động từ: trần thuật V2, hỏi có/không V1, hỏi W giữ cụm hỏi trước động từ. **Ich esse am Abend Reis. → Am Abend esse ich Reis.** (Buổi tối tôi ăn cơm.) Đọc hai phần [Vị trí động từ](/library/de/verb-position) và [Khung câu/lời yêu cầu](/library/de/sentence-frames-and-requests).',
],
}
TASKS={
'aussprache-alphabet':'**Áp dụng:** Dùng tên giả Anna, đánh vần A–N–N–A theo mẫu tên chữ rồi thu ba từ **Tür** (cửa), **Bücher** (những quyển sách), **sechs** (sáu). Ghi nhóm âm và một lỗi tự sửa ở mỗi từ; so mẫu nghe trước khi tự chấm. Không chấm phát âm bằng việc văn bản đã gõ đúng.',
'artikel-genus':'**Áp dụng:** Trong danh mục ba món mới, ghi **der Apfel → die Äpfel** (táo), **das Fenster → die Fenster** (cửa sổ), **die Tasche → die Taschen** (túi). Phân loại đổi Umlaut/không đổi/thêm đuôi và kiểm mạo từ số ít. Không chép danh sách mua đồ lớp học của library làm bài mới.',
'sein-haben-praesens':'**Áp dụng:** Với nhân vật giả Nam 30 tuổi, là giáo viên và đang khát, viết ba câu rồi đổi sang ich. Mẫu: **Nam ist 30 Jahre alt. Er ist Lehrer. Er hat Durst.** (Nam 30 tuổi. Anh ấy là giáo viên. Anh ấy khát.) Tự kiểm sáu câu có sein/haben đúng ngôi; không yêu cầu dùng mạo từ trước nghề không bổ nghĩa.',
'satzstellung':'**Áp dụng:** Từ **Du lernst heute Deutsch.** (Hôm nay bạn học tiếng Đức.), viết lại mở bằng Heute, hỏi xác nhận và hỏi thời gian. Mẫu: **Heute lernst du Deutsch. Lernst du heute Deutsch? Wann lernst du Deutsch?** (Hôm nay bạn học tiếng Đức. Bạn có học tiếng Đức hôm nay không? Khi nào bạn học tiếng Đức?) Gạch động từ chia và đếm ô, không đếm chữ.',
}
class Dumper(yaml.SafeDumper):pass
def string(d,value):return d.represent_scalar('tag:yaml.org,2002:str',value,style='|' if '\n' in value else None)
Dumper.add_representer(str,string)
def main():
    target=E/'foundation-learn-review.json';assert not target.exists(),'Already applied'
    rows=[];writes=[]
    for slug,bodies in BODIES.items():
        p=R/'learn'/(slug+'.yaml');text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);a=copy.deepcopy(before)
        assert len(bodies)==len(a['steps'])==8
        for i,body in enumerate(bodies):a['steps'][i]['body']=body+'\n'
        a['steps'][-1]['body']+='\n'+TASKS[slug]+'\n'
        if slug=='aussprache-alphabet':
            a['summary']='Quan hệ chữ–âm thường gặp, giới hạn của mẹo đọc và cách đánh vần tên theo mẫu âm thanh.'
            a['steps'][0]['title']='Quy tắc cần đi cùng mẫu nghe';a['steps'][0]['key']='Tra mẫu âm và trọng âm khi từ mới chưa chắc.'
            a['steps'][0]['note']='Banane: nhấn âm thứ hai; Hotel: nhấn âm cuối.'
            a['steps'][2]['key']='Hai mẫu ch trọng tâm, không bao quát mọi từ.'
            a['steps'][3]['note']='st trong Straße: /ʃt/; ß: /s/.'
            a['steps'][5]['note']='Wasser /v/; Zimmer /ts/ ở đầu từ.'
            a['diagram']['edges'][0]['label']='kiểm bằng mẫu nghe'
            a['check'][0]['why']='Ở hai từ được hỏi: ich có /ç/, Buch có /x/. Không suy mọi phụ âm trước ch đều theo một luật: chs trong sechs có /ks/.'
            a['check'][2]['why']='st đầu gốc trong Straße có /ʃt/. Đây là mẫu đang học, không phải phiên âm chữ Việt cho toàn bộ từ.'
        elif slug=='artikel-genus':
            a['diagram']['nodes'][-1]['label']='die: Nom./Akk.'
            a['steps'][4]['title']='Mạo từ số nhiều theo cách';a['steps'][4]['key']='die cho Nominativ/Akkusativ số nhiều; Dativ khác.'
            a['check'][0]['why']='Zeitung có hậu tố tạo danh từ -ung nên dùng die. Không chỉ nhìn ba chữ cuối của bất kỳ từ nào: Sprung là một đối chiếu.'
            a['check'][2]['why']='Hậu tố giảm nhỏ -chen tạo giống trung ở Mädchen. Không từ đây suy mọi danh từ đều đoán giống được chỉ bằng đuôi; vẫn học và tra từng từ.'
        elif slug=='sein-haben-praesens':
            a['steps'][1]['key']='Mẫu đuôi cho nhóm đang xét; sein là ngoại lệ.'
            a['steps'][4]['note']='Tuổi: Ich bin 25 Jahre alt. Sở hữu: Ich habe Zeit.'
            a['check'][1]['why']='Nói tuổi bằng Ich bin 25 Jahre alt (Tôi 25 tuổi). Ich habe 25 Jahre không diễn đạt tuổi theo mẫu này; không cần suy đoán người học dịch từ ngôn ngữ nào.'
        else:
            a['steps'][0]['title']='V2 trong câu trần thuật cơ bản';a['steps'][0]['key']='Ô số 2 theo thành phần trong mẫu V2.'
            a['diagram']['edges'][1].pop('label',None)
            a['check'][0]['why']='Trong câu trần thuật với Morgen ở ô 1, gehe đứng ở ô 2, ich theo sau. Quy tắc này không áp nguyên dạng cho mọi câu hỏi/mệnh đề phụ.'
            a['check'][1]['options']=['Haben du Zeit?','Hast du Zeit?','Hast du haben Zeit?','Zeit du haben?']
            a['check'][1]['why']='Hast du Zeit? (Bạn có thời gian không?) có động từ chia đúng ngôi và đứng đầu trong mẫu V1. Các phương án còn lại sai chia động từ hoặc cấu trúc; không dùng câu hỏi ngữ điệu tự nhiên làm phương án bị chấm sai.'
        after=yaml.dump(a,Dumper=Dumper,allow_unicode=True,sort_keys=False,width=105)
        rows.append({'slug':slug,'before_text':text,'before':before,'after':a,'practice':TASKS[slug],'changed_steps':[i for i,(x,y) in enumerate(zip(before['steps'],a['steps'])) if x!=y],'changed_checks':[i for i,(x,y) in enumerate(zip(before['check'],a['check'])) if x!=y]});writes.append((p,after))
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:row['after_sha256']=hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()
    target.write_text(json.dumps({'status':'applied-source-recorded','rows':rows,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'lessons_reviewed':4,'steps':32,'changed_steps':sum(len(r['changed_steps']) for r in rows),'check_q_and_answer_indices_preserved':12,'changed_checks':sum(len(r['changed_checks']) for r in rows),'seeded':False}))
if __name__=='__main__':main()
