"""One Python-only B3 session; reuse the shared CDC reading without requiring SQL."""
from pathlib import Path
from copy import deepcopy
import json,yaml
R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-rag-replay-review-01'
def main():
    raw=(O/'path.yaml.before').read_bytes();assert (R/'path.yaml').read_bytes()==raw
    path=yaml.safe_load(raw);chapter=next(c for c in path['chapters'] if c['id']=='rag-data');anchor=next(l for l in chapter['lessons'] if l['id']=='document-freshness')
    lesson=deepcopy(anchor);lesson.update(id='rag-version-replay',title='Event lệch thứ tự và gate chunk theo phiên bản',guide='Đã biết list/tuple/dict và manifest. Đọc phần Event đến lệch thứ tự trong bài liên kết (khoảng 15 phút), cùng đoạn Vì sao MERGE theo key vẫn sai của lab CDC. Không cần SQL hoặc toàn dự án data-eng. Trong phần còn lại, tự ghi trạng thái nhận v3→v1→v2→v3 và phân biệt tombstone với xóa vật lý. Chạy hoán vị/replay/conflict và thử gate chunk trong giờ thực hành riêng; khi kẹt, tách source version khỏi thời điểm nhận.',resources=[dict(title='RAG: tombstone và gate phiên bản',url='/library/ai-eng/ingestion-acl-freshness'),dict(title='Tái dùng CDC: chỉ đọc phần tombstone/version',url='/library/data-eng/b3-cdc-replay-lab')])
    chapter['lessons'].insert(chapter['lessons'].index(anchor),lesson)
    old=yaml.safe_load(raw);assert [l for c in path['chapters'] for l in c['lessons'] if l['id']!='rag-version-replay']==[l for c in old['chapters'] for l in c['lessons']]
    (R/'path.yaml').write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=110),encoding='utf-8');print(json.dumps(dict(passed=True,old_lessons_preserved=77,new_lessons=1)))
if __name__=='__main__':main()
