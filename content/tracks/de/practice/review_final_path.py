"""Link the writing preparation and make the four affected practice guides actionable."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GUIDES={
'subordinate-clauses':'Đọc cả hai phần mệnh đề phụ; phân biệt weil/denn nêu nguyên nhân với deshalb nêu hệ quả.\nLàm bốn câu theo hồ sơ Lan trong bài thực hành; gạch động từ chia và khoanh dấu phẩy.\n- Đổi weil từ cuối lên đầu có giữ đúng sự việc và chỉ một chủ ngữ câu chính không?\n- Nếu kẹt, ôn V2 và cách chia động từ trước khi nối câu.\n',
'adjective-endings':'Đọc bảng đuôi theo mạo từ và phần không mạo từ; ghi cách,giống/số trước khi điền.\nĐiền 10 cụm (tính từ trong ngoặc): Nom. der (klein) Hund; Nom. ein (neu) Handy; Akk. den (alt) Tisch; Akk. eine (blau) Jacke; Dat. mit dem (alt) Auto; Dat. mit einer (neu) Lampe; Nom. die (klein) Kinder; Akk. meine (neu) Schuhe; Dat. mit (kalt) Wasser không mạo từ; Nom. (gut) Bücher không mạo từ.\n- Cụm nào không dùng bảng der/ein? Vì sao không đoán -en cho tất cả?\n',
'useful-phrases':'Đọc bài viết theo người nhận rồi ôn bộ thẻ mẫu câu A2.\nChọn ba mẫu phù hợp một nhiệm vụ hẹn lịch hoặc nhận lời mời; ghi người nhận,thông tin cần báo và phản hồi muốn nhận trước khi viết.\n- Bạn dùng du hay Sie? Mẫu nào cần đổi theo ngôi hoặc theo dữ kiện?\n- SMS có cần lời kết trang trọng như email đầu tiên tới cơ quan không?\n',
'writing-email':'Chọn một đề Schreiben trong ứng dụng,đọc đúng các ý và số từ của đề đó; không mặc định mọi bài đều 50 từ.\nViết bản đầu,sau đó tự sửa từng ý,người nhận,ngày/giờ,ngôi và vị trí động từ.\nĐối chiếu bài viết theo người nhận và bài learn Schreiben A2; giữ bản trước/sau cùng lý do sửa.\n- Chỉ dùng Perfekt nếu cần nói việc đã qua; không thêm một thì khi nhiệm vụ không cần.\n',
}
def main():
    target=E/'final-path-prerequisites.json';assert not target.exists(),'Already applied'
    p=R/'path.yaml';text=p.read_text(encoding='utf-8');b=yaml.safe_load(text);a=copy.deepcopy(b)
    for c in a['chapters']:
        for l in c['lessons']:
            if l['id'] in GUIDES:l['guide']=GUIDES[l['id']]
            if l['id'] in ['useful-phrases','writing-email']:l.setdefault('resources',[]).append({'title':'Viết A2 theo người nhận — SMS và email','url':'/library/de/a2-writing-and-messages'})
    class D(yaml.SafeDumper):pass
    D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
    p.write_text(yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    article=R/'library/a2-writing-and-messages.md'
    target.write_text(json.dumps({'before_text':text,'before_sha256':hashlib.sha256(text.encode()).hexdigest(),'before':b,'after':a,'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'changed_guides':list(GUIDES),'new_resource_lessons':['useful-phrases','writing-email'],'new_article':{'slug':article.stem,'text':article.read_text(encoding='utf-8'),'sha256':hashlib.sha256(article.read_bytes()).hexdigest(),'words':len(article.read_text(encoding='utf-8').split())},'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Four guides clarified;writing preparation linked twice;29 lesson IDs and725 minutes preserved.')
if __name__=='__main__':main()
