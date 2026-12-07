"""Historical pre-approval proposal generator.

The user approved option B and source implementation is now present. Use
compare_legacy_card_ids.py for the current ID comparison; this old generator
must not overwrite its pre-approval evidence/report.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import subprocess
import yaml

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
E=ROOT/'practice/runtime-evidence'
BASE='b4de008341de3651021f26a65cfc8fd8ad2709c4'
FIELDS=['back','example','reading','tags']
registry=json.loads((REPO/'content/identities/cards.json').read_text(encoding='utf-8'))
if registry.get('approval'):
    raise SystemExit('Superseded after approval: use practice/compare_legacy_card_ids.py; do not rewrite pre-approval evidence.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sid(deck,front):return 's_'+hashlib.sha1((deck+'\0'+front.strip()).encode()).hexdigest()[:16]
def gitdeck(revision,deck):
    result=subprocess.run(['git','show',revision+':content/tracks/ai-eng/decks/'+deck+'.yaml'],
        cwd=REPO,capture_output=True)
    return yaml.safe_load(result.stdout.decode('utf-8')) if result.returncode==0 else None
def display(value):
    return '— (không có)' if value is None else json.dumps(value,ensure_ascii=False) if isinstance(value,list) else str(value)
def cell(value):return display(value).replace('|','\\|').replace('\n','<br>')

def derive():
    chain=read(E/'content-review-chain.json')
    assert all(sha(ROOT/p)==h for p,h in chain['source_sha256'].items())
    seed=(REPO/'scripts/seed.mjs').read_text(encoding='utf-8')
    assert 'const id = `s_${hash(d.id, front)}`' in seed
    assert "parts.join('\\u0000')" in seed
    notes=read(ROOT/'legacy-card-review-notes.json')
    entries=[line.strip('|').split('|') for line in (ROOT/'card-migration-map.md').read_text(encoding='utf-8').splitlines() if line.startswith('|s_')]
    assert len(entries)==len(notes['rows'])==23
    original={deck:gitdeck(BASE,deck) for deck in ['ai-agents-mcp-graph','ai-llm-rag','ai-career-llmops']}
    current={p.stem:yaml.safe_load(p.read_text(encoding='utf-8')) for p in (ROOT/'decks').glob('*.yaml')}
    rows=[]
    for number,((oldid,olddeck,newid,newdeck,front),note) in enumerate(zip(entries,notes['rows']),1):
        assert number==note['number'] and front==note['front']
        old=next(c for c in original[olddeck]['cards'] if c['front']==front)
        new=next(c for c in current[newdeck]['cards'] if c['front']==front)
        old_target=original.get(newdeck)
        canonical=next((c for c in old_target['cards'] if c['front']==front),None) if old_target else None
        assert sid(olddeck,front)==oldid and sid(newdeck,front)==newid
        # The bounded releases deliberately excluded these records: prove Git HEAD still has the legacy sources.
        head=gitdeck('HEAD',olddeck)
        assert next(c for c in head['cards'] if c['front']==front)==old
        if canonical:
            target_head=gitdeck('HEAD',newdeck)
            assert next(c for c in target_head['cards'] if c['front']==front)==canonical
        kind='duplicate-to-existing-canonical' if canonical else 'move-to-optional-deck'
        changes={f:dict(old=old.get(f),legacy_target=canonical.get(f) if canonical else None,
                       reviewed=new.get(f),changed=old.get(f)!=new.get(f)) for f in FIELDS}
        rows.append(dict(number=number,front=front,old_id=oldid,old_deck=olddeck,
            current_hash_id=newid,current_deck=newdeck,kind=kind,legacy_canonical_existed=canonical is not None,
            legacy_original=old,legacy_canonical=canonical,current_reviewed=new,fields=changes,
            changed_fields=[f for f in FIELDS if changes[f]['changed']],
            classification=note['classification'],reason=note['reason'],requested_default='A',
            proposed=note['proposal'],proposal_reason=note['proposal_reason'],approval_received=False,applied=False,
            proposed_active_id=newid if canonical else oldid,
            proposed_identity_action='Alias redundant old ID to already-existing canonical; retain original state/log rows.' if canonical else 'Keep legacy old ID active in optional deck; pin seed identity instead of creating the location hash ID.'))
    assert Counter(r['kind'] for r in rows)=={'move-to-optional-deck':14,'duplicate-to-existing-canonical':9}
    assert len({r['current_hash_id'] for r in rows if r['legacy_canonical_existed']})==8
    assert all(not r['fields']['reading']['changed'] for r in rows)
    legacy_ids={sid(deck,c['front']) for deck,doc in original.items() for c in doc['cards']}
    current_ids={sid(deck,c['front']) for deck,doc in current.items() for c in doc['cards']}
    effective=set(current_ids)
    moves=[r for r in rows if r['kind']=='move-to-optional-deck']
    for row in moves:
        assert row['current_hash_id'] in effective and row['old_id'] not in effective
        effective.remove(row['current_hash_id']);effective.add(row['old_id'])
    retired={r['old_id'] for r in rows if r['legacy_canonical_existed']}
    assert len(effective)==324 and effective & retired==set()
    assert legacy_ids <= effective|retired
    assert len(legacy_ids)==167 and len(legacy_ids & effective)==158 and len(retired)==9
    assert len(effective-legacy_ids)==166
    return dict(base_commit=BASE,git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        input_map_sha256=sha(ROOT/'card-migration-map.md'),notes_sha256=sha(ROOT/'legacy-card-review-notes.json'),
        protected_source_sha256=chain['source_sha256'],seed_script_sha256=sha(REPO/'scripts/seed.mjs'),
        helper_sha256=sha(Path(__file__)),rows=rows,
        summary=dict(rows=23,moves=14,redundant_ids=9,duplicate_front_groups=8,reading_changes=0,
            changes_caused_by_back_example_reading_tags=0,default_requested='A',proposed_B_pending=23,
            classification_counts=dict(Counter(r['classification'] for r in rows))),
        identity_simulation=dict(scope='Set arithmetic only, not a D1 migration or SRS simulation.',legacy_id_count=167,
            legacy_ids_kept_active=158,legacy_ids_retained_as_inactive_aliases=9,new_curriculum_ids=166,
            projected_active_cards=324,projected_physical_ids_if_all_legacy_rows_retained=333,
            legacy_ids_deleted=0,legacy_ids_renamed=0,unnecessary_new_hash_ids_suppressed=14,
            caveat='Only these 23 cases; later semantic decisions may change the active-card total. Existing D1 states/alias collisions not inspected here.'),
        approval_received=False,applied=False,seeded=False,project_database_reads=0,project_database_writes=0)

def markdown(doc):
    lines=['# Đối chiếu chi tiết 23 trường hợp ID thẻ gốc','',
      'Bản gốc: `'+BASE+'`; bản đối chiếu hiện hành theo manifest first pass 324 thẻ.',
      'Đây là báo cáo/đề xuất, không phải quyết định đã duyệt, migration SQL hoặc thay đổi deck.', '',
      '## Kết luận về nguyên nhân ID','',
      '- ID seed là hash của `deck_id + NUL + front.trim()`. Sửa back/example/reading/tags không đổi ID.',
      '- 14 hàng chuyển sang deck graph tùy chọn; 9 hàng bỏ bản dư về 8 canonical đã có trong Git gốc.',
      '- Cả 23 reading đều không đổi (đều vắng ở bản nguồn). Tags chỉ khác ở 9 hàng canonical hóa;',
      '  14 thẻ graph giữ tags. Back/example được sửa qua review, không phải nguyên nhân identity đổi.',
      '- Script xác nhận 23 bản nguồn trong HEAD còn đúng nguyên văn bản gốc; không suy điều này là đã đọc D1 production.', '',
      '## Mặc định A và đề xuất B cần duyệt','',
      'A theo yêu cầu ban đầu: hoàn nguyên nội dung cũ, đưa bản sửa vào thẻ mới. Tôi không coi đề xuất dưới đây',
      'là đã được bạn cho phép thay mặc định A. Tuy nhiên, làm A thành hai thẻ học cùng mục tiêu sẽ xung đột',
      'với yêu cầu sau “không chấp nhận trùng”; với 9 bản dư còn khôi phục chính các bản trùng cũ.',
      'Hoàn nguyên câu chữ cũng không khôi phục ID nếu vẫn để thẻ ở deck khác.', '',
      'Vì vậy tôi kiến nghị B cho từng hàng, với hai đường xử lý khác nhau:',
      '14 thẻ chuyển deck giữ **ID gốc**, chỉ cập nhật deck/nội dung qua cơ chế seed identity bền;',
      '9 bản dư alias về canonical đã có, giữ bản ghi/lịch sử gốc ở trạng thái không phát lại thành thẻ học.',
      'Giữ nguyên văn cũ trong hồ sơ audit, không cần một thẻ học trùng để giữ lịch sử sửa.',
      'B chưa được áp dụng. Không tự gộp thông số FSRS hoặc đổi front đang chờ duyệt.', '',
      '## Bảng từng thẻ','',
      '| # | Front | Loại ID | Trường đổi | Nhận định bản cũ | Đề xuất và lý do |',
      '|---|---|---|---|---|---|']
    for r in doc['rows']:
        kind='chuyển deck' if r['kind']=='move-to-optional-deck' else 'bản dư → canonical'
        lines.append(f"| {r['number']} | {cell(r['front'])} | {kind} | {', '.join(r['changed_fields'])}; reading không đổi | {cell(r['classification'])}. {cell(r['reason'])} | **B, chờ duyệt**. {cell(r['proposal_reason'])} |")
    lines += ['', '## Old/new nguyên văn và ID từng trường hợp','',
      'Cột canonical gốc giúp phân biệt thay đổi nội dung với việc chọn một thẻ đã tồn tại.',
      'Ở 14 thẻ chuyển deck, canonical gốc chưa có. Các ô back/example dưới đây giữ nguyên văn để kiểm lại.', '']
    for r in doc['rows']:
        lines += [f"### {r['number']}. {r['front']}",'',
          f"Nguồn: `{r['old_deck']}` / `{r['old_id']}`. Đích curriculum: `{r['current_deck']}` / hash `{r['current_hash_id']}`.",
          f"ID active đề xuất sau xử lý: `{r['proposed_active_id']}`; chưa áp dụng.",'',
          '| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |',
          '|---|---|---|---|']
        for f in FIELDS:
            vals=r['fields'][f]
            lines.append('| '+f+' | '+cell(vals['old'])+' | '+(cell(vals['legacy_target']) if r['legacy_canonical_existed'] else 'chưa có thẻ đích')+' | '+cell(vals['reviewed'])+' |')
        lines += ['',r['classification']+': '+r['reason'],'']
    lines += ['## Thiết kế migration đề xuất, chưa viết code áp dụng','',
      '1. Identity map bên ngoài YAML đã duyệt gắn `(deck đích, front)` của 14 thẻ vào ID gốc.',
      '   Seed hiện chỉ tính hash vị trí và ON CONFLICT không cập nhật deck_id; cần sửa có guard cho đúng',
      '   các hàng source=seed/old-deck/front được duyệt, không bật di chuyển tùy ý cho thẻ user/import.',
      '   Nếu ID hash mới đã có trên D1, dừng preflight để xử lý collision/state riêng, không đoán là trống.',
      '2. Với 9 bản dư, giữ hàng cards/card_state/review_log gốc và quan hệ alias về 8 canonical.',
      '   Ẩn alias khỏi mọi danh sách/queue/count/search; suspended đơn lẻ chưa đủ vì có thể được bật lại.',
      '   Client cũ gửi review cho alias cần báo đổi target/refresh có kiểm, không âm thầm chấm thẻ khác.',
      '3. Không DELETE bản dư: schema hiện có ON DELETE CASCADE từ card_state/review_log.',
      '   Không lấy stability/reps mới nhất để đoán trạng thái FSRS tốt nhất, không ghi đè state canonical.',
      '   Nếu cả hai có state, giữ từng bản lịch sử; cách chọn lịch active hoặc khởi tạo lại cần bạn chốt.',
      '   Hàng 2 và 23 cùng alias về một canonical, phải kiểm cả ba state nếu tồn tại.',
      '4. Test trên bản sao D1: các ID gốc vẫn tồn tại, 14 thẻ active giữ ID, 9 bản dư không hiện trong UI,',
      '   raw lịch sử giữ nguyên, alias không tạo vòng, seed chạy lại không tạo thêm thẻ và không sửa user/import.',
      '   Thử collision, một/hai/nhiều state, client cũ và rollback; không gọi set arithmetic là SRS migration test.',
      '5. Sau duyệt mới áp dụng, chạy `npm run validate && npm run content:check`, và script so ID theo hai lớp:',
      '   physical legacy IDs và active learner IDs. Báo riêng alias/retirement và curriculum mới;',
      '   không ghi “0 thay đổi” chung để che 9 bản bị ẩn khỏi active set hoặc 14 hash vị trí bị thay bằng ID gốc.', '',
      '## Mô phỏng identity, chưa chạy D1','',
      'Git gốc có 167 ID: đề xuất giữ 158 active và 9 alias lịch sử; curriculum mới có thêm 166 thẻ.',
      'Dự kiến 324 thẻ học active và 333 ID vật lý nếu giữ đủ bản cũ. Không xóa/đổi tên 167 ID gốc;',
      '14 hash vị trí không cần được tạo. Đây chỉ là phép đối chiếu tập ID cho 23 trường hợp, chưa kiểm D1/SRS,',
      'và số active có thể đổi tiếp nếu các nhóm semantic mới được duyệt xử lý.', '',
      '## Bằng chứng/phạm vi','',
      '- [JSON đầy đủ](practice/runtime-evidence/legacy-card-review.json) có old/canonical/current, delta, hash và mô phỏng ID.',
      '- [Map 23 ID](card-migration-map.md) giữ nguyên; [first pass](card-first-pass-review.md) không bị viết lại.',
      '- [Graph thực thi](practice/runtime-evidence/optional-card-review/native-references.json) kiểm label, RDF, Cypher và SQL baseline.',
      '- [Eval B6](b6-card-review.md) phân biệt unsupported/correctness, scope chi phí và mẫu số.',
      '- [Schema gốc](../../../migrations/0001_init.sql) có FK cascade; [seed](../../../scripts/seed.mjs) cho thấy identity và ON CONFLICT.',
      '- Các giới hạn chi phí/GraphRAG là điều kiện cần đo, không nhận đã benchmark model/provider hoặc biết trạng thái luật/permission trên corpus thật.',
      '- Không đọc/ghi D1 trong lượt đối chiếu này; không đổi file học, không seed, không áp migration hoặc gộp lịch sử.', '',
      'Điểm cần bạn quyết: có thay mặc định A bằng thiết kế B ở trên cho 14 thẻ chuyển deck và 9 bản dư hay không;',
      'nếu canonical và bản dư đều đã học, chọn giữ lịch active canonical hay một quy tắc khác được kiểm trên snapshot.', '']
    return '\n'.join(lines)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=derive();target=E/'legacy-card-review.json';report=ROOT/'legacy-card-review.md'
    if args.check:
        assert read(target)==result
        assert report.read_text(encoding='utf-8')==markdown(result)
    else:
        assert not target.exists() and not report.exists(),'Preserve the reviewed report snapshot'
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        report.write_text(markdown(result),encoding='utf-8')
    assert all(sha(ROOT/p)==h for p,h in result['protected_source_sha256'].items())
    print(json.dumps(dict(passed=True,rows=23,moves=14,redundant_ids=9,reading_changes=0,
        protected_study_files=88,study_file_changes=0,identity_simulation=result['identity_simulation'],applied=False)))

if __name__=='__main__':main()
