"""Record exact existing identities for review decisions; never retire/migrate them here."""
from pathlib import Path
import hashlib
import json
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b6-card-review'
def card(deck,front):
    doc=yaml.safe_load((ROOT/'decks'/(deck+'.yaml')).read_text(encoding='utf-8'))
    assert any(c['front']==front for c in doc['cards']),(deck,front)
    return dict(deck=deck,front=front,id='s_'+hashlib.sha1((deck+'\0'+front).encode()).hexdigest()[:16])
rows=[]
for deck,front,other,confidence,reason in [
    ('ai-llm-rag','Recall@k (retrieval)','Recall@k','same learning objective',
      'Cùng đo relevant evidence trong top-k và phân biệt recall/hit; giữ bản B3, dùng tham chiếu ôn ở B6.'),
    ('ai-ml-evaluation','Test split','Held-out set','candidate',
      'Cùng dạy giữ độc lập với tuning; kiểm giao thức eval B6 có mục tiêu đủ khác trước khi retire thẻ B6.'),
    ('ai-llm-rag','Stale data trong RAG','Ma của tài liệu cũ (stale chunk)','candidate',
      'B6 lặp chẩn đoán serving cũ, đồng thời ví dụ late event liên quan thẻ Tombstone B3; gộp tham chiếu troubleshooting.')]:
    rows.append(dict(keep=card(deck,front),candidate=card('ai-career-llmops',other),confidence=confidence,
      reason=reason,proposed_action='Giữ canonical, duyệt retire/thiết kế mục tiêu khác và xử lý SRS trước khi áp dụng.',
      approval_received=False,applied=False))
target=OUT/'semantic-candidates.json';assert not target.exists()
target.write_text(json.dumps(dict(rows=rows,card_id_changes_applied=0,fully_duplicate_free=False,
    helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded three semantic groups; no ID/content changes.')
