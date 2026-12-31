"""Insert one action/object grant lesson, preserving every existing session."""
from pathlib import Path
from copy import deepcopy
import yaml,json
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-share-rights-review-01'
def main():
    raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    p=yaml.safe_load(raw);chapter=next(c for c in p['chapters'] if c['id']=='safety-ethics');anchor=next(l for l in chapter['lessons'] if l['id']=='pii-and-data-rights')
    lesson=deepcopy(anchor);lesson.update(id='read-and-share-policy',title='Quyền đọc và quyền cấp tiếp là hai action',guide='Đã biết dict/set, principal và ranh giới quyền. Đọc bài liên kết (20 phút), rồi ghi ma trận Ana/Bao/Chi trước và sau hai yêu cầu cấp read. Không suy grant_read từ read hoặc ngược lại. Dùng 5 phút còn lại giải thích vì sao Chi không cấp tiếp được. Chạy ma trận, đổi tenant và thử snapshot thu hồi trong 25–40 phút thực hành riêng; khi kẹt, viết tuple principal/object/action và kiểm quyền nào thực sự được thêm.',resources=[dict(title='Read không tự thành grant_read',url='/library/ai-eng/read-versus-share-rights')]);chapter['lessons'].insert(chapter['lessons'].index(anchor),lesson)
    old=yaml.safe_load(raw);assert [l for c in p['chapters'] for l in c['lessons'] if l['id']!='read-and-share-policy']==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(p,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8');print(json.dumps(dict(passed=True,old_lessons_preserved=79,new_lessons=1)))
if __name__=='__main__':main()
