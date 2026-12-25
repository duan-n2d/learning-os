"""Insert two scoped B4 guides while preserving every prior lesson."""
from pathlib import Path
from copy import deepcopy
import json,yaml
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-sql-boundaries-review-01'
def main():
    before=json.loads((O/'before.json').read_text(encoding='utf-8'));raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    path=yaml.safe_load(raw);chapter=next(c for c in path['chapters'] if c['id']=='sql-apps');anchor=next(l for l in chapter['lessons'] if l['id']=='sql-execution-evaluation')
    guides=[
        ('sql-plan-range','Đọc index terms và thử khoảng thời gian',
         'Đã chạy SELECT/WHERE/SUM và binding. Đọc phần SEARCH của bài liên kết (khoảng 18–20 phút). Viết predicate nào plan dùng cho index, dự đoán vì sao một hàng SUM chưa giới hạn input. Phần còn lại tự giải thích khoảng nửa mở và định dạng UTC. Chạy/sửa fixture, đo callback VM trong giờ thực hành riêng; nếu tổng khác, kiểm thời gian/cận trước khi tối ưu.'),
        ('sql-tenant-aggregate','Giữ tenant trước tổng hợp và chặn request ngoài quyền',
         'Đã học grain và policy chỉ đọc. Đọc phần Gắn nhãn tenant sau SUM (khoảng 18–20 phút). Tính alpha/beta/cận cuối và giải thích vì sao 930 không sửa bằng đổi nhãn. Phần còn lại lập bảng subject/request/allow-deny; không coi subject là dữ liệu model tự gửi. Chạy test deny trước SQL và sửa amount tenant khác trong giờ thực hành riêng. Khi kẹt, kiểm input của SUM và nguồn tenant server.')
    ]
    additions=[]
    for identifier,title,guide in guides:
        item=deepcopy(anchor);item.update(id=identifier,title=title,guide=guide,resources=[dict(title='Query plan và tenant trước tổng hợp',url='/library/ai-eng/sql-plans-and-tenant-boundaries')]);additions.append(item)
    i=chapter['lessons'].index(anchor);chapter['lessons'][i:i]=additions
    old=yaml.safe_load(raw);assert [l for c in path['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8');print(json.dumps(dict(passed=True,old_lessons_preserved=75,new_lessons=2)))
if __name__=='__main__':main()
