"""One-shot manual review of104 food/shopping/travel cards;retain original IDs."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
NOTES={
'de-food':{
'das Brot':'Brote là các ổ/loại bánh mì;ví dụ ein Brot chỉ một ổ,không đánh đồng mọi Brot với bánh mì Việt Nam.',
'das Brötchen':'Bánh mì nhỏ,Brötchen không đổi ở số nhiều;zwei đi với số nhiều.',
'die Butter':'Giữ giống cái và không số nhiều trong nghĩa thực phẩm;không coi biến thể giống theo vùng là mục tiêu ở đây.',
'der Käse':'Käse có số nhiều khi nói các loại/miếng;mit Käse không buộc chia số nhiều theo lượng phô mai.',
'die Wurst':'Würste có umlaut;giò chỉ tương đương gần theo món,không khẳng định công thức giống nhau.',
'das Ei':'Eier là số nhiều;ein Ei sau essen là Akkusativ trung.',
'die Milch':'Giữ không số nhiều trong nghĩa sữa ở ví dụ;im Kaffee là vị trí của sữa trong đồ uống.',
'das Wasser':'Bổ sung Wässer thông dụng hơn ở nghĩa các loại nước;Wasser cũ vẫn là số nhiều có nguồn,không đánh dấu sai tuyệt đối.',
'der Kaffee':'Giữ trọng âm đầu theo nguồn;nguồn còn có kaˈfeː,không sửa theo một vùng duy nhất.Hai tách không bắt Kaffee thành số nhiều.',
'der Tee':'Tees là các loại trà;gern nói sở thích,không phải quy tắc mọi người uống trà vào mùa đông.',
'der Saft':'Säfte có umlaut;Apfelsaft minh họa từ ghép nước ép táo.',
'das Bier':'Biere có thể nói các loại bia;Ein Bier là gọi một phần đồ uống.',
'der Wein':'Weine là số nhiều;ein Glas Wein dùng đơn vị chứa.',
'der Reis':'Giữ nghĩa cơm/gạo theo ngữ cảnh,không số nhiều trong nghĩa thực phẩm;không nhầm Reis với Reise.',
'die Nudel':'Một sợi mì;Nudeln số nhiều trong ví dụ món ăn.',
'die Kartoffel':'Kartoffeln là số nhiều;zum Fleisch là món khoai ăn kèm thịt.',
'das Fleisch':'Giữ không số nhiều ở nghĩa chất/thực phẩm;viel chứ không viele trong ví dụ.',
'der Fisch':'Fische là số nhiều;ví dụ Freitags là lịch của gia đình giả,không quy mọi người ăn cá thứ Sáu.',
'das Gemüse':'Nghĩa rau củ tập hợp;nhãn không số nhiều thông dụng phù hợp ngữ cảnh,không cấm mọi cách dùng chuyên biệt.',
'das Obst':'Trái cây tập hợp không số nhiều trong nghĩa học;zum Nachtisch nêu món tráng miệng.',
'der Apfel':'Äpfel có umlaut;ví dụ là diễn đạt đời thường về ăn táo,không phải chỉ dẫn điều trị.',
'die Banane':'Bananen;mitnehmen tách thành nehme … mit.',
'die Tomate':'Tomaten;Salat hat … diễn tả thành phần món ăn,không cần sửa sang chỉ một cấu trúc mới.',
'die Zwiebel':'Zwiebeln;Schneide là mệnh lệnh du của schneiden.',
'der Salat':'Giữ hai nghĩa rau xà lách/món salad;ví dụ einen Salat chọn nghĩa món ăn.',
'die Suppe':'Suppen;noch heiß là vẫn nóng,không phải mới nấu xong bắt buộc.',
'der Kuchen':'Số nhiều Kuchen không đổi;ein Stück dùng lượng miếng bánh.',
'die Schokolade':'Làm rõ von meiner Oma là nguồn nhận từ bà trong tình huống này,không nhất thiết sở hữu của bà.',
'der Zucker':'Giữ không số nhiều theo nghĩa đường dùng pha đồ uống;Ohne Zucker là cụm gọi món lược câu.',
'das Salz':'Giới hạn không số nhiều ở muối ăn,không phủ định số nhiều Salze trong nghĩa hóa học.',
'das Frühstück':'Frühstücke;khung7–10 là ví dụ phục vụ bữa sáng,không lịch chung mọi khách sạn.',
'das Mittagessen':'Số nhiều Mittagessen không đổi;Kantine là căng-tin,giá rẻ chỉ tình huống giả.',
'das Abendessen':'machen das Abendessen diễn tả chuẩn bị/nấu bữa tối,không tự đổi thành đã ăn.',
'das Restaurant':'Restaurants;ins Restaurant là đích đến,giữ biến thể phát âm mũi.',
'die Speisekarte':'Speisekarten;Können wir … haben là lời nhờ xem thực đơn.',
'die Rechnung':'Rechnungen;giữ công thức thanh toán ngắn,không nhầm với bài toán trong ngữ cảnh khác.',
'das Glas':'Gläser có umlaut;zwei Gläser Wasser là đơn vị chứa và danh từ chất.',
'die Tasse':'Tassen;wäre là cách nói mong muốn nhẹ/lịch sự,không phải điều kiện sai.',
'die Flasche':'Flaschen;nehmen là chọn/gọi một chai trong tình huống nhà hàng.',
'lecker':'Tính từ vị ngữ với schmecken không đuôi cách;không trùng front ngon ở deck khác theo snapshot.',
'Guten Appetit!':'Lời chúc bữa ăn,giữ cả dấu chấm than và front để bảo toàn ID.',
'Ich hätte gern …':'Mẫu gọi món/mua hàng lịch sự,hätte KonjunktivII;giữ dấu ba chấm front,ví dụ điền đồ uống.',
},
'de-shopping-clothes':{
'das Geschäft':'Geschäfte;giờ20 là ví dụ địa phương giả,không lịch mở cửa mọi cửa hàng.',
'der Markt':'Märkte;auf den Markt là đích đi tới chợ.',
'der Preis':'Preise;zu hoch là cao quá theo người nói.',
'das Angebot':'Angebote;im Angebot ở ví dụ là khuyến mãi,không mọi Angebot đều giảm giá.',
'die Kasse':'Kassen;an der Kasse là nơi thanh toán,Dativ.',
'das Geld':'Giữ không số nhiều thông dụng,không cấm Gelder ở các nghĩa chuyên biệt.',
'der Euro':'Euro trong số tiền zwölf Euro;không đổi sang Euros bắt buộc.Dịch rõ50cent trong giá12,50.',
'die Tüte':'Tüten;giấy/nhựa là vật liệu minh họa,không định nghĩa bao trùm mọi loại túi.',
'die Kreditkarte':'Kreditkarten;mit đi với Dativ,ví dụ không suy mọi cửa hàng chấp nhận mọi thẻ.',
'das Kleid':'Kleider;nghĩa váy liền khác Rock chân váy,steht dir gut nói hợp với người mặc.',
'die Hose':'Hosen;mir zu lang là dài quá đối với người nói,một Hose không buộc số nhiều như tiếng Anh trousers.',
'das Hemd':'Hemden;ein weißes Hemd đúng đuôi Akkusativ trung.',
'das T-Shirt':'T-Shirts;giữ nguyên IPA dài và từ ghép thay vì ép theo phát âm tiếng Anh.',
'der Pullover':'Làm rõ kiểu áo chui đầu thường dệt kim,không ép mọi áo phải làm từ len tự nhiên.',
'die Jacke':'Jacken;an der Tür là vị trí treo áo.',
'der Mantel':'Mäntel;giữ nghĩa áo măng tô,một loại áo khoác chứ không trùng mọi nghĩa Jacke.',
'der Rock':'Bỏ giới hạn ngắn sai:chân váy có thể dài hoặc ngắn,số nhiều Röcke.',
'der Schuh':'Schuhe;neue Schuhe là số nhiều Akkusativ không mạo từ.',
'die Socke':'Socken;zweite Socke là chiếc còn lại của đôi trong tình huống này.',
'die Mütze':'Mützen;nhãn ví dụ mũ len là một loại phù hợp mùa đông,không phải mọi Mütze đều len.',
'die Tasche':'Taschen;chọn nghĩa túi/cặp ở ví dụ,không buộc liệt kê mọi nghĩa túi áo.',
'die Brille':'Brillen;tiếng Đức một bộ kính là số ít Brille,không theo số nhiều tiếng Anh glasses.',
'die Größe':'Größen;Größe M là cỡ quần áo ở ví dụ,chữM không phải đơn vị mét.',
'die Farbe':'Farben;welche Farbe là chủ ngữ với gefällt,dir là Dativ.',
'rot':'rote Kleid có đuôi tính từ sau das;không đổi lemma rot theo biến thể trong ví dụ.',
'blau':'Màu xanh dương,không gộp xanh lá trong tiếng Việt.',
'grün':'grüne Jacke có đuôi phù hợp giống cái;giữ ü trong từ và IPA.',
'schwarz':'schwarze Schuhe số nhiều;không áp quy tắc đọc ch vào nhómsch.',
'weiß':'weiße không có trong ví dụ nhưng weiß vị ngữ không đuôi;giữ ß,không viết weiss vì chuẩn mục tiêu Đức.',
'teuer':'teuer là đắt;mir zu teuer là đánh giá chủ quan của người mua.',
'billig':'Rẻ trong tình huống giá áo,không buộc nghĩa chất lượng kém trong mọi câu.',
'Was kostet das?':'Công thức hỏi giá;chủ ngữ das đi với kostet số ít.',
},
'de-travel-hotel':{
'die Reise':'Reisen;chuyến tới Wien8giờ là giả định minh họa,không thời lượng tuyến thật.',
'die Ferien':'Mở rộng kỳ nghỉ ngoài trường học;vẫn chỉ có số nhiều theo Duden.',
'der Koffer':'Koffer không đổi số nhiều;zu schwer quá nặng,không nêu giới hạn hành lý hãng bay.',
'das Gepäck':'Danh từ tập hợp không số nhiều;viel Gepäck không nhiều hành lý bằng viele.',
'der Reisepass':'Reisepässe có umlaut;Ihren Akkusativ lời nhắc,không phải yêu cầu nhập cảnh cụ thể.',
'der Ausweis':'Ausweise;giấy tờ tùy thân là nghĩa đang học,không giới hạn mọi thẻ định danh vào một quốc gia.',
'das Visum':'Visa số nhiều đúng,giữ;đổi ví dụ sang visa nhân vật còn hiệu lực,không phát biểu điều kiện nhập cảnh Đức khi thiếu quốc tịch.',
'das Ticket':'Tickets;máy bay/sự kiện là ví dụ nghĩa không giới hạn toàn bộ,không tạo thẻ mới trùng Fahrkarte.',
'die Reservierung':'Reservierungen;auf den Namen Nguyen là đặt dưới tên,không nhầm für chỉ số đêm.',
'das Flugzeug':'Flugzeuge;landet là hạ cánh khácstartet,mốc14giờ giả.',
'der Flughafen':'Flughäfen;weit vom Zentrum là cách nói xa trung tâm,không bắt buộc phải thêm entfernt.',
'der Flug':'Flüge;ausgebucht hết chỗ,khác hủy chuyến.',
'die Verspätung':'Verspätungen;hat20MinutenVerspätung là trễ20phút trong tình huống giả.',
'die Abfahrt':'Abfahrten;9.15Uhr là giờ khởi hành,không9,15giờ dạng thập phân.',
'die Ankunft':'Ankünfte;unsere Ankunft là giờ đến nơi,có chủ thể chúng tôi trong bản dịch.',
'das Hotel':'Hotels;am Strand là vị trí ven biển,không phải đi tới bãi biển.',
'das Einzelzimmer':'Einzelzimmer;für drei Nächte là thời gian lưu trú,không tự coi mọi phòng đơn cùng số giường.',
'das Doppelzimmer':'Doppelzimmer;frei là còn phòng trống trong tình huống hỏi đặt phòng.',
'die Übernachtung':'Giữ trọng âm nacht theo Duden;giá80euro giả không phải báo giá dịch vụ thật.',
'die Rezeption':'Rezeptionen;an der Rezeption là nơi hỏi lễ tân,chọn đúng nghĩa khách sạn.',
'die Jugendherberge':'Jugendherbergen;giữ ý nhà nghỉ thanh niên,không suy điều kiện tuổi/thành viên chưa nêu.',
'der Strand':'Strände;am Strand khácim Meer,chọn nằm trên bãi biển.',
'das Meer':'Meere;am Meer wohnen là ở ven biển,khác sống dưới biển.',
'der Berg':'Berge;auf den Berg là đích đi bộ lên núi,khácwandernaufdemBerg.',
'der See':'Seen;giống đực nghĩa hồ,khácdieSee nghĩa biển,tránh đổi theo chữSeegiốngnhau.',
'die Sehenswürdigkeit':'Sehenswürdigkeiten;größte trong ví dụ là quy mô chứ không tự thêm nổi tiếng nhất.',
'der Reiseführer':'Reiseführer;chọn nghĩa sách bởiim Reiseführersteht…,từ còn nghĩa người hướng dẫn,không tạo front trùng.',
'der Tourist':'Touristen;giữ giống đực và số nhiều,yếu ở cách khác sẽ cần bài chuẩn bị khi dùng.',
'das WLAN':'Sửa khẳng định không số nhiều thànhWLANs;giữIPA dài có nguồn,nêu nghĩa mạng không dây trong tình huống khách sạn.',
'die Karte':'Karten;ví dụ bản đồ chọn một trong các nghĩa đã liệt kê,không tạo thẻ Speisekarte thứhai.',
}}
CHANGES={
('de-food','das Wasser'):{'back':'nước · thường dùng như danh từ chất; Pl. chỉ các loại nước: die Wässer, cũng có die Wasser'},
('de-food','die Schokolade'):{'example':'Meine Oma hat mir Schokolade geschenkt. (Bà tôi đã tặng tôi sô cô la.)'},
('de-food','das Salz'):{'back':'muối ăn · nghĩa này không dùng số nhiều; muối trong hóa học: Pl. die Salze'},
('de-shopping-clothes','der Euro'):{'example':'Das macht zwölf Euro fünfzig. (Tổng cộng mười hai euro năm mươi cent: 12,50 €.)'},
('de-shopping-clothes','der Pullover'):{'back':'áo chui đầu, thường bằng vải dệt kim (áo len) · Pl.: die Pullover','example':'Nimm einen Pullover mit, es wird kalt. (Mang theo một chiếc áo chui đầu ấm đi, trời sẽ lạnh.)'},
('de-shopping-clothes','der Rock'):{'back':'chân váy (có thể dài hoặc ngắn) · Pl.: die Röcke'},
('de-travel-hotel','die Ferien'):{'back':'kỳ nghỉ (thường là nghỉ học; cũng dùng cho kỳ nghỉ nói chung) · chỉ có số nhiều'},
('de-travel-hotel','das Visum'):{'example':'Mein Visum ist noch gültig. (Thị thực của tôi vẫn còn hiệu lực.)'},
('de-travel-hotel','das WLAN'):{'back':'mạng không dây (Wi-Fi) · Pl.: die WLANs'},
}
SOURCES={front:['https://www.duden.de/rechtschreibung/'+slug] for front,slug in {
'die Butter':'Butter','das Wasser':'Wasser','der Kaffee':'Kaffee','das Salz':'Salz',
'der Pullover':'Pullover','der Rock':'Rock_Kleidungsstueck','die Ferien':'Ferien',
'das Visum':'Visum','die Übernachtung':'Uebernachtung','das WLAN':'WLAN'}.items()}

def main():
    target=E/'daily-card-review.json';assert not target.exists(),'Already applied'
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];rows=[];files=[];writes=[]
    sid=lambda d,f:'s_'+hashlib.sha1((d+'\0'+f.strip()).encode()).hexdigest()[:16]
    for deck,notes in NOTES.items():
        p=R/'decks'/(deck+'.yaml');text=p.read_text(encoding='utf-8');assert text==snapshot['decks/'+deck+'.yaml']
        before=yaml.safe_load(text);after=copy.deepcopy(before);assert set(notes)=={c['front'] for c in after['cards']}
        for i,card in enumerate(after['cards']):
            old=copy.deepcopy(card);card.update(CHANGES.get((deck,card['front']),{}));identifier=sid(deck,card['front'])
            rows.append(dict(deck=deck,index=i,front=card['front'],id_before=identifier,id_after=identifier,before=old,after=copy.deepcopy(card),changed_fields=[k for k in card if card[k]!=old.get(k)],review_note=notes[card['front']],targeted_sources=SOURCES.get(card['front'],[]),review_scope='Manual meaning/morphology/example/IPA review with targeted dictionary checks;not independent acoustic verification'))
        writes.append((p,yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105)))
        files.append(dict(path='decks/'+deck+'.yaml',before_text=text,before_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    assert len(rows)==104 and sum(bool(r['changed_fields']) for r in rows)==9
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for f in files:f['after_sha256']=hashlib.sha256((R/f['path']).read_bytes()).hexdigest()
    result=dict(status='manual-reviewed-with-targeted-source-corrections',cards_reviewed=len(rows),changed_cards=9,files=files,rows=rows,seeded=False,deployed=False,limits=['No independent acoustic verification of every phone or regional variant.','403 cards and stage coverage/checkpoints/month work remain;ten bank stem proposals unapplied.'])
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Reviewed104 cards;changed9 cards/10fields;allfronts preserved.')
if __name__=='__main__':main()
