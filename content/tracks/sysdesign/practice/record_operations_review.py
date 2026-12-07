"""Record pending retry/observability/deployment findings with actual runtime evidence."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qid(domain,stem):return 's_'+hashlib.sha1(('sysdesign\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    retry=read('timeout-retry-effect-check.json');trace=read('trace-observability-check.json');schema=read('schema-rollback-check.json')
    for proof in [retry,trace,schema]:
        assert proof['passed'] and proof['source_edits']==proof['ids_changed']==proof['project_database_writes']==0
        assert not proof['seeded'] and not proof['deployed']
        for path,sha in proof['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha
    assert retry['timeout']['timed_out'] and retry['timeout']['effect_committed_after_client_timeout']==1
    assert retry['nested_retries']['counts']=={'3':1,'2':3,'1':9,'leaf':27}
    assert retry['breaker']['outcomes']==['failed','failed','blocked','success']
    assert retry['http_server_stopped'] and retry['fixture_sqlite_closed']
    assert trace['trace']['client_server_child_parent_links_verified'] and trace['trace']['invalid_zero_trace_id_starts_new_trace']
    assert len(trace['trace']['spans'])==5 and trace['trace']['http_requests']==2
    assert trace['percentile_math']['combined_p99']==1 and trace['percentile_math']['unweighted_average_of_group_p99']==500.5
    assert trace['error_budget_math']['time_slo_met'] and not trace['error_budget_math']['request_slo_met']
    assert trace['http_server_stopped'] and trace['tracer_provider_shutdown']
    assert schema['post_backfill_old_writer']['semantic_read_mismatch'] and schema['contract']['old_binary_alone_not_sufficient_for_rollback']
    workflow=schema['repository_workflow'];assert not workflow['workflow_modified'] and not workflow['ci_or_deploy_triggered']
    assert hashlib.sha256((R/workflow['path']).read_bytes()).hexdigest()==workflow['sha256']
    checks=read('operations-review-validation.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:
        assert row['exit_code']==0 and hashlib.sha256((R/row['log']).read_bytes()).hexdigest()==row['log_sha256']

    md=(R/'operations-question-proposals.md').read_text(encoding='utf-8')
    parts=re.split(r'\n## (reliability|architecture) Q(\d+)\n',md)
    blocks={(parts[i],int(parts[i+1])):parts[i+2] for i in range(1,len(parts),3)}
    assert set(blocks)=={('reliability',8),('reliability',11),('reliability',13),('architecture',20),('architecture',21)}
    proposals=[];source_hashes={}
    for (domain,number),block in blocks.items():
        p=R/'questions'/(domain+'.yaml');source_hashes['questions/'+domain+'.yaml']=hashlib.sha256(p.read_bytes()).hexdigest()
        source=yaml.safe_load(p.read_text(encoding='utf-8'));assert source['domain']==domain
        old=source['questions'][number-1];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',block)[1]
        stem=re.search(r'- Stem đề xuất: “([^”]+)”',block)
        if stem:proposed['stem']=stem[1]
        old_id=qid(domain,old['stem']);assert old_id in block
        assert all(old[k]==proposed[k] for k in old if k not in ['stem','explanation'])
        proposals.append(dict(domain=domain,number=number,old_id=old_id,proposed_id=qid(domain,proposed['stem']),
            old=old,proposed=proposed,changed_fields=[k for k in old if old[k]!=proposed[k]],
            id_change_required=old['stem']!=proposed['stem'],approval_received=False,applied=False))
    assert sum(row['id_change_required'] for row in proposals)==2
    write(E/'operations-question-proposals.json',dict(scope='Five concrete pending proposals,including two clarified stems',
        source_sha256=source_hashes,rows=proposals,proposed_stem_changes=2,applied_source_edits=0,ids_changed=0,seeded=False,deployed=False))

    reviewed=[];card_hashes={}
    for filename in ['sd-comm-reliability','sd-architecture']:
        p=R/'decks'/(filename+'.yaml');doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        card_hashes['decks/'+filename+'.yaml']=hashlib.sha256(p.read_bytes()).hexdigest()
        if filename=='sd-architecture':cards=[c for c in doc['cards'] if 'deploy' in c.get('tags',[])]
        else:
            names={'Timeout: vì sao bắt buộc','Exponential backoff với jitter','Retry storm','Circuit breaker: ba trạng thái','Bulkhead','Graceful degradation'}
            cards=[c for c in doc['cards'] if 'observability' in c.get('tags',[]) or c['front'] in names]
        reviewed.extend(dict(deck=doc['id'],id='s_'+hashlib.sha1((doc['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],
            front=c['front'],source_row=c,changed=False) for c in cards)
    assert len(reviewed)==19
    write(E/'operations-card-review.json',dict(scope='Nineteen related cards read with pending findings,not full deck acceptance',
        source_sha256=card_hashes,rows=reviewed,reviewed=len(reviewed),ids_changed=0,source_edits=0))
    ledger=read('technical-lecture-review-ledger.json');rows={row['slug']:row for row in ledger['rows']}
    for row in rows.values():assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,steps,checks_count in [('timeouts-retries',7,4),('observability',7,3),('cicd-deployments',8,3)]:
        p=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        assert len(doc['steps'])==steps and len(doc['check'])==checks_count
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),steps=steps,checks=checks_count,
            review_report='reliability-operations-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==26 and sum(row['steps'] for row in rows.values())==200
    assert all((R/row['review_report']).is_file() for row in rows.values())
    ledger.update(scope='Twenty-six current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=26,reviewed_steps=200,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['reliability_operations_review']=dict(lessons=3,steps=22,checks=10,related_questions_read=12,related_cards_read=19,
        source_changed=False,ids_changed=0,actual_http_timeout_effects_verified=True,actual_nested_http_retries_verified=True,
        actual_otel_propagation_verified=True,otel_sdk_version=trace['opentelemetry_sdk_version'],collector_export_tested=False,
        actual_sqlite_schema_coexistence_verified=True,kubernetes_or_cloud_rollback_tested=False,workflow_modified=False,
        new_question_proposals=5,new_proposed_stem_changes=2,technical_corrections_applied=False,validation=checks,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=26;status['technical_review_steps_with_pending_findings']=200
    status['pending_question_proposal_count']=28;status['pending_question_stem_change_count']=4;status['full_track_review_complete']=False
    write(p,status)
    p=R/'review-progress.md';text=p.read_text(encoding='utf-8');marker='## 2026-12-04 — review timeout/retry, observability và CI/CD'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/22 step/10 check, 12 câu liên quan và 19 thẻ. HTTP/SQLite kiểm tác dụng còn xảy ra sau timeout, 27 call qua ba lớp retry và breaker reviewer; OTel SDK 1.45.2 truyền context thật qua HTTP, năm span; SQL kiểm old-writer sau backfill và reader cũ sau contract. Workflow hiện có hai build, chưa sửa hoặc trigger. [Báo cáo chi tiết và đề xuất code riêng](reliability-operations-review-findings.md).\n\nTổng **26/30 learn, 200/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Năm đề xuất câu mới chưa áp dụng, gồm hai stem; tổng 28 đề xuất, bốn stem data Q4/Q20 và reliability Q8/Q13 cần duyệt ID. Không thay bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn chưa giải quyết.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=26,reviewed_steps=200,new_checks_reviewed=10,related_cards_reviewed=19,
        pending_question_proposals=28,pending_stem_changes=4,source_edits=0,ids_changed=0,full_track_complete=False,
        new_proposed_id_changes=[dict(old=row['old_id'],new=row['proposed_id']) for row in proposals if row['id_change_required']])))

if __name__=='__main__':main()
