"""Add two prerequisite sessions while preserving all 71 existing lesson objects."""
from pathlib import Path
import hashlib,json,yaml

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-rag-evidence-review-01'
def main():
    before=json.loads((O/'before.json').read_text(encoding='utf-8'));p=R/'path.yaml'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==before['source_sha256']['path.yaml']
    old=yaml.safe_load(p.read_text(encoding='utf-8'));doc=yaml.safe_load(p.read_text(encoding='utf-8'))
    chapter=next(c for c in doc['chapters'] if c['id']=='rag');base=next(l for l in chapter['lessons'] if l['id']=='rag-eval-failures')
    additions=[dict(id='rag-source-coverage',title='Độ phủ theo nguồn khi nhiều chunk trùng nguồn',minutes=25,
        guide='Đã học top-k và biết list/set trong Python. Đọc phần “Một nguồn nhiều chunk” của bài liên kết (khoảng 15–18 phút), tự viết tập nguồn và ba mẫu số. Trong phần thời gian còn lại, dự đoán tác động khi thêm một chunk lặp và một chunk từ nguồn còn thiếu. Chạy/sửa code, kiểm version và nộp bảng đối chiếu ở phiên thực hành riêng. Không lấy số chunk thuộc nguồn gold làm source recall hoặc chunk precision.',
        resources=[dict(title='RAG: đơn vị nguồn và điều kiện của claim',url='/library/ai-eng/evidence-units-and-conditions')]),
        dict(id='rag-claim-conditions',title='Claim có giữ đủ điều kiện và ngoại lệ?',minutes=25,
        guide='Đọc phần citation/điều kiện của bài liên kết (khoảng 17–20 phút), đối chiếu bản dịch với nguồn giả. Viết ba phản ví dụ: thiếu yêu cầu, sai loại đơn và sai dấu >5/≥5. Phân biệt đủ điều kiện với đã chi tiền. Chạy mô hình 44 trường hợp và đổi một guard ở phiên thực hành riêng; code không đọc hiểu tiếng tự nhiên. Trước checkpoint, lưu nguồn/version, claim, điều kiện đã ánh xạ và phần chưa đủ chứng cứ.',
        resources=[dict(title='RAG: đơn vị nguồn và điều kiện của claim',url='/library/ai-eng/evidence-units-and-conditions')])]
    for l in additions:
        for key in ['deck','domain','concepts']:
            if key in base:l[key]=base[key]
    position=chapter['lessons'].index(base);chapter['lessons'][position:position]=additions
    filtered=[l for c in doc['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]
    original=[l for c in old['chapters'] for l in c['lessons']]
    assert filtered==original and len(original)==71
    assert [c['id'] for c in doc['chapters']]==[c['id'] for c in old['chapters']]
    assert all(a['lessons'][-1]['id']==b['lessons'][-1]['id'] for a,b in zip(old['chapters'],doc['chapters']))
    p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100),encoding='utf-8')
    print(json.dumps(dict(passed=True,old_lessons_preserved=71,new_lessons=2,current_lessons=73,added_study_minutes=50)))
if __name__=='__main__':main()
