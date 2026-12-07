"""Bind API/auth/rate findings to actual Chrome/HTTP/SQLite/Redis evidence."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def qid(domain,stem):return 's_'+hashlib.sha1(('sysdesign\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def main():
    http=read('http-api-contract-check.json');redis=read('redis-rate-limit-check.json')
    for proof in [http,redis]:
        assert proof['passed'] and proof['source_edits']==proof['ids_changed']==proof['project_database_writes']==0
        assert not proof['seeded'] and not proof['deployed']
        for path,sha in proof['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha
    assert http['authorization']==dict(anonymous=401,own_resource=200,other_owner=403,forged_role_header=403,revoked_session=401)
    assert http['delete']['statuses']==[204,404]
    assert http['idempotency']['total_payment_rows']==3 and http['idempotency']['concurrent_same_key_same_receipt']
    assert http['pagination']['offset_second']==[20,30] and http['pagination']['keyset_second']==[30,40]
    assert not http['pagination']['snapshot_consistency_proved']
    assert http['cookie']['javascript_cannot_read_sid'] and http['cookie']['authenticated_fetch_still_works']
    assert not http['cookie']['csrf_protection_verified'] and not http['oauth_oidc_jwt_runtime_tested']
    assert http['http_server_closed'] and http['fixture_sqlite_closed'] and not http['javascript_errors']
    assert redis['incr_expire_gap']['pttl']==-1 and redis['atomic_incr_expire']['positive_pttl_observed']
    assert redis['atomic_guard']['admissions']==[1,0]
    assert redis['concurrent_http']['allowed']==3 and redis['concurrent_http']['rejected_429']==17
    assert redis['token_bucket']['admissions']==[1,1,1,0,1,0]
    assert redis['redis_process_stopped'] and redis['http_server_stopped'] and redis['owned_fixture_cleaned']
    checks=read('api-auth-rate-review-validation.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:
        assert row['exit_code']==0 and hashlib.sha256((R/row['log']).read_bytes()).hexdigest()==row['log_sha256']

    md=(R/'api-auth-rate-question-proposals.md').read_text(encoding='utf-8')
    parts=re.split(r'\n## (communication|architecture|reliability) Q(\d+)\n',md)
    blocks={(parts[i],int(parts[i+1])):parts[i+2] for i in range(1,len(parts),3)}
    assert set(blocks)=={('communication',1),('communication',2),('communication',3),('communication',5),
                         ('architecture',3),('architecture',4),('reliability',5)}
    proposals=[]
    for (domain,number),block in blocks.items():
        source=yaml.safe_load((R/'questions'/(domain+'.yaml')).read_text(encoding='utf-8'))
        assert source['domain']==domain
        old=source['questions'][number-1];proposed=copy.deepcopy(old)
        proposed['explanation']=re.search(r'- Explanation đề xuất: “([^”]+)”',block)[1]
        old_id=qid(domain,old['stem']);assert old_id in block
        assert all(old[k]==proposed[k] for k in old if k!='explanation')
        proposals.append(dict(domain=domain,number=number,old_id=old_id,proposed_id=qid(domain,proposed['stem']),
            old=old,proposed=proposed,changed_fields=['explanation'],id_change_required=False,approval_received=False,applied=False))
    write(E/'api-auth-rate-question-proposals.json',dict(scope='Seven pending explanation corrections;source rows and IDs unchanged',
        source_sha256={p:sha for p,sha in http['source_sha256'].items() if p.startswith('questions/')},rows=proposals,
        proposed_stem_changes=0,applied_source_edits=0,ids_changed=0,seeded=False,deployed=False))

    reviewed=[]
    for filename in ['sd-comm-reliability','sd-architecture']:
        doc=yaml.safe_load((R/'decks'/(filename+'.yaml')).read_text(encoding='utf-8'))
        if filename=='sd-architecture':cards=[c for c in doc['cards'] if 'auth' in c.get('tags',[])]
        else:
            limiter={'Rate limiting: mục đích','Token bucket','Fixed window vs sliding window rate limit','Leaky bucket'}
            cards=[c for c in doc['cards'] if 'api' in c.get('tags',[]) or c['front'] in limiter]
        reviewed.extend(dict(deck=doc['id'],id='s_'+hashlib.sha1((doc['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],
                             front=c['front'],source_row=c,changed=False) for c in cards)
    write(E/'api-auth-rate-card-review.json',dict(scope='Related API/auth/limiter cards read;not complete deck acceptance',
        source_sha256={p:sha for p,sha in http['source_sha256'].items() if p.startswith('decks/')},rows=reviewed,reviewed=len(reviewed),ids_changed=0,source_edits=0))
    ledger=read('technical-lecture-review-ledger.json');rows={row['slug']:row for row in ledger['rows']}
    for row in rows.values():assert hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()==row['source_sha256']
    for slug,steps in [('apis',7),('authentication-authorization',9),('rate-limiting',7)]:
        p=R/'learn'/(slug+'.yaml');doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        assert len(doc['steps'])==steps and len(doc['check'])==3
        rows[slug]=dict(slug=slug,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),steps=steps,checks=3,
            review_report='api-auth-rate-review-findings.md',findings_recorded=True,technical_corrections_applied=False,accepted_complete=False)
    assert len(rows)==23 and sum(row['steps'] for row in rows.values())==178
    assert all((R/row['review_report']).is_file() for row in rows.values())
    ledger.update(scope='Twenty-three current learn lessons read in full with pending findings;not full track or stage acceptance',
        rows=list(rows.values()),reviewed_lessons=23,reviewed_steps=178,full_track_complete=False)
    write(E/'technical-lecture-review-ledger.json',ledger)
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status['api_auth_rate_review']=dict(lessons=3,steps=23,checks=9,related_questions_read=12,related_cards_read=len(reviewed),
        source_changed=False,ids_changed=0,actual_chrome_http_sqlite_verified=True,actual_redis_runtime_verified=True,
        redis_banner=redis['redis_banner'],redis_service_installed=False,redis_instance_stopped=True,
        oauth_oidc_jwt_runtime_verified=False,graphql_grpc_runtime_verified=False,tls_or_cross_site_csrf_verified=False,
        new_question_proposals=7,new_proposed_stem_changes=0,technical_corrections_applied=False,validation=checks,seeded=False,deployed=False)
    status['technical_review_lessons_with_pending_findings']=23;status['technical_review_steps_with_pending_findings']=178
    status['pending_question_proposal_count']=23;status['pending_question_stem_change_count']=2;status['full_track_review_complete']=False
    write(p,status)
    write(E/'redis-setup-review.json',dict(scope='Private extracted packages;no system service installation',
        attempts=[dict(log='redis-setup.log',exit_code=100,reason='stale system package index referenced removed Redis packages'),
                  dict(log='redis-setup-refreshed.log',exit_code=127,reason='binary missing libatomic'),
                  dict(log='redis-setup-complete.log',exit_code=0,reason='private indexes and dependency complete')],
        actual_runtime_result='redis-rate-limit-check.json',setup_script_sha256=hashlib.sha256((R/'practice/setup_redis_review.sh').read_bytes()).hexdigest(),
        system_apt_state_changed=False,system_service_installed=False))
    p=R/'review-progress.md';text=p.read_text(encoding='utf-8');marker='## 2026-12-04 — review API, auth và rate limiting'
    if marker not in text:
        heading,rest=text.split('\n',1)
        section='\n\n'+marker+'\n\nĐã đọc thêm ba bài/23 step/9 check, 12 câu liên quan và '+str(len(reviewed))+' thẻ. Chrome/HTTP/SQLite kiểm quyền tài nguyên, HttpOnly, receipt idempotency và pagination; Redis 7.0.15 riêng trên WSL kiểm TTL/race, Lua, sliding/token bucket và 20 request HTTP đồng thời (3 đạt/17 trả 429). Process/server/browser fixture đã dừng. Chưa kiểm OAuth/OIDC/JWT, TLS/CSRF xuyên site hoặc GraphQL/gRPC runtime. [Review chi tiết](api-auth-rate-review-findings.md).\n\nTổng **23/30 learn, 178/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Bảy đề xuất explanation mới giữ ID, chưa áp dụng; tổng 23 đề xuất, vẫn hai stem data Q4/Q20 cần duyệt. Không sửa nội dung bài/thẻ/câu hỏi nguồn; không seed/deploy. Blueprint và bốn nhóm front trùng vẫn còn.\n'
        p.write_text(heading+section+rest,encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=23,reviewed_steps=178,new_checks_reviewed=9,related_cards_reviewed=len(reviewed),
        pending_question_proposals=23,pending_stem_changes=2,source_edits=0,ids_changed=0,actual_redis_verified=True,full_track_complete=False)))

if __name__=='__main__':main()
