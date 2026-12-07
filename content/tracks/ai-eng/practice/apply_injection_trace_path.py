"""Insert one B4 trace session, leaving prior lessons unchanged."""
from pathlib import Path
from copy import deepcopy
import yaml,json
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-injection-trace-review-01'
def main():
    raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    p=yaml.safe_load(raw);chapter=next(c for c in p['chapters'] if c['id']=='safety-ethics');anchor=next(l for l in chapter['lessons'] if l['id']=='pii-and-data-rights')
    lesson=deepcopy(anchor);lesson.update(id='injection-effect-trace',title='Trace gate: denied trước hay sau tác dụng phụ?',guide='Đã học HTTP/JSON và phần đầu ranh giới prompt injection. Đọc bài trace liên kết (khoảng 20 phút), rồi ghi gate đầu chặn và delta outbox ở hai trace cùng status denied. Không gọi model hoặc gửi email. Dùng 5 phút còn lại giải thích vì sao append đã là effect và schema không cấp quyền. Chạy input/mutant và ghi counter trong 25–40 phút thực hành riêng; khi kẹt, so thứ tự append/policy thay vì chỉ nhìn status.',resources=[dict(title='Trace injection và gate trước outbox',url='/library/ai-eng/injection-gate-traces')]);chapter['lessons'].insert(chapter['lessons'].index(anchor),lesson)
    old=yaml.safe_load(raw);assert [l for c in p['chapters'] for l in c['lessons'] if l['id']!='injection-effect-trace']==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(p,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8');print(json.dumps(dict(passed=True,old_lessons_preserved=78,new_lessons=1)))
if __name__=='__main__':main()
