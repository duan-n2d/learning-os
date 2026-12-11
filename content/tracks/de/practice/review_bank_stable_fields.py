"""Correct question explanations,distractors and essay rubrics without touching any stem or ID."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EXPLANATIONS={
'grammar':{
2:'Trong mẫu ich gebe der Frau das Buch, người nhận der Frau dùng Dativ giống cái, còn vật được đưa das Buch là Akkusativ. Đây là cấu trúc đang dùng; không có nghĩa mọi câu với geben đều phải nêu cả người nhận.',
3:'Phương tiện trong câu này dùng mit + Dativ: mit dem Bus (bằng xe buýt). Nach thường chỉ đích đến với tên thành phố/quốc gia không mạo từ hoặc thời gian sau một mốc; không thay cho mit để nói phương tiện ở đây.',
4:'Ở mẫu Perfekt thức dậy này, aufstehen đi với sein và ich chia thành bin: Heute bin ich früh aufgestanden (Hôm nay tôi đã dậy sớm). Học kèm nghĩa/cấu trúc và phân từ, không đoán mọi động từ chuyển động đều có cùng trợ động từ.',
5:'Trong mẫu kể bằng Präteritum: Gestern waren wir im Kino (Hôm qua chúng tôi ở rạp). Wir chia sein thành waren; seid thuộc ihr. Präsens vẫn có thể dùng kể chuyện quá khứ trong ngữ cảnh khác, nên không nói mọi sind đều bắt buộc kèm gewesen.',
7:'Câu đang nêu lý do ở mẫu viết trung tính: weil ich krank bin (vì tôi bị ốm), với bin ở khung phải. Deshalb nêu hệ quả; nếu deshalb đứng ở ô 1 của câu chính thì động từ chia theo sau nó.',
8:'Deshalb nghĩa là vì thế: Ich bin krank, deshalb bleibe ich zu Hause (Tôi bị ốm, vì thế tôi ở nhà). Deshalb đang chiếm ô 1 của câu chính sau dấu phẩy; bleibe ở ô 2 rồi ich. Weil mở mẫu mệnh đề phụ khác.',
9:'Trong câu trần thuật đang hỏi, Morgen chiếm ô 1 và fahre đã chia ở ô 2: Morgen fahre ich nach Berlin (Ngày mai tôi đi Berlin). Đếm theo thành phần, không theo từng từ; không tổng quát V2 cho mọi loại câu.',
11:'Mẫu câu chính trung tính: Ich rufe dich morgen an (Ngày mai tôi gọi bạn). Rufe chia theo ich ở ô 2, an tạo khung phải. Rufst thuộc du, không khớp ich; nguyên mẫu anrufen không giữ nguyên ở vị trí động từ chia của mẫu này.',
14:'Với aufstehen, Partizip II là aufgestanden: auf + ge + standen. Đây là gốc nhận ge; không chèn ge vào mọi động từ tách, chẳng hạn ausprobieren có ausprobiert.',
17:'Mẫu phủ định trung tính của haben + danh từ Zeit không mạo từ dùng keine Zeit (không có thời gian). Zeit giống cái, ở Akkusativ nên keine. Các dạng kein/keinen/keiner không khớp cụm này. Cách phủ định đối chiếu với nicht có ngữ cảnh riêng, không phải quy tắc cấm mọi nicht trước danh từ.',
18:'Trong câu Ich bin nicht müde (Tôi không mệt), nicht phủ định vị ngữ müde. Kein- là từ hạn định phủ định trong cụm danh từ; không thay vào vị trí này.',
22:'Theo cách hiểu rạp là đích đến, dùng in + Akkusativ: ins Kino = in das Kino (đi vào/đến rạp). Im = in dem có thể chỉ nơi đi lại diễn ra, không bắt buộc đứng yên. Cần phân biệt nghĩa đích với vị trí, không chỉ nhìn thấy động từ gehen.',
24:'Khi mặt bàn là đích đặt đèn, dùng auf + Akkusativ: auf den Tisch (lên bàn). Dativ có thể diễn tả nơi hành động diễn ra trong cấu trúc khác; không đồng nhất mọi stellen với một đuôi cách bất kể nghĩa.',
25:'Mẫu Perfekt của chuyến đi trong bài là Wir sind nach München gefahren (Chúng tôi đã đi xe tới München). Waren gefahren là Plusquamperfekt, dùng khi đặt chuyến đi trước một mốc quá khứ khác; đó không phải dạng sai ngữ pháp. Hai thì cần được phân biệt bằng yêu cầu/ngữ cảnh.',
37:'Với mẫu weil và modal Präsens này: weil ich in Deutschland arbeiten will (vì tôi muốn làm việc ở Đức). Nguyên mẫu arbeiten đứng trước dạng chia will ở khung phải; không suy vị trí từ cuối tuyệt đối cho mọi tổ hợp nhiều động từ.',
38:'Trong mẫu Am Wochenende haben wir Freunde besucht (Cuối tuần chúng tôi đã thăm bạn), besuchen có tân ngữ Freunde và tạo Perfekt với haben. Chọn theo động từ, nghĩa và cấu trúc; không dùng chỉ tiêu có/không chuyển động làm cách đoán duy nhất.',
39:'Partizip II chuẩn của lesen là gelesen: Ich habe das Buch gelesen (Tôi đã đọc sách đó). Gelest/gelasen không phải dạng cần của lesen; không nói gelest là một dạng đúng chỉ vì trông giống công thức động từ yếu.',
40:'Präteritum theo ich của können là konnte: Gestern konnte ich nicht kommen (Hôm qua tôi không thể đến). Könnte là Konjunktiv II, có thể diễn đạt giả định/lời nói mềm hơn; kann là Präsens, kannte thuộc kennen.',
43:'Auto giống trung, là tân ngữ Akkusativ của haben; mẫu phủ định không có xe dùng kein Auto. Keinen/keines/keine không phải dạng của kein cần trước Auto trong câu này. Mẫu đối chiếu: Ich habe kein Auto, aber ich habe ein Fahrrad (Tôi không có ô tô nhưng có xe đạp).',
46:'Doch là cách phản bác rõ phủ định trong câu hỏi: Doch, ich habe Hunger (Có chứ, tôi đói). Nein xác nhận không đói trong mẫu này; keinen/kein không tạo lời đáp phù hợp với câu khẳng định đó. Ja/nein trong giao tiếp còn phụ thuộc câu hỏi và ngữ cảnh, không coi mọi ja trước lời giải thích là sai.',
},
'vocabulary':{
1:'Ở Mädchen và Brötchen, hậu tố giảm nhẹ -chen gắn với giống trung: das Mädchen, das Brötchen. Đây là hậu tố, không phải cứ một từ có các chữ c-h-e-n ở cuối đều tự động giống trung; der Kuchen là ví dụ cần học riêng.',
5:'Trong bốn từ, Küche giống cái: die Küche. Haus, Zimmer, Bett giống trung. Đuôi -e là một gợi ý thường gặp, không thay việc học mạo từ của từng danh từ.',
6:'Teuer là đắt; billig đối lập về giá thấp trong lựa chọn này. Günstig cũng có thể nói giá hợp lý/có lợi tùy ngữ cảnh, không phải mọi nghĩa của günstig đều đối lập với teuer.',
13:'Kalt nghĩa là lạnh và là từ gắn với hình ảnh mùa đông lạnh trong bài học. Không nói warm/heiß chỉ có thể xuất hiện vào mùa hè; thời tiết còn tùy nơi và hoàn cảnh.',
14:'Bruder meiner Mutter là anh/em trai của mẹ: mein Onkel (cậu/bác trai theo cách gọi tiếng Việt và tuổi/quan hệ). Cousin là anh/em họ, không phải người thuộc thế hệ cha mẹ trong quan hệ này.',
20:'Từ cần cho vé đi tàu là Fahrkarte. Postkarte là bưu thiếp; tại một số nhà ga cũng có thể mua bưu thiếp, nên địa điểm Bahnhof tự nó không có nghĩa mọi thứ được bán ở đó đều là vé.',
24:'Ledig ở tình trạng hôn nhân nghĩa là chưa kết hôn, phân biệt verheiratet (đã kết hôn) và geschieden (đã ly hôn). Không suy người ledig nhất thiết sống một mình, không có người yêu hoặc không có con.',
30:'Die Rechnung, bitte! (Cho tôi xin hóa đơn!) là công thức thường dùng để xin thanh toán khi kết thúc bữa ăn. Speisekarte là thực đơn; vẫn có thể xin xem lại thực đơn trong tình huống khác, không chỉ lúc đầu bữa.',
33:'Gleis là đường tàu có ray/số hiệu đường tàu trong thông báo: Der Zug fährt von Gleis 5 ab (Tàu khởi hành từ đường tàu số 5). Bahnsteig là chỗ hành khách đứng để lên/xuống tàu; không đồng nhất hai vật thể trong mọi nghĩa.',
34:'Trong bốn lựa chọn, danh từ chỉ người Lehrer ở dạng này là giống đực: der Lehrer. Zeitung, Wohnung và Tür giống cái. Không suy mọi danh từ kết thúc bằng -er đều giống đực.',
35:'Das Auto tạo số nhiều die Autos, thêm -s. Đây là dạng của Auto; từ mượn có nhiều kiểu số nhiều khác nhau, không phải tất cả đều thêm -s.',
36:'Viertel nach sieben là 7 giờ 15 phút: một phần tư giờ sau mốc 7 giờ. Viertel vor sieben là 6 giờ 45 phút, trước mốc 7 giờ 15 phút.',
38:'Heiß nghĩa là nóng, từ được chọn trong hình ảnh mùa hè nóng của bài. Kalt là lạnh; nebelig là có sương mù. Không khẳng định mọi ngày hè ở mọi nơi đều nóng hoặc mọi ngày đông đều lạnh.',
},
'reading':{
10:'Văn bản nêu rõ Balkon và Aufzug. Garten/Garage không được nhắc tới nên không có bằng chứng để chọn trong bài đọc này; việc không được nhắc không chứng minh ngoài đời chúng nhất thiết không tồn tại.',
24:'Bring bitte nur etwas zu trinken mit yêu cầu mang đồ uống. Wir grillen nói hoạt động nướng, không tự chứng minh họ chỉ nướng thịt hoặc yêu cầu khách mang thịt.',
26:'Thứ Tư ghi 8–12 Uhr, nên theo lịch trong đoạn, buổi chiều đóng cửa. Câu hướng dẫn gọi 112 không đủ để kết luận phòng khám không bao giờ tiếp nhận trường hợp khẩn cấp; đáp án giờ mở cửa dựa vào chính lịch ghi trong đoạn.',
32:'Thông tin được nêu là Miete 320 Euro warm: giá thuê warm 320 euro theo tin đăng giả. Không suy từ đoạn ngắn này rằng mọi khoản điện/internet hoặc mọi dịch vụ đều đã được bao gồm. Số 16 m² là diện tích, không phải giá.',
},
}
RUBRICS=[
'''Chấm luyện viết nội bộ trên 10 điểm; đây không phải thang điểm hay quy đổi chính thức của Goethe. Đề tự soạn yêu cầu khoảng 50 từ, khác độ dài các nhiệm vụ mẫu Goethe A2. Chấm nội dung người học thực sự viết, không ép khớp câu mẫu.
- Hoàn thành nhiệm vụ (3): cảm ơn lời mời, nói không thể đến, nêu lý do, đề xuất một dịp gặp khác. Chia đều 0,75 cho mỗi ý rõ; có thể diễn đạt bằng cấu trúc tương đương.
- Mạch lạc (2): người đọc theo được lời nhắn; các ý nối hợp lý. Không bắt có weil hoặc một số lượng liên từ cố định.
- Từ vựng/register (2): ngôn ngữ hợp với người bạn và lịch hẹn; lời chào Hallo Lena/Liebe Lena hoặc tương đương, lời kết phù hợp. Không bắt chép đúng một mẫu; lỗi chính tả nhỏ không cản hiểu chỉ trừ nhẹ.
- Ngữ pháp (3): chia theo người nói/người nhận, câu hỏi/lời đề nghị và phủ định đúng ý; nếu dùng weil thì khung động từ phù hợp, nếu dùng denn thì giữ câu chính. Chấp nhận câu đơn đúng, không yêu cầu dùng cấu trúc phức chỉ để khoe.
Độ dài khoảng 50 từ là mục tiêu luyện. Chỉ giảm phần hoàn thành nhiệm vụ khi độ dài làm thiếu ý hoặc bỏ nhiều nội dung không liên quan; không tự cho 0 toàn bài hoặc trừ lặp ở nhiều mục chỉ vì lệch một số từ. Phản hồi phải chỉ ra bằng chứng cụ thể từ bài, nêu một ưu tiên sửa và một cách diễn đạt thay thế.''',
'''Chấm luyện viết nội bộ trên 10 điểm, không tự nhận là rubric Goethe chính thức. Mục tiêu độ dài khoảng 50 từ của đề này.
- Hoàn thành nhiệm vụ (3): nói việc đã làm, mô tả thời tiết, cho biết cảm nhận về cuối tuần; mỗi yêu cầu 1 điểm khi rõ. Đề không yêu cầu ít nhất ba hoạt động, nên không thêm điều kiện đó khi chấm.
- Mạch lạc (2): trình tự và liên kết giúp hiểu chuyến đi; không cần danh sách liên từ bắt buộc.
- Từ vựng/register (2): đủ từ cho hoạt động/thời tiết/cảm nhận; người nhận là đồng nghiệp nhưng đề chưa chốt quan hệ du/Sie, nên chấp nhận cách xưng hô nhất quán phù hợp. Tin nhắn không buộc theo khung email trang trọng hoặc một lời kết duy nhất.
- Ngữ pháp (3): dùng thời quá khứ và trật tự câu hợp nghĩa, đúng ngôi; chấp nhận Perfekt hoặc Präteritum hợp ngữ cảnh. Không bắt dùng đồng thời cả hai thì, không chấm bin gewesen/habe gehabt sai chỉ vì có thể nói war/hatte gọn hơn. Với Perfekt, kiểm trợ động từ và phân từ theo nghĩa/cấu trúc.
Lỗi mức A2 không ngăn hiểu được xem theo mức ảnh hưởng, không trừ máy móc mọi lỗi bằng nhau. Không thêm địa danh, số hoạt động hoặc ý bắt buộc ngoài đề. Độ dài là mục tiêu luyện; thiếu ý/lan man xét tại phần nhiệm vụ, không phạt lặp. Phản hồi trích ngắn chỗ cần sửa và giải thích bằng tiếng Việt.''',
'''Rubric luyện viết nội bộ 10 điểm, không phải chứng nhận/chấm Goethe chính thức; khoảng 50 từ là yêu cầu riêng của đề tự soạn.
- Hoàn thành nhiệm vụ (3): nói rõ phòng ồn, hệ thống sưởi không hoạt động và xin phòng khác; mỗi ý 1 điểm. Không ép thêm số phòng/ngày tới vì đề không cho và không yêu cầu.
- Mạch lạc (2): người nhận hiểu vấn đề và lời nhờ; câu ngắn đúng được chấp nhận, không bắt dùng weil/deshalb nếu đã rõ.
- Từ vựng/register (2): lịch sự với lễ tân; chấp nhận lời chào/lời kết tương đương phù hợp. Nếu dùng Sie/Ihnen/Ihr thì nhất quán. Có thể dùng Bitte hoặc lời nhờ với können/könnten/möchten, không bắt một câu học thuộc.
- Ngữ pháp (3): chia động từ, phủ định và lời nhờ hợp nghĩa; dùng thì theo nội dung đang diễn ra hoặc việc đã đặt phòng. Không yêu cầu Perfekt nếu bài không kể việc đã qua. Danh từ viết hoa; lời kết riêng dòng thường không có dấu câu.
Đánh giá lỗi theo mức ảnh hưởng đến hiểu, không tạo điều kiện trượt/đạt Goethe từ điểm nội bộ. Mục tiêu khoảng 50 từ không tự biến thành điểm 0 nếu lệch nhẹ. Mỗi nhận xét cần nêu đoạn bằng chứng, điều đã làm được và một việc sửa tiếp; tránh trừ nhiều lần cho cùng một thiếu ý.''',
]
WRITING_HINTS=[
'Đề luyện nội bộ khoảng 50 từ. Lập bốn ý trước: cảm ơn → không đến được → lý do → ngày khác. Có thể mở Hallo Lena, / Liebe Lena, rồi dùng mảnh câu danke für deine Einladung (cảm ơn lời mời), leider kann ich … nicht kommen (tiếc là tôi không thể đến…), hast du … Zeit? (…bạn rảnh không?). Chọn du nhất quán theo quan hệ bạn bè. Weil nêu lý do ở mẫu mệnh đề phụ; denn nối câu chính. Lời kết riêng dòng như Viele Grüße rồi tên, không cần chép lại nguyên một thư mẫu.',
'Đề chỉ hỏi ba điều: đã làm gì, thời tiết ra sao, có thích cuối tuần không. Ghi dữ kiện thật/giả bạn chọn, rồi viết đoạn riêng khoảng 50 từ. Mảnh gợi ý: Wir haben ein Museum besucht (Chúng tôi đã thăm bảo tàng); es hat geregnet (trời đã mưa); das Wochenende hat mir gefallen (tôi thích cuối tuần ấy). Không phải dùng cả ba câu này, không bắt kể ba hoạt động hoặc dùng đúng một địa danh. Du hoặc Sie tùy quan hệ bạn chọn với đồng nghiệp, giữ nhất quán.',
'Lập dàn ý: phòng ồn → sưởi hỏng → xin đổi phòng. Mảnh câu: Das Zimmer ist sehr laut (Phòng rất ồn); die Heizung funktioniert nicht (Hệ thống sưởi không hoạt động); Könnten Sie mir bitte ein anderes Zimmer geben? (Ông/bà có thể cho tôi phòng khác không ạ?). Có thể dùng cách nhờ tương đương lịch sự. Viết khoảng 50 từ theo đề nội bộ; lời kết Mit freundlichen Grüßen và tên ở hai dòng riêng, không đặt dấu phẩy giữa chúng. Không thêm một số phòng như thể đề đã cho.',
]
def main():
    target=E/'bank-stable-field-review.json';assert not target.exists(),'Already applied'
    files=[];changes=[];writes=[]
    class D(yaml.SafeDumper):pass
    D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
    for domain in ['grammar','vocabulary','reading','writing']:
        p=R/'questions'/(domain+'.yaml');before_text=p.read_text(encoding='utf-8');b=yaml.safe_load(before_text);a=copy.deepcopy(b)
        if domain=='reading':
            for n,question in {10:'Was gehört zur Wohnung? (zwei Antworten)',24:'Was soll Sara mitbringen?',26:'Am Mittwochnachmittag ist die Praxis ...',32:'Wie viel kostet das Zimmer im Monat?'}.items():assert b['questions'][n-1]['stem'].split('\n\n')[-1]==question
        for number,explanation in EXPLANATIONS.get(domain,{}).items():a['questions'][number-1]['explanation']=explanation
        if domain=='grammar':
            a['questions'][4]['options'][1]='seid'
            a['questions'][10]['options'][2]='Ich rufst dich morgen an.'
            a['questions'][16]['options'][2]='keiner'
            a['questions'][42]['options'][2]='keines'
            a['questions'][45]['options'][0]='Keinen'
        elif domain=='vocabulary':a['questions'][23]['options'][0]='chưa kết hôn (tình trạng hôn nhân)'
        elif domain=='writing':
            for q,rubric,hint in zip(a['questions'],RUBRICS,WRITING_HINTS):q['answer']=rubric;q['explanation']=hint
        for i,(old,new) in enumerate(zip(b['questions'],a['questions'])):
            for key in ['stem','type','difficulty']:assert old[key]==new[key]
            if domain!='writing':assert old['answer']==new['answer']
            fields=[k for k in new if new[k]!=old.get(k)]
            if fields:changes.append({'domain':domain,'index':i,'row':i+1,'before':old,'after':new,'changed_fields':fields})
        after_text=yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105)
        files.append({'domain':domain,'path':'questions/'+domain+'.yaml','before_text':before_text,'before_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'after_text':after_text,'after_sha256':hashlib.sha256(after_text.encode()).hexdigest()});writes.append((p,after_text))
    assert all(set(r['changed_fields'])<=({'answer','explanation'} if r['domain']=='writing' else {'options','explanation'}) for r in changes)
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for f in files:f['after_sha256']=hashlib.sha256((R/f['path']).read_bytes()).hexdigest()
    result={'status':'applied-nonstem-fields-only','files':files,'rows':changes,'question_rows':125,'stems_changed':0,'ids_changed':0,'difficulty_changed':0,'type_changed':0,'seeded':False,'deployed':False,'limits':['Ten additional proposed stem replacements remain unapplied pending explicit approval.','This edit ledger records authorized stable-ID corrections;it does not mark the complete bank accepted.']}
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'changed_rows':len(changes),'stems_changed':0,'ids_changed':0,'changed_by_domain':{d:sum(r['domain']==d for r in changes) for d in ['grammar','vocabulary','reading','writing']}}))
if __name__=='__main__':main()
