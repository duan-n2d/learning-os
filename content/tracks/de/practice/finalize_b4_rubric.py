"""Finalize modal-past coverage and a measurable self-assessment rubric."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'path.yaml';path=yaml.safe_load(p.read_text(encoding='utf-8'));ch=next(c for c in path['chapters'] if c['id']=='a2-grammar');lessons={l['id']:l for l in ch['lessons']}
lesson=lessons['praeteritum'];needle='Đọc lại cách dùng theo ngữ cảnh;'
assert needle in lesson['guide'];lesson['guide']=lesson['guide'].replace(needle,'Luyện thêm hai mẫu theo hồ sơ đổi, không tự gán vào chuyện lỡ tàu: Gestern konnte Lan nicht kommen. Wir mussten zwanzig Minuten warten. (Hôm qua Lan không thể đến. Chúng tôi đã phải chờ hai mươi phút.) Đổi wir thành ich: Ich musste zwanzig Minuten warten. (Tôi đã phải chờ hai mươi phút.)\n'+needle)
cp=lessons['a2-grammar-checkpoint'];guide=cp['guide']
old='3. Dùng Präteritum theo chủ ngữwir: Wir ___ müde. Wir ___ einen Koffer. (Chúng tôi đã mệt. Chúng tôi có một vali.) Điền sein/haben.'
if old not in guide:old=old.replace('chủ ngữwir','chủ ngữwir')
assert old in guide
guide=guide.replace(old,'3. Dùng Präteritum theo chủ ngữ wir: Wir ___ müde. Wir ___ einen Koffer. Wir ___ warten. (Chúng tôi đã mệt. Chúng tôi có một vali. Chúng tôi đã phải chờ.) Điền sein/haben/müssen; đúng cả ba chỗ mới được 1 điểm.')
assert '3. waren; hatten, đều theo wir ở Präteritum.' in guide
guide=guide.replace('3. waren; hatten, đều theo wir ở Präteritum.','3. waren; hatten; mussten, đều theo wir ở Präteritum.')
assert 'đoạn hiểu được và không mâu thuẫn' in guide
start=guide.index('đoạn hiểu được và không mâu thuẫn');end=guide.index('Nếu bản đầu không có lỗi',start)
guide=guide[:start]+'''đoạn hiểu được và không mâu thuẫn (4đ: chủ ngữ/đại từ rõ1đ, trình tự kế hoạch–sự việc đúng1đ, không tự thêm xác nhận1đ, ít nhất6/8câu hiểu được mà không phải đoán dữ kiện1đ); hai thay đổi có giải thích (4đ: mỗi thay đổi có bản trước/sau1đ và lý do đúng1đ). '''+guide[end:]
import re
guide=re.sub(r'(?<=[^\W\d_Bb])(?=\d)|(?<=\d)(?=[^\W\d_])',' ',guide);guide=re.sub(r'(?<=;)(?=\S)',' ',guide);cp['guide']=guide
p.write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8');f=E/'b4-path-review.json';log=json.loads(f.read_text(encoding='utf-8'));log['after']=path;log['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();log['rubric_note']='Added modal-past practice before testing mussten;specified each coherence/revision point.';f.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('B4 modal-past coverage and20-point rubric finalized.')
