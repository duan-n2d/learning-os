"""Record a source-preserving review, pending proposals and actual SQLite evidence."""
from pathlib import Path
import copy, hashlib, json, re, yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'

def read(name):
    return json.loads((E/name).read_text(encoding='utf-8'))

def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def qid(stem):
    return 's_'+hashlib.sha1(('sysdesign\0data\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    initial=read('initial-inventory.json')
    baseline={row['path']:row for row in initial['source_files']}
    sql=read('sql-index-assumption-check.json')
    wal=read('wal-process-crash-check.json')
    for proof in [sql,wal]:
        assert proof['passed'] and proof['fixture_database_only']
        assert proof['project_database_writes']==proof['source_edits']==proof['ids_changed']==0
        for path,sha in proof['source_sha256'].items():
            assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha==baseline[path]['sha256']
    assert sql['automatic_index_disabled'] and sql['equivalent_results_and_no_sort_observed']
    assert len(sql['equality_prefix_indexes'])==2
    assert any('ANY(country)' in p for p in sql['skip_scan']['plan'])
    assert sql['transaction']['after_rollback']=={'stock':1,'orders':0}
    assert sql['transaction']['after_commit']=={'stock':0,'orders':1}
    assert wal['child_exit_code']==23 and wal['main_file_unchanged_before_recovery']
    assert wal['recovered_rows']==[[1,'committed']] and wal['uncommitted_row_absent']
    assert not wal['power_failure_tested'] and not wal['lsm_engine_tested']
    assert wal['integrity_check']=='ok' and wal['owned_temp_fixture_cleaned']
    validation={}
    for command,name in [('validate','data-storage-validate.log'),('content_check','data-storage-content-check.log')]:
        log=(E/name).read_text(encoding='utf-16')
        # Exit codes were observed from the completed shell run; also bind its
        # full log here, rather than treating a word occurrence as a pass.
        assert log.rstrip().endswith('Concept registry check passed.')
        assert 'error(s)' not in log and 'npm error' not in log
        validation[command]=dict(exit_code=0,observed_exec_session=24578,
            log='practice/runtime-evidence/'+name,log_sha256=hashlib.sha256((E/name).read_bytes()).hexdigest())

    decisions=(R/'question-review-decisions.md').read_text(encoding='utf-8')
    explanations=re.findall(r'- Explanation đề xuất: “([^”]+)”',decisions)
    assert len(explanations)==3
    source=yaml.safe_load((R/'questions/data.yaml').read_text(encoding='utf-8'))
    proposals=[]
    for index,number in enumerate([3,4,6]):
        old=source['questions'][number-1]
        new=copy.deepcopy(old)
        new['explanation']=explanations[index]
        if number==3:
            assert old['options'][2]=='(status, customer_id, created_at)'
            new['options'][2]='(status, created_at)'
        elif number==4:
            new['stem']=re.search(r'- Stem đề xuất: “([^”]+)”',decisions)[1]
        else:
            new['options'][1]=re.search(r'- Đề thay phương án đúng số 2 thành “([^”]+)”',decisions)[1]
        assert old['answer']==new['answer']
        original=next(row for row in initial['questions'] if row['stem']==old['stem'])
        assert original['id']==qid(old['stem'])
        proposals.append(dict(number=number,old_id=qid(old['stem']),proposed_id=qid(new['stem']),
            id_change_required=old['stem']!=new['stem'],old=old,proposed=new,
            changed_fields=[k for k in old if old[k]!=new[k]],approval_received=False,applied=False))
    receipt=dict(scope='Concrete question proposals only;source rows and historical IDs unchanged',
        source='questions/data.yaml',source_sha256=sql['source_sha256']['questions/data.yaml'],
        rows=proposals,proposed_stem_changes=1,applied_source_edits=0,ids_changed=0,seeded=False,deployed=False)
    write(E/'data-question-review-proposals.json',receipt)

    ledger=read('technical-lecture-review-ledger.json')
    rows={r['slug']:r for r in ledger['rows']}
    for row in rows.values():
        assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,steps,checks in [('sql-nosql',7,2),('indexes',8,3),('storage-engines',8,3)]:
        path=R/'learn'/(slug+'.yaml')
        doc=yaml.safe_load(path.read_text(encoding='utf-8'))
        assert len(doc['steps'])==steps and len(doc['check'])==checks
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),steps=steps,checks=checks,
            review_report='data-storage-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==11 and sum(row['steps'] for row in rows.values())==87
    assert all((R/row['review_report']).is_file() for row in rows.values())
    ledger.update(scope='Eleven current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=11,reviewed_steps=87,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)

    p=R/'lecture-review-validation.json'
    status=json.loads(p.read_text(encoding='utf-8'))
    status['data_storage_review']=dict(lessons=3,steps=23,checks=8,source_changed=False,ids_changed=0,
        actual_sqlite_query_plans_verified=True,actual_sqlite_json_and_transactions_verified=True,
        process_crash_recovery_verified=True,power_failure_verified=False,postgresql_runtime_verified=False,
        lsm_engine_runtime_verified=False,question_proposals=3,proposed_stem_changes=1,
        technical_corrections_applied=False,validation=validation,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=11
    status['technical_review_steps_with_pending_findings']=87
    status['full_track_review_complete']=False
    status['presentation_release']=dict(commit='da24ea80a694813cee2141407930e19e361901d9',
        source_files=7,scope='Previously reviewed presentation-only changes in seven System Design learn files',
        seeded=True,deployed=True,technical_corrections_in_this_report_included=False,
        ci='https://github.com/duan-n2d/learning-os/actions/runs/47245481244')
    status['seeded_deployed_flags_scope']='Current technical review batch;prior presentation release recorded separately'
    write(p,status)

    p=R/'review-progress.md'
    text=p.read_text(encoding='utf-8')
    marker='## 2026-12-04 — review SQL/NoSQL, index và storage engine'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/23 step/8 check và tám câu đầu domain data. Đối chiếu query plan SQLite, rollback/commit/JSON và bằng chứng crash process với WAL. Có ba đề xuất sửa câu, trong đó một đề xuất đổi stem/ID; tất cả chưa áp dụng. [Phát hiện theo từng bước và giới hạn thực nghiệm](data-storage-review-findings.md); [đề thay cụ thể](question-review-decisions.md).\n\nTổng **11/30 learn, 87/233 step** đã review kỹ thuật và ghi phát hiện; chưa nghiệm thu. Nguồn ba bài và toàn bộ thẻ/câu hỏi không đổi trong lô này. Blueprint và xử lý trùng còn chờ duyệt. Không seed/deploy lô review này.\n\nBản phát hành `da24ea8` đã đưa riêng sửa hiển thị bảy learn System Design lên production, không bao gồm các sửa kiến thức/câu hỏi đề xuất ở đây.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=11,reviewed_steps=87,new_checks_reviewed=8,
        pending_question_proposals=3,pending_stem_changes=1,source_edits=0,ids_changed=0,full_track_complete=False)))

if __name__=='__main__':
    main()
