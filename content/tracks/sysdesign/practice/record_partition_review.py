"""Bind pending reviews/proposals to current source and independently produced evidence."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qid(stem):return 's_'+hashlib.sha1(('sysdesign\0data\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    mapping=read('partition-mapping-check.json');replication=read('replication-contract-check.json')
    for proof in [mapping,replication]:
        assert proof['passed'] and proof['source_edits']==proof['ids_changed']==proof['project_database_writes']==0
        assert not proof['seeded'] and not proof['deployed']
        for path,sha in proof['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha
    assert mapping['ring_add']['moved']==128 and mapping['skewed_add']['moved']==600
    assert mapping['replica_selection']['distinct_physical_owners']==['A','B','C']
    assert mapping['dictionary_migration']['missing_after_routing_change']==128
    assert mapping['dictionary_migration']['missing_after_copy']==0
    assert replication['fixed_time_pin']['stale_after_expiry']
    assert replication['receipt_vs_apply']['applied_version_before_apply']==0
    assert replication['fencing_guard']['old_owner_updates']==0
    assert replication['version_barrier_routing']['missing_version_after_promotion']==['unavailable',None]
    assert replication['connections_closed']==3 and not replication['postgres_mysql_replication_tested']
    checks=read('partition-review-validation.json');assert checks['passed'] and len(checks['commands'])==2
    for result in checks['commands']:
        assert result['exit_code']==0 and hashlib.sha256((R/result['log']).read_bytes()).hexdigest()==result['log_sha256']

    source=yaml.safe_load((R/'questions/data.yaml').read_text(encoding='utf-8'))
    markdown=(R/'replication-question-proposals.md').read_text(encoding='utf-8')
    sections=re.split(r'\n## Data Q(\d+) [^\n]+\n',markdown)
    blocks={int(sections[i]):sections[i+1] for i in range(1,len(sections),2)}
    assert set(blocks)=={10,14,15,17};proposals=[]
    for number in sorted(blocks):
        old=source['questions'][number-1];proposed=copy.deepcopy(old);block=blocks[number]
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',block)[1]
        if number in [10,15]:proposed['options'][1]=re.search(r'- Phương án đúng số 2 đề xuất: “([^”]+)”',block)[1]
        elif number==17:
            for option in [1,4]:proposed['options'][option-1]=re.search(r'- Option số '+str(option)+r' đề xuất: “([^”]+)”',block)[1]
        assert old['stem']==proposed['stem'] and old['answer']==proposed['answer']
        old_id=qid(old['stem']);assert old_id in block
        proposals.append(dict(number=number,old_id=old_id,proposed_id=qid(proposed['stem']),old=old,proposed=proposed,
            changed_fields=[k for k in old if old[k]!=proposed[k]],id_change_required=False,approval_received=False,applied=False))
    write(E/'replication-question-proposals.json',dict(scope='Pending non-stem options/explanation corrections only',source='questions/data.yaml',
        source_sha256=mapping['source_sha256']['questions/data.yaml'],rows=proposals,ids_changed=0,source_edits=0,applied=False,seeded=False,deployed=False))
    deck=yaml.safe_load((R/'decks/sd-data-storage.yaml').read_text(encoding='utf-8'))
    tags={'replication','sharding','consistent-hashing'};cards=[c for c in deck['cards'] if set(c.get('tags',[]))&tags]
    reviewed_cards=[dict(id='s_'+hashlib.sha1((deck['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],front=c['front'],source_row=c,changed=False) for c in cards]
    write(E/'replication-card-review.json',dict(scope='Related tagged cards read with pending technical findings,not accepted full deck',
        deck=deck['id'],source_sha256=mapping['source_sha256']['decks/sd-data-storage.yaml'],rows=reviewed_cards,reviewed=len(reviewed_cards),
        ids_changed=0,source_edits=0,full_deck_review_complete=False))

    ledger=read('technical-lecture-review-ledger.json');rows={r['slug']:r for r in ledger['rows']}
    for row in rows.values():assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,steps in [('replication',8),('sharding',7),('consistent-hashing',8)]:
        path=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(path.read_text(encoding='utf-8'))
        assert len(doc['steps'])==steps and len(doc['check'])==3
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),steps=steps,checks=3,
            review_report='replication-partition-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==14 and sum(r['steps'] for r in rows.values())==110
    assert all((R/r['review_report']).is_file() for r in rows.values())
    ledger.update(scope='Fourteen current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=14,reviewed_steps=110,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['partition_replication_review']=dict(lessons=3,steps=23,checks=9,related_questions_read=9,related_cards_read=len(reviewed_cards),
        source_changed=False,ids_changed=0,deterministic_mapping_verified=True,sqlite_protocol_counterexamples_verified=True,
        vendor_replication_runtime_verified=False,cluster_migration_verified=False,new_question_proposals=4,new_proposed_stem_changes=0,
        technical_corrections_applied=False,validation=checks,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=14;status['technical_review_steps_with_pending_findings']=110
    status['pending_question_proposal_count']=7;status['pending_question_stem_change_count']=1;status['full_track_review_complete']=False
    write(p,status)
    p=R/'review-progress.md';text=p.read_text(encoding='utf-8');marker='## 2026-12-04 — review replication, sharding và consistent hashing'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/23 step/9 check, Q9–Q17 domain data và '+str(len(reviewed_cards))+' thẻ cùng tag trong sd-data-storage. Kiểm ánh xạ mod/vòng/vnode, replica khác máy và copy dữ liệu bằng fixture xác định; dùng SQL thật trong SQLite riêng để minh họa lag, receipt/apply, thiếu ghi sau promote và epoch guard. Chưa kiểm cluster PostgreSQL/MySQL/Cassandra/Redis thật. [Review từng bước và kết quả](replication-partition-review-findings.md).\n\nTổng **14/30 learn, 110/233 step** có review kỹ thuật/ghi phát hiện, chưa nghiệm thu. Bốn đề xuất Q10/Q14/Q15/Q17 giữ stem/ID, chưa áp dụng; cộng ba đề xuất lô trước thành bảy, chỉ Q4 đề nghị đổi stem/ID. Blueprint và xử lý trùng vẫn chờ duyệt. Không thay nguồn bài/thẻ/câu hỏi, không seed/deploy lô này.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=14,reviewed_steps=110,new_checks_reviewed=9,related_cards_reviewed=len(reviewed_cards),
        pending_question_proposals=7,pending_stem_changes=1,source_edits=0,ids_changed=0,full_track_complete=False)))

if __name__=='__main__':main()
