"""Bind authored semantic judgments to exact current cards; proposals only, no card/ID mutation."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import subprocess
import yaml

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
OUT=ROOT/'practice/runtime-evidence/card-semantic-review'
BASE='b4de008341de3651021f26a65cfc8fd8ad2709c4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def cell(s):return str(s).replace('|','\\|').replace('\n','<br>')

def derive():
    screen=read(OUT/'lexical-screen.json');decisions=read(ROOT/'card-semantic-decisions-01.json')
    assert decisions['screen_sha256']==sha(OUT/'lexical-screen.json')
    assert all(sha(ROOT/p)==h for p,h in screen['source_sha256'].items())
    cards={c['id']:c for c in screen['cards']};by_position={(c['deck'],c['number']):c for c in cards.values()}
    assert len(cards)==len(by_position)==324
    assert sorted(r['rank'] for r in decisions['ranked'])==list(range(1,71))
    legacy={}
    for deck in ['ai-llm-rag','ai-career-llmops','ai-agents-mcp-graph']:
        raw=subprocess.check_output(['git','show',BASE+':content/tracks/ai-eng/decks/'+deck+'.yaml'],cwd=REPO)
        for c in yaml.safe_load(raw.decode('utf-8'))['cards']:
            key='s_'+hashlib.sha1((deck+'\0'+c['front'].strip()).encode()).hexdigest()[:16]
            legacy[key]=dict(deck=deck,front=c['front'])
    rows=[]
    for authored in decisions['ranked']+decisions['explicit']:
        if 'rank' in authored:
            candidate=screen['candidates'][authored['rank']-1]
            left,right=cards[candidate['left']],cards[candidate['right']]
            rank=authored['rank'];score=candidate['score']
        else:
            left,right=by_position[tuple(authored['left'])],by_position[tuple(authored['right'])]
            rank=None;score=None
        assert authored['verdict'] in ['distinct','merge','revise-scope']
        assert len(authored['why'])>20 and len(authored['counterexample'])>30
        row=dict(pair_key='|'.join(sorted([left['id'],right['id']])),screen_rank=rank,lexical_score=score,
            left=left,right=right,verdict=authored['verdict'],why=authored['why'],counterexample=authored['counterexample'],
            applied=False,approval_received=False)
        if authored['verdict']=='merge':
            assert authored['keep'] in ['left','right']
            keep=left if authored['keep']=='left' else right
            retire=right if authored['keep']=='left' else left
            row.update(proposed_keep=keep['id'],proposed_retire=retire['id'],
                keep_existed_in_original_git=keep['id'] in legacy,retire_existed_in_original_git=retire['id'] in legacy,
                identity_action='Proposal only: one active learning card, preserve redundant identity/history via approved mapping; no automatic FSRS merge.')
        rows.append(row)
    assert len(rows)==len({r['pair_key'] for r in rows})==75
    totals=Counter(r['verdict'] for r in rows);assert totals=={'distinct':64,'merge':9,'revise-scope':2}
    retire={r['proposed_retire'] for r in rows if r['verdict']=='merge'}
    keep={r['proposed_keep'] for r in rows if r['verdict']=='merge'}
    assert len(retire)==9 and not retire&keep
    counts=Counter(c['deck'] for c in cards.values())
    projected=counts.copy()
    for key in retire:projected[cards[key]['deck']]-=1
    assert sum(projected.values())==315
    underfilled={deck:n for deck,n in projected.items() if n<25}
    candidates={p['key'] for p in screen['candidates']};judged={r['pair_key'] for r in rows}
    return dict(source_sha256=screen['source_sha256'],screen_sha256=sha(OUT/'lexical-screen.json'),
        decisions_sha256=sha(ROOT/'card-semantic-decisions-01.json'),helper_sha256=sha(Path(__file__)),
        scope='Manual judgments for 75 pairs, not full semantic acceptance. Lexical screening is not a semantic oracle.',
        pair_rows=rows,totals=dict(totals),manual_pair_count=75,screen_candidate_count=len(candidates),
        screened_pairs_reviewed=len(candidates&judged),screened_pairs_not_reviewed=len(candidates-judged),
        extra_manual_pairs_outside_screen=len(judged-candidates),
        cards_in_manual_pairs=len({c['id'] for r in rows for c in [r['left'],r['right']]}),
        projected_retirements=sorted(retire),current_deck_counts=dict(counts),projected_deck_counts=dict(projected),
        projected_active_cards_before_rebalancing=315,underfilled_decks_if_naively_applied=underfilled,
        deck_rebalance_approved=False,study_file_changes=0,id_changes_applied=0,applied=False,
        migration_23_approval_received=False,fully_duplicate_free=False,full_track_review_complete=False,
        seeded=False,deployed=False)

def markdown(doc):
    lines=['# Audit trùng ý thẻ — lô 01','',
      'Rà thủ công 75 cặp trên snapshot 324 thẻ: 64 cặp có mục tiêu khác, 9 cặp nên gộp,',
      '2 cặp cần đổi phạm vi kiến thức để có bài kiểm độc lập. **Chưa thay thẻ, ID hoặc SRS.**','',
      '## Cách chọn và giới hạn','',
      'Sàng lọc TF-IDF từ vựng cho đủ 52.326 cặp, chọn 782 ứng viên bằng threshold 0,15',
      'hoặc top-2 neighbor của từng thẻ. Chọn từ vựng không chứng minh đủ recall semantic.',
      'Lô này đọc top 70 và 5 cặp bổ sung theo nội dung; không suy đã review đủ 52.326 cặp.',
      f"Còn {doc['screened_pairs_not_reviewed']} ứng viên sàng lọc chưa có quyết định trong lô này; "
      f"{doc['extra_manual_pairs_outside_screen']} cặp review bổ sung nằm ngoài danh sách ứng viên.",
      'Ví dụ cặp giống chữ nhất là TP/FP vẫn phải giữ: một ca là dương thật, một ca là âm thật.',
      'Mỗi quyết định dưới đây có lý do và tình huống phân biệt. Không gộp chỉ vì cùng deck/chủ đề,',
      'cũng không giữ hai định nghĩa cùng mục tiêu chỉ vì nằm ở hai bậc khác nhau.','',
      '## Chín cặp đề xuất một thẻ học chuẩn','',
      '| Giữ đề xuất | Bản dư đề xuất | Vì sao cùng mục tiêu | Kiểm bằng cùng một tình huống |','|---|---|---|---|']
    for row in doc['pair_rows']:
        if row['verdict']!='merge':continue
        keep=next(c for c in [row['left'],row['right']] if c['id']==row['proposed_keep'])
        retire=next(c for c in [row['left'],row['right']] if c['id']==row['proposed_retire'])
        fmt=lambda c:f"{cell(c['front'])}<br>{c['deck']}<br>`{c['id']}`"
        lines.append('| '+fmt(keep)+' | '+fmt(retire)+' | '+cell(row['why'])+' | '+cell(row['counterexample'])+' |')
    lines+=['','Chín nhóm này **khác** 9 bản dư literal trong 23 migration gốc. Không cộng lẫn hoặc coi',
      'duyệt nhóm này là duyệt nhóm kia. Canonical ở bảng chỉ là đề xuất; JSON ghi rõ ID nào đã có',
      'trong Git gốc. Trước áp dụng cần kiểm state/collision và giữ raw lịch sử, không DELETE cascade',
      'hoặc trộn stability/reps. Đề xuất sửa front encoder cũ vẫn là gate riêng nếu giữ identity đó.','',
      '## Hai cặp cần sửa phạm vi, chưa đạt không trùng','',
      '| Cặp | Vấn đề hiện hành | Bài kiểm riêng cần có |','|---|---|---|']
    for row in doc['pair_rows']:
        if row['verdict']=='revise-scope':
            lines.append('| '+cell(row['left']['front']+' / '+row['right']['front'])+' | '+cell(row['why'])+' | '+cell(row['counterexample'])+' |')
    lines+=['','Đây là thay đổi năng lực kiểm, không chỉ đổi vài từ. Chưa sửa back/example hoặc tạo thêm thẻ',
      'trong lượt audit; receipt first pass giữ nguyên.','',
      '## Kiểm ràng buộc deck trước khi áp dụng','',
      'Nếu chỉ retire chín bản dư, số thẻ active tạm tính là 315. Nhưng sẽ có deck dưới 25 thẻ:',
      '', '| Deck | Hiện tại | Sau retire giả định |','|---|---:|---:|']
    for deck,n in doc['underfilled_decks_if_naively_applied'].items():
        lines.append(f"| {deck} | {doc['current_deck_counts'][deck]} | {n} |")
    lines+=['','Không tự thêm filler cho đủ số hoặc lặng lẽ bỏ quy tắc 25–60. Sau audit phải xem cách',
      'gộp/tái phân bổ deck có giữ ID hoặc bổ sung đúng kiến thức thiếu được chứng minh. Bảng 315 là',
      'phép đếm đề xuất trước cân lại deck, không là blueprint mới đã duyệt hoặc số content sau áp dụng.','',
      '## Từng cặp đã đọc','',
      '| Nguồn | Cặp | Kết luận | Lý do | Tình huống kiểm |','|---|---|---|---|---|']
    names={'distinct':'giữ khác mục tiêu','merge':'đề xuất gộp, chờ duyệt','revise-scope':'cần sửa phạm vi, chưa đạt'}
    for row in doc['pair_rows']:
        where='rank '+str(row['screen_rank']) if row['screen_rank'] else 'bổ sung'
        a,b=row['left'],row['right']
        pair=f"{a['deck']} #{a['number']} {a['front']} / {b['deck']} #{b['number']} {b['front']}"
        lines.append('| '+where+' | '+cell(pair)+' | '+names[row['verdict']]+' | '+cell(row['why'])+' | '+cell(row['counterexample'])+' |')
    lines+=['','## Bằng chứng và trạng thái','',
      '- [Snapshot/sàng lọc](practice/runtime-evidence/card-semantic-review/lexical-screen.json) giữ đúng text 324 thẻ và hash 88 nguồn.',
      '- [Ledger đầy đủ](practice/runtime-evidence/card-semantic-review/ledger-01.json) có ID/cặp, text, provenance Git và proposal, không mutation.',
      '- `python content/tracks/ai-eng/practice/record_card_semantic_review.py --check` tái dựng quyết định từ cùng snapshot.',
      '- [324 first pass](card-first-pass-review.md) vẫn đúng ở scope từng thẻ; không cập nhật receipt cũ để gọi là semantic đạt.',
      '- [23 migration gốc](legacy-card-review.md) vẫn chờ duyệt, chưa thực hiện. Không hỏi lại hoặc coi automatic continuation là đồng ý.',
      '- Không đọc/ghi D1, không đổi deck/front/ID, không seed/deploy. `fully_duplicate_free` và `full_track_review_complete` vẫn false.','']
    return '\n'.join(lines)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=derive();target=OUT/'ledger-01.json';report=ROOT/'card-semantic-review-01.md'
    if args.check:
        assert read(target)==result
        assert report.read_text(encoding='utf-8')==markdown(result)
    else:
        assert not target.exists() and not report.exists()
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        report.write_text(markdown(result),encoding='utf-8')
    assert all(sha(ROOT/p)==h for p,h in result['source_sha256'].items())
    print(json.dumps({key:result[key] for key in ['manual_pair_count','totals','screened_pairs_not_reviewed',
        'cards_in_manual_pairs','projected_active_cards_before_rebalancing','underfilled_decks_if_naively_applied','study_file_changes','applied']}))

if __name__=='__main__':main()
