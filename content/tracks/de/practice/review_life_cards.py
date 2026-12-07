"""One-shot review of121 weather/health/hobbies/work cards;front correction remains pending."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
NOTES={
'de-weather-seasons':{
'das Wetter':'Nghĩa thời tiết ở đây dùng số ít;không suy mọi nghĩa chuyên ngành của từ đều không số nhiều.',
'die Sonne':'Sonnen là số nhiều khi nói các mặt trời/ngôi sao;ví dụ mặt trời của một ngày chỉ dùng số ít.',
'der Regen':'Mưa như danh từ chất;bei Regen dùng trong tình huống ở nhà,không hỏi dự báo thật.',
'der Schnee':'Tuyết không số nhiều ở nghĩa học;thángGiêng có tuyết là tình huống giả theo vùng,không suy mọi nước đều có tuyết.',
'der Wind':'Winde số nhiều;ein starker Wind đúng đuôi tính từ chủ ngữ.',
'die Wolke':'Wolken;am Himmel là vị trí mây.',
'das Gewitter':'Gewitter không đổi số nhiều;giông buổi tối là ví dụ giả,không nguồn dự báo.',
'der Nebel':'Nebel có cách dùng số nhiều nhưng không thông dụng trong nghĩa hiện tượng;giữ nhãn đã có giới hạn.',
'die Temperatur':'Temperaturen;bei25Grad là số đo giả,không nhiệt độ hiện tại.',
'das Grad':'Lỗi giống ở front và nhãn số nhiều:nguồn ghi der Grad/Grade nhưng sau số đo dùng Grad;chưa sửa vì đổi front làm đổi ID,có đề xuất riêng.',
'der Frühling':'Frühlinge;hoa nở là bối cảnh minh họa mùa xuân,không định nghĩa tháng toàn cầu.',
'der Sommer':'Sommer không đổi số nhiều;ans Meer là đích tới biển,khácamMeer.',
'der Herbst':'Herbste;fallen die Blätter là lá rụng,không nói mọi cây đều rụng lá.',
'der Winter':'Winter không đổi số nhiều;ví dụ mô tả mùa đông ở Đức không tự gán nhiệt độ cố định hoặc tháng theo ViệtNam.',
'die Jahreszeit':'Jahreszeiten;am liebsten là mức thích nhất,khácgern chỉ sở thích.',
'der Regenschirm':'Regenschirme;Nimm … mit là mệnh lệnh động từ tách mitnehmen.',
'der Wetterbericht':'Wetterberichte;Laut Wetterbericht là thông tin nguồn bên trong tình huống giả.',
'es regnet':'Cụm mưa có chủ ngữ giả es;khácdanh từRegen về mục tiêu sử dụng,câuHamburg là ví dụ địa phương.',
'es schneit':'Cụm tuyết rơi cóes;ví dụ ở vùng núi không ràng buộc mọi mùa đông mọi nơi.',
'die Sonne scheint':'Câu hoàn chỉnh nói trời nắng,khác học nghĩa danh từSonne riêng.',
'warm':'Ấm trong ngữ cảnh thời tiết;thángNăm là ví dụ địa phương không thang nhiệt độ bắt buộc.',
'kalt':'Lạnh trong ngữ cảnh bên ngoài;vị ngữ không đuôi tính từ.',
'heiß':'Nóng trong bối cảnh thángBảy;không suy tất cả vùng thángBảy nóng.',
'kühl':'Mát/se lạnh;wird là chuyển trạng thái trời trở mát.',
'sonnig':'Có nắng;wird sonnig là dự báo giả cho ngàymai.',
'windig':'Có gió;oft là thường chứ không mọi bờ biển mọi ngày.',
'bewölkt':'Nhiều mây;giữö trongtừvàIPA,khácWolke danh từ.',
'nass':'Ướt;Schuhe số nhiều dùngsind,nass vịngữ không đuôi.',
'trocken':'Khô;Wäsche là đồ giặt nghĩa tập hợp dù bản dịch quần áo có thể hiểu số nhiều.',
},
'de-health-body':{
'der Körper':'Körper không đổi số nhiều;ví dụ thể thao là câu đời thường,không chỉ định chế độ điều trị.',
'der Kopf':'Köpfe;Mein Kopf tut weh số ít,không tun.',
'das Gesicht':'Gesichter là số nhiều khuôn mặt;không nhầmGesichte ở nghĩa thị kiến khác.',
'das Auge':'Augen;Meine Augen sind müde là mỏi mắt,có thể dịchmỏi thaybuồnngủ.',
'das Ohr':'Ohren;im Ohr là vị trí đau,không phải chẩn đoán bệnh.',
'die Nase':'Nasen;läuft là chảy nước mũi trong thành ngữ,không mũi chạy bộ.',
'der Mund':'Münder;machen … auf là mệnh lệnhSie há miệng,không đổi theo số nhiều tiếngViệt.',
'der Zahn':'Zähne;mir Dativ với bộ phận cơ thể là mẫu tự chăm sóc,không chấm theo lời khuyên cá nhân.',
'der Hals':'Hälse;chọn nghĩa cổhọng trong câuđau,có thể chỉcổ ở tìnhhuốngkhác.',
'der Rücken':'Rücken không đổi số nhiều;Rückenschmerzen là từghép liênquan,vẫn giữfront danh từbộphận.',
'der Bauch':'Bäuche;meinBauch chủngữ sốít,tutweh.',
'der Arm':'Arme;hat sichdenArmgebrochen là cấu trúc phản thân với bộphận cơthể,giữ nghĩa gãy tay.',
'die Hand':'Hände;Waschdir … dieHände có chủthểdu và tânngữsốnhiều.',
'der Finger':'Sửa bản dịch cắt vào ngón tay để không hiểu đứt rời;giữ nguyên câu Đức và Perfekt.',
'das Bein':'Beine;dieBeine sốnhiều đi vớitunweh,mirlàDativ.',
'der Fuß':'Füße;zuFuß là cụm đi bộ,không tự xemgiới từzu như đích tới bànchân.',
'das Herz':'Herzen;schlägt là dạng ngôi3củaschlagen,không cần chẩn đoán nhịp trong ví dụ.',
'der Arzt':'Ärzte;số nhiều cóumlaut,giữâmcuốitst trongArzt theo cách chép hiệncó.',
'die Ärztin':'Ärztinnen;Tabletten ở ví dụ là thuốc nhânvật được cho,không liều dùng cho người học.',
'die Krankheit':'DịchGrippe là cúm để phânbiệt vớiErkältung cảm lạnh;không đưa chẩnđoán hoặc tưvấnđiềutrị.',
'das Fieber':'Bỏ khẳngđịnh tuyệtđối không sốnhiều:thường không dùng,nhưng Duden ghi số nhiều hiếmFieber.',
'die Erkältung':'Erkältungen;nghĩa cảm lạnh khácGrippe,starke chỉ mức mô tả của nhânvật.',
'der Husten':'Dùngho/tình trạngho vớiHustenhaben,không ép thành đơnvị đếm mộtcơn nhưHustenanfall.',
'der Schmerz':'Schmerzen;HabenSieSchmerzen là hỏi triệu chứng,không xácđịnh nguyênnhân.',
'das Medikament':'Medikamente;ví dụ mệnhlệnh giả để học từ,không áp liều ba lần cho thuốc bất kỳ ngoài tình huống.',
'die Tablette':'Tabletten;hai viên/ngày là lời kể của nhânvật giả,không lời khuyên dùngthuốc cho người học.',
'das Rezept':'Rezepte;ví dụ chọn đơnthuốc,khác côngthức nấuăn;thuốc không tên trong câu giả không phải quyđịnh kêđơn.',
'die Praxis':'Praxen;chọnnghĩaphòngkhám,chứkhôngthực hành;thứTư đóng là tìnhhuốnggiả.',
'krank':'Ốm/bệnh;seitgestern nói trạngthái kéo dài đến hiện tại.',
'gesund':'Khỏe mạnh ởngười/tốtchosứckhỏe ởđồăn;không gộp với danh từGesundheit.',
'müde':'Mệt/buồnngủ;nghĩa cụ thể dựa bối cảnh,hômnayrấtmệt dịch phùhợp.',
},
'de-hobbies':{
'die Freizeit':'Nghĩa thời gianrảnh không sốnhiều;khácFreizeiten ở nghĩa các đợttrạigiảitrí.',
'das Hobby':'Hobbys đúngsốnhiều tiếngĐức,khôngHobbies;Fotografieren là danh từhóa viết hoa.',
'der Sport':'Nghĩa thểthao tập hợp;dreimalproWoche đếm sốlầntập không đếmSport.',
'das Spiel':'Spiele;trongvídụ chọn trậnđấu chứkhông bắt buộc mọiSpiel là trận.',
'die Musik':'Nghĩa âmnhạc ởvídụ dùngsốít,khôngáp mọinghĩachuyênbiệt;imZug là nơi nghe.',
'das Konzert':'Konzerte;insKonzert là cấu trúc đúng đi nghenhạc,không bắtđổizu.',
'der Film':'Filme;war là Präteritum sein,spannend làhấpdẫn/gaycấn.',
'die Serie':'Serien;chọnnghĩa phimnhiềutập,khôngđồngnhấtmọiSerien với loạt sảnphẩm.',
'das Foto':'Fotos;vomUrlaub giữ nguồn/bối cảnh ảnh kỳnghỉ,chưa cần đổi frontPhototheobiếnthể.',
'die Party':'Partys làsốnhiều tiếngĐức;waren đi vớivieleLeute.',
'der Ausflug':'Làm rõ chuyếnđichơi/ngắpngày thườngtrongngày,không buộc mọiAusflug kết thúc cùngngày.',
'der Spaziergang':'Spaziergänge;macheneinenSpaziergang là cụmđidạo khác lernenđộngtừspazierengehen.',
'das Schwimmbad':'Schwimmbäder;voll ởđây đôngngười theo ngữcảnh,không chỉbể đầynước.',
'der Verein':'Vereine;câulạcbộ/hộivớivídụbóngđá,khôngtựáp quychếhộiviên.',
'das Fitnessstudio':'Fitnessstudios;giữ cáchchépIPA hiệncó,chưa có bảnIPA đầyđủ từ nguồn để loại biếnthể.',
'die Wanderung':'Wanderungen;bốntiếng là thời lượng chuyến giả,khôngđịnhnghĩamọiđibộđườngdài.',
'die Gitarre':'Gitarren;seitJahren vớiPräsens nói hoạtđộng kéodàiđếnnay.',
'das Klavier':'Klaviere;Klavierlernen cóthểlượcbỏspielen,mẫucũkhôngsai.',
'schwimmen':'Giữ cảsein/haben,thêm điều kiệnsein khi chỉđíchchuyểnchỗ,khôngđặtquytắcmọibơiđềucùngtrợđộngtừ.',
'tanzen':'tanzt/getanzt;giữhaben cho hoạtđộngnhảy,khôngsuy mọibiếnthểditớibằngnhảyđềuhaben.',
'singen':'singt/gesungen;ineinemChor là trongdànhợpxướng,không nói hát riêngcánhân.',
'wandern':'wandert/istgewandert;indenAlpen chỉnơidiễnrađibộ,Dativ sốnhiều.',
'Rad fahren':'fährtRad/istRadgefahren;Rad danh từviếthoa,dùngcùngnguyênmẫufahren.',
'spazieren gehen':'gehtspazieren/istspazierengegangen;hai từnguyênmẫukhôngghépthànhtừmới.',
'gern':'Bỏquytắc luôn sauđộngtừ:vịtríphụthuộcmẫucâu;gern làtrạngtừ,khôngtựchianhưđộngtừthích.',
'lieber':'So sánhthíchhơn trongcấutrúcTeealsKaffee,khôngghépnhầmLieberlờichào.',
'am liebsten':'Mức thíchnhất củagern;giữviếtthường trongcụm saufirstword.',
},
'de-work-school':{
'die Arbeit':'Arbeiten cóthểchỉcáctácvụ/tácphẩm;vídụcôngviệc nhưtậphợpởsốít.',
'der Beruf':'Berufe;vônBeruf hỏinghề,danh từnghềthườngkhôngmạotừ sausein ởmẫuđơngiản.',
'die Firma':'Firmen;beieinerFirma là nơilàmviệc,Dativ.',
'das Büro':'Büros;imdrittenStock lànhãntầngtheocáchĐức,chưatựquyđổicáchđếmtầngViệt.',
'der Chef':'Chefs;sếpnam không phải đầubếpchỉvìcùngtừChef tiếngAnh.',
'die Chefin':'Chefinnen;sếpnữ,hateineBesprechung là cócuộchọp.',
'der Kollege':'Kollegen;giốngđựcbiếncáchyếu,sốnhiềutrongvídụđúng.',
'die Kollegin':'Kolleginnen;hilftmirDativ,vớidemBericht sau mit.',
'der Termin':'Termine;beimArzt làcuộchẹnkhámtrongtìnhhuốnggiả,khôngđặtphòng.',
'die Besprechung':'Besprechungen; beginnt um zehn chỉ giờ bắt đầu cuộc họp giả.',
'das Gehalt':'Gehälter nghĩa lương,chọngiốngtrung;khácderGehalt hàmlượngởnghĩakhác.',
'der Vertrag':'Verträge;denVertragAkkusativ,mệnhlệnhlịchsựSie.',
'der Urlaub':'Urlaube;kỳnghỉphép ởnghĩacôngviệc,khácchỉnghỉhọcFerien.',
'die Pause':'Pausen;inderPause làthờigiannghỉ,khôngmộtmốcgiờcụthể.',
'die Überstunde':'Überstunden là các giờ làm thêm; ví dụ không phát biểu quy định trả lương.',
'die Bewerbung':'Bewerbungen;chọnđơn/hồsơứngtuyểnởnghĩaxinviệc,mẫualsTechniker làvịtrí.',
'der Lebenslauf':'Làm rõCV/tómtắthọcvấnkinhnghiệmtrongngữcảnhxinviệc,khôngbuộclàbiểumẫusơyếucóchứngthựcViệtNam.',
'der Ingenieur':'Ingenieure;nghềkhôngmạotừsausein;giữâmPhápø theoIPAhiệncó.',
'die Datenbank':'Datenbanken;khácBankngânhàng,Datenbộphậntừghépchọnnghĩadữliệu.',
'der Lehrer':'Lehrerkhôngđổisốnhiều;erklärtsehrgut mô tảcáchgiảng.',
'die Lehrerin':'Lehrerinnen;gibtuns Dativ,Hausaufgaben sốnhiều.',
'der Student':'Studenten;nghĩasinhviênđạihọckháctừchunghọcsinh,cóbiếncáchyếu.',
'die Universität':'Universitäten;imZentrumlàvịtrí,Dativ.',
'die Schule':'LàmrõbảndịchDieSchulebeginntumbacht làbuổihọcbắtđầuchứkhôngtòanhàbắtđầu.',
'der Kurs':'Kurse;einenDeutschkursAkkusativ,besuchennóiđihọcởnghĩanày.',
'der Unterricht':'GiữtrọngâmUntertheonguồn;fälltauslàbuổihọcbịhủy,khôngrơirakhỏiphòng.',
'die Prüfung':'Prüfungen;nächstenMonatkhônggiớitừ,thờigiangiả.',
'die Hausaufgabe':'Hausaufgaben;hast…gemacht làPerfekt,giữkhôngsửaIDđểkhớpvídụsốnhiều.',
'das Heft':'Hefte;insHeftlàđíchghivàovở,Akkusativ.',
'das Buch':'Bücher;leichtzulesenlàdễđọc,khôngđánhgiámọiquyểnsách.',
'das Wörterbuch':'Wörterbücher;Wörter làcáctừriênglẻtrongtừđiển,khôngđổithànhWorte.',
'die Frage':'Fragen; eine Frage sau haben là Akkusativ.',
'die Antwort':'Antworten;istrichtiglàmô tảđápántrongtìnhhuốnggiả.',
'der Fehler':'Fehlerkhôngđổisốnhiều;dreiFehlerlàđếmba lỗitrongđoạnvăngiả.',
}}
CHANGES={
('de-health-body','der Finger'):{'example':'Ich habe mir in den Finger geschnitten. (Tôi bị cắt vào ngón tay.)'},
('de-health-body','die Krankheit'):{'example':'Eine Grippe ist eine Krankheit. (Cúm là một căn bệnh.)'},
('de-health-body','das Fieber'):{'back':'sốt · thường không dùng số nhiều; số nhiều hiếm: die Fieber'},
('de-health-body','der Husten'):{'back':'ho, tình trạng ho · không có số nhiều'},
('de-hobbies','der Ausflug'):{'back':'chuyến đi chơi ngắn (thường trong ngày) · Pl.: die Ausflüge'},
('de-hobbies','schwimmen'):{'back':'bơi · er schwimmt · ist/hat geschwommen; có đích chuyển chỗ: ist geschwommen'},
('de-hobbies','gern'):{'back':'thích/sẵn lòng làm gì (trạng từ; vị trí tùy cấu trúc câu)'},
('de-work-school','der Lebenslauf'):{'back':'CV, bản tóm tắt học vấn và kinh nghiệm (khi xin việc) · Pl.: die Lebensläufe','example':'Schicken Sie uns bitte Ihren Lebenslauf. (Xin gửi cho chúng tôi CV của ông/bà.)'},
('de-work-school','die Schule'):{'example':'Die Schule beginnt um acht Uhr. (Buổi học bắt đầu lúc tám giờ.)'},
}
SOURCES={front:['https://www.duden.de/rechtschreibung/'+slug] for front,slug in {
'das Grad':'Grad','gern':'gern','der Ausflug':'Ausflug','schwimmen':'schwimmen','das Fieber':'Fieber','der Husten':'Husten','der Lebenslauf':'Lebenslauf','die Krankheit':'Grippe','das Fitnessstudio':'Fitnessstudio','der Unterricht':'Unterricht'}.items()}
SOURCES['schwimmen'].append('https://grammis.ids-mannheim.de/fragen/86')

def main():
    target=E/'life-card-review.json';assert not target.exists(),'Already applied'
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];rows=[];files=[];writes=[]
    sid=lambda d,f:'s_'+hashlib.sha1((d+'\0'+f.strip()).encode()).hexdigest()[:16]
    for deck,notes in NOTES.items():
        p=R/'decks'/(deck+'.yaml');text=p.read_text(encoding='utf-8');assert text==snapshot['decks/'+deck+'.yaml'];before=yaml.safe_load(text);after=copy.deepcopy(before)
        assert set(notes)=={c['front'] for c in after['cards']}
        for i,card in enumerate(after['cards']):
            old=copy.deepcopy(card);card.update(CHANGES.get((deck,card['front']),{}));identifier=sid(deck,card['front'])
            rows.append(dict(deck=deck,index=i,front=card['front'],id_before=identifier,id_after=identifier,before=old,after=copy.deepcopy(card),changed_fields=[k for k in card if card[k]!=old.get(k)],review_note=notes[card['front']],targeted_sources=SOURCES.get(card['front'],[]),review_scope='Manual lexical/grammar/example review with targeted sources;not medical advice or independent acoustic verification'))
        writes.append((p,yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105)));files.append(dict(path='decks/'+deck+'.yaml',before_text=text,before_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    assert len(rows)==121 and sum(bool(r['changed_fields']) for r in rows)==9
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for f in files:f['after_sha256']=hashlib.sha256((R/f['path']).read_bytes()).hexdigest()
    target.write_text(json.dumps(dict(status='manual-reviewed-partial-one-front-error-pending',cards_reviewed=121,changed_cards=9,files=files,rows=rows,seeded=False,deployed=False,limits=['Grad front/gender correction unapplied pending approval;reviewed is not accepted.','282 remaining cards and stage/checkpoint/month work remain;ten bank stems unapplied.','No independent acoustic verification of every phone or clinical/learner assessment.']),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    row=next(r for r in rows if r['front']=='das Grad');proposed={**row['after'],'front':'der Grad','back':'độ (đơn vị đo, ví dụ nhiệt độ) · sau số đo: Grad, ví dụ zehn Grad; Pl. khác: die Grade'}
    proposal=dict(status='pending-not-applied',file='decks/de-weather-seasons.yaml',index=row['index'],old_id=row['id_before'],new_id=sid(row['deck'],proposed['front']),before=row['after'],proposed=proposed,source_sha256=next(f['after_sha256'] for f in files if f['path']=='decks/de-weather-seasons.yaml'),reason='Factual gender error:der Grad;plural Grade but invariant Grad after a measurement number.',source='https://www.duden.de/rechtschreibung/Grad',recommendation='B:replace this card after explicit approval;do not add a duplicate or teach the incorrect front.',seeded=False)
    (E/'pending-grad-card-migration.json').write_text(json.dumps(proposal,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (R/'card-review-decisions.md').write_text('# Quyết định ID thẻ de: Grad\n\nChưa áp dụng, chưa seed. Yêu cầu giữ ID gốc cần ngoại lệ này trước khi đổi front.\n\n| Deck | Trước → sau | ID cũ → mới | Lý do |\n|---|---|---|---|\n'+f"| de-weather-seasons | das Grad → der Grad | {proposal['old_id']} → {proposal['new_id']} | Lỗi sự thật về giống; Duden ghi giống đực. |\n\n"+'Back đề xuất: '+proposed['back']+'\n\nĐề xuất B: sửa front và ghi migration; giữ các field khác. A (giữ nguyên nội dung sai rồi thêm thẻ mới) tiếp tục dạy sai và tạo hai thẻ cùng mục tiêu, nên không phù hợp yêu cầu không trùng. Không có thay đổi frontend/schema trong đề xuất này.\n\nNguồn: [Duden: Grad](https://www.duden.de/rechtschreibung/Grad). Bản đầy đủ, chỉ mục và SHA nguồn: [pending-grad-card-migration.json](practice/runtime-evidence/pending-grad-card-migration.json).\n',encoding='utf-8')
    print(json.dumps({'reviewed':121,'changed':9,'fields':sum(len(r['changed_fields']) for r in rows),'pending_grad_ids':[proposal['old_id'],proposal['new_id']]}))
if __name__=='__main__':main()
