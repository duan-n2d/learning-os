"""Record candidate duplicate clusters and a single effective pending proposal per source question."""
from pathlib import Path
from collections import Counter
import copy,hashlib,json,re
import yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def identity(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    total=read('technical-lecture-review-ledger.json');hashes=total['source_sha256']
    for path,digest in hashes.items():assert sha(R/path)==digest,path
    initial=read('initial-inventory.json');cards={};questions={}
    for item in initial['source_files']:
        path=item['path']
        if not path.startswith(('decks/','questions/')):continue
        old=yaml.safe_load(item['text']);doc=yaml.safe_load((R/path).read_text(encoding='utf-8'));assert old==doc,path
        if path.startswith('decks/'):
            for n,row in enumerate(doc['cards'],1):cards[(doc['id'],n)]=dict(deck=doc['id'],number=n,
                id=identity(doc['id'],row['front'].strip()),source_row=row,path=path)
        else:
            for n,row in enumerate(doc['questions'],1):questions[(Path(path).stem,n)]=dict(file=Path(path).stem,number=n,
                file_domain=doc['domain'],id=identity('dp600',doc['domain'],row['stem'].strip()),source_row=row,path=path)
    assert (len(cards),len(questions))==(291,148)
    prefixes=['foundation-ingestion','modeling-context','storage-refresh','security-lifecycle','remaining']
    effective={};origins={}
    for prefix in prefixes:
        receipt=prefix+'-question-proposals.json'
        for row in read(receipt)['rows']:
            assert row['old_id'] not in effective
            effective[row['old_id']]=copy.deepcopy(row);origins[row['old_id']]=receipt
    assert len(effective)==87 and sum(x['id_change_required'] for x in effective.values())==16
    text=(R/'dedup-question-proposals.md').read_text(encoding='utf-8')
    blocks=re.split(r'\n## (prepare-2|maintain-2|semantic-1|maintain-1|semantic-2) Q(\d+)\n',text)
    fresh=[];superseded=[]
    for i in range(1,len(blocks),3):
        name,number,body=blocks[i],int(blocks[i+1]),blocks[i+2]
        src=questions[(name,number)];old=src['source_row'];proposed=copy.deepcopy(old)
        proposed['stem']=re.search(r'- Stem đề xuất: “([^”]+)”',body)[1]
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',body)[1]
        for label,key in [('Options','options'),('Answer','answer')]:
            match=re.search(r'- '+label+r' đề xuất: ([^\n]+)',body)
            if match:proposed[key]=json.loads(match[1])
        assert old['type']==proposed['type'] and old['difficulty']==proposed['difficulty']
        if old['type']=='single':assert isinstance(proposed['answer'],int) and 0<=proposed['answer']<len(proposed['options'])
        if old['type']=='multi':assert len(proposed['answer'])==len(set(proposed['answer'])) and all(0<=a<len(proposed['options']) for a in proposed['answer'])
        row=dict(file=name,number=number,old_id=src['id'],proposed_id=identity('dp600',src['file_domain'],proposed['stem'].strip()),
            old=old,proposed=proposed,changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=True,
            approval_received=False,applied=False)
        if src['id'] in effective:
            prior=effective[src['id']];row['supersedes_receipt']=origins[src['id']]
            row['supersedes_proposed_id']=prior['proposed_id']
            superseded.append(dict(source_id=src['id'],receipt=origins[src['id']],previous=prior,replacement=row))
        else:row['supersedes_receipt']=None
        fresh.append(row);effective[src['id']]=row;origins[src['id']]='dedup-question-proposals.json'
    assert len(fresh)==7 and len(superseded)==3 and len(effective)==91
    assert sum(x['id_change_required'] for x in effective.values())==21
    new_ids=[row['proposed_id'] for row in effective.values() if row['id_change_required']]
    assert len(new_ids)==len(set(new_ids))==21 and not set(new_ids)&{x['id'] for x in questions.values()}
    assert all(not x['approval_received'] and not x['applied'] for x in effective.values())
    write(E/'dedup-question-proposals.json',dict(rows=fresh,superseded=superseded,source_edits=0,ids_changed=0,seeded=False,deployed=False))
    write(E/'effective-question-proposals.json',dict(scope='One current pending proposal per old source ID;historical receipts retained',
        rows=[dict(row,receipt=origins[sid]) for sid,row in effective.items()],unique_source_questions=91,pending_stem_changes=21,
        superseded_versions=3,approval_received=False,applied=False,source_edits=0,ids_changed=0))
    config=json.loads((R/'dedup-review-config.json').read_text(encoding='utf-8'))
    card_clusters=[];q_clusters=[]
    for row in config['card_clusters']:
        card_clusters.append(dict(key=row['key'],keep=cards[tuple(row['keep'])],proposed_archive=cards[tuple(row['archive'])],
            reason=row['reason'],approval_received=False,applied=False))
    assert len(card_clusters)==11 and len({x['proposed_archive']['id'] for x in card_clusters})==11
    assert not {x['keep']['id'] for x in card_clusters}&{x['proposed_archive']['id'] for x in card_clusters}
    for row in config['question_clusters']:
        keep=questions[tuple(row['keep'])];replace=questions[tuple(row['replace'])]
        q_clusters.append(dict(key=row['key'],keep=keep,replace=replace,proposal=effective[replace['id']],resolution=row['resolution'],
            approval_received=False,applied=False))
    assert len(q_clusters)==10
    for row in config['related_but_distinct']:
        for ref in row['refs']:assert tuple(ref) in (cards if row['kind']=='card' else questions)
    sizes=Counter(x['deck'] for x in cards.values())
    for row in card_clusters:sizes[row['proposed_archive']['deck']]-=1
    assert sum(sizes.values())==280
    write(E/'dedup-candidate-review.json',dict(scope=config['scope'],card_clusters=card_clusters,question_clusters=q_clusters,
        related_but_distinct=config['related_but_distinct'],cards_if_all_archives_approved=280,deck_sizes_if_approved=dict(sizes),
        source_card_archive_count=11,semantic_duplicates_audited=False,fully_duplicate_free=False,
        source_edits=0,ids_changed=0,seeded=False,deployed=False))
    runtime=read('dedup-reference-check.json');assert runtime['passed'] and runtime['sql_user_a_total']==150 and runtime['naive_mapping_join_total']==250
    assert runtime['sqlite_closed'] and not runtime['dax_engine_tested'] and runtime['project_database_writes']==0
    assert sha(R/runtime['reused_delta_receipt'])==runtime['reused_delta_receipt_sha256']
    sources=read('dedup-official-sources.json');assert len(sources['rows'])==4 and all(x['status']==200 for x in sources['rows'])
    checks=read('dedup-review-checks.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:assert row['exit_code']==0 and sha(R/row['log'])==row['log_sha256']
    lines=['# Trùng ý DP-600: các cụm đã đối chiếu','','Đây là review candidate clusters, không phải kết luận toàn bộ track đã hết trùng. Chưa sửa source/ID hoặc archive.','',
        '## 11 cặp thẻ: giữ một ID nguồn, đề archive một ID','','Giữ chỉ là chọn canonical source ID; các lỗi kiến thức trong keeper vẫn cần sửa trước nghiệm thu.','',
        '| Cụm | Giữ deck/#/ID | Đề archive deck/#/ID | Lý do |','|---|---|---|---|']
    for row in card_clusters:
        a,b=row['keep'],row['proposed_archive']
        lines.append(f"| {row['key']} | {a['deck']} #{a['number']} `{a['id']}` | {b['deck']} #{b['number']} `{b['id']}` | {row['reason']} |")
    lines+=['','Nếu duyệt đủ11 archive: 291→280 thẻ; lifecycle còn24, OneLake24, performance22. Nếu dùng mục tiêu25–60/deck cần thêm năm thẻ về khoảng thiếu thật sau blueprint, không bù bằng thẻ lặp/filler. Không tự chuyển deck vì deck ID tham gia tính card ID.','',
        '## 10 cụm câu hỏi và hướng tách kỹ năng','','| Cụm | Giữ | Thay | Hướng xử lý pending |','|---|---|---|---|']
    for row in q_clusters:
        a,b=row['keep'],row['replace']
        lines.append(f"| {row['key']} | {a['file']} Q{a['number']} | {b['file']} Q{b['number']} | {row['resolution']} |")
    lines+=['','## Cặp liên quan nhưng có thể giữ khi thực hiện đúng scope','','Không đánh đồng cùng concept với cùng nhiệm vụ. Các điều kiện dưới đây vẫn cần được thực hiện trong bản sửa, không nhận source hiện tại tự đạt.','',
        '| Loại | Các mục | Phân biệt cần giữ |','|---|---|---|']
    for row in config['related_but_distinct']:lines.append('| '+row['kind']+' | '+', '.join(f'{a} #{b}' for a,b in row['refs'])+' | '+row['reason']+' |')
    lines+=['','## Proposal hiện hành và bằng chứng','','[Bảy đề cụ thể](dedup-question-proposals.md) thêm bốn source questions và thay ba phiên bản cũ. Registry `practice/runtime-evidence/effective-question-proposals.json` có **91 câu nguồn duy nhất/21 stem cần duyệt**, không đếm chồng ba phiên bản superseded. Các receipt cũ vẫn giữ nguyên.','',
        'Native Delta receipt đã chạy trước đó xác nhận compaction12→1 giữ total78 và separate-table writes150/100→150/150; không rerun khi code/data không đổi. SQL WHERE EXISTS reference mới cho mapping EU/APAC total150; JOIN mapping trùng cho250. Đây không là native Fabric RLS hoặc model framing.','',
        'DAX scalar VAR/strict BLANK và model RLS additive dựa [VAR](https://learn.microsoft.com/en-us/dax/var-dax), [variable context](https://learn.microsoft.com/en-us/dax/best-practices/dax-variables), [operators](https://learn.microsoft.com/en-us/dax/dax-operator-reference), [RLS FAQ](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security). Chưa chạy engine DAX/model Fabric.','',
        '## Archive và code cần quyết riêng','','Không xóa SQL cards/history hoặc tự đồng nhất progress của hai thẻ. Static review xác nhận GET deck và DeckScreen vẫn trả/render card suspended, còn DELETE cascade card_state/review_log; bỏ khỏi YAML cũng không là retirement đã kiểm. [Review code và đề xuất riêng](archive-code-review.md) ghi phạm vi cần kiểm trước seed nếu duyệt11 archive. Lô này không sửa app/schema/migration.','',
        'Chưa được duyệt Bước0 để lập blueprint. Rà các cụm khác và nghiệm thu no-duplicate trên bản cuối vẫn còn việc; full_track_review_complete=false.','']
    (R/'semantic-duplicate-review.md').write_text('\n'.join(lines),encoding='utf-8')
    lines=['# ID đề xuất hiện hành cho bảy câu lô dedup','','Chưa áp dụng. Ba dòng supersede thay proposal cũ, không đổi source hoặc coi đã duyệt.','','| Câu | ID nguồn cũ | ID mới đề xuất | Bản đề xuất trước bị thay |','|---|---|---|---|']
    for row in fresh:lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` | {row.get('supersedes_proposed_id','—')} |")
    (R/'dedup-id-map.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    phase=dict(scope='11 card and10 question candidate clusters,not exhaustive semantic completion',source_sha256=hashes,
        card_archive_proposals=11,question_cluster_count=10,new_question_proposal_versions=7,new_distinct_source_questions=4,
        superseded_versions=3,effective_pending_question_count=91,effective_pending_stem_count=21,validation=checks,
        source_edits=0,ids_changed=0,full_track_review_complete=False,seeded=False,deployed=False,
        helper_sha256={'practice/check_dedup_reference.py':sha(R/'practice/check_dedup_reference.py')},
        report_sha256={p:sha(R/p) for p in ['semantic-duplicate-review.md','dedup-question-proposals.md','dedup-review-config.json','dedup-id-map.md','archive-code-review.md']},
        archive_static_code_sha256={p:sha(R.parents[2]/p) for p in ['worker/index.ts','src/screens/Deck.tsx','migrations/0001_init.sql','scripts/seed.mjs']},
        archive_browser_or_migration_verified=False)
    write(E/'dedup-review-ledger.json',phase)
    total.update(pending_question_proposal_count=91,pending_question_stem_change_count=21,
        effective_question_proposal_receipt='effective-question-proposals.json',pending_card_archive_count=11,
        duplicate_candidate_review_receipt='dedup-candidate-review.json',semantic_duplicates_audited=False,fully_duplicate_free=False)
    write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json';status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='first-pass-source-and-dedup-candidate-decisions-recorded-approval-and-corrections-pending',
        dedup_candidate_review=phase,cumulative_technical_review=total,full_track_review_complete=False)
    write(path,status)
    print(json.dumps(dict(card_pairs=11,question_clusters=10,effective_pending_questions=91,pending_stems=21,
        superseded_versions=3,cards_if_archives_approved=280,source_edits=0,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':main()
