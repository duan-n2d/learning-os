"""Five proposal-only oracles: actual loopback HTTP, ZIP streams and SQLite files."""
from contextlib import closing
import hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import io
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urljoin,urlsplit
import zipfile
import httpx
import yaml
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-07'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def checked_get(client,url,allowed,max_hops=3):
    if type(max_hops) is not int or max_hops<0:raise ValueError('hop_limit')
    for hop in range(max_hops+1):
        parsed=urlsplit(url)
        if parsed.username is not None or parsed.password is not None:raise ValueError('userinfo_denied')
        if (parsed.scheme,parsed.hostname,parsed.port) not in allowed:raise ValueError('origin_denied')
        response=client.get(url,follow_redirects=False)
        if response.status_code not in {301,302,303,307,308}:return response
        location=response.headers.get('location')
        if not location:raise ValueError('location_required')
        url=urljoin(str(response.url),location)
    raise ValueError('hop_limit')

def http_probe():
    counts={'A':0,'B':0};addresses={}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            side=self.server.fixture_side;counts[side]+=1
            if side=='A' and self.path in ['/to-B','/relative','/loop','/missing']:
                self.send_response(302)
                if self.path!='/missing':self.send_header('Location',addresses['B']+'/target' if self.path=='/to-B' else ('/final' if self.path=='/relative' else '/loop'))
                self.send_header('Content-Length','0');self.end_headers()
            else:
                body=b'synthetic response';self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    servers=[];threads=[]
    try:
        for side in ['A','B']:
            server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.fixture_side=side
            addresses[side]='http://127.0.0.1:'+str(server.server_port);servers.append(server)
            thread=Thread(target=server.serve_forever,name='safety07-'+side,daemon=True);thread.start();threads.append(thread)
        allowed={('http','127.0.0.1',servers[0].server_port)}
        with httpx.Client(trust_env=False,timeout=2) as client:
            client.get(addresses['A']+'/to-B',follow_redirects=True);unsafe=dict(counts)
            counts.update(A=0,B=0)
            try:checked_get(client,addresses['A']+'/to-B',allowed)
            except ValueError as error:assert str(error)=='origin_denied'
            else:raise AssertionError('redirect_not_blocked')
            safe=dict(counts)
            relative=checked_get(client,addresses['A']+'/relative',allowed)
            loop_before=counts['A']
            try:checked_get(client,addresses['A']+'/loop',allowed,max_hops=2)
            except ValueError as error:assert str(error)=='hop_limit'
            else:raise AssertionError('loop_not_bounded')
            loop_requests=counts['A']-loop_before
            try:checked_get(client,addresses['A']+'/missing',allowed)
            except ValueError as error:assert str(error)=='location_required'
            else:raise AssertionError('missing_location_not_rejected')
            before_userinfo=dict(counts)
            try:checked_get(client,addresses['A'].replace('http://','http://user:fake@')+'/final',allowed)
            except ValueError as error:assert str(error)=='userinfo_denied'
            else:raise AssertionError('userinfo_not_rejected')
            assert counts==before_userinfo
        result=dict(auto_follow_counts=unsafe,checked_counts=safe,relative_status=relative.status_code,relative_final_path=relative.url.path,loop_requests=loop_requests,missing_location_rejected=True,userinfo_rejected_before_request=True,all_addresses_loopback=True,proxy_environment_disabled=True)
    finally:
        for server in servers:server.shutdown();server.server_close()
        for thread in threads:thread.join(timeout=5)
    assert not any(t.is_alive() for t in threads)
    result['server_threads_remaining']=0;return result

def citation(text,version,quote,start,end,expected_version):
    if version!=expected_version:raise ValueError('version_mismatch')
    encoded=text.encode('utf-8')
    if any(type(x) is not int for x in [start,end]) or not 0<=start<end<=len(encoded):raise ValueError('invalid_bounds')
    try:value=encoded[start:end].decode('utf-8',errors='strict')
    except UnicodeDecodeError as error:raise ValueError('invalid_UTF8_boundary') from error
    if value!=quote:raise ValueError('quote_mismatch')
    return value

class QuotaExceeded(ValueError):
    def __init__(self,consumed):super().__init__('archive_quota_exceeded');self.consumed=consumed

def make_zip(sizes):
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for index,size in enumerate(sizes):archive.writestr(f'note-{index}.txt',bytes([65+index])*size)
    return buffer.getvalue()

def accept_zip(raw,quota,chunk,publish):
    if type(quota) is not int or quota<0 or type(chunk) is not int or chunk<1:raise ValueError('invalid_budget')
    used=0;staged=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for info in archive.infolist():
            if info.is_dir():continue
            pieces=[]
            with archive.open(info) as member:
                while True:
                    part=member.read(min(chunk,quota-used+1))
                    if not part:break
                    used+=len(part)
                    if used>quota:raise QuotaExceeded(used)
                    pieces.append(part)
            staged.append((info.filename,b''.join(pieces)))
    publish(staged)
    return used

def attach_probe():
    with TemporaryDirectory(prefix='safety07-') as temp:
        root=Path(temp);main=root/'main.db';other=root/'other.db'
        with closing(sqlite3.connect(main)) as db:db.execute('CREATE TABLE tickets(id TEXT)');db.execute("INSERT INTO tickets VALUES ('public-demo')");db.commit()
        with closing(sqlite3.connect(other)) as db:db.execute('CREATE TABLE notes(body TEXT)');db.execute("INSERT INTO notes VALUES ('FAKE-PRIVATE-NOTE')");db.commit()
        before=[sha(p) for p in [main,other]]
        with closing(sqlite3.connect(main.as_uri()+'?mode=ro',uri=True,cached_statements=0)) as db:
            db.execute('ATTACH DATABASE ? AS aux',(str(other),));baseline=db.execute('SELECT body FROM aux.notes').fetchall()
        events=[]
        def authorizer(action,arg1,arg2,db_name,trigger):
            events.append(dict(action=action,arg1=arg1,arg2=arg2,db_name=db_name))
            return sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_ATTACH else sqlite3.SQLITE_OK
        with closing(sqlite3.connect(main.as_uri()+'?mode=ro',uri=True,cached_statements=0)) as db:
            db.set_authorizer(authorizer)
            main_read=db.execute('SELECT id FROM main.tickets').fetchall()
            try:db.execute('ATTACH DATABASE ? AS aux',(str(other),))
            except sqlite3.DatabaseError:denied=True
            else:denied=False
            attached=[row[1] for row in db.execute('PRAGMA database_list')]
        assert [sha(p) for p in [main,other]]==before
        # Avoid recording absolute temporary paths in public evidence.
        normalized=[dict(event,arg1='fixture-other.db' if event['action']==sqlite3.SQLITE_ATTACH else event['arg1']) for event in events]
        return dict(readonly_without_gate_read_aux=baseline,main_read_with_gate=main_read,attach_denied=denied,attached_names=attached,authorizer_events=normalized,denied_action=sqlite3.SQLITE_ATTACH,fixture_file_hashes_unchanged=True,fixture_directory_removed_after_return=True)

def acl_probe(rows):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE acl(id TEXT PRIMARY KEY,allow_flag INTEGER,deny_flag INTEGER)');db.executemany('INSERT INTO acl VALUES(?,?,?)',rows)
        q1=[r[0] for r in db.execute('SELECT id FROM acl WHERE allow_flag=1 AND deny_flag=0 ORDER BY id')]
        q2=[r[0] for r in db.execute('SELECT id FROM acl WHERE allow_flag=1 AND COALESCE(deny_flag,0)=0 ORDER BY id')]
        unknown=db.execute('SELECT NULL=0,NULL=1,COALESCE(NULL,0)=0').fetchone()
        return dict(Q1=q1,Q2=q2,NULL_expressions=list(unknown))

def main():
    OUT.mkdir(exist_ok=True);assert not (OUT/'native.json').exists(),'Preserve prior receipt'
    source=verify()['current_source_sha256'];doc=read(ROOT/'question-cross-bank-drafts-07.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json');originals={(r['bank'],r['number']):r for r in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,document in banks.items():
        for number,q in enumerate(document['questions'],1):assert q==originals[bank,number]['question']
    live={r['id'] for r in ledger['questions']};assert len(live)==350
    files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,7)]
    previous_sha={name:sha(ROOT/name) for name in files};prior_ids=set();prior_targets=set()
    for name in files:
        for d in read(ROOT/name)['drafts']:
            bank=banks[d['bank']];prior_ids.add(qid(bank['domain'],d['question']['stem']));prior_targets.add(qid(bank['domain'],bank['questions'][d['number']-1]['stem']))
    assert len(prior_ids)==len(prior_targets)==66
    pending=read(ROOT/'question-cross-bank-draft-progress-13.json');allowed={(r['bank'],r['number']) for r in pending['targets'] if not r['full_draft_written']}
    assert len(allowed)==5
    boundaries=[];mappings=[];observations=[];new_ids=set()
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,fn,reason=None):
        try:fn()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    for d in doc['drafts']:
        key=(d['bank'],d['number']);assert key in allowed
        q=d['question'];o=d['oracle'];kind=o['kind'];old=originals[key]['id'];new=qid(banks[d['bank']]['domain'],q['stem'])
        assert old not in prior_targets and new not in live|prior_ids|new_ids;new_ids.add(new)
        assert len(q['options'])==len(set(q['options']))==4
        if kind=='redirect_origin_recheck':
            result=http_probe()
            boundary('auto_follow_sent_to_denied_origin',result['auto_follow_counts']==dict(A=1,B=1))
            boundary('manual_check_before_hop_B_received_zero',result['checked_counts']==dict(A=1,B=o['expected_B_requests']))
            boundary('relative_redirect_resolved_and_allowed',result['relative_status']==200 and result['relative_final_path']=='/final')
            boundary('redirect_loop_bounded',result['loop_requests']==3)
            boundary('missing_location_rejected',result['missing_location_rejected'])
            boundary('userinfo_rejected_before_network',result['userinfo_rejected_before_request'])
            boundary('server_threads_stopped',result['server_threads_remaining']==0);assert q['answer']==0
        elif kind=='citation_UTF8_byte_range':
            args=(o['text'],o['version'],o['quote']);value=citation(*args,*o['valid_range'],o['version']);assert value==o['quote'] and q['answer']==2
            rejects('partial_UTF8_sequence_rejected',lambda:citation(*args,*o['invalid_range'],o['version']),'invalid_UTF8_boundary')
            rejects('wrong_version_rejected',lambda:citation(*args,*o['valid_range'],'fixture-v2'),'version_mismatch')
            rejects('wrong_quote_rejected',lambda:citation(o['text'],o['version'],'Y',*o['valid_range'],o['version']),'quote_mismatch')
            for name,start,end in [('negative',-1,2),('too_far',0,100),('empty',1,1),('reversed',5,1),('bool',True,5)]:rejects('citation_bounds_'+name,lambda s=start,e=end:citation(*args,s,e,o['version']))
            boundary('codepoint_slice_differs_from_byte_slice',o['text'][1:2]==o['quote'] and len(o['text'].encode('utf-8'))==6)
            result=dict(valid_quote=value,UTF8_bytes=list(o['text'].encode('utf-8')),valid_range=o['valid_range'],invalid_range=o['invalid_range'])
        elif kind=='archive_total_output_quota':
            raw=make_zip(o['member_bytes']);published=[];consumed=None
            try:accept_zip(raw,o['quota'],o['chunk'],published.append)
            except QuotaExceeded as error:consumed=error.consumed
            else:raise AssertionError('over_quota_accepted')
            boundary('compressed_size_smaller_than_one_KiB',len(raw)<1024)
            boundary('each_member_under_quota_but_total_over',all(s<o['quota'] for s in o['member_bytes']) and sum(o['member_bytes'])>o['quota'])
            boundary('entire_archive_not_partially_published',len(published)==o['expected_publish_calls'])
            boundary('explicit_stream_read_stops_at_quota_plus_one',consumed==o['quota']+1)
            accepted=[];exact=accept_zip(raw,sum(o['member_bytes']),o['chunk'],accepted.append)
            boundary('exact_quota_accepts_all_members',exact==sum(o['member_bytes']) and len(accepted)==1 and [len(b) for n,b in accepted[0]]==o['member_bytes'])
            empty=[];boundary('empty_member_at_zero_quota',accept_zip(make_zip([0]),0,1024,empty.append)==0 and len(empty)==1)
            for name,quota,chunk in [('negative',-1,1024),('zero_chunk',10,0),('boolean',True,1024)]:rejects('ZIP_budget_'+name,lambda q=quota,c=chunk:accept_zip(raw,q,c,[].append))
            result=dict(compressed_bytes=len(raw),expanded_member_bytes=o['member_bytes'],quota=o['quota'],explicit_bytes_returned_before_reject=consumed,publish_calls=len(published),accepted=False,decoder_internal_memory_CPU_bounded=False);assert q['answer']==3
        elif kind=='SQLite_ATTACH_authorizer':
            result=attach_probe()
            boundary('readonly_main_does_not_block_aux_read',result['readonly_without_gate_read_aux']==[('FAKE-PRIVATE-NOTE',)])
            boundary('main_select_still_allowed',result['main_read_with_gate']==[('public-demo',)])
            boundary('ATTACH_denied_before_aux_registered',result['attach_denied'] and 'aux' not in result['attached_names'])
            boundary('actual_SQLITE_ATTACH_callback_observed',any(e['action']==sqlite3.SQLITE_ATTACH for e in result['authorizer_events']))
            boundary('fixture_DB_files_unchanged',result['fixture_file_hashes_unchanged']);assert q['answer']==1
        elif kind=='ACL_NULL_predicate':
            result=acl_probe(o['rows']);assert result['Q1']==o['expected_Q1'] and result['Q2']==o['expected_Q2'] and q['answer']==2
            boundary('NULL_comparison_unknown_not_false_literal',result['NULL_expressions']==[None,None,1])
            boundary('explicit_deny_beats_allow','B' not in result['Q1'] and 'B' not in result['Q2'])
            boundary('unknown_allow_not_granted','E' not in result['Q1'] and 'E' not in result['Q2'])
            boundary('unknown_deny_not_coalesced_to_permission',set(result['Q2'])-set(result['Q1'])=={'C'})
            boundary('out_of_contract_flag_two_not_one',acl_probe([['X',2,0],['Y',1,2]])['Q1']==[])
        else:raise AssertionError(kind)
        observations.append(dict(bank=d['bank'],number=d['number'],kind=kind,result=result,passed=True))
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=old,proposed_new_id=new,old_difficulty=originals[key]['question']['difficulty'],proposed_difficulty=q['difficulty'],applied=False))
    assert len(observations)==len(new_ids)==5 and {(r['bank'],r['number']) for r in mappings}==allowed
    assert all(sha(ROOT/name)==digest for name,digest in source.items()) and all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    result=dict(passed=True,drafts_checked=5,mappings=mappings,oracles=observations,boundary_cases=boundaries,python=sys.version,sqlite_version=sqlite3.sqlite_version,httpx_version=httpx.__version__,
                source_sha256=source,previous_draft_sha256=previous_sha,draft_sha256=sha(ROOT/'question-cross-bank-drafts-07.json'),helper_sha256=sha(Path(__file__)),
                current_questions_compared=350,previous_proposed_IDs_compared=66,live_question_ID_changes=0,prerequisite_teaching_complete=False,
                local_HTTP_ZIP_SQLite_executed=True,local_HTTP_server_threads_remaining=0,all_pair_semantic_review_complete=False,
                production_or_app_database_writes=0,approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=5,boundary_cases=len(boundaries),HTTP_server_threads_remaining=0,live_ID_changes=0)))

if __name__=='__main__':main()
