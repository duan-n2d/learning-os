"""Review every step in the existing three A1 case/negation lectures."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
BODIES={
'akkusativ':[
'Trước bài này, nhận được chủ ngữ, mạo từ số ít/số nhiều và động từ đã chia. **Ich sehe den Mann.** (Tôi thấy người đàn ông.) ich là chủ ngữ, den Mann là tân ngữ Akkusativ của sehen. Câu hỏi **Wen oder was?** (ai/cái gì?) giúp kiểm khi đã biết mẫu động từ; không chọn cách chỉ bằng câu hỏi tiếng Việt, vì helfen (giúp) lại dùng Dativ.',
'**Khi so mạo từ với Nominativ**, cột giống đực đổi der→den, ein→einen, kein→keinen; cột cái/trung/số nhiều trong bảng này giữ dạng. ein là mạo từ không xác định, kein là dạng phủ định danh từ trong mẫu nhập môn, sẽ học kỹ ở bài phủ định. **Ich kaufe den Tisch / die Lampe / das Buch / die Bücher.** (Tôi mua cái bàn / cái đèn / quyển sách / những quyển sách.) Không suy mọi đại từ hoặc tính từ đều chỉ đổi ở giống đực.',
'**Ich habe einen Bruder.** (Tôi có một anh/em trai.) Bruder giống đực nên haben với tân ngữ dùng einen, không dùng ein. **Ich habe eine Schwester.** (Tôi có một chị/em gái.) **Ich habe ein Kind.** (Tôi có một người con.) **Ich möchte einen Kaffee.** (Tôi muốn một cà phê.) Câu cuối là mẫu gọi đồ uống; cách chia möchte sẽ học ở bài động từ khuyết thiếu.',
'Nhóm mẫu tân ngữ: haben (có), brauchen (cần), kaufen (mua), sehen (thấy), suchen (tìm), essen (ăn), trinken (uống), mögen (thích), lieben (yêu), besuchen (thăm). **Ich brauche einen Stift.** (Tôi cần một bút.) **Wir suchen eine Wohnung.** (Chúng tôi tìm một căn hộ.) Với vị ngữ danh từ của sein, dùng Nominativ: **Das ist ein Stift.** (Đó là một cây bút.) Không phải cứ danh từ đứng sau động từ là Akkusativ.',
'Đổi từ chủ ngữ sang tân ngữ: **ich→mich, du→dich, er→ihn, wir→uns, ihr→euch**; sie (cô ấy/họ), es và Sie giữ dạng ở cột Akkusativ. **Ich sehe ihn.** (Tôi thấy anh ấy.) **Er besucht uns.** (Anh ấy thăm chúng tôi.) **Ich liebe dich.** (Tôi yêu bạn.) er không phải ngôi duy nhất đổi dạng; phải tra theo ngôi và vai trò, không học một mẹo thay mọi đại từ.',
'Nhóm giới từ trong bài: für (cho/dành cho), ohne (không có), durch (xuyên qua), gegen (chống lại/khoảng giờ), um (quanh/vào lúc). **für den Vater** (cho bố), **ohne den Hund** (không có con chó), **durch den Park** (xuyên công viên), **um den Tisch** (quanh bàn). **Das Geschenk ist für dich.** (Món quà dành cho bạn.) dich do für yêu cầu Akkusativ, không phải vì Geschenk tác động lên người nhận.',
'Học cách cùng động từ/giới từ, rồi kiểm mạo từ hoặc đại từ phù hợp. **Ich habe keinen Hunger, aber ich brauche einen Kaffee.** (Tôi không đói nhưng cần một cà phê.) keinen trong cụm này là phủ định Akkusativ giống đực; không biến “chỉ giống đực đổi” thành luật cho mọi từ. Đọc cả hai phần [Bảng cách](/library/de/cases-overview), [Mẫu cách/thực hành](/library/de/cases-patterns-and-practice) và [Đại từ](/library/de/personal-pronouns).',
],
'dativ-praepositionen':[
'Biết Nominativ, Akkusativ và cách đọc bảng mạo từ trước khi bắt đầu. **Ich gebe dem Mann das Buch.** (Tôi đưa người đàn ông quyển sách.) ich là chủ ngữ, dem Mann là người nhận Dativ, das Buch là vật được đưa Akkusativ. **Wem gebe ich das Buch?** (Tôi đưa sách cho ai?) hỏi người nhận; Dativ trong những cấu trúc khác không nhất thiết là người nhận vật.',
'Mạo từ Dativ xác định: dem/der/dem/den theo đực/cái/trung/số nhiều: **dem Vater, der Mutter, dem Kind, den Kindern** (bố, mẹ, đứa trẻ, những đứa trẻ ở Dativ). ein có einem/einer/einem và không có dạng số nhiều. Dativ số nhiều thường thêm n vào dạng như Kinder→Kindern, nhưng đã có n thì giữ: **mit den Frauen** (với những phụ nữ); đuôi s giữ: **mit den Autos** (bằng các ô tô).',
'Theo thứ tự ngôi: **ich→mir, du→dir, er→ihm, sie→ihr, es→ihm, wir→uns, ihr→euch, sie→ihnen, Sie→Ihnen**. **Das Buch gehört mir.** (Cuốn sách thuộc về tôi.) **Ich helfe ihm.** (Tôi giúp anh ấy.) Hai đại từ không nhấn thường có Akkusativ trước Dativ: **Ich gebe es ihm.** (Tôi đưa nó, cuốn sách, cho anh ấy.) Đây là trật tự trung tính, không cấm mọi thứ tự có trọng tâm khác.',
'Nhóm giới từ Dativ đã chọn: aus/bei/mit/nach/seit/von/zu. **aus dem Haus** (từ trong nhà ra), **bei der Arbeit** (ở chỗ làm), **mit dem Bus** (bằng xe buýt), **nach der Schule** (sau giờ học), **seit einem Jahr** (từ một năm trước đến mốc đang nói), **von der Mutter** (từ mẹ), **zum Arzt** (đến bác sĩ; zu+dem). im/am là dạng in+dem/an+dem khi các giới từ hai chiều dùng Dativ; không vì dạng rút gọn mà coi in/an luôn Dativ.',
'**Ich fahre mit dem Bus.** (Tôi đi bằng xe buýt.) mit đòi Dativ, Bus giống đực nên dem, không phải den. **Ich gehe zur Schule.** (Tôi đến trường.) zu+der=zur, dù có hướng đi vẫn Dativ. So **mit den Kindern** (với những trẻ em; Kinder thêm n) với **mit den Kollegen** (với các đồng nghiệp; dạng số nhiều Kollegen đã có n, không thêm nữa).',
'Học các mẫu riêng: **Ich helfe dem Mann.** (Tôi giúp người đàn ông; Mann ở Dativ.) **Das Auto gefällt ihm.** (Anh ấy thích chiếc xe; Auto là chủ ngữ Nominativ, ihm ở Dativ.) **Ich gebe ihm das Buch.** (Tôi đưa anh ấy cuốn sách; ihm Dativ, Buch Akkusativ.) Không nói “vật luôn Nominativ” cho mọi động từ có Dativ; geben/schenken/zeigen thường có thêm vật Akkusativ, còn gefallen/gehören có chủ ngữ chỉ vật trong các ví dụ này.',
'Chín giới từ hai chiều khi dùng **nghĩa không gian**: in/an/auf/vor/hinter/neben/über/unter/zwischen. **Das Buch liegt auf dem Tisch.** (Sách nằm trên bàn.) **Ich lege das Buch auf den Tisch.** (Tôi đặt sách lên bàn.) Dativ cũng có thể chỉ nơi đang di chuyển: **Ich laufe im Park.** (Tôi chạy trong công viên.) So **Ich laufe in den Park.** (Tôi chạy vào công viên.): cụm chỉ đích đến dùng Akkusativ; đừng nhìn riêng động từ laufen để quyết định.',
'Phân biệt giới từ cố định với giới từ hai chiều, rồi xét đúng nghĩa của cụm. **Ich fahre mit dem Bus zur Arbeit, und bei der Arbeit helfe ich meinem Chef.** (Tôi đi xe buýt tới chỗ làm, và ở đó tôi giúp sếp.) mit/zu/bei và helfen trong câu này dùng Dativ; có đi lại không tự tạo Akkusativ. Đọc [Giới từ cơ bản](/library/de/prepositions) và [Nghĩa/cụm cố định](/library/de/prepositions-context-and-practice).',
],
'negation-nicht-kein':[
'Chuẩn bị: nhận danh từ, mạo từ và đuôi Akkusativ/Dativ đã học. **Ich habe keinen Hund.** (Tôi không có chó.) **Ich arbeite nicht.** (Tôi không làm việc.) kein/nicht là hai công cụ cơ bản; không có quy tắc tuyệt đối “mọi danh từ dùng kein, phần còn lại dùng nicht” vì phạm vi và đối chiếu cũng quan trọng.',
'Trong phủ định trung tính, kein thay ein hoặc đi với nhiều danh từ trống mạo từ: **Das ist kein Auto.** (Đó không phải ô tô.) **Ich habe keine Zeit.** (Tôi không có thời gian.) **Wir haben keinen Hunger.** (Chúng tôi không đói.) **Sie hat keine Kinder.** (Cô ấy không có con.) Chia theo giống/cách/số: Bruder giống đực Akkusativ cho **Ich habe keinen Bruder.** (Tôi không có anh/em trai.)',
'Câu trung tính thường dùng **Ich bin kein Student.** (Tôi không phải sinh viên.) Tuy nhiên **Ich bin nicht Student, sondern Lehrer.** (Tôi không phải sinh viên mà là giáo viên.) có đối chiếu hợp lệ; không chấm nicht Student luôn sai. Khi tự luyện một câu phủ định thông tin bình thường, dùng kein là lựa chọn rõ ràng; khi sửa một nhầm lẫn, phải đọc cả ngữ cảnh và phần đối chiếu.',
'Dùng nicht trong các mẫu có danh từ xác định/sở hữu hoặc tả tính chất: **Ich kenne den Mann nicht.** (Tôi không biết người đàn ông đó.) **Das ist nicht meine Tasche.** (Đó không phải túi tôi.) **Er kommt nicht.** (Anh ấy không đến.) **Das Essen ist nicht gut.** (Món ăn không ngon.) Không ghép kein chồng lên mạo từ như keinen den Hund.',
'Nicht không luôn là từ cuối: **Ich kenne ihn nicht.** (Tôi không biết anh ấy.) nhưng **Ich wohne nicht in Berlin.** (Tôi không sống ở Berlin.) và **Das Auto ist nicht neu.** (Ô tô không mới.) Khi đối chiếu, **Ich komme nicht heute, sondern morgen.** (Tôi không đến hôm nay mà ngày mai.) xác định thời điểm bị phủ định. Trong khung động từ, nicht thường trước phần đóng khung; các dạng Perfekt/modal/tách sẽ học riêng, chưa yêu cầu tự tạo ở đây.',
'Để phản bác câu hỏi phủ định một cách rõ ràng, dùng **doch**: **Hast du keinen Hunger? — Doch, ich habe Hunger.** (Bạn không đói à? — Có chứ, tôi đói.) Nếu thật sự không đói, đáp **Nein, ich habe keinen Hunger.** (Không, tôi không đói.) Không tuyên bố mọi lời đáp ja đều sai ngữ pháp; nó có thể gây mơ hồ, còn doch diễn đạt ý phản bác ở bài này.',
'**Er wohnt nicht mehr hier.** (Anh ấy không còn sống ở đây.) **Ich habe kein Geld mehr.** (Tôi hết tiền rồi.) **noch nicht** là chưa, khác không còn; **Ich habe noch nicht gegessen.** (Tôi chưa ăn.) là mẫu nhận diện Perfekt, sẽ học cách tạo sau. **nie/nichts/niemand** nghĩa không bao giờ/không gì/không ai; **Ich esse nie Fleisch.** (Tôi không bao giờ ăn thịt.) Không thêm nicht chỉ để tăng mức phủ định: hai phủ định có thể đổi nghĩa, không đơn giản mạnh hơn.',
'Chọn theo ý muốn nói và cấu trúc, không thay mỗi chữ tiếng Việt bằng một từ cố định. **Ich habe keinen Bruder, aber ich habe eine Schwester. Sie ist nicht verheiratet.** (Tôi không có anh/em trai nhưng có một chị/em gái. Chị/em ấy chưa kết hôn.) Kiểm riêng phủ định danh từ, tính chất và lời đáp doch; đọc [Phủ định cơ bản](/library/de/negation) và [Phạm vi/đối chiếu](/library/de/negation-scope-and-practice).',
],
}
TASKS={
'akkusativ':'**Áp dụng:** Bạn giả định cần một cây bút, đang tìm chìa khóa và nhìn thấy một người bạn nam. Viết **Ich brauche einen Stift. Ich suche den Schlüssel. Ich sehe ihn.** (Tôi cần một cây bút. Tôi tìm chìa khóa. Tôi thấy anh ấy.) Đánh dấu hai mạo từ và đại từ; đổi người được nhìn thấy thành một nhóm: **Ich sehe sie.** (Tôi thấy họ.) Tự kiểm bốn câu có tiền ngữ rõ và không dùng ihm sau sehen trong mẫu này.',
'dativ-praepositionen':'**Áp dụng:** Cửa hàng giả có hai khách: một phụ nữ được giúp và một người đàn ông nhận hóa đơn. Viết **Ich helfe der Frau. Ich gebe dem Mann die Rechnung.** (Tôi giúp người phụ nữ. Tôi đưa người đàn ông hóa đơn.) Đổi người nhận nam thành đại từ: **Ich gebe ihm die Rechnung.** (Tôi đưa anh ấy hóa đơn.) Đánh dấu Dativ/Akkusativ và giải thích Rechnung không phải chủ ngữ; tự kiểm ba câu, không dùng chung quy tắc “vật Nominativ” cho mọi câu.',
'negation-nicht-kein':'**Áp dụng:** Nhân vật giả Nina không có xe đạp và không mệt. Viết **Nina hat kein Fahrrad. Sie ist nicht müde.** (Nina không có xe đạp. Cô ấy không mệt.) Trong vai Nina, đáp **Bist du nicht müde? — Nein, ich bin nicht müde.** (Bạn không mệt à? — Không, tôi không mệt.) Đổi đúng một dữ kiện thành Nina đang mệt thì phải đổi lời đáp thành **Doch, ich bin müde.** (Có chứ, tôi mệt.) Tự kiểm hai câu mô tả và hai lời đáp khớp hai hồ sơ, không chép cùng đáp án cho cả hai.',
}
class Dumper(yaml.SafeDumper):pass
Dumper.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
def main():
    target=E/'cases-learn-review.json';assert not target.exists(),'Already applied'
    rows=[];writes=[]
    for slug,bodies in BODIES.items():
        p=R/'learn'/(slug+'.yaml');text=p.read_text(encoding='utf-8');b=yaml.safe_load(text);a=copy.deepcopy(b);assert len(bodies)==len(a['steps'])
        for i,body in enumerate(bodies):a['steps'][i]['body']=body+'\n'
        a['steps'][-1]['body']+='\n'+TASKS[slug]+'\n'
        if slug=='akkusativ':
            a['summary']='Nhận Akkusativ theo mẫu động từ/giới từ, đổi mạo từ và đại từ với phạm vi rõ ràng.'
            a['learn'][1]='So mạo từ Nom./Akk.: cột giống đực đổi thành den/einen/keinen'
            a['steps'][1]['title']='Mạo từ Akkusativ so với Nominativ';a['steps'][1]['key']='Trong bảng mạo từ: cột giống đực đổi, không phải mọi từ chỉ đổi ở giống đực.'
            a['steps'][4]['note']='ich→mich; wir→uns; er→ihn'
            a['check'][0]['why']='suchen dùng tân ngữ Akkusativ; Schlüssel giống đực nên den Schlüssel (chìa khóa). dem là Dativ; không chọn cách chỉ từ nghĩa Việt “tìm ai/cái gì” mà quên học mẫu động từ.'
        elif slug=='dativ-praepositionen':
            a['summary']='Dativ theo mẫu động từ/giới từ, đuôi số nhiều có ngoại lệ và nghĩa nơi/đích của giới từ hai chiều.'
            a['learn'][0]='Mạo từ Dativ dem/der/dem/den; thêm n số nhiều khi dạng từ cần'
            a['learn'][2]='helfen/gefallen/gehören với Dativ; geben có người nhận Dativ và vật Akkusativ'
            a['learn'][3]='Giới từ hai chiều nghĩa không gian: nơi hoạt động Dativ, đích đến Akkusativ'
            a['steps'][1]['key']='Dativ số nhiều: thường thêm n; không thêm nữa sau n hoặc s.'
            a['steps'][6]['key']='Xét nghĩa nơi/đích với giới từ hai chiều; không chỉ xem có chuyển động.'
            a['check'][1]['why']='Trong mẫu in chỉ đích đến rạp, dùng in+das=ins. Không áp Wohin→Akkusativ cho mọi giới từ: zum Kino vẫn có zu+Dativ trong một câu khác.'
            a['check'][2]['options'][3]='des'
            a['check'][2]['why']='Cụm auf chỉ vị trí sách trên bàn nên Dativ: auf dem Tisch. So đặt sách lên bàn: auf den Tisch. Chuyển động trong một nơi có thể vẫn Dativ; phải đọc quan hệ không gian của cụm.'
        else:
            a['learn'][0]='kein cho phủ định trung tính nhiều danh từ có ein hoặc trống mạo từ'
            a['steps'][1]['key']='Mẫu trung tính: ein/không mạo từ thường dùng kein theo giống/cách/số.'
            a['steps'][2]['title']='Mẫu trung tính khác câu đối chiếu';a['steps'][2]['key']='kein thường dùng trung tính; nicht có thể tạo đối chiếu hợp lệ.'
            a['check'][0]['options'][0]='keinem'
            a['check'][0]['why']='Trong phủ định trung tính của haben+Zeit, dùng keine Zeit: Zeit giống cái, Akkusativ. keinem là Dativ đực/trung; kein không đúng đuôi ở cụm này. Trong câu đối chiếu, nicht cũng có thể đứng trước Zeit; ở đây ta luyện cách nói trung tính.'
            a['check'][1]['options']=['Nein, ich bin nicht müde.','Doch, ich bin müde.','Doch, du bist müde.','Kein, ich bin müde.']
            a['check'][1]['why']='Người trả lời thực sự mệt nên Doch, ich bin müde (Có chứ, tôi mệt) phản bác phủ định rõ ràng. Nein, ich bin nicht müde trái dữ kiện; du đổi sang người khác. Doch làm ý phản bác rõ hơn một lời đáp ja có thể gây mơ hồ.'
            a['check'][2]['options'][0]='Er ist keine Lehrer.'
            a['check'][2]['why']='Er ist kein Lehrer (Anh ấy không phải giáo viên) dùng kein ở Nominativ giống đực. keine/keinen không đúng dạng với Lehrer số ít ở câu này. Khi đối chiếu như nicht Lehrer, sondern Arzt (không phải giáo viên mà là bác sĩ), cách dùng nicht có thể đúng.'
        for kind in ['nodes','edges']:assert [x['id'] for x in b['diagram'][kind]]==[x['id'] for x in a['diagram'][kind]]
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        out=yaml.dump(a,Dumper=Dumper,allow_unicode=True,sort_keys=False,width=105)
        rows.append({'slug':slug,'before_text':text,'before_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'before':b,'after':a,'practice':TASKS[slug],'changed_steps':[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y],'changed_checks':[i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y]});writes.append((p,out))
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:row['after_sha256']=hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()
    target.write_text(json.dumps({'status':'applied-source-recorded','rows':rows,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'reviewed_lessons':3,'steps':sum(len(r['after']['steps']) for r in rows),'preserved_checks':sum(len(r['after']['check']) for r in rows),'changed_checks':sum(len(r['changed_checks']) for r in rows),'seeded':False}))
if __name__=='__main__':main()
