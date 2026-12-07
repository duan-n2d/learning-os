"""Teach wusste before its project use and make adjective practice readable."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'path.yaml';path=yaml.safe_load(p.read_text(encoding='utf-8'));ch=next(c for c in path['chapters'] if c['id']=='a2-grammar');lessons={l['id']:l for l in ch['lessons']}
lessons['praeteritum']['guide']='''Chuẩn bị: biết Perfekt trước khi so cách kể quá khứ. Đọc hai phần Präteritum, xem bảng war/hatte/konnte/musste và ghi điều câu thực sự khẳng định.
Dữ kiện: trong câu chuyện giả, Lan đã mệt, có vali và chưa biết câu trả lời về chuyến tàu tiếp. Viết ba câu chính: Lan war müde. Sie hatte einen Koffer. Sie wusste die Antwort nicht. (Lan đã mệt. Cô ấy có một vali. Cô ấy chưa biết câu trả lời.) Wissen ở hiện tại có er weiß; ở mẫu Präteritum này dùng er/sie wusste. Dạng này cũng có trong thẻ wissen, không tạo wisste theo suy đoán.
Đổi hai câu đầu sang wir: Wir waren müde. Wir hatten einen Koffer. (Chúng tôi đã mệt. Chúng tôi có một vali.) Gạch động từ chia và kiểm chủ ngữ trước khi dùng bảng. Chưa bắt tự viết mệnh đề ob ở đây; bài mệnh đề phụ tiếp theo sẽ dạy cách nói rõ điều chưa biết.
Đọc lại cách dùng theo ngữ cảnh; không kết luận mọi câu quá khứ bắt buộc trộn hai thì hoặc Perfekt luôn sai trong một loại văn bản. Ở đây chọn war/hatte/wusste để luyện các dạng vừa học, không đặt luật cho mọi cách kể.
25 phút đọc/đối chiếu; thêm 30–40 phút viết và sửa đoạn theo dữ kiện ở phiên thực hành riêng.
'''
lesson=lessons['adjective-endings'];old=lesson['guide'];start=old.index('Điền mười cụm');end=old.index('Đáp án để tự đối chiếu')
lesson['guide']=old[:start]+'''Điền mười cụm và ghi cách, giống/số, loại mạo từ trước khi chọn đuôi:
- Nominativ: der (klein) Hund.
- Nominativ: ein (neu) Handy.
- Akkusativ: den (alt) Tisch.
- Akkusativ: eine (blau) Jacke.
- Dativ: mit dem (alt) Auto.
- Dativ: mit einer (neu) Lampe.
- Nominativ số nhiều: die (klein) Kinder.
- Akkusativ số nhiều: meine (neu) Schuhe.
- Dativ, không mạo từ: mit (kalt) Wasser.
- Nominativ số nhiều, không mạo từ: (gut) Bücher.
'''+old[end:]
p.write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8');f=E/'b4-path-review.json';log=json.loads(f.read_text(encoding='utf-8'));log['after']=path;log['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();log['prerequisite_note']='Added explicit wusste instruction in the prior simple-clause lesson;ob and adjective forms remain for their later lessons.';f.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('B4 prerequisites and practice typography refined;IDs unchanged.')
