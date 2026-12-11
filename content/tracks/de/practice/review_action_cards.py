"""One-shot review of109 verb cards;all original fronts and IDs retained."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
NOTES={
'de-verbs-50':{
'sein':'Giữ ist/gewesen/war; ở văn phòng chọn nghĩa ở, không bắt dịch thành là.',
'haben':'Giữ hat/gehabt/hatte; einen Hund là Akkusativ.',
'werden':'Phân biệt geworden ở động từ chính trở thành/trở nên với werden + nguyên mẫu diễn đạt tương lai.',
'gehen':'Giữ geht/gegangen/ging và sein theo nghĩa đi ở ví dụ; früh là sớm.',
'kommen':'Giữ kommt/gekommen/kam; gleich là sắp đến trong tình huống xe buýt.',
'fahren':'Làm rõ ist khi đi bằng phương tiện và hat khi lái một phương tiện làm tân ngữ; ví dụ hiện có chọn nghĩa đi tàu.',
'laufen':'Giữ läuft/gelaufen/lief; trong công viên chạy là nghĩa chọn ở ví dụ, không ép laufen chỉ chạy.',
'fliegen':'Giữ sein ở nghĩa chủ thể bay/đi máy bay; không suy mọi cách dùng có tân ngữ máy bay đều sein.',
'bleiben':'Giữ bleibt/geblieben/blieb, zu Hause là ở nhà.',
'sitzen':'Giữ hat gesessen là dạng chuẩn dùng được; nguồn còn ghi sein theo vùng, không coi biến thể đó sai.',
'stehen':'Giữ hat gestanden; ô tô ở trước cửa không cần có tư thế đứng như người.',
'liegen':'Giữ hat gelegen; mô tả vị trí cuốn sách, khác legen đặt vật.',
'schlafen':'Giữ schläft/geschlafen/schlief; schon chỉ trạng thái bé đã ngủ.',
'essen':'Giữ isst/gegessen/aß; zum Frühstück là ăn vào bữa sáng.',
'trinken':'Giữ trinkt/getrunken/trank; einen Tee có thể gọi một phần đồ uống.',
'nehmen':'Giữ nimmt/genommen/nahm; den Bus là chọn phương tiện đi.',
'geben':'Giữ gibt/gegeben/gab; mir Dativ, seine Nummer Akkusativ.',
'sehen':'Giữ sieht/gesehen/sah; tấm biển đằng kia là tân ngữ.',
'lesen':'Giữ liest/gelesen/las; ein Kapitel là một chương, không cả sách.',
'schreiben':'Giữ schreibt/geschrieben/schrieb; an meinen Chef là người nhận email.',
'sprechen':'Giữ spricht/gesprochen/sprach; gut Deutsch nói năng lực ngôn ngữ.',
'sagen':'Giữ sagt/gesagt; câu hỏi Perfekt có hat trước chủ ngữ.',
'fragen':'Giữ fragt/gefragt; hỏi ai dùng Akkusativ den Lehrer, khác antworten với Dativ.',
'antworten':'Dịch bis Freitag thành chậm nhất vào thứ Sáu để không loại trừ cả ngày thứ Sáu.',
'hören':'Giữ hört/gehört; Radio hören là nghe đài, khác zuhören lắng nghe ai.',
'machen':'Giữ macht/gemacht; am Wochenende là thời gian, không địa điểm.',
'arbeiten':'Giữ arbeitet/gearbeitet; phụ âm t trong gốc cần âm đệm ở ngôi3.',
'lernen':'Giữ lernt/gelernt; zwanzig Wörter là mục tiêu học của nhân vật, không hạn mức bắt buộc.',
'wohnen':'Làm rõ Schwester có thể chị hoặc em gái; giữ wohnt/gewohnt.',
'kaufen':'Giữ kauft/gekauft; ein neues Handy đúng Akkusativ trung.',
'kosten':'Giữ kostet/gekostet ở nghĩa có giá, không bắt buộc dịch thành nếm.',
'bezahlen':'Giữ bezahlt, không thêm ge- vào động từ có be-; mit Karte không chứng minh mọi cửa hàng nhận thẻ.',
'finden':'Giữ findet/gefunden/fand; ở ví dụ là đánh giá thấy phim hay, khác suchen tìm kiếm.',
'bringen':'Giữ bringt/gebracht/brachte; uns Dativ, das Essen Akkusativ.',
'denken':'Giữ denkt/gedacht/dachte; denken an + Akkusativ với gia đình.',
'wissen':'Giữ weiß/gewusst/wusste; biết thông tin khác kennen quen biết.',
'kennen':'Mở rộng quen/biết người, nơi hoặc vật, không giới hạn mọi kennen vào người quen.',
'verstehen':'Giữ versteht/verstanden/verstand; không thêm ge- sau ver-.',
'helfen':'Giữ hilft/geholfen/half và mir Dativ; nguyên mẫu cuối câu sau modal.',
'brauchen':'Giữ braucht/gebraucht; mehr Zeit là danh từ chất trong ví dụ.',
'spielen':'Giữ spielt/gespielt; draußen là ngoài trời, không cần nêu một trò cụ thể.',
'kochen':'Giữ kocht/gekocht; kochen không tân ngữ có thể nghĩa nấu ăn.',
'treffen':'Giữ trifft/getroffen/traf; eine Freundin chọn một người bạn nữ, không ép thành bạn gái tình cảm.',
'heißen':'Giữ heißt/geheißen/hieß và ß; Wie heißt du hỏi tên.',
'beginnen':'Giữ beginnt/begonnen/begann; không thêm ge- vào begonnen.',
'warten':'Giữ wartet/gewartet; warten auf den Bus dùng Akkusativ theo giới từ đi kèm.',
'rufen':'Giữ ruft/gerufen/rief; gọi người phục vụ khác anrufen gọi điện.',
'schicken':'Giữ schickt/geschickt; dir Dativ, die Fotos Akkusativ.',
'tragen':'Giữ trägt/getragen/trug; chọn nghĩa mặc ở ví dụ, không bỏ nghĩa mang.',
'besuchen':'Giữ besucht không thêm ge-; Oma trong gia đình có thể không mạo từ.',
'suchen':'Giữ sucht/gesucht; tìm kiếm không hàm ý đã tìm thấy.',
'bekommen':'Giữ bekommt/bekommen/bekam; không dịch theo tiếng Anh become.',
'verlieren':'Giữ verliert/verloren/verlor; mất giấy tờ trong ví dụ khác thua trận ở nghĩa khác.',
'gefallen':'Làm rõ khiến ai thấy thích/hợp ý và người thích ở Dativ, tránh hiểu làm hài lòng như nỗ lực phục vụ.',
'öffnen':'Giữ öffnet/geöffnet; bảo tàng mở10giờ chỉ là tình huống giả.',
},
'de-modal-verbs':{
'können':'Giữ kann/konnte; có thể, biết làm theo năng lực trong ví dụ bơi.',
'müssen':'Giữ muss/musste; phải, phân biệt phủ định nghĩa vụ với cấm ở các thẻ sau.',
'wollen':'Giữ will/wollte; ý định muốn làm, không cùng mức lịch sự như möchten.',
'sollen':'Giữ soll/sollte; ví dụ được dặn gọi lúc3 là nguồn yêu cầu từ bên ngoài.',
'dürfen':'Giữ darf/durfte; không được phép hút thuốc là phủ định sự cho phép.',
'mögen':'Giữ mag/mochte; keinen Fisch phủ định sở thích với danh từ, không biến thành nicht Fish.',
'möchten':'Nêu quan hệ KonjunktivII của mögen, không dựng nguyên mẫu độc lập với quá khứ möchtete.',
'Kannst du mir helfen?':'Bổ sung IPA hướng dẫn; mir Dativ với helfen, câu nhờ giúp tìm đường.',
'Ich kann nicht kommen.':'Bổ sung IPA; không thể đến ở hiện tại, khác konnte quá khứ.',
'Können Sie das wiederholen?':'Bổ sung IPA; wiederholen nghĩa nhắc lại không tách và trọng âm holen.',
'Ich muss arbeiten.':'Bổ sung IPA; muss + nguyên mẫu arbeiten; länger không tự ấn định số giờ.',
'Du musst nicht kommen.':'Bổ sung IPA; mục tiêu đối chiếu không cần đến với không được phép đến, không gán nghĩa cấm.',
'Ich will nach Berlin fahren.':'Bổ sung IPA; nach Berlin là đích thành phố và fahren cuối câu.',
'Was soll ich tun?':'Bổ sung IPA; hỏi nên làm gì ở tình huống máy không khởi động.',
'Du sollst mehr schlafen.':'Bổ sung IPA; lời dặn được thuật lại, không áp vào người học như tư vấn sức khỏe.',
'Darf ich Sie etwas fragen?':'Bổ sung IPA; hỏi xin phép, Sie viết hoa và là tân ngữ với fragen.',
'Hier darf man nicht parken.':'Bổ sung IPA; không được phép đỗ khác nicht müssen không cần.',
'Ich möchte einen Termin.':'Bổ sung IPA; một cuộc hẹn, câu ví dụ dùng vereinbaren, không phải tự đặt lịch thật.',
'Möchten Sie etwas trinken?':'Bổ sung IPA; mời đồ uống lịch sự, không hỏi uống vật gì bằng tân ngữ xác định.',
'Ich mag Pizza.':'Bổ sung IPA; mag nói thích món ăn, khác möchte muốn gọi món trong tình huống.',
'Ich konnte nicht kommen.':'Bổ sung IPA; konnte là Präteritum, nguyên nhân war krank.',
'Wir mussten warten.':'Bổ sung IPA; mussten số nhiều, một giờ là thời lượng giả.',
'Er wollte schlafen.':'Bổ sung IPA; ý định quá khứ không bảo đảm người đó đã ngủ.',
'Als Kind durfte ich nicht fernsehen.':'Bổ sung IPA; als Kind là cụm danh từ, không phải mệnh đề als kéo động từ xuống cuối.',
'Ich muss das nicht machen.':'Bổ sung IPA và phân biệt phạm vi nicht machen/không cần làm với nicht heute/không cần hôm nay; không dùng ví dụ thứ hai thay cho nghĩa front.',
},
'de-separable-verbs':{
'anfangen':'Giữ fängt an/angefangen; tiền tố cuối câu chính, khác beginnen về hình thức.',
'aufstehen':'Giữ steht auf/ist aufgestanden; ví dụ chọn dậy khỏi giường, phân biệt aufwachen chỉ tỉnh.',
'einkaufen':'Giữ kauft ein/eingekauft; samstags là các thứBảy trong lịch nhân vật.',
'ankommen':'Giữ kommt an/ist angekommen; mốc10giờ là giờ đến giả.',
'abfahren':'Giữ fährt ab/ist abgefahren; in zwei Minuten là hai phút nữa, không trong hai phút kéo dài.',
'aussteigen':'Giữ steigt aus/ist ausgestiegen; xuống khỏi phương tiện, khác einsteigen lên.',
'einsteigen':'Giữ steigt ein/ist eingestiegen; cửa sau là lời nhắc trong tình huống, không quy định mọi tuyến.',
'umsteigen':'Giữ steigt um/ist umgestiegen; đổi phương tiện, không nhầm đổi nhà.',
'mitkommen':'Giữ kommt mit/ist mitgekommen; mit cuối câu chính, ins Kino là đích.',
'mitbringen':'Giữ bringt mit/mitgebracht; mang theo bánh, không tự bỏ nghĩa mang đến cùng người.',
'anrufen':'Giữ ruft an/angerufen; dich Akkusativ, không thêm an như giới từ trước người được gọi.',
'fernsehen':'Giữ sieht fern/ferngesehen; có ge giữa nhưng không suy mọi động từ tách đều vậy.',
'aufräumen':'Giữ räumt auf/aufgeräumt; căn hộ là tân ngữ được dọn.',
'abholen':'Làm rõ đón người hoặc đến lấy đồ; không dịch đồ vật là đón trong mọi câu.',
'einladen':'Giữ lädt ein/eingeladen; euch Akkusativ, zu meiner Party Dativ.',
'ausfüllen':'Giữ füllt aus/ausgefüllt; Formular là mẫu đơn được điền.',
'aufmachen':'Giữ macht auf/aufgemacht; cửa sổ mở trong lời nhờ modal dùng nguyên mẫu liền.',
'zumachen':'Giữ macht zu/zugemacht; cửa hàng đóng19giờ là tình huống giả.',
'ausgehen':'Giữ geht aus/ist ausgegangen; chọn nghĩa đi chơi, đèn tắt là nghĩa liên quan khác.',
'anziehen':'Giữ zieht an/angezogen; eine Jacke mặc vào, chưa đồng nhất mọi nghĩa kéo/hút với nghĩa quần áo.',
'umziehen':'Giữ ist umgezogen ở nghĩa chuyển nhà, không gán cho sich umziehen thay đồ.',
'vorbereiten':'Thêm nhắc không ge- vào dạng đúng vorbereitet; mô tả deck cũng bỏ quy tắc tuyệt đối.',
'anprobieren':'Thêm nhắc không ge- vào anprobiert; giữ trọng âm tiền tố an, gốc probieren.',
'teilnehmen':'Giữ nimmt teil/teilgenommen; an einem Kurs đi với Dativ theo động từ.',
'aufwachen':'Giữ wacht auf/ist aufgewacht; tỉnh giấc khác đứng dậy ở aufstehen.',
'zuhören':'Giữ hört zu/zugehört và mir Dativ; chủ động lắng nghe khác hören nghe âm.',
'aussehen':'Giữ sieht aus/ausgesehen; trông mệt không khẳng định người đó thực sự mệt.',
'stattfinden':'Giữ findet statt/stattgefunden; buổi hòa nhạc diễn ra, không dùng có người làm tân ngữ.',
'absagen':'Giữ sagt ab/abgesagt; den Termin hủy cuộc hẹn, không tự cho nghĩa mọi lời từ chối dùng như nhau.',
}}
IPA={
'Kannst du mir helfen?':'/kanst duː miːɐ̯ ˈhɛlfn̩/',
'Ich kann nicht kommen.':'/ɪç kan nɪçt ˈkɔmən/',
'Können Sie das wiederholen?':'/ˈkœnən ziː das viːdɐˈhoːlən/',
'Ich muss arbeiten.':'/ɪç mʊs ˈaʁbaɪ̯tn̩/',
'Du musst nicht kommen.':'/duː mʊst nɪçt ˈkɔmən/',
'Ich will nach Berlin fahren.':'/ɪç vɪl naːx bɛʁˈliːn ˈfaːʁən/',
'Was soll ich tun?':'/vas zɔl ɪç tuːn/',
'Du sollst mehr schlafen.':'/duː zɔlst meːɐ̯ ˈʃlaːfn̩/',
'Darf ich Sie etwas fragen?':'/daʁf ɪç ziː ˈɛtvas ˈfʁaːɡn̩/',
'Hier darf man nicht parken.':'/hiːɐ̯ daʁf man nɪçt ˈpaʁkn̩/',
'Ich möchte einen Termin.':'/ɪç ˈmœçtə ˈaɪ̯nən tɛʁˈmiːn/',
'Möchten Sie etwas trinken?':'/ˈmœçtn̩ ziː ˈɛtvas ˈtʁɪŋkn̩/',
'Ich mag Pizza.':'/ɪç maːk ˈpɪtsa/',
'Ich konnte nicht kommen.':'/ɪç ˈkɔntə nɪçt ˈkɔmən/',
'Wir mussten warten.':'/viːɐ̯ ˈmʊstn̩ ˈvaʁtn̩/',
'Er wollte schlafen.':'/eːɐ̯ ˈvɔltə ˈʃlaːfn̩/',
'Als Kind durfte ich nicht fernsehen.':'/als kɪnt ˈdʊʁftə ɪç nɪçt ˈfɛʁnˌzeːən/',
'Ich muss das nicht machen.':'/ɪç mʊs das nɪçt ˈmaxn̩/',
}
CHANGES={
('de-verbs-50','werden'):{'back':'trở thành/trở nên · er wird · ist geworden (động từ chính; Prät.: wurde); “sẽ”: werden + nguyên mẫu'},
('de-verbs-50','fahren'):{'back':'đi bằng phương tiện, lái · er fährt · ist gefahren khi đi; hat gefahren khi lái một phương tiện làm tân ngữ (Prät.: fuhr)'},
('de-verbs-50','antworten'):{'example':'Bitte antworten Sie bis Freitag. (Xin hãy trả lời chậm nhất vào thứ Sáu.)'},
('de-verbs-50','wohnen'):{'example':'Wo wohnt deine Schwester? (Chị/em gái của bạn sống ở đâu?)'},
('de-verbs-50','kennen'):{'back':'quen/biết người, nơi hoặc vật · er kennt · hat gekannt (Prät.: kannte)'},
('de-verbs-50','gefallen'):{'back':'khiến ai thấy thích/hợp ý (người thích ở Dativ) · es gefällt · hat gefallen (Prät.: gefiel)'},
('de-modal-verbs','möchten'):{'back':'muốn (lịch sự; Konjunktiv II của mögen) · ich möchte, er möchte'},
('de-separable-verbs','abholen'):{'back':'đón người; đến lấy đồ · er holt ab · hat abgeholt'},
('de-separable-verbs','vorbereiten'):{'back':'chuẩn bị · er bereitet vor · hat vorbereitet (không thêm ge-)'},
('de-separable-verbs','anprobieren'):{'back':'mặc thử · er probiert an · hat anprobiert (không thêm ge-)'},
('de-modal-verbs','Ich muss das nicht machen.'):{'example':'Ich muss das nicht machen; Lan übernimmt die Aufgabe. (Tôi không phải làm việc đó; Lan đảm nhận việc này.) Khác phạm vi: Ich muss das nicht heute machen. (Tôi không cần làm việc đó hôm nay.)'},
}
for front,ipa in IPA.items():CHANGES.setdefault(('de-modal-verbs',front),{})['reading']=ipa
SOURCES={front:['https://www.duden.de/rechtschreibung/'+slug] for front,slug in {
'fahren':'fahren','fliegen':'fliegen','werden':'werden_Vollverb','mögen':'moegen','möchten':'moegen',
'vorbereiten':'vorbereiten','anprobieren':'anprobieren','abholen':'abholen',
'Können Sie das wiederholen?':'wiederholen_wiederholt','müssen':'muessen','können':'koennen','dürfen':'duerfen','wollen':'wollen_moechten_wuenschen','sollen':'sollen','helfen':'helfen',
}.items()}
SOURCES['sitzen']=['https://www.duden.de/sprachwissen/sprachratgeber/Perfektbildung-mit-haben-oder-sein']

def main():
    target=E/'action-card-review.json';assert not target.exists(),'Already applied'
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];rows=[];files=[];writes=[];deck_changes=[]
    sid=lambda d,f:'s_'+hashlib.sha1((d+'\0'+f.strip()).encode()).hexdigest()[:16]
    for deck,notes in NOTES.items():
        p=R/'decks'/(deck+'.yaml');text=p.read_text(encoding='utf-8');assert text==snapshot['decks/'+deck+'.yaml'];before=yaml.safe_load(text);after=copy.deepcopy(before)
        assert set(notes)=={c['front'] for c in after['cards']}
        if deck=='de-separable-verbs':
            after['description']='Động từ có tiền tố tách: ngôi er/sie/es, Partizip II (vị trí ge- hoặc trường hợp không thêm ge-) và câu mẫu với Satzklammer.'
            deck_changes.append(dict(deck=deck,field='description',before=before['description'],after=after['description']))
        for i,card in enumerate(after['cards']):
            old=copy.deepcopy(card);card.update(CHANGES.get((deck,card['front']),{}));identifier=sid(deck,card['front'])
            rows.append(dict(deck=deck,index=i,front=card['front'],id_before=identifier,id_after=identifier,before=old,after=copy.deepcopy(card),changed_fields=[k for k in card if card[k]!=old.get(k)],review_note=notes[card['front']],targeted_sources=SOURCES.get(card['front'],[]),review_scope='Manual grammar/meaning/example review;18 new broad IPA transcriptions are authored guidance,not acoustic verification'))
        writes.append((p,yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105)));files.append(dict(path='decks/'+deck+'.yaml',before_text=text,before_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    assert len(rows)==109
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for f in files:f['after_sha256']=hashlib.sha256((R/f['path']).read_bytes()).hexdigest()
    result=dict(status='manual-reviewed-with-targeted-corrections',cards_reviewed=109,changed_cards=sum(bool(r['changed_fields']) for r in rows),deck_changes=deck_changes,files=files,rows=rows,seeded=False,deployed=False,limits=['18 phrase IPA additions are broad reading guidance;not all possible stress/reduction/regional variants.','173 cards remain;Grad front and ten bank stem proposals unapplied.','Stage prerequisites,checkpoint coverage and month mapping still incomplete.'])
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(reviewed=len(rows),changed=result['changed_cards'],fields=sum(len(r['changed_fields']) for r in rows),deck_metadata_changes=len(deck_changes))))
if __name__=='__main__':main()
