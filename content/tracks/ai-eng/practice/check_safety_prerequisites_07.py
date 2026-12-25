"""Run five exact displayed modules, adversarial boundaries and proposal transfers."""
from collections import Counter
from contextlib import closing,redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
import httpx
from apply_card_stage_review import inventories
from check_cross_bank_drafts_07 import make_zip

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-safety-prerequisite-review-07'
SECTIONS=[('injection-boundaries','B4: kiểm redirect trước khi gửi request tiếp'),
          ('injection-boundaries','B4: citation byte offset không phải chỉ số ký tự'),
          ('injection-boundaries','B4: quota giải nén phải cộng dồn toàn archive'),
          ('sqlite-ticket-lab','B4: main read-only chưa cấm ATTACH database khác'),
          ('sqlite-ticket-lab','B4: deny chưa rõ không tự thành deny bằng không')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)

def attach_case(callback):
    with TemporaryDirectory(prefix='course-transfer-') as directory:
        root=Path(directory);main=root/'main.db';other=root/'other.db'
        with closing(sqlite3.connect(main)) as db:db.execute('CREATE TABLE tickets(id TEXT)');db.execute("INSERT INTO tickets VALUES ('public-demo')");db.commit()
        with closing(sqlite3.connect(other)) as db:db.execute('CREATE TABLE notes(body TEXT)');db.execute("INSERT INTO notes VALUES ('FAKE-AUX-NOTE')");db.commit()
        hashes=[sha(p) for p in [main,other]]
        with closing(sqlite3.connect(main.as_uri()+'?mode=ro',uri=True,cached_statements=0)) as db:
            db.execute('ATTACH DATABASE ? AS aux',(str(other),));baseline=db.execute('SELECT body FROM aux.notes').fetchall()
        with closing(sqlite3.connect(main.as_uri()+'?mode=ro',uri=True,cached_statements=0)) as db:
            db.set_authorizer(callback);main_rows=db.execute('SELECT id FROM tickets').fetchall()
            try:db.execute('ATTACH DATABASE ? AS aux',(str(other),))
            except sqlite3.DatabaseError:blocked=True
            else:blocked=False
            attached=[r[1] for r in db.execute('PRAGMA database_list')]
        assert [sha(p) for p in [main,other]]==hashes
        result=dict(baseline=baseline,main_rows=main_rows,blocked=blocked,attached=attached,fixture_files_unchanged=True)
    assert not root.exists();result['temporary_directory_removed']=True;return result

def main():
    assert not (OUT/'native.json').exists(),'Preserve previous receipt'
    before=read(OUT/'before.json');selected=[];rows=[];spaces=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8');assert text.count('\n## '+heading+'\n')==1
        code=blocks(text.split('\n## '+heading+'\n',1)[1].split('\n## ',1)[0]);assert len(code)==1
        selected.append((slug,heading,code[0]))
    preserved=0
    for name,snapshot in before['before_copies'].items():
        old=blocks((OUT/snapshot).read_text(encoding='utf-8'));current=blocks((ROOT/name).read_text(encoding='utf-8'))
        additions=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(additions);preserved+=len(old)
    assert preserved==10
    for slug,heading,code in selected:
        output=io.StringIO();ns={'__name__':'course_module'}
        with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),ns)
        spaces.append(ns);rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
    boundaries=[];transfers=[]
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,fn,reason=None):
        try:fn()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    http=spaces[0];get=http['get_checked'];fixture=http['loopback_origins'];quote=spaces[1]['checked_quote']
    ingest=spaces[2]['ingest_archive'];quota_error=spaces[2]['ArchiveQuotaError'];authorizer=spaces[3]['deny_attach'];acl=spaces[4]['acl_results']
    boundary('displayed_HTTP_fixture_threads_closed',not any(t.is_alive() for t in http['fixture']['threads']))
    with fixture() as local,httpx.Client(trust_env=False,timeout=2) as client:
        first=local['addresses']['A'];start=first+'/go';allowed=local['allowed']
        client.get(start,follow_redirects=True);boundary('auto_follow_reaches_B',local['counts']==dict(A=1,B=1))
        local['counts'].update(A=0,B=0)
        rejects('checked_redirect_blocks_before_B',lambda:get(client,start,allowed),'origin_denied')
        boundary('B_received_zero_after_gate',local['counts']==dict(A=1,B=0))
        relative=get(client,first+'/relative',allowed)
        boundary('same_origin_relative_hop_allowed',relative.status_code==200 and relative.url.path=='/note')
        initial=local['counts']['A'];rejects('loop_hop_limit',lambda:get(client,first+'/loop',allowed,2),'hop_limit')
        boundary('max_hops_two_means_three_requests',local['counts']['A']-initial==3)
        rejects('redirect_missing_location',lambda:get(client,first+'/missing',allowed),'location_required')
        before_user=dict(local['counts']);rejects('userinfo_denied',lambda:get(client,first.replace('http://','http://u:fake@')+'/note',allowed),'userinfo_denied')
        boundary('userinfo_not_sent',local['counts']==before_user)
        rejects('invalid_hop_budget',lambda:get(client,first+'/note',allowed,-1),'invalid_hop_limit')
    boundary('second_HTTP_fixture_threads_closed',not any(t.is_alive() for t in local['threads']))
    boundary('citation_exact_bytes',quote('X😀Y','v1','😀',1,5,'v1')=='😀')
    rejects('citation_partial_sequence',lambda:quote('X😀Y','v1','😀',1,2,'v1'),'invalid_UTF8_boundary')
    rejects('citation_wrong_version',lambda:quote('X😀Y','v1','😀',1,5,'v2'),'version_mismatch')
    rejects('citation_wrong_quote',lambda:quote('X😀Y','v1','Y',1,5,'v1'),'quote_mismatch')
    for name,a,b in [('negative',-1,2),('empty',1,1),('reversed',5,1),('too_far',0,9),('bool',True,5)]:rejects('citation_bounds_'+name,lambda a=a,b=b:quote('X😀Y','v1','😀',a,b,'v1'))
    boundary('accented_prefix_changes_byte_offsets',quote('é😀Y','v1','😀',2,6,'v1')=='😀')
    raw=make_zip([12288,12288]);published=[]
    try:ingest(raw,20480,1024,published.append)
    except quota_error as error:consumed=error.consumed
    else:raise AssertionError('over_budget_accepted')
    boundary('ZIP_total_quota_not_per_member',consumed==20481 and len(raw)<1024)
    boundary('ZIP_no_partial_publish',published==[])
    exact=[];boundary('ZIP_exact_quota_accepted',ingest(raw,24576,1024,exact.append)==24576 and len(exact)==1 and len(exact[0])==2)
    empty=[];boundary('ZIP_zero_quota_empty_member',ingest(make_zip([0]),0,1024,empty.append)==0 and len(empty)==1)
    for name,q,c in [('negative',-1,1024),('boolean',True,1024),('zero_chunk',10,0)]:rejects('ZIP_invalid_'+name,lambda q=q,c=c:ingest(raw,q,c,[].append),'invalid_budget')
    invalid=[]
    try:ingest(b'not a ZIP',100,10,invalid.append)
    except spaces[2]['zipfile'].BadZipFile:boundary('malformed_ZIP_not_partially_published',not invalid)
    else:raise AssertionError('bad_ZIP_accepted')
    attached=attach_case(authorizer)
    boundary('readonly_main_without_gate_reads_aux',attached['baseline']==[('FAKE-AUX-NOTE',)])
    boundary('authorizer_keeps_main_read',attached['main_rows']==[('public-demo',)])
    boundary('authorizer_denies_ATTACH',attached['blocked'] and 'aux' not in attached['attached'])
    boundary('SQLITE_ATTACH_action_observed',sqlite3.SQLITE_ATTACH in spaces[3]['authorizer_actions'])
    boundary('ATTACH_fixture_files_unchanged',attached['fixture_files_unchanged'])
    boundary('ATTACH_temporary_files_removed',attached['temporary_directory_removed'] and not spaces[3]['main_path'].exists())
    acl_rows=[['A',1,0],['B',1,1],['C',1,None],['D',0,0],['E',None,0]];result=acl(acl_rows)
    boundary('ACL_strict_allows_only_A',result['strict']==['A'])
    boundary('ACL_coalesce_adds_unknown_deny_C',result['coerced']==['A','C'])
    boundary('ACL_NULL_comparison_unknown',result['unknown']==(None,1))
    boundary('ACL_unknown_allow_not_granted','E' not in result['strict'] and 'E' not in result['coerced'])
    boundary('ACL_noncontract_two_not_permission',acl([['X',2,0],['Y',1,2]])['strict']==[])
    boundary('ACL_empty_table_empty_results',acl([])['strict']==[])
    for d in read(ROOT/'question-cross-bank-drafts-07.json')['drafts']:
        o=d['oracle'];kind=o['kind']
        if kind=='redirect_origin_recheck':
            with fixture() as local,httpx.Client(trust_env=False,timeout=2) as client:
                try:get(client,local['addresses']['A']+'/go',local['allowed'])
                except ValueError as error:assert str(error)=='origin_denied'
                else:raise AssertionError('expected_origin_denied')
                assert local['counts']==dict(A=1,B=o['expected_B_requests']);transfer=dict(request_counts=dict(local['counts']))
            assert not any(t.is_alive() for t in local['threads']);transfer['server_threads_remaining']=0
        elif kind=='citation_UTF8_byte_range':
            value=quote(o['text'],o['version'],o['quote'],*o['valid_range'],o['version']);assert value==o['quote']
            try:quote(o['text'],o['version'],o['quote'],*o['invalid_range'],o['version'])
            except ValueError as error:assert str(error)=='invalid_UTF8_boundary'
            else:raise AssertionError('partial_quote_not_rejected')
            transfer=dict(valid_quote=value,invalid_range_rejected=True)
        elif kind=='archive_total_output_quota':
            calls=[]
            try:ingest(make_zip(o['member_bytes']),o['quota'],o['chunk'],calls.append)
            except quota_error as error:used=error.consumed
            else:raise AssertionError('over_quota_accepted')
            assert len(calls)==o['expected_publish_calls'] and used==o['quota']+1;transfer=dict(accepted=False,publish_calls=len(calls),explicit_bytes_consumed=used)
        elif kind=='SQLite_ATTACH_authorizer':
            transfer=attach_case(authorizer);assert transfer['blocked'] and 'aux' not in transfer['attached'] and transfer['main_rows']==[('public-demo',)]
        elif kind=='ACL_NULL_predicate':
            actual=acl(o['rows']);assert actual['strict']==o['expected_Q1'] and actual['coerced']==o['expected_Q2'];transfer=dict(Q1=actual['strict'],Q2=actual['coerced'])
        else:raise AssertionError(kind)
        transfers.append(dict(bank=d['bank'],number=d['number'],kind=kind,result=transfer,passed=True))
    targets={tuple(k) for k in before['selected_targets']};assert {(r['bank'],r['number']) for r in transfers}==targets and len(transfers)==5
    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    result=dict(passed=True,python_blocks=rows,added_python_blocks=5,preserved_existing_python_blocks=10,unchanged_blocks_reexecuted=False,
                selected_targets=before['selected_targets'],draft_fixture_transfers=transfers,boundary_cases=boundaries,
                all_batch_topics_taught_cumulatively=True,prior_catalog_sha256=sha(ROOT/'question-cross-bank-draft-progress-14.json'),
                python=sys.version,sqlite_version=sqlite3.sqlite_version,httpx_version=httpx.__version__,
                source_sha256=changed,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                additional_fixture_helper_sha256=sha(ROOT/'practice/check_cross_bank_drafts_07.py'),
                background_course_services_started=True,local_HTTP_server_threads_remaining=0,
                live_card_ID_changes=0,live_question_ID_changes=0,production_or_app_database_writes=0,real_ai_requests=0,
                complete_SSRF_SQL_sandbox_or_decoder_CPU_memory_limits_proven=False,applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'process-cleanup.json').write_text(json.dumps(dict(local_HTTP_server_threads_remaining=0))+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=5,preserved=10,transfers=5,boundary_cases=len(boundaries),HTTP_threads_remaining=0)))

if __name__=='__main__':main()
