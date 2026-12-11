"""Review both foundation decks;apply four sourced corrections with stable card IDs."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
NOTES={
'de-greetings':[
'Hallo: chọn biến thể trọng âm đầu với o ngắn theo Duden; giữ nghĩa chào thân mật và ví dụ giới thiệu.',
'Guten Morgen: chào buổi sáng; ví dụ Frau Weber thống nhất xưng hô, n có thể tạo âm tiết trong phiên âm.',
'Guten Tag: lời chào ban ngày; /k/ cuối Tag phản ánh mất hữu thanh cuối, không sửa thành /g/.',
'Guten Abend: chào buổi tối; möchten einen Tisch là lời yêu cầu bàn rút gọn hợp ngữ cảnh nhà hàng.',
'Gute Nacht: lời chúc lúc chia tay/đi ngủ, không gộp với lời chào Guten Abend; ví dụ schlaf gut phù hợp.',
'Tschüss: chào tạm biệt thân mật; /tʃʏs/ là một biến thể, không bắt mọi người đọc cùng độ dài nguyên âm.',
'Auf Wiedersehen: tạm biệt lịch sự; tiếng Đức ghép Wiedersehen khác động từ sehen đứng riêng nhưng không cần đổi front.',
'Bis später: hẹn gặp lại sau/lát nữa; ví dụ Ich muss los nêu bối cảnh chia tay, không đồng nhất bis morgen.',
'Wie geht es Ihnen?: Ihnen Dativ viết hoa theo xưng hô lịch sự; ví dụ cùng Frau Lang.',
"Wie geht's?: dạng rút gọn của Wie geht es; hỏi thân mật, câu trả lời Gut,danke phù hợp.",
'Danke: cảm ơn; für deine Hilfe dùng Akkusativ, bản dịch Việt đủ nghĩa.',
'Bitte: các chức năng khác nhau được liệt kê; ví dụ einen Kaffee,bitte minh họa lời nhờ, không nói cả ba nghĩa là một.',
'Entschuldigung: dùng gọi chú ý/xin lỗi; ví dụ hỏi nhà vệ sinh minh họa công thức lịch sự, không bắt hiểu danh từ luôn là lời xin phép.',
'Es tut mir leid: tiếc/xin lỗi; ví dụ đến muộn thể hiện xin lỗi, không gộp với Bitte.',
'Ich heiße …: heißen với ich là heiße; ví dụ tên riêng có thể thay, giữ front và dấu ba chấm.',
'Wie heißen Sie?: câu hỏi V1 với Sie; heißen đúng ngôi, bản dịch lịch sự qua ông/bà.',
'Woher kommen Sie?: hỏi nguồn gốc; câu trả lời aus Vietnam phù hợp, không dùng wo thay woher.',
'Ich komme aus Vietnam.: sửa trọng âm riêng Vietnam sang âm cuối, chọn nguyên âm cuối ngắn được Duden ghi; không đổi câu hoặc nghĩa.',
'Wo wohnen Sie?: hỏi nơi ở hiện tại; In Hamburg minh họa khác câu hỏi nguồn gốc.',
'Freut mich: công thức gặp gỡ rút gọn; nghĩa trong thẻ giới hạn ngữ cảnh giới thiệu, không định nghĩa mọi cách dùng freuen.',
'Wie bitte?: yêu cầu nhắc/làm rõ điều vừa nghe; câu Können Sie das wiederholen hỗ trợ nghĩa.',
'Ich verstehe nicht.: verstehen chia ich, phủ định không hiểu; Bitte langsamer là lời nhờ rút gọn phù hợp.',
'Sprechen Sie Englisch?: câu hỏi Sie, sprechen đúng ngôi; Englisch trong ví dụ là tên ngôn ngữ.',
'Gute Besserung!: lời chúc người ốm mau khỏe; không nhầm lời chúc ngủ ngon.',
'Herzlichen Glückwunsch!: lời chúc mừng; zum Geburtstag chỉ rõ sinh nhật, không dịch thành chúc sức khỏe.',
'der Name: giống đực,số nhiều Namen; ví dụ Ihr Name ở Nominativ, không tự thêm -n ở chủ ngữ.',
'der Vorname: tên riêng phân biệt họ; số nhiều Vornamen, ví dụ giữ tên Hùng.',
'der Nachname: họ,số nhiều Nachnamen; Ihren Nachnamen là Akkusativ đúng theo mẫu hỏi cách viết.',
'die Adresse: giống cái,số nhiều Adressen; tên đường/số trong ví dụ là dữ kiện giả để giới thiệu địa chỉ.',
'die Telefonnummer: số điện thoại,số nhiều Telefonnummern; seine là sở hữu, không trộn Sie lịch sự trong ví dụ du.',
'das Land: giống trung,số nhiều Länder; ví dụ ein schönes Land đúng đuôi tính từ.',
'die Sprache: giống cái,số nhiều Sprachen; eine neue Sprache là Akkusativ đúng theo lernen.',
'Ja: câu trả lời khẳng định ở ví dụ Das stimmt; không coi là quy tắc giải mọi câu hỏi phủ định.',
'Nein: câu từ chối/phủ định; Nein,danke minh họa từ chối lịch sự, không gộp với nicht phủ định trong câu.',
],
'de-family':[
'die Familie: giống cái,Familien; IPA faˈmiːli̯ə đối chiếu Duden, ví dụ gia đình ở Hà Nội không bắt cả nhà luôn cùng một chỗ.',
'der Vater: giống đực,Väter có Umlaut; bố/cha là nghĩa quan hệ gia đình đang học.',
'die Mutter: giống cái,Mütter có Umlaut; kocht sehr gut có bản dịch đủ nghĩa.',
'die Eltern: giữ dạng plural-only cho mục Eltern theo Duden; không tự tạo một số ít bằng cách xóa -n.',
'der Sohn: con trai,Söhne; ví dụ fünf Jahre alt là tuổi, không dịch Sohn thành mọi bé trai.',
'die Tochter: con gái,Töchter; zur Schule đi học là công thức phù hợp ví dụ.',
'das Kind: giống trung,Kinder; /t/ cuối từ phản ánh mất hữu thanh cuối, không đổi thành /d/.',
'der Bruder: anh/em trai,Brüder; bản dịch anh trai trong ví dụ là một lựa chọn quan hệ, không suy Bruder luôn lớn tuổi.',
'die Schwester: chị/em gái,Schwestern; Ärztin là bác sĩ nữ phù hợp chủ ngữ ví dụ.',
'die Geschwister: anh chị em dùng số nhiều trong nghĩa này; bỏ khẳng định tuyệt đối cho mọi nghĩa, vì Duden có das Geschwister ở phạm vi chuyên môn/Thụy Sĩ.',
'der Großvater: ông,Großväter; kể chuyện trong ví dụ không đổi nghĩa thành người đàn ông lớn tuổi nói chung.',
'die Großmutter: bà,Großmütter; auf dem Land chỉ ở nông thôn trong ví dụ.',
'die Großeltern: ông bà,dạng số nhiều; besuchen + Akkusativ die Großeltern đúng mẫu đã học.',
'der Onkel: nhiều quan hệ chú/bác/cậu/dượng theo tiếng Việt; Onkel số nhiều không thêm -s.',
'die Tante: cô/dì/thím/mợ là các cách gọi theo quan hệ; Tanten số nhiều, không coi danh sách Việt là mọi cách xưng hô vùng miền.',
'der Cousin: anh/em họ nam,Cousins; giữ IPA kuˈzɛ̃ː được Duden ghi, không biến âm mũi thành -n bắt buộc.',
'die Cousine: chị/em họ nữ,Cousinen; ngữ cảnh cưới tháng Năm được dịch, không đánh đồng với Schwester.',
'der Mann: người đàn ông/chồng,Männer; Ihr Mann trong ví dụ được hiểu chồng chị ấy theo ngữ cảnh.',
'die Frau: phụ nữ/vợ/bà,Frauen; meine Frau minh họa nghĩa vợ, không thay một từ mới cho từng ngữ cảnh.',
'der Freund: bạn nam/bạn trai,Freunde; Ein Freund hilft mir không tự suy quan hệ tình cảm.',
'die Freundin: bạn nữ/bạn gái,Freundinnen; giữ hai cách dịch ở ví dụ vì ngữ cảnh chưa quyết định một nghĩa.',
'der Nachbar: giữ a đầu ngắn sau đối chiếu markup Duden; Nachbarn đúng số nhiều.',
'die Nachbarin: giữ a đầu ngắn theo nguồn riêng; Nachbarinnen đúng số nhiều, ví dụ gießt có dịch Việt.',
'das Baby: giống trung,Babys thêm -s; ví dụ ngủ chưa thức được dịch đúng.',
'das Mädchen: giống trung,Mädchen số nhiều giữ dạng; IPA mɛːtçən được Duden ghi, không suy giống ngữ pháp từ giới tính.',
'der Junge: bé trai,Jungen; ví dụ der Junge là Nom., không xóa -n khỏi số nhiều.',
'die Hochzeit: đám cưới,Hochzeiten; giữ nguyên âm đầu ngắn của nghĩa cưới, không lẫn Hochzeit nghĩa thời kỳ hưng thịnh.',
'verheiratet: đã kết hôn; câu hỏi tình trạng hôn nhân không tự khẳng định có con hay không.',
'ledig: làm rõ chưa kết hôn trong trường tình trạng hôn nhân,phân biệt geschieden; ví dụ có con để không đồng nhất ledig với không con.',
'geschieden: đã ly hôn,khác ledig; ví dụ dì đã ly hôn không dùng để suy quan hệ hiện tại có người yêu hay không.',
'mein,dein,sein,ihr,unser,euer: ghi thứ tự sở hữu và nhóm chia như ein/kein; ví dụ mein Bruder/seine Frau đúng ngôi,không tự coi euer giữ nguyên mọi vị trí e.',
],
}
CHANGES={
('de-greetings','Hallo'):{'reading':'/ˈhalo/'},
('de-greetings','Ich komme aus Vietnam.'):{'reading':'/ɪç ˈkɔmə aʊs vi̯ɛtˈnam/'},
('de-family','die Geschwister'):{'back':'anh chị em · nghĩa này dùng số nhiều'},
('de-family','ledig'):{'back':'chưa kết hôn (tình trạng hôn nhân; phân biệt geschieden: đã ly hôn)','example':'Ich bin ledig und habe ein Kind. (Tôi chưa kết hôn và có một con.)'},
}
SOURCES={
'Hallo':['https://www.duden.de/rechtschreibung/hallo'],
'Ich komme aus Vietnam.':['https://www.duden.de/rechtschreibung/Vietnam'],
'die Geschwister':['https://www.duden.de/rechtschreibung/Geschwister'],
'ledig':['https://www.duden.de/rechtschreibung/ledig'],
'der Nachbar':['https://www.duden.de/rechtschreibung/Nachbar'],
'die Nachbarin':['https://www.duden.de/rechtschreibung/Nachbarin'],
'das Mädchen':['https://www.duden.de/rechtschreibung/Maedchen'],
'der Cousin':['https://www.duden.de/rechtschreibung/Cousin'],
'die Familie':['https://www.duden.de/rechtschreibung/Familie'],
'die Eltern':['https://www.duden.de/rechtschreibung/Eltern'],
}
def main():
    target=E/'foundation-card-review.json';assert not target.exists(),'Already applied'
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];rows=[];writes=[]
    sid=lambda deck,front:'s_'+hashlib.sha1((deck+'\0'+front.strip()).encode()).hexdigest()[:16]
    for deck,notes in NOTES.items():
        p=R/'decks'/(deck+'.yaml');text=p.read_text(encoding='utf-8');assert text==snapshot['decks/'+deck+'.yaml'];b=yaml.safe_load(text);a=copy.deepcopy(b);assert len(notes)==len(a['cards'])
        for i,(card,note) in enumerate(zip(a['cards'],notes)):
            old=copy.deepcopy(card);card.update(CHANGES.get((deck,card['front']),{}));assert sid(deck,old['front'])==sid(deck,card['front'])
            rows.append({'deck':deck,'index':i,'id_before':sid(deck,old['front']),'id_after':sid(deck,card['front']),'front':card['front'],'before':old,'after':copy.deepcopy(card),'changed_fields':[k for k in card if card[k]!=old.get(k)],'review_note':note,'targeted_sources':SOURCES.get(card['front'],[]),'review_scope':'Manual meaning/morphology/example/IPA review;targeted lexical sources listed,not independent acoustic verification of every phone'})
        writes.append((p,yaml.safe_dump(a,allow_unicode=True,sort_keys=False,width=105),text))
    files=[]
    for p,new,old in writes:
        p.write_text(new,encoding='utf-8');files.append({'path':str(p.relative_to(R)),'before_text':old,'before_sha256':hashlib.sha256(old.encode()).hexdigest(),'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    result={'status':'manual-reviewed-with-targeted-source-corrections','cards_reviewed':len(rows),'changed_cards':sum(bool(r['changed_fields']) for r in rows),'files':files,'rows':rows,'seed_id_source':'scripts/seed.mjs:hash(deck.id,front.trim());SHA1 first16hex','seeded':False,'deployed':False,'limits':['No independent acoustic/lexical verification of every transcribed phone or regional variant.','Remaining616 cards and125 bank-question semantic review are outside this batch.']}
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'cards_reviewed':len(rows),'changed_cards':result['changed_cards'],'changed_fields':sum(len(r['changed_fields']) for r in rows),'ids_changed':0,'seeded':False}))
if __name__=='__main__':main()
