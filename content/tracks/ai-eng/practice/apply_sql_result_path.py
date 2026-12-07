"""Insert two prerequisite sessions without changing existing lesson objects."""
from pathlib import Path
from copy import deepcopy
import json,yaml
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-sql-results-review-01'
def main():
    before=json.loads((O/'before.json').read_text(encoding='utf-8'))
    raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    path=yaml.safe_load(raw);chapter=next(c for c in path['chapters'] if c['id']=='sql-apps')
    anchor=next(l for l in chapter['lessons'] if l['id']=='sql-execution-evaluation')
    guides=[
        ('sql-code-identity','Mã chuỗi: binding, affinity và CAST',
         'Đã chạy SELECT và binding trong sql-preparation. Đọc phần “Mã nghiệp vụ là chuỗi” của bài liên kết (khoảng 15–18 phút); tự dự đoán ID khớp cho parameter integer 1, text 01 và CAST. Ghi DDL/kiểu parameter/expected, giải thích vì sao binding không tự giữ identity. Phần còn lại tự giải thích real 1.0 và literal comparison. Chạy/sửa fixture thuộc giờ thực hành riêng; khi kẹt, kiểm typeof và DDL trước khi ép kiểu.'),
        ('sql-result-bags','So kết quả SQL có giữ số lần lặp',
         'Đã biết tuple/list; đọc phần “Result bag” của bài liên kết (khoảng 15–18 phút) và cách Counter đếm tuple. Viết counts của east/open, west/closed trước khi code; tìm thiếu/thừa dù số hàng và set giống nhau. Dùng phần còn lại giải thích đảo thứ tự, NULL và DISTINCT. Chạy query, sửa event và kiểm sai schema trong giờ thực hành riêng. Khi kẹt, quay lại yêu cầu mỗi ticket và grain, không sửa gold theo dự đoán.')
    ]
    new=[]
    for identifier,title,guide in guides:
        lesson=deepcopy(anchor);lesson.update(id=identifier,title=title,guide=guide,resources=[dict(title='Hợp đồng kết quả SQL: mã chuỗi và số lần lặp',url='/library/ai-eng/sql-result-contracts')])
        new.append(lesson)
    i=chapter['lessons'].index(anchor);chapter['lessons'][i:i]=new
    old=yaml.safe_load(raw);assert [l for c in path['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8')
    print(json.dumps(dict(passed=True,old_lessons_preserved=73,new_lessons=2)))
if __name__=='__main__':main()
