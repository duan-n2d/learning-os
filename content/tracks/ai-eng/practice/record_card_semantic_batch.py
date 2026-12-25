"""Append authored pair judgments without rewriting earlier semantic or first-pass receipts."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/card-semantic-review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')
def key(left,right):return '|'.join(sorted([left,right]))

def history(filename,seen_files=None):
    seen_files=set() if seen_files is None else seen_files
    assert re.fullmatch(r'ledger-\d\d\.json',filename) and filename not in seen_files
    seen_files.add(filename);path=OUT/filename;doc=read(path)
    rows=[]
    if doc.get('previous_ledger'):
        assert doc['previous_ledger_sha256']==sha(OUT/doc['previous_ledger'])
        rows=history(doc['previous_ledger'],seen_files)
    rows+=doc['pair_rows']
    assert len(rows)==len({r['pair_key'] for r in rows})
    return rows

def derive(batch):
    screen=read(OUT/'lexical-screen.json');authored=read(ROOT/('card-semantic-decisions-'+batch+'.json'))
    assert authored['screen_sha256']==sha(OUT/'lexical-screen.json')
    assert all(sha(ROOT/name)==h for name,h in screen['source_sha256'].items())
    cards={c['id']:c for c in screen['cards']};assert len(cards)==324
    previous_name=authored['previous_ledger'];previous=history(previous_name)
    done={r['pair_key']:r for r in previous}
    assert read(OUT/previous_name)['source_sha256']==screen['source_sha256']
    first,last=authored['first_rank'],authored['last_rank']
    assert 1<=first<=last<=len(screen['candidates'])
    expected=set(range(first,last+1));inherited=set(authored['inherited_ranks'])
    ranked={r['rank']:r for r in authored['ranked']}
    assert len(ranked)==len(authored['ranked']) and set(ranked)|inherited==expected and not set(ranked)&inherited
    inherited_rows=[]
    for rank in sorted(inherited):
        pair=screen['candidates'][rank-1];old=done[pair['key']]
        inherited_rows.append(dict(rank=rank,pair_key=pair['key'],verdict=old['verdict'],previous_ledger=previous_name,
            left=cards[pair['left']]['front'],right=cards[pair['right']]['front']))
    rows=[]
    for rank,decision in sorted(ranked.items()):
        pair=screen['candidates'][rank-1]
        assert pair['key'] not in done,'Never re-count/reclassify an already reviewed pair silently'
        assert decision['verdict'] in ['distinct','merge','revise-scope']
        assert len(decision['why'])>20 and len(decision['counterexample'])>30
        row=dict(pair_key=pair['key'],screen_rank=rank,lexical_score=pair['score'],
            left=cards[pair['left']],right=cards[pair['right']],verdict=decision['verdict'],
            why=decision['why'],counterexample=decision['counterexample'],approval_received=False,applied=False)
        if decision['verdict']=='merge':
            assert decision['keep'] in ['left','right']
            keep=row[decision['keep']];retire=row['right' if decision['keep']=='left' else 'left']
            row.update(proposed_keep=keep['id'],proposed_retire=retire['id'],
                identity_action='Proposal only; preserve raw identity/history with approved alias handling; no automatic FSRS merge.')
        rows.append(row)
    all_rows=previous+rows;all_keys={r['pair_key'] for r in all_rows}
    assert len(all_rows)==len(all_keys)
    candidates={p['key'] for p in screen['candidates']}
    retire={r['proposed_retire'] for r in all_rows if r['verdict']=='merge'}
    keep={r['proposed_keep'] for r in all_rows if r['verdict']=='merge'}
    assert not retire&keep,'Resolve canonical chains explicitly before projection'
    counts=Counter(c['deck'] for c in cards.values());projected=counts.copy()
    for card_id in retire:projected[cards[card_id]['deck']]-=1
    result=dict(batch=batch,source_sha256=screen['source_sha256'],screen_sha256=sha(OUT/'lexical-screen.json'),
        decisions_sha256=sha(ROOT/('card-semantic-decisions-'+batch+'.json')),helper_sha256=sha(Path(__file__)),
        previous_ledger=previous_name,previous_ledger_sha256=sha(OUT/previous_name),
        scope='Manual pair review, lexical candidates only. No semantic completeness or identity-migration acceptance claim.',
        first_rank=first,last_rank=last,pair_rows=rows,inherited_rows=inherited_rows,
        new_pair_count=len(rows),new_totals=dict(Counter(r['verdict'] for r in rows)),
        cumulative_pair_count=len(all_rows),cumulative_totals=dict(Counter(r['verdict'] for r in all_rows)),
        screened_pairs_reviewed=len(all_keys&candidates),screened_pairs_not_reviewed=len(candidates-all_keys),
        extra_manual_pairs_outside_screen=len(all_keys-candidates),
        cards_in_manual_pairs=len({c['id'] for r in all_rows for c in [r['left'],r['right']]}),
        proposed_retirement_ids=sorted(retire),current_deck_counts=dict(counts),projected_deck_counts=dict(projected),
        projected_active_cards_before_rebalancing=sum(projected.values()),
        underfilled_decks_if_naively_applied={deck:n for deck,n in projected.items() if n<25},
        deck_rebalance_approved=False,study_file_changes=0,id_changes_applied=0,
        fully_duplicate_free=False,full_track_review_complete=False,seeded=False,deployed=False,applied=False)
    return result

def markdown(doc):
    batch=doc['batch'];totals=doc['cumulative_totals']
    lines=['# Audit trùng ý thẻ — lô '+batch,'',
      f"Đọc rank {doc['first_rank']}–{doc['last_rank']} của cùng snapshot 324 thẻ: "
      f"{doc['new_pair_count']} cặp mới, {len(doc['inherited_rows'])} cặp kế thừa để không đếm trùng.",
      f"Lũy kế {doc['cumulative_pair_count']} cặp: {totals.get('distinct',0)} khác mục tiêu, "
      f"{totals.get('merge',0)} đề xuất gộp và {totals.get('revise-scope',0)} cặp cần sửa phạm vi.",
      f"Còn {doc['screened_pairs_not_reviewed']} trong 782 ứng viên chưa có quyết định; "
      f"{doc['extra_manual_pairs_outside_screen']} cặp review bổ sung ngoài sàng lọc. **Chưa sửa thẻ/ID/SRS.**",'',
      '## Kết luận và giới hạn','',
      'Đây là đọc thủ công từng cặp dựa trên back/example hiện hành và tình huống phân biệt.',
      'Điểm giống từ vựng chỉ chọn ứng viên, không là oracle semantic. Không suy số cặp đã đọc thành',
      'bằng chứng hết trùng trong mọi cặp hoặc toàn bộ bài giảng/library/learn.',
      'Tình huống trong bảng là lập luận phân biệt mục tiêu, không được tính là lượt chạy model/test mới.','',
      'Nhóm Metadata filter/Authorization filter/ACL metadata hiện còn chồng lặp. Việc thêm một cặp',
      'trong cùng nhóm không tạo thêm một retirement: cần tách bộ lọc nghiệp vụ, predicate quyền bắt buộc',
      'và bài kiểm propagation/revocation qua cache bằng mục tiêu thực sự khác. Chưa đổi vài từ để gọi là hết trùng.','',
      'Các thẻ cùng nguyên tắc nhưng khác hợp đồng được giữ: JSON null/SQL NULL, Cypher/SQL binding,',
      'recall ANN/relevance recall, body/idempotency, manifest/quarantine, trace topology/retrieval parent-child.',
      'Thẻ còn chờ gộp ở cặp khác không làm mọi cặp liên quan tới nó tự động bị gộp.','',
      '## Cặp đã có quyết định, không đếm lại','',
      '| Rank | Cặp | Kết luận kế thừa |','|---|---|---|']
    for row in doc['inherited_rows']:
        lines.append(f"| {row['rank']} | {cell(row['left']+' / '+row['right'])} | {row['verdict']}, xem ledger trước |")
    lines+=['','## Từng cặp mới','',
      '| Rank | Cặp | Kết luận | Lý do | Tình huống phân biệt |','|---|---|---|---|---|']
    labels={'distinct':'giữ khác mục tiêu','merge':'đề xuất gộp, chờ duyệt','revise-scope':'cần sửa phạm vi, chưa đạt'}
    for row in doc['pair_rows']:
        a,b=row['left'],row['right']
        pair=f"{a['deck']} #{a['number']} {a['front']} / {b['deck']} #{b['number']} {b['front']}"
        lines.append(f"| {row['screen_rank']} | {cell(pair)} | {labels[row['verdict']]} | {cell(row['why'])} | {cell(row['counterexample'])} |")
    lines+=['','## Kiểm ràng buộc và bước tiếp','',
      f"Retire theo các proposal hiện có sẽ tạm còn {doc['projected_active_cards_before_rebalancing']} active, trước cân lại deck; chưa áp dụng.",
      'Các deck xuống dưới 25 nếu retire máy móc vẫn phải được xử lý trong kế hoạch riêng, không thêm filler/hạ chuẩn:',
      '', '| Deck | Hiện tại | Projection |','|---|---:|---:|']
    for deck,n in doc['underfilled_decks_if_naively_applied'].items():
        lines.append(f"| {deck} | {doc['current_deck_counts'][deck]} | {n} |")
    lines+=['','- [Lô 01](card-semantic-review-01.md) và ledger cũ giữ nguyên; lô này nối hash tới ledger trước.',
      f"- [Ledger {batch}](practice/runtime-evidence/card-semantic-review/ledger-{batch}.json) có ID và text chính xác từng cặp.",
      '- [Snapshot sàng lọc](practice/runtime-evidence/card-semantic-review/lexical-screen.json) giữ hash 88 nguồn.',
      f"- `python content/tracks/ai-eng/practice/record_card_semantic_batch.py {batch} --check` kiểm lại nguồn và kết quả đếm.",
      '- [23 migration](legacy-card-review.md) vẫn chờ duyệt; không coi continuation là đồng ý, không hỏi lại ở lô này.',
      '- Giữ mọi ID, không D1/FSRS mutation, không seed/deploy; full-track-review-complete/fully-duplicate-free vẫn false.','']
    return '\n'.join(lines)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('batch');parser.add_argument('--check',action='store_true');args=parser.parse_args()
    assert re.fullmatch(r'\d\d',args.batch) and int(args.batch)>=2
    result=derive(args.batch);target=OUT/('ledger-'+args.batch+'.json');report=ROOT/('card-semantic-review-'+args.batch+'.md')
    if args.check:
        assert read(target)==result and report.read_text(encoding='utf-8')==markdown(result)
    else:
        assert not target.exists() and not report.exists(),'Preserve earlier snapshots'
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        report.write_text(markdown(result),encoding='utf-8')
    assert all(sha(ROOT/name)==h for name,h in result['source_sha256'].items())
    print(json.dumps({k:result[k] for k in ['batch','new_pair_count','new_totals','cumulative_pair_count',
        'cumulative_totals','screened_pairs_not_reviewed','cards_in_manual_pairs','study_file_changes','applied']}))

if __name__=='__main__':main()
