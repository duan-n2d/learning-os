"""One-shot continuation: gloss example lists and tighten remaining phonetic scope."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GLOSSES={
'der Tisch, die Stadt, das Wasser':'bàn, thành phố, nước',
'Boot, Tee':'thuyền, trà','essen, Wasser, dass':'ăn, nước, rằng',
'Zahl, Tag, Hut':'con số, ngày, mũ','Bett, Stadt, Mutter, kommen':'giường, thành phố, mẹ, đến',
'Liebe, Bier, Tier':'tình yêu, bia, động vật','Hast, Fenster':'có ở ngôi du, cửa sổ',
'Buch, acht, machen, auch':'sách, tám, làm, cũng','wichtig, fleißig':'quan trọng, chăm chỉ',
'Zimmer, Zug, zehn':'phòng, tàu, mười','sitzen':'ngồi','Wasser, wohnen':'nước, sống',
'Vater, viel':'bố, nhiều','ja, Januar':'vâng, tháng Một','sieben, Sonne':'bảy, mặt trời',
'Haus, Wurst':'nhà, xúc xích','Quark':'phô mai tươi','Pferd':'ngựa','Brücke':'cầu',
'Eis, drei, Zeit':'kem/băng, ba, thời gian','Brief, nie, Liebe':'thư, không bao giờ, tình yêu',
'neun, Freund, Häuser':'chín, bạn nam, những ngôi nhà','Haus, Frau':'nhà, phụ nữ',
'Tag':'ngày','Hund':'chó','Korb':'giỏ','der Tag':'ngày','die Tage':'những ngày',
'Vater':'bố','Lehrer':'giáo viên nam','hier':'ở đây','beZAHlen, verSTEhen':'thanh toán, hiểu',
'AUFstehen, ANkommen':'thức dậy, đến nơi','nicht, Haus, Mann':'không, nhà, người đàn ông',
'der Tisch, die Tische':'bàn, những cái bàn','das Mädchen':'cô gái','der Lehrer':'giáo viên nam',
'die Frau, die Lehrerin':'phụ nữ, giáo viên nữ','die Rose':'hoa hồng','das Gold, das Essen':'vàng, đồ ăn',
'das Kind, das Baby':'trẻ em, em bé','der Käse':'phô mai','das Auge':'mắt','der Name':'tên',
'die Tasche → die Taschen':'túi: số ít → số nhiều','die Wohnung → die Wohnungen':'căn hộ: số ít → số nhiều',
'die Stadt → die Städte':'thành phố: số ít → số nhiều','der Kühlschrank':'tủ lạnh',
'die Haltestelle':'điểm dừng','das Wohnzimmer':'phòng khách','die Kühlschränke':'những tủ lạnh',
'der große Tisch':'cái bàn lớn','die Tür öffnen':'mở cửa','das Buch → die Bücher':'sách: số ít → số nhiều',
'du lernst':'bạn học','arbeiten → du arbeitest, er arbeitet, ihr arbeitet':'làm việc → bạn/anh ấy/các bạn làm việc',
'finden → du findest, er findet':'tìm thấy → bạn/anh ấy tìm thấy','öffnen → er öffnet':'mở → anh ấy mở',
'heißen → du heißt':'tên là → bạn tên là','tanzen → du tanzt':'nhảy → bạn nhảy',
'Wie heißt du? / Wie heißen Sie?':'Bạn/ông bà tên gì?','Woher kommst du?':'Bạn đến từ đâu?',
'Wo wohnst du?':'Bạn sống ở đâu?','Ich mache':'tôi làm','er spricht':'anh ấy nói','er fährt':'anh ấy đi xe',
'Ich fahre morgen mit dem Zug nach Berlin.':'Ngày mai tôi đi tàu tới Berlin.',
'Ich lerne Deutsch, weil ich in Berlin arbeiten möchte.':'Tôi học tiếng Đức vì muốn làm việc ở Berlin.',
'Ich weiß, dass er morgen kommt.':'Tôi biết rằng mai anh ấy đến.',
'Wenn es regnet, bleibe ich zu Hause.':'Nếu trời mưa, tôi ở nhà.',
'Heute gehe ich ins Kino.':'Hôm nay tôi đi xem phim.','Ich rufe dich an.':'Tôi gọi điện cho bạn.',
}
def main():
    p=E/'foundation-library-review.json';doc=json.loads(p.read_text(encoding='utf-8'));assert not doc.get('presentation_followup')
    prior=json.loads(json.dumps(doc));writes=[]
    for row in doc['rows']:
        reviewed=row['reviewed'];extra=[]
        if row['slug']=='pronunciation-spelling':
            replacements=[
            ('Ở giữa hoặc cuối từ đọc bình thường:', 'Trong các ví dụ sau, st có /st/, không suy mọi tổ hợp nằm giữa cả từ đều vậy vì có thể bắt đầu một gốc mới:'),
            ('**s** trước nguyên âm đọc /z/ (có rung dây thanh):', '**s** đầu âm tiết trước nguyên âm trong nhóm ví dụ có /z/ (rung dây thanh), không phải mọi s trước mọi nguyên âm:'),
            ('Từ hai âm tiết thông thường nhấn âm đầu:', 'Một số từ cơ bản có trọng âm đầu như các ví dụ dưới; không dùng số âm tiết để đoán chắc mọi từ:'),
            ]
            for old,new in replacements:assert reviewed.count(old)==1;reviewed=reviewed.replace(old,new);extra.append({'old':old,'new':new})
        # Only add a gloss when an italic example is not already followed by one.
        for german,viet in sorted(GLOSSES.items(),key=lambda x:len(x[0]),reverse=True):
            pattern=r'(?<!\*)\*'+re.escape(german)+r'\*(?!\*)(?!\s*(?:/[^/\n]+/\s*)?\()'
            replacement='*'+german+'* ('+viet+')'
            reviewed,count=re.subn(pattern,lambda m:replacement,reviewed)
            if count:extra.append({'pattern':pattern,'replacement':replacement,'count':count})
        row['followup_edits']=extra;row['reviewed']=reviewed
        front,body=reviewed.split('---',2)[1:];meta=yaml.safe_load(front);title=yaml.safe_load(row['outputs'][1]['text'].split('---',2)[1])['title'];tail=row['continuation']
        choices=[]
        for m in re.finditer(r'^## ',body,re.M):
            n1,n2=len(body[:m.start()].split()),len(body[m.start():].split())
            if 410<=n1<=840 and 410<=n2<=840:choices.append((abs(n1-n2),m.start()))
        assert choices,(row['slug'],len(body.split()));_,cut=min(choices);head,rest=body[:cut],body[cut:]
        first='---'+front+'---'+head.rstrip()+f'\n\nĐọc tiếp: [{title}](/library/de/{tail}).\n'
        tailfront=row['outputs'][1]['text'].split('---',2)[1]
        second='---'+tailfront+'---\n\n# '+title+f'\n\nBài này nối tiếp [{meta["title"]}](/library/de/{row["slug"]}); đọc phần trước nếu chưa biết các thuật ngữ đang dùng.\n\n'+rest.rstrip()+'\n'
        row['head']=head;row['tail_text']=rest
        for o,text in zip(row['outputs'],[first,second]):
            file=R/'library'/(o['slug']+'.md');assert hashlib.sha256(file.read_bytes()).hexdigest()==o['sha256']
            assert 400<=len(text.split())<=900,(o['slug'],len(text.split()));o['text']=text;o['words']=len(text.split());writes.append((file,text))
    for file,text in writes:file.write_text(text,encoding='utf-8')
    for row in doc['rows']:
        for o in row['outputs']:o['sha256']=hashlib.sha256((R/'library'/(o['slug']+'.md')).read_bytes()).hexdigest()
    (E/'foundation-library-before-polish.json').write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    doc['presentation_followup']='Gloses and remaining scope corrections,recorded before rendering';p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'articles':8,'words':{o['slug']:o['words'] for row in doc['rows'] for o in row['outputs']}}))
if __name__=='__main__':main()
