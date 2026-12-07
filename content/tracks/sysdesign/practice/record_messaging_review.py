"""Record source-preserving message/stream reviews and reuse the existing Spark runner."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qid(stem):return 's_'+hashlib.sha1(('sysdesign\0communication\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    effects=read('message-effect-boundary-check.json');spark=read('spark-reused-results.json')
    assert effects['passed'] and effects['source_edits']==effects['ids_changed']==effects['project_database_writes']==0
    for path,sha in effects['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha
    assert effects['atomic_local']['final_cents']==100 and effects['atomic_local']['processed_rows']==1
    assert effects['separate_marker_first']['effect_cents']==0 and effects['separate_effect_first']['effect_cents']==200
    assert effects['external_http']['notification_calls_for_same_event']==2 and effects['outbox']['http_notifications']==2
    assert effects['ordered_read_concurrent_effects']['http_effect_order']==[2,1]
    assert effects['actual_loopback_http_requests']==6 and effects['http_server_closed'] and effects['sqlite_connections_closed']==4
    assert not effects['broker_runtime_tested'] and not effects['os_process_crash_tested']
    runner=R.parent/'data-eng/practice/b4_spark.py'
    assert spark['passed'] and hashlib.sha256(runner.read_bytes()).hexdigest()==spark['script_sha256']
    assert spark['spark_version']=='4.3.0' and spark['platform']=='Linux' and spark['rows_dropped_by_watermark']==1
    assert spark['closed_windows']==[['2026-01-01 00:00:00',100],['2026-01-01 00:01:00',200],['2026-01-01 00:10:00',300]]
    assert spark['batch_paid_cents']=={'EU':16000,'APAC':3000}
    assert 'BroadcastHashJoin' in spark['broadcast_plan'] and 'Exchange' in spark['shuffle_plan']
    shared={}
    for name in ['b4_spark.py','b3_cdc.py','b1_lab.py','b2_model.py']:
        p=runner.parent/name;assert p.is_file();shared['../data-eng/practice/'+name]=hashlib.sha256(p.read_bytes()).hexdigest()
    write(E/'shared-spark-review.json',dict(passed=True,scope='Reuse current data-eng Spark runner;result written in sysdesign,not a duplicated lesson',
        runner='../data-eng/practice/b4_spark.py',source_sha256=shared,spark_version=spark['spark_version'],java_version=spark['java_version'],
        local_mode='local[2]',memory_sink=True,broker_runtime_tested=False,checkpoint_restart_tested=False,
        new_result='practice/runtime-evidence/spark-reused-results.json',
        initial_attempt=dict(exit_code=1,reason='JAVA_HOME parent directory did not contain bin/java',log='practice/runtime-evidence/spark-shared-run.log'),
        corrected_attempt=dict(exit_code=0,observed_exec_session=31478,log='practice/runtime-evidence/spark-shared-rerun.log'),
        sibling_track_source_edits=0,project_database_writes=0,seeded=False,deployed=False))
    checks=read('messaging-review-validation.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:
        assert row['exit_code']==0 and hashlib.sha256((R/row['log']).read_bytes()).hexdigest()==row['log_sha256']
    source=yaml.safe_load((R/'questions/communication.yaml').read_text(encoding='utf-8'))
    md=(R/'messaging-question-proposals.md').read_text(encoding='utf-8')
    parts=re.split(r'\n## communication Q(\d+)\n',md)
    blocks={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
    assert set(blocks)=={7,8,10,11,13};proposals=[]
    for number,block in blocks.items():
        old=source['questions'][number-1];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',block)[1]
        old_id=qid(old['stem']);assert old_id in block
        assert old['stem']==proposed['stem'] and old['answer']==proposed['answer'] and old['options']==proposed['options']
        proposals.append(dict(domain='communication',number=number,old_id=old_id,proposed_id=qid(proposed['stem']),old=old,proposed=proposed,
            changed_fields=['explanation'],id_change_required=False,approval_received=False,applied=False))
    write(E/'messaging-question-proposals.json',dict(scope='Five pending explanation corrections;all source rows and IDs unchanged',
        source='questions/communication.yaml',source_sha256=effects['source_sha256']['questions/communication.yaml'],
        rows=proposals,proposed_stem_changes=0,applied_source_edits=0,ids_changed=0,seeded=False,deployed=False))
    deck=yaml.safe_load((R/'decks/sd-comm-reliability.yaml').read_text(encoding='utf-8'))
    cards=[c for c in deck['cards'] if set(c.get('tags',[]))&{'queue','pubsub','stream'}]
    reviewed=[dict(deck=deck['id'],id='s_'+hashlib.sha1((deck['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],
        front=c['front'],source_row=c,changed=False) for c in cards]
    write(E/'messaging-card-review.json',dict(scope='Tagged queue/pubsub/stream cards read with pending findings;not full deck acceptance',
        source_sha256=effects['source_sha256']['decks/sd-comm-reliability.yaml'],rows=reviewed,reviewed=len(reviewed),ids_changed=0,source_edits=0))
    ledger=read('technical-lecture-review-ledger.json');rows={row['slug']:row for row in ledger['rows']}
    for row in rows.values():assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,checks_count in [('queues',3),('pubsub-events',3),('batch-stream',4)]:
        p=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        assert len(doc['steps'])==7 and len(doc['check'])==checks_count
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),steps=7,checks=checks_count,
            review_report='messaging-stream-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==20 and sum(row['steps'] for row in rows.values())==155
    assert all((R/row['review_report']).is_file() for row in rows.values())
    ledger.update(scope='Twenty current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=20,reviewed_steps=155,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['messaging_stream_review']=dict(lessons=3,steps=21,checks=10,related_questions_read=9,related_cards_read=len(reviewed),
        source_changed=False,ids_changed=0,actual_sqlite_http_effect_boundaries_verified=True,actual_spark_runtime_verified=True,
        shared_spark_runner='../data-eng/practice/b4_spark.py',spark_version=spark['spark_version'],sibling_track_source_edits=0,
        sqs_rabbitmq_kafka_runtime_verified=False,flink_runtime_verified=False,new_question_proposals=5,new_proposed_stem_changes=0,
        technical_corrections_applied=False,validation=checks,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=20;status['technical_review_steps_with_pending_findings']=155
    status['pending_question_proposal_count']=16;status['pending_question_stem_change_count']=2;status['full_track_review_complete']=False
    write(p,status)
    p=R/'review-progress.md';text=p.read_text(encoding='utf-8');marker='## 2026-12-04 — review queue, pub/sub và batch/stream'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/21 step/10 check, communication Q6–Q14 và '+str(len(reviewed))+' thẻ cùng tag. Kiểm SQLite và HTTP loopback các khoảng lỗi dedup/side effect/outbox cùng xử lý song song đảo thứ tự. Chạy lại runner Spark 4.3.0 có sẵn ở data-eng trên WSL, lưu kết quả riêng tại sysdesign; không viết lại bài hoặc sửa nguồn data-eng. [Review chi tiết và giới hạn](messaging-stream-review-findings.md).\n\nTổng **20/30 learn, 155/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Năm đề xuất explanation mới giữ stem/ID, chưa áp dụng; tổng 16 đề xuất, hai stem Q4/Q20 vẫn chờ duyệt. Không sửa bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn còn.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=20,reviewed_steps=155,new_checks_reviewed=10,related_cards_reviewed=len(reviewed),
        pending_question_proposals=16,pending_stem_changes=2,source_edits=0,ids_changed=0,spark_version=spark['spark_version'],full_track_complete=False)))

if __name__=='__main__':main()
