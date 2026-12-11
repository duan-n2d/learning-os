"""Move existing verb foundations before cases and scope five related guides;keep allIDs."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GUIDES={
'cases-overview':'Chuẩn bị: học “Thì hiện tại, sein và haben”, “Vị trí động từ” và mạo từ trước; đọc cả hai phần bảng cách.\n- Chọn ba mẫu: haben + vật, helfen + người và geben + người + vật; viết hai câu mới cho mỗi mẫu.\n- Gạch mạo từ/đại từ, ghi cách và lý do dựa vào động từ; không suy chỉ từ “ai/cái gì” tiếng Việt.\n- Với Dativ số nhiều, đối chiếu Kinder/Frauen/Autos: dạng nào thêm n, dạng nào giữ?\nĐầu ra: sáu câu có vai trò đúng; nếu sai bảng, ôn lại bảng trước khi làm domain grammar.\n',
'personal-pronouns':'Chuẩn bị: biết ba cách và danh từ làm tiền ngữ; đọc hai phần đại từ.\n- Thay danh từ trong ba câu: một tân ngữ Akkusativ, một Dativ sau helfen, một câu có hai tân ngữ.\n- Ghi đại từ thay cho ai/vật nào; nếu không rõ thì giữ danh từ.\n- So ich/wir/ihr ở Nominativ với mich/uns/euch ở Akkusativ; ngôi nào thực sự đổi?\nĐầu ra: ba cặp trước/sau và ba lý do chọn cách; phần phản thân là mở rộng sau bảng cơ bản, không bắt làm khi chưa sẵn sàng.\n',
'prepositions':'Chuẩn bị: học Akkusativ/Dativ trước; đọc hai phần giới từ và ôn deck liên quan.\n- Viết bốn câu: nơi đang di chuyển, đích đến với in, đích đến với zu và chờ xe bằng warten auf.\n- Vì sao có di chuyển mà vẫn Dativ? Vì sao đang đứng yên vẫn có thể Akkusativ trong cụm cố định?\n- Chọn Wo/Wohin chỉ khi đang xét nghĩa không gian của giới từ hai chiều.\nĐầu ra: bốn câu có giới từ, cách và nghĩa rõ; nếu kẹt, tra cả mẫu động từ + giới từ rồi mới test domain grammar.\n',
'negation':'Chuẩn bị: biết mạo từ/động từ cơ bản và các cách; đọc hai phần phủ định.\n- Viết ba câu phủ định trung tính và hai câu đối chiếu theo tình huống tự đặt; nêu rõ điều muốn phủ định.\n- Khi nào nicht có thể đi với tên nghề? Vì sao nicht không luôn là từ cuối?\n- Đáp một câu hỏi phủ định theo hai hồ sơ trái nhau, chọn lời đáp rõ ràng theo dữ kiện.\nĐầu ra: năm câu và hai lời đáp khớp ngữ cảnh. Nếu sai đuôi kein, ôn bảng cách; nếu sai phạm vi, ôn bài đối chiếu, không chỉ học vị trí đáp án.\n',
'separable-verbs':'Chuẩn bị: biết Präsens và khung câu cơ bản; đọc bài động từ tách và ôn deck.\n- Viết năm câu lịch sinh hoạt ở Präsens, đánh dấu động từ chia và tiền tố ở khung phải.\n- Giữ đúng thời gian và ngôi khi đưa một thành phần lên đầu câu.\nChưa bắt tự chia Perfekt tại đây; sau khi học bài Perfekt ở chặng A2, quay lại đối chiếu dạng phân từ và ngoại lệ theo bài tương ứng. Đầu ra hiện tại là năm câu Präsens, không phải năm câu quá khứ chưa được dạy.\n',
}
class D(yaml.SafeDumper):pass
D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
def main():
    target=E/'cases-path-prerequisites.json';assert not target.exists()
    p=R/'path.yaml';text=p.read_text(encoding='utf-8');b=yaml.safe_load(text);a=copy.deepcopy(b);chapters={c['id']:c for c in a['chapters']}
    verbs=chapters['verbs'];sound=chapters['sound'];moved=[l for l in verbs['lessons'] if l['id'] in ['present-sein-haben','verb-position']]
    assert [l['id'] for l in moved]==['present-sein-haben','verb-position'];verbs['lessons']=[l for l in verbs['lessons'] if l not in moved];sound['lessons']+=moved;sound['title']='Phát âm, danh từ và câu cơ bản'
    for c in a['chapters']:
        for l in c['lessons']:
            if l['id'] in GUIDES:l['guide']=GUIDES[l['id']]
    old={l['id']:l for c in b['chapters'] for l in c['lessons']};new={l['id']:l for c in a['chapters'] for l in c['lessons']};assert old.keys()==new.keys() and len(new)==29
    for id in old:
        assert {k:v for k,v in old[id].items() if k!='guide'}=={k:v for k,v in new[id].items() if k!='guide'}
    order=[l['id'] for c in a['chapters'] for l in c['lessons']];assert order.index('present-sein-haben')<order.index('verb-position')<order.index('cases-overview')
    out=yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=110);p.write_text(out,encoding='utf-8')
    target.write_text(json.dumps({'before_text':text,'before':b,'after':a,'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'moved_lessons':['present-sein-haben','verb-position'],'changed_guides':list(GUIDES),'chapter_title_changed':'sound','seeder_identity':'lesson ID uses track--lesson.id,not chapter assignment;chapter IDs unchanged','seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'path_lessons':29,'moved_existing_lessons':2,'guides_scoped':5,'new_IDs':0,'seeded':False}))
if __name__=='__main__':main()
