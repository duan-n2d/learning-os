"""Record pending CAP/isolation/failover findings without changing learning source."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qid(domain,stem):return 's_'+hashlib.sha1(('sysdesign\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    quorum=read('quorum-recovery-assumption-check.json');isolation=read('duckdb-isolation-check.json')
    for proof in [quorum,isolation]:
        assert proof['passed'] and proof['source_edits']==proof['ids_changed']==proof['project_database_writes']==0
        assert not proof['seeded'] and not proof['deployed']
        for path,sha in proof['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha
    assert quorum['quorum_configurations_checked']==140
    assert quorum['naive_quorum']['read1']==[2,'new'] and quorum['naive_quorum']['read2']==[1,'old']
    assert not quorum['repaired_schedule']['general_linearizability_proved']
    assert not quorum['hypothetical_recovery']['actual_failover_drill']
    assert isolation['write_skew']['both_transactions_committed'] and isolation['write_skew']['final_rows']==[[1,False],[2,False]]
    assert isolation['snapshot']==dict(before_other_commit=10,after_other_commit_in_same_transaction=10,after_new_transaction=20,dirty_read_observed=False)
    assert isolation['same_row_write_conflict']['type']=='TransactionException' and isolation['connections_closed']==3
    checks=read('consistency-review-validation.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:
        assert row['exit_code']==0 and hashlib.sha256((R/row['log']).read_bytes()).hexdigest()==row['log_sha256']

    md=(R/'consistency-question-proposals.md').read_text(encoding='utf-8')
    parts=re.split(r'\n## (data|reliability) Q(\d+)\n',md)
    blocks={(parts[i],int(parts[i+1])):parts[i+2] for i in range(1,len(parts),3)}
    assert set(blocks)=={('data',18),('data',20),('data',24),('reliability',3)}
    proposals=[]
    for (domain,number),block in blocks.items():
        source=yaml.safe_load((R/'questions'/(domain+'.yaml')).read_text(encoding='utf-8'))
        assert source['domain']==domain
        old=source['questions'][number-1];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',block)[1]
        if number==20 and domain=='data':proposed['stem']=re.search(r'- Stem đề xuất: “([^”]+)”',block)[1]
        assert old['options']==proposed['options'] and old['answer']==proposed['answer']
        old_id=qid(domain,old['stem']);assert old_id in block
        proposals.append(dict(domain=domain,number=number,old_id=old_id,proposed_id=qid(domain,proposed['stem']),
            old=old,proposed=proposed,changed_fields=[k for k in old if old[k]!=proposed[k]],
            id_change_required=old['stem']!=proposed['stem'],approval_received=False,applied=False))
    sources={p:sha for p,sha in quorum['source_sha256'].items() if p.startswith('questions/')}
    write(E/'consistency-question-proposals.json',dict(scope='Pending explicit question proposals only',source_sha256=sources,
        rows=proposals,proposed_stem_changes=1,applied_source_edits=0,ids_changed=0,seeded=False,deployed=False))

    reviewed_cards=[]
    for filename in ['sd-data-storage','sd-comm-reliability']:
        doc=yaml.safe_load((R/'decks'/(filename+'.yaml')).read_text(encoding='utf-8'))
        if filename=='sd-data-storage':
            cards=[c for c in doc['cards'] if set(c.get('tags',[]))&{'cap','consistency','quorum','transaction','isolation'}]
        else:
            names={'Single point of failure (SPOF)','Availability: các số chín','Active-passive vs active-active','RTO và RPO','Split-brain','Fencing'}
            cards=[c for c in doc['cards'] if c['front'] in names];assert len(cards)==6
        reviewed_cards.extend(dict(deck=doc['id'],id='s_'+hashlib.sha1((doc['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],
                                   front=c['front'],source_row=c,changed=False) for c in cards)
    write(E/'consistency-card-review.json',dict(scope='Related cards read with pending findings;not two complete deck reviews',
        source_sha256={p:sha for p,sha in quorum['source_sha256'].items() if p.startswith('decks/')},rows=reviewed_cards,
        reviewed=len(reviewed_cards),ids_changed=0,source_edits=0,accepted_complete=False))

    ledger=read('technical-lecture-review-ledger.json');rows={row['slug']:row for row in ledger['rows']}
    for row in rows.values():assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,steps,checks_count in [('cap-consistency',8,4),('transactions-isolation',9,4),('redundancy-failover',7,3)]:
        p=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        assert len(doc['steps'])==steps and len(doc['check'])==checks_count
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),steps=steps,checks=checks_count,
            review_report='consistency-isolation-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==17 and sum(row['steps'] for row in rows.values())==134
    assert all((R/row['review_report']).is_file() for row in rows.values())
    ledger.update(scope='Seventeen current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=17,reviewed_steps=134,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['consistency_isolation_review']=dict(lessons=3,steps=24,checks=11,related_questions_read=10,related_cards_read=len(reviewed_cards),
        source_changed=False,ids_changed=0,actual_duckdb_snapshot_and_write_skew_verified=True,duckdb_version=isolation['duckdb_version'],
        quorum_counterexample_verified=True,postgresql_runtime_verified=False,cassandra_runtime_verified=False,
        actual_failover_drill=False,new_question_proposals=4,new_proposed_stem_changes=1,technical_corrections_applied=False,
        validation=checks,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=17;status['technical_review_steps_with_pending_findings']=134
    status['pending_question_proposal_count']=11;status['pending_question_stem_change_count']=2;status['full_track_review_complete']=False
    write(p,status)
    p=R/'review-progress.md';text=p.read_text(encoding='utf-8');marker='## 2026-12-04 — review CAP, transaction/isolation và dự phòng'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/24 step/11 check, data Q18–Q24, reliability Q1–Q3 và '+str(len(reviewed_cards))+' thẻ liên quan. Chạy DuckDB '+isolation['duckdb_version']+' thật: snapshot ổn định, write skew của hai transaction khác dòng, xung đột khi cùng sửa một dòng. Kiểm 140 cấu hình giao tập và phản ví dụ quorum bằng SQLite riêng; RTO/RPO chỉ kiểm số học giả định, chưa diễn tập failover thật. [Báo cáo theo từng bước](consistency-isolation-review-findings.md).\n\nTổng **17/30 learn, 134/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Bốn đề xuất câu mới chưa áp dụng; cộng các lô trước thành 11 đề xuất, hai stem data Q4/Q20 cần duyệt ID. Không thay bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn chờ xử lý.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=17,reviewed_steps=134,new_checks_reviewed=11,related_cards_reviewed=len(reviewed_cards),
        pending_question_proposals=11,pending_stem_changes=2,source_edits=0,ids_changed=0,full_track_complete=False,
        proposed_id_changes=[dict(old=row['old_id'],new=row['proposed_id']) for row in proposals if row['id_change_required']])))

if __name__=='__main__':main()
