"""Review all32 steps in four existing verb lectures;preserve lesson/check identities."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
TR_FIRST_WHY='Trong câu viết trung tính này: rufe đã chia theo ich ở ô 2, an đóng khung phải. rufst thuộc du, không khớp ich. Vị trí morgen/dich có thể thay đổi theo trọng tâm trong cấu trúc phù hợp; ở đây luyện mẫu trung tính.'
BODIES={
'modalverben':[
'Chuẩn bị: biết chia Präsens, trật tự V2 và phủ định. Modal diễn đạt khả năng, nghĩa vụ, ý muốn hoặc cho phép trong các mẫu này: **Ich kann Deutsch sprechen.** (Tôi biết nói tiếng Đức.) Ở câu trần thuật cơ bản, kann đã chia ở ô 2 theo thành phần, sprechen là nguyên mẫu không zu ở khung phải. Không phải mọi câu có modal đều bắt buộc nêu một động từ thứ hai nếu ngữ cảnh đã rõ.',
'**können**: ich kann, du kannst, er/sie/es kann, wir können, ihr könnt, sie/Sie können; **müssen**: ich muss, du musst, er/sie/es muss, wir müssen, ihr müsst, sie/Sie müssen. Đây là khả năng/phải theo các ngôi đã học. Với các modal Präsens Indikativ trong nhóm này, ich và er/sie/es cùng dạng, không thêm -e/-t: **Er kann schwimmen.** (Anh ấy biết bơi.) **Ich muss heute arbeiten.** (Hôm nay tôi phải làm việc.)',
'**wollen**: ich will, du willst (muốn/có ý định); **dürfen**: ich darf, du darfst (được phép); **sollen**: ich soll, du sollst (được dặn/yêu cầu). **Ich will nach Deutschland fahren.** (Tôi muốn đi Đức.) **Du sollst mehr schlafen.** (Bạn được khuyên/dặn ngủ nhiều hơn.) **ich möchte, du möchtest** là dạng Konjunktiv II của mögen dùng cho mong muốn lịch sự: **Ich möchte einen Kaffee.** (Tôi muốn một cà phê.) möchte có e, không theo mẹo không thêm e/t của bảng modal chỉ định trên.',
'Câu hỏi có/không: **Kannst du mir helfen?** (Bạn giúp tôi được không?) **Darf ich hier sitzen?** (Tôi ngồi ở đây được không?) Modal chia đứng đầu trong mẫu này. Khi đưa thời gian lên đầu câu trần thuật: **Morgen muss ich früh aufstehen.** (Mai tôi phải dậy sớm.) Morgen là ô 1, muss ô 2 và ich theo sau; nguyên mẫu aufstehen vẫn viết liền ở khung phải.',
'Với modal trong các mẫu đang học, động từ đi kèm ở nguyên mẫu không zu: **Ich kann schwimmen.** (Tôi biết bơi.) **Ich muss gehen.** (Tôi phải đi.) Không viết *Ich kann zu schwimmen* hoặc *Ich muss gehe*. **Er kann gut Deutsch.** (Anh ấy giỏi tiếng Đức.) là mẫu có thể không nêu sprechen; không cần tự thêm động từ chỉ để mọi câu đủ hai động từ.',
'**Du musst nicht kommen.** (Bạn không cần đến.) không đặt nghĩa vụ phải đến; **Du darfst nicht kommen.** (Bạn không được phép đến.) nói việc đến bị cấm. Hai phủ định khác phạm vi, không đổi cho nhau vì đều thấy từ nicht. **Hier darf man nicht parken.** (Ở đây không được đỗ xe.) là thông báo giả minh họa cấm, không phải quy định của một địa điểm thật.',
'**Könnten Sie mir bitte helfen?** (Ông/bà giúp tôi được không ạ?) là mẫu nhờ lịch sự; könnten ở đây không phải Präteritum kể việc đã xảy ra. **Ich möchte einen Termin vereinbaren.** (Tôi muốn đặt một cuộc hẹn.) **Darf ich Sie etwas fragen?** (Tôi hỏi ông/bà một điều được không?) Học các mẫu theo tình huống; không suy mọi wollen đều thô lỗ hoặc mọi câu có können đều chỉ khả năng.',
'Trong câu trần thuật cơ bản, modal chia và nguyên mẫu tạo khung; câu hỏi đổi vị trí phần đã chia. Phân biệt không cần với bị cấm, đồng thời nhớ **ich möchte** có e. **Heute muss ich arbeiten, aber morgen darf ich ausschlafen.** (Hôm nay tôi phải làm việc nhưng mai tôi được ngủ nướng.) Đọc [Bảng modal](/library/de/modal-verbs) và [Nghĩa/lời nhờ](/library/de/modal-meaning-and-practice).',
],
'trennbare-verben':[
'Chuẩn bị: biết Präsens và ô động từ ở câu chính. **aufstehen** (thức dậy) viết liền ở nguyên mẫu; trong câu trần thuật mẫu, **Ich stehe um sieben Uhr auf.** (Tôi dậy lúc bảy giờ.) có stehe đã chia ở ô 2 và auf tại khung phải. Không suy hễ động từ đã chia là phải tách: trong mệnh đề phụ, dạng hữu hạn có thể viết liền, sẽ học sau.',
'**Der Zug kommt um neun Uhr an.** (Tàu đến lúc chín giờ.) **Ich rufe dich morgen an.** (Mai tôi gọi bạn.) **Wir kaufen im Supermarkt ein.** (Chúng tôi mua sắm ở siêu thị.) Các tiền tố tách thường gặp như an-, ab-, auf-, aus-, ein-, mit-, vor-, zu-, zurück-, fern- giúp nhận dạng; vẫn học cả từ theo nghĩa thay vì chỉ nhìn mấy chữ đầu.',
'Mẫu câu chính cần tách: **Ich stehe um sieben Uhr auf.** (Tôi dậy lúc bảy giờ.) **Ich rufe dich an.** (Tôi gọi bạn.) Các dạng *Ich aufstehe...* và *Ich anrufe dich* không theo mẫu câu chính này. Ký hiệu **auf|stehen** trong tài liệu chỉ chỗ tách để học; khi viết câu hoặc nguyên mẫu thông thường không chép dấu |.',
'**Kommst du mit?** (Bạn đi cùng không?) **Stehst du früh auf?** (Bạn dậy sớm không?) là câu hỏi V1, còn **Mach das Licht aus!** (Hãy tắt đèn!) và **Ruf mich an!** (Hãy gọi tôi!) là lời yêu cầu cho du. Tiền tố vẫn ở khung phải trong những mẫu này; mệnh lệnh có dạng riêng, không chỉ xóa -st ở mọi động từ.',
'Modal đã chia, động từ tách giữ nguyên nguyên mẫu: **Ich muss früh aufstehen.** (Tôi phải dậy sớm.) **Kannst du mich anrufen?** (Bạn gọi tôi được không?) **Wir wollen morgen einkaufen.** (Mai chúng tôi muốn đi mua sắm.) Không viết rufen an như hai từ cho nguyên mẫu sau modal. Dạng hữu hạn ở mệnh đề phụ như ankommt cũng viết liền, nên tiêu chí phải gồm loại câu chứ không chỉ việc đã chia hay chưa.',
'Nhóm tiền tố không tách như be-/ge-/emp-/ent-/er-/ver-/zer- có các mẫu **Ich besuche dich.** (Tôi thăm bạn.) **Ich verstehe das.** (Tôi hiểu điều đó.) So **Er kommt an.** (Anh ấy đến nơi.) với **Er bekommt ein Geschenk.** (Anh ấy nhận quà.) Khi gặp từ có thể tách hoặc không tùy nghĩa/trọng âm, tra cả mục từ trước khi chọn quy tắc.',
'**Partizip II** là dạng phân từ dùng với haben/sein trong Perfekt, không phải một câu quá khứ hoàn chỉnh khi đứng riêng. Với các gốc nhận ge-, có **aufstehen→aufgestanden** (thức dậy), **einkaufen→eingekauft** (mua sắm), **anrufen→angerufen** (gọi), **mitbringen→mitgebracht** (mang tới). Nhưng **ausprobieren→ausprobiert** (thử) không thêm ge vì gốc -ieren. **Ich habe Brot eingekauft.** (Tôi đã mua bánh mì.) chỉ là mẫu nhận diện trước bài Perfekt đầy đủ.',
'Câu chính V1/V2, nguyên mẫu và mệnh đề phụ có mẫu khác nhau; xét loại câu trước khi tách. **Ich stehe auf. Ich muss aufstehen. Ich bin aufgestanden.** (Tôi thức dậy. Tôi phải thức dậy. Tôi đã thức dậy.) Câu cuối dùng Partizip II; cách chọn trợ động từ sẽ học ở Perfekt. Đọc [Động từ tách](/library/de/separable-verbs) và [Dạng/ngoại lệ](/library/de/separable-forms-and-practice).',
],
'perfekt':[
'Chuẩn bị: biết Präsens của haben/sein, khung câu và đã nhận Partizip II ở bài động từ tách. **Ich habe gestern Pizza gegessen.** (Hôm qua tôi đã ăn pizza.) là mẫu Perfekt kể việc đã qua: habe đã chia, gegessen ở khung phải. Cách dùng hay gặp trong hội thoại, không phải quy định mọi văn bản hay mọi vùng chỉ được dùng Perfekt.',
'Nhóm động từ yếu cơ bản: **machen→gemacht** (làm), **lernen→gelernt** (học), **kaufen→gekauft** (mua), **arbeiten→gearbeitet** (làm việc; thêm e). **Ich habe Deutsch gelernt.** (Tôi đã học tiếng Đức.) **Wir haben lange gearbeitet.** (Chúng tôi đã làm việc lâu.) Đây là nhóm có ge- trong mẫu này; -ieren và tiền tố không tách được xét riêng, không đặt ge trước mọi từ.',
'Nhóm mạnh có thể đổi gốc và thường có đuôi -en: **schreiben→geschrieben** (viết), **trinken→getrunken** (uống), **essen→gegessen** (ăn), **sehen→gesehen** (thấy), **nehmen→genommen** (lấy), **lesen→gelesen** (đọc), **finden→gefunden** (tìm thấy). Còn dạng hỗn hợp đổi gốc với -t như **bringen→gebracht** (mang), **denken→gedacht** (nghĩ); không đồng nhất mọi bất quy tắc với ge-...-en. Học phân từ kèm nguyên mẫu và trợ động từ theo nghĩa.',
'Nhiều mẫu không có tân ngữ Akkusativ và nói chuyển nơi/đổi trạng thái dùng sein: **Wir sind nach München gefahren.** (Chúng tôi đã đi xe tới München.) **Er ist zu Hause geblieben.** (Anh ấy đã ở lại nhà.) Nhưng **Ich habe den Bus gefahren.** (Tôi đã lái chiếc xe buýt.) có fahren với tân ngữ nên dùng haben. Xét cả nghĩa/cấu trúc và tra mẫu, không chọn sein chỉ vì thấy việc di chuyển trong câu.',
'Với mẫu gehen về nhà, dùng **Ich bin nach Hause gegangen.** (Tôi đã đi bộ về nhà.), không dùng *habe gegangen*. **Gestern bin ich ins Kino gegangen.** (Hôm qua tôi đã đi xem phim.) minh họa ô 2 đúng của trợ động từ. Không cấm mọi cách dùng Präsens để kể chuyện quá khứ trong văn cảnh khác; ở đây luyện Perfekt, nên giữ cấu trúc và dữ kiện của mẫu đã chọn.',
'Gốc -ieren không có ge bổ sung: **studieren→studiert** (học đại học), **telefonieren→telefoniert** (gọi điện). **passieren→ist passiert** (xảy ra) cho thấy hình thức -ieren không tự quyết định trợ động từ. Nhóm không tách: **bezahlen→bezahlt** (thanh toán), **verstehen→verstanden** (hiểu), **besuchen→besucht** (thăm). **Ich habe in Berlin studiert.** (Tôi đã học đại học ở Berlin.) **Ich habe das nicht verstanden.** (Tôi đã không hiểu điều đó.)',
'Với gốc nhận ge, động từ tách viết **anrufen→angerufen** (gọi điện), **einkaufen→eingekauft** (mua sắm), **aufstehen→aufgestanden** (thức dậy), **mitbringen→mitgebracht** (mang tới). **Ich habe dich gestern angerufen.** (Hôm qua tôi đã gọi bạn.) **Er hat Brot mitgebracht.** (Anh ấy đã mang bánh mì tới.) Gốc không nhận ge như **ausprobieren→ausprobiert** (thử) vẫn không có ge dù tiền tố tách.',
'Chọn trợ động từ đúng ngôi và đúng mẫu nghĩa/cấu trúc, tra phân từ rồi đặt trong khung câu. **Am Samstag bin ich früh aufgestanden, habe eingekauft und bin dann zu Anna gefahren.** (Thứ Bảy tôi đã dậy sớm, đi mua sắm rồi đến chỗ Anna.) Phân biệt nhóm yếu, mạnh, hỗn hợp và trường hợp không ge thay vì nhớ một công thức duy nhất. Xem [Perfekt cơ bản](/library/de/perfekt) và [Trợ động từ/thực hành](/library/de/perfekt-auxiliary-and-practice).',
],
'praeteritum-sein-haben':[
'Chuẩn bị: biết Präsens và đã học Perfekt. **Gestern war ich müde.** (Hôm qua tôi mệt.) là mẫu Präteritum ngắn thường gặp; **Gestern bin ich müde gewesen.** (Hôm qua tôi đã mệt.) cũng có thể đúng. Khóa ưu tiên war/hatte/modal trước, không cấm Perfekt của sein/haben hoặc khẳng định mọi người nói cùng một vùng/phong cách.',
'**ich war, du warst, er/sie/es war, wir waren, ihr wart, sie/Sie waren** là các dạng quá khứ của sein theo các ngôi. **Gestern war ich im Büro.** (Hôm qua tôi ở văn phòng.) **Wo wart ihr am Wochenende?** (Cuối tuần các bạn ở đâu?) **Das Wetter war schön.** (Thời tiết đã đẹp.) ich/er cùng war, không tự thêm -st hoặc -t.',
'**ich hatte, du hattest, er/sie/es hatte, wir hatten, ihr hattet, sie/Sie hatten** là các dạng quá khứ của haben. **Ich hatte Fieber.** (Tôi đã bị sốt.) **Wir hatten keine Zeit.** (Chúng tôi đã không có thời gian.) **Hattest du gestern Unterricht?** (Hôm qua bạn có buổi học không?) Thử đổi ich thành wir để kiểm hatte thành hatten.',
'Học các gốc **können→konnte, müssen→musste, wollen→wollte, dürfen→durfte, sollen→sollte** (có thể, phải, muốn, được phép, được yêu cầu). ich/er cùng dạng, du có konntest/musstest... **Ich musste lange arbeiten.** (Tôi đã phải làm việc lâu.) **Wir konnten nicht kommen.** (Chúng tôi đã không đến được.) **Er wollte schlafen.** (Anh ấy đã muốn ngủ.) Không chỉ cắt -en rồi thêm -te máy móc cho mọi động từ.',
'Với nhiều hành động trong hội thoại, Perfekt thường dùng: **Gestern bin ich ins Kino gegangen.** (Hôm qua tôi đã đi xem phim.) **Ich habe viel gelernt.** (Tôi đã học nhiều.) Präteritum như **ging** (đã đi), **aß** (đã ăn) cũng có thể xuất hiện theo loại văn bản, vùng và phong cách. Mục tiêu hiện tại ưu tiên nhận diện hai dạng này, không tuyên bố các thì bị chia cứng theo nói/viết.',
'Dùng **Ich war zu Hause.** (Tôi đã ở nhà.) **Ich war müde.** (Tôi đã mệt.) **Ich hatte Hunger.** (Tôi đã đói.), không ghép *habe war/habe hatte* như một thì mới. Với modal quá khứ, **Ich konnte nicht kommen.** (Tôi đã không đến được.) giữ kommen nguyên mẫu, không thay thành gekommen. Muốn dùng Perfekt của sein, mẫu có **bin gewesen**, không phải *habe gewesen*.',
'Có thể kết hợp: **Am Samstag war ich müde, aber ich hatte viel Arbeit. Ich musste einkaufen. Danach bin ich zu Hause geblieben.** (Thứ Bảy tôi mệt nhưng có nhiều việc. Tôi đã phải đi mua sắm. Sau đó tôi ở lại nhà.) war/hatte/musste và bin geblieben cùng kể một chuỗi đã qua; không cần đổi tất cả về cùng một hình thức chỉ để đoạn văn trông đồng nhất.',
'war/hatte/modal là những mẫu Präteritum thường gặp, còn Perfekt vẫn hợp lệ theo cấu trúc và ngữ cảnh. **Gestern war ich krank, ich hatte Fieber und musste im Bett bleiben.** (Hôm qua tôi ốm, bị sốt và phải nằm nghỉ.) Không gọi *ich bin gewesen/ich habe gehabt* sai chỉ vì bài này ưu tiên dạng ngắn. Đọc [Bảng Präteritum](/library/de/praeteritum-sein-haben-modal) và [Chọn thì/thực hành](/library/de/past-tense-choice-and-practice).',
],
}
TASKS={
'modalverben':'**Áp dụng:** Hồ sơ giả: ngày mai có thể tham gia, không bắt buộc mang đồ ăn và không được gọi điện trong buổi học. Viết **Ich kann morgen kommen. Ich muss kein Essen mitbringen. Ich darf im Kurs nicht telefonieren.** (Mai tôi đến được. Tôi không cần mang đồ ăn. Tôi không được gọi điện trong buổi học.) Tự kiểm ba câu không đổi ý “không cần” thành “bị cấm”; sau đó viết một lời xin phép dùng Darf ich...? theo đúng tình huống.',
'trennbare-verben':'**Áp dụng:** Chọn hai việc giả: thức dậy lúc sáu giờ và gọi Anna lúc tám giờ. Viết **Ich stehe um sechs Uhr auf. Um acht Uhr rufe ich Anna an.** (Tôi dậy lúc sáu giờ. Lúc tám giờ tôi gọi Anna.) Đổi câu thứ hai sang modal: **Ich muss Anna anrufen.** (Tôi phải gọi Anna.) Tự kiểm ba câu giữ đúng tiền tố, ngôi và nguyên mẫu; không biến mỗi câu có động từ đã chia thành một câu tách tiền tố.',
'perfekt':'**Áp dụng:** Chuyến đi giả có ba việc: đến Köln, chụp ảnh và gọi Anna. Viết **Wir sind nach Köln gefahren. Wir haben fotografiert. Wir haben Anna angerufen.** (Chúng tôi đã đi xe tới Köln. Chúng tôi đã chụp ảnh. Chúng tôi đã gọi Anna.) Giải thích sein/haben theo từng việc và vì sao fotografiert không có ge. Đổi sang ich: trợ động từ thành bin/habe, các phân từ trong mẫu giữ nguyên; tự kiểm sáu câu không đổi dữ kiện.',
'praeteritum-sein-haben':'**Áp dụng:** Hồ sơ giả tối qua: Mai ở nhà, có nhiều việc và không đến lớp được. Viết **Mai war zu Hause. Sie hatte viel Arbeit. Sie konnte nicht kommen.** (Mai đã ở nhà. Cô ấy đã có nhiều việc. Cô ấy đã không đến được.) Đổi sang wir với waren/hatten/konnten; tự kiểm sáu câu giữ mốc quá khứ, ngôi và nguyên mẫu kommen, không dùng könnte như thể đang kể sự việc đã xảy ra.',
}
class D(yaml.SafeDumper):pass
D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
def main():
    target=E/'verbs-learn-review.json';assert not target.exists(),'Already applied'
    rows=[];writes=[]
    for slug,bodies in BODIES.items():
        p=R/'learn'/(slug+'.yaml');text=p.read_text(encoding='utf-8');b=yaml.safe_load(text);a=copy.deepcopy(b);assert len(bodies)==len(a['steps'])==8
        for i,body in enumerate(bodies):a['steps'][i]['body']=body+'\n'
        a['steps'][-1]['body']+='\n'+TASKS[slug]+'\n'
        if slug=='modalverben':
            a['steps'][0]['key']='Câu trần thuật cơ bản: modal chia ở ô 2, nguyên mẫu ở khung phải.'
            a['steps'][1]['key']='Với können/müssen chỉ định: ich và er/sie/es cùng dạng.'
            a['check'][1]['options']=['darfst','musst','sollst','kannst']
            a['check'][1]['why']='Du musst heute nicht arbeiten nghĩa là hôm nay bạn không cần làm, phù hợp dữ kiện không bắt buộc. darfst nicht nói cấm; kannst nicht nói không thể; sollst nicht nói được yêu cầu không làm, khác với tự do nghỉ hoặc làm.'
            a['check'][2]['why']='Ich kann schwimmen (Tôi biết bơi) là câu chính với nguyên mẫu không zu. Trong mệnh đề có weil, có thể viết weil ich schwimmen kann (vì tôi biết bơi); cụm đó không biến Ich schwimmen kann thành câu chính hoàn chỉnh.'
        elif slug=='trennbare-verben':
            a['summary']='Tách tiền tố ở câu chính V1/V2, giữ nguyên mẫu viết liền và nhận dạng phân từ có hoặc không ge.'
            a['steps'][0]['title']='Nguyên mẫu và câu chính có mẫu khác nhau';a['steps'][0]['key']='Câu chính mẫu V2: phần chia ở ô 2, tiền tố ở khung phải.'
            a['steps'][6]['title']='Nhận Partizip II trước bài Perfekt đầy đủ'
            a['diagram']['nodes'][-1]['label']='Partizip: aufgestanden'
            a['check'][0]['options'][3]='Ich rufst dich morgen an.'
            a['check'][0]['why']=TR_FIRST_WHY
            a['check'][1]['why']='einkaufen có gốc nhận ge nên Partizip II là ein+ge+kauft=eingekauft. Không áp quy tắc thêm ge cho mọi động từ tách: ausprobieren có ausprobiert.'
        elif slug=='perfekt':
            a['summary']='Kể việc đã qua với haben/sein và Partizip II,chọn trợ động từ theo nghĩa/cấu trúc và nhận ngoại lệ.'
            a['learn'][1]='Nhận dạng Partizip II nhóm yếu, mạnh, hỗn hợp và các dạng không thêm ge-'
            a['learn'][2]='Chọn sein/haben theo nghĩa và cấu trúc,không chỉ nhìn chuyển động'
            a['steps'][0]['key']='Mẫu câu trần thuật Perfekt: trợ động từ chia và phân từ tạo khung.'
            a['steps'][2]['title']='Động từ mạnh và dạng hỗn hợp';a['steps'][3]['title']='Chọn trợ động từ theo mẫu đang dùng';a['steps'][3]['key']='Tra nghĩa/cấu trúc: fahren với tân ngữ có thể dùng haben.'
            next(n for n in a['diagram']['nodes'] if n['id']=='irreg')['label']='Mạnh: ...-en'
            next(n for n in a['diagram']['nodes'] if n['id']=='sein')['label']='sein: mẫu đã chọn'
            a['check'][0]['options'][2]='seid'
            a['check'][0]['why']='Ở mẫu đi vào rạp bằng gehen, ich dùng bin trong Perfekt: bin gegangen. habe không tạo đúng mẫu này; seid không chia theo ich. Chọn trợ động từ với đúng nghĩa/cấu trúc thay vì mặc định mọi chuyển động đều sein.'
            a['check'][2]['options']=['Ich habe gestern einen Brief geschrieben.','Ich habest gestern einen Brief geschrieben.','Ich bin gestern einen Brief geschrieben.','Ich habe gestern einen Brief geschreiben.']
            a['check'][2]['why']='Câu đúng chia haben theo ich thành habe và dùng Partizip II geschrieben (đã viết). habest không khớp ngôi; bin không phải trợ động từ của mẫu schreiben này; geschreiben sai dạng phân từ. Mẫu trung tính đặt geschrieben ở khung phải.'
        else:
            a['summary']='Dùng war/hatte và modal quá khứ theo ngôi,phân biệt với Konjunktiv II và các lựa chọn Perfekt hợp lệ.'
            a['steps'][0]['key']='Ưu tiên học war/hatte/modal trước,không cấm Perfekt theo ngữ cảnh.'
            a['steps'][4]['title']='Lựa chọn thì theo ngữ cảnh,không chia cứng nói/viết'
            next(n for n in a['diagram']['nodes'] if n['id']=='jetzt')['label']='Präsens'
            next(n for n in a['diagram']['nodes'] if n['id']=='perf')['label']='Perfekt: cũng có thể'
            a['check'][0]['options'][3]='seid'
            a['check'][0]['why']='Trong mẫu kể trạng thái ở quá khứ bằng Präteritum, wir đi với waren: Gestern waren wir im Kino (Hôm qua chúng tôi ở rạp). seid thuộc ihr, không khớp wir; không thêm trợ động từ trước waren.'
            a['check'][1]['options'][1]='musstest'
            a['check'][1]['why']='Präteritum theo ich là musste. musstest thuộc du; müsste là Konjunktiv II, thường diễn đạt nghĩa giả định/đề nghị,không phải dạng kể quá khứ thực tế trong bài này.'
        for k in ['nodes','edges']:assert [n['id'] for n in a['diagram'][k]]==[n['id'] for n in b['diagram'][k]]
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        writes.append((p,yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105)));rows.append({'slug':slug,'before_text':text,'before_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'before':b,'after':a,'practice':TASKS[slug],'changed_steps':[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y],'changed_checks':[i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y]})
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:row['after_sha256']=hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()
    target.write_text(json.dumps({'status':'applied-source-recorded','rows':rows,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'reviewed_learn':4,'steps':32,'check_stems_and_answers_preserved':12,'changed_checks':sum(len(r['changed_checks']) for r in rows),'seeded':False}))
if __name__=='__main__':main()
