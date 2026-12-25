"""Read all historical receipts plus the explicitly scoped RAG expansion.

The frozen v1 reader only supports library revisions and the old native schema.
This version validates the nucleus receipt's actual schema and the one declared
article/path expansion; it does not edit or regenerate earlier evidence.
"""
from pathlib import Path
import hashlib,json,subprocess
from functools import lru_cache
from apply_card_stage_review import inventories

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_sql_expansion(folder,receipt,native,render,expected,additions,current):
    assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
    assert native['old_path_lessons_preserved']==73 and native['new_path_lessons']==2
    assert native['bag_pair_cases']==7225 and native['bag_invalid_schema_cases']==7
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==6 and len(focus['sections'])==2 and not focus['page_errors']
    assert focus['path_sha256']==current['path.yaml'] and focus['article_sha256']==additions['library/sql-result-contracts.md']
    assert focus['helper_sha256']==sha(R/'practice/render_sql_result_guides.py') and focus['GETs_only']
    assert focus['real_database_writes']==focus['real_AI_calls']==0
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==['sql-result-contracts']
    assert receipt['added_path_IDs']==['sql-code-identity','sql-result-bags']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==20 and ui['passed'] and len(ui['cases'])==12 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-04.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    assert grade['helper_sha256']==sha(R/'practice/check_kernel_draft_grading.mjs')
    assert ui['helper_sha256']==sha(R/'practice/render_kernel_draft_batch.py')
    assert ui['all_api_requests_intercepted'] and ui['real_database_writes']==ui['real_ai_requests']==0
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    audit=read(folder/'node-ids-all.json')
    assert audit['passed'] and audit['total_proposed_IDs_verified']==79 and audit['live_ID_changes']==0

def verify_sql_boundary_expansion(folder,receipt,native,render,expected,additions,current):
    assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
    assert native['old_path_lessons_preserved']==75 and native['new_path_lessons']==2
    assert native['plan_semantic_cases']==204 and native['policy_cases']==48 and native['denied_before_SQL']==45
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==6 and len(focus['sections'])==2 and not focus['page_errors']
    assert focus['path_sha256']==current['path.yaml'] and focus['article_sha256']==additions['library/sql-plans-and-tenant-boundaries.md']
    assert focus['helper_sha256']==sha(R/'practice/render_sql_boundary_guides.py') and focus['GETs_only']
    assert focus['real_database_writes']==focus['real_AI_calls']==0
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==['sql-plans-and-tenant-boundaries']
    assert receipt['added_path_IDs']==['sql-plan-range','sql-tenant-aggregate']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==20 and ui['passed'] and len(ui['cases'])==12 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-05.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    assert grade['helper_sha256']==sha(R/'practice/check_kernel_draft_grading.mjs')
    assert ui['helper_sha256']==sha(R/'practice/render_kernel_draft_batch.py')
    assert ui['all_api_requests_intercepted'] and ui['real_database_writes']==ui['real_ai_requests']==0
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    audit=read(folder/'node-ids-all.json')
    assert audit['passed'] and audit['total_proposed_IDs_verified']==81 and audit['live_ID_changes']==0

def verify_rag_replay(folder,receipt,native,render,expected):
    assert native['source_sha256']==expected
    assert render['source_sha256']=={'library/ingestion-acl-freshness.md':expected['library/ingestion-acl-freshness.md']}
    assert native['delivery_cases']==42 and native['conflict_cases']==5 and native['invalid_event_cases']==7
    assert native['shared_CDC_permutations']==6 and native['preserved_existing_python_blocks']==2
    assert native['old_path_lessons_preserved']==77 and native['new_path_lessons']==1
    assert native['shared_code_sha256']==receipt['additional_repo_file_sha256']
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==3 and len(focus['sections'])==1 and not focus['page_errors']
    assert focus['path_sha256']==expected['path.yaml'] and focus['article_sha256']==expected['library/ingestion-acl-freshness.md']
    assert focus['helper_sha256']==sha(R/'practice/render_rag_replay_guide.py') and focus['GETs_only']
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==[] and receipt['added_path_IDs']==['rag-version-replay']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==10 and ui['passed'] and len(ui['cases'])==6 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-06.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    assert focus['real_database_writes']==focus['real_AI_calls']==ui['real_database_writes']==ui['real_ai_requests']==0
    assert ui['all_api_requests_intercepted']
    audit=read(folder/'node-ids-all.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==82 and audit['live_ID_changes']==0

def verify_injection_trace(folder,receipt,native,render,expected,additions):
    assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
    assert native['gate_cases']==240 and native['extra_field_rejections']==4 and native['wrong_order_mutants_caught']==2
    assert native['old_path_lessons_preserved']==78 and native['new_path_lessons']==1
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==3 and len(focus['sections'])==1 and not focus['page_errors']
    assert focus['path_sha256']==expected['path.yaml'] and focus['article_sha256']==additions['library/injection-gate-traces.md']
    assert focus['helper_sha256']==sha(R/'practice/render_injection_trace_guide.py') and focus['GETs_only']
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==['injection-gate-traces'] and receipt['added_path_IDs']==['injection-effect-trace']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==23 and ui['passed'] and len(ui['cases'])==6 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-07.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    assert grade['helper_sha256']==sha(R/'practice/check_kernel_multi_grading.mjs')
    assert ui['helper_sha256']==sha(R/'practice/render_kernel_multi_batch.py')
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    assert focus['real_database_writes']==focus['real_AI_calls']==ui['real_database_writes']==ui['real_ai_requests']==0
    assert ui['all_api_requests_intercepted']
    audit=read(folder/'node-ids-all.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==83 and audit['live_ID_changes']==0

def verify_share_rights(folder,receipt,native,render,expected,additions):
    assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
    assert native['grant_state_cases']==64 and native['denied_state_cases']==56 and native['action_object_lookups']==45
    assert native['self_grant_permitted_by_fixture']
    assert native['old_path_lessons_preserved']==79 and native['new_path_lessons']==1
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==3 and len(focus['sections'])==1 and not focus['page_errors']
    assert focus['path_sha256']==expected['path.yaml'] and focus['article_sha256']==additions['library/read-versus-share-rights.md']
    assert focus['helper_sha256']==sha(R/'practice/render_share_rights_guide.py') and focus['GETs_only']
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==['read-versus-share-rights'] and receipt['added_path_IDs']==['read-and-share-policy']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==10 and ui['passed'] and len(ui['cases'])==6 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-08.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    assert grade['helper_sha256']==sha(R/'practice/check_kernel_draft_grading.mjs')
    assert ui['helper_sha256']==sha(R/'practice/render_kernel_draft_batch.py')
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    assert focus['real_database_writes']==focus['real_AI_calls']==ui['real_database_writes']==ui['real_ai_requests']==0
    assert ui['all_api_requests_intercepted']
    audit=read(folder/'node-ids-all.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==84 and audit['live_ID_changes']==0

def verify_mcp_oneof(folder,receipt,native,render,expected,additions):
    assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
    assert native['schema_cases']==103 and native['real_mcp_stdio']
    assert native['server_request_count']==7 and native['business_execution_count']==3 and native['rejected_requests_at_server']==4
    assert native['server_business_counters']==[1,2,2,2,2,2,3] and native['negotiated_protocol']=='2026-07-28'
    assert native['old_path_lessons_preserved']==80 and native['new_path_lessons']==2
    for n,h in native['course_files_sha256'].items():assert sha(folder/'course-files'/n)==h
    wire=read(folder/'wire-client.stdout.json');assert wire['passed'] and len(wire['calls'])==7
    received=read(folder/'wire-server-requests.json');assert len(received)==7 and [v['business_calls'] for v in received]==[1,2,2,2,2,2,3]
    assert [v['received'] for v in received]==[v['arguments'] for v in wire['calls']]
    focus=read(folder/'path-render.json')
    assert focus['passed'] and len(focus['cases'])==6 and len(focus['sections'])==3 and not focus['page_errors']
    assert focus['path_sha256']==expected['path.yaml'] and focus['article_sha256']==additions['library/mcp-schema-alternatives.md']
    assert focus['helper_sha256']==sha(R/'practice/render_mcp_oneof_guides.py') and focus['GETs_only']
    for row in focus['cases']+focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
    for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
    assert receipt['added_article_IDs']==['mcp-schema-alternatives']
    assert receipt['added_path_IDs']==['mcp-schema-alternatives','mcp-schema-wire-check']
    grade=read(folder/'draft-worker-grading.json');ui=read(folder/'draft-render.json')
    assert grade['passed'] and grade['checks']==10 and ui['passed'] and len(ui['cases'])==6 and not ui['page_errors']
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-09.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts') and ui['worker_grading_sha256']==sha(folder/'draft-worker-grading.json')
    for n,h in ui['ui_sha256'].items():assert_ui_revision(n,h)
    for n,h in ui['screenshots_sha256'].items():assert sha(folder/n)==h
    assert focus['real_database_writes']==focus['real_AI_calls']==ui['real_database_writes']==ui['real_ai_requests']==0 and ui['all_api_requests_intercepted']
    audit=read(folder/'node-ids-all.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==85 and audit['live_ID_changes']==0


# Historical screenshots bind their original UI, not every later UI revision.
# Preserve those hashes and verify source content against authenticated Git blobs.
_UI_BASES=('12656e676507a7e628a67cb2262d43bf95f6d98e','30a0f2422df4a157b0570a2d1e6a61e16ec36bef')
_ARCHIVED_UI_USES=set()
@lru_cache(maxsize=None)
def _historical_ui_digests(name):
    assert name.startswith('src/') and '..' not in Path(name).parts
    values=set()
    for revision in _UI_BASES:
        proc=subprocess.run(['git','show',revision+':'+name],cwd=R.parents[2],capture_output=True)
        if proc.returncode:continue
        normalized=proc.stdout.replace(b'\r\n',b'\n')
        values.update(hashlib.sha256(v).hexdigest() for v in [normalized,normalized.replace(b'\n',b'\r\n')])
    return values

def assert_ui_revision(name,digest):
    if sha(R.parents[2]/name)==digest:return
    assert digest in _historical_ui_digests(name),name
    _ARCHIVED_UI_USES.add(name)

def verify(require_current=True):
    _ARCHIVED_UI_USES.clear()
    release=read(R.parents[2]/'docs/releases/2026-12-05-feedback.json')
    for n,h in release['ui_source_sha256'].items():
        assert hashlib.sha256((R.parents[2]/n).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h
    index=read(E/'teaching-review-chain.json');baseline=read(E/'content-review-chain.json')
    assert sha(E/'content-review-chain.json')==index['baseline_sha256']
    current=dict(baseline['source_sha256']);previous=None;phases=[]
    for entry in index['phases']:
        p=E/entry['receipt'];folder=p.parent
        assert p.name=='transition.json' and p.parent.parent==E and sha(p)==entry['receipt_sha256']
        receipt=read(p);before=read(folder/'before.json')
        assert receipt['passed'] and receipt['before_snapshot_sha256']==sha(folder/'before.json')
        assert before['source_sha256']==current
        if previous:
            assert before['parent_receipt']==previous.relative_to(E).as_posix()
            assert before['parent_receipt_sha256']==sha(previous)
            if 'parent_chain_sha256' in receipt:
                assert receipt['parent_chain_sha256']==sha(previous)
        else:
            assert receipt['parent_chain_sha256']==index['baseline_sha256']
            for name,h in before['historical_receipt_sha256'].items():assert sha(E/name)==h
        kind=receipt['kind'];changes=receipt['source_changes'];additions=receipt.get('source_additions',{})
        assert changes
        if kind=='kernel-nucleus-prerequisite-teaching':
            assert folder.name=='kernel-nucleus-prerequisite-review-01' and set(changes)=={'library/attention-and-context.md'} and not additions
            copies={'library/attention-and-context.md':'attention-and-context.before.md'}
        else:copies=before['before_copies']
        assert set(copies)==set(changes)
        if kind=='rag-evidence-curriculum-expansion':
            assert folder.name=='kernel-rag-evidence-review-02' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/evidence-units-and-conditions.md'}
        elif kind=='mcp-oneof-curriculum-expansion':
            assert folder.name=='kernel-mcp-oneof-review-01' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/mcp-schema-alternatives.md'}
        elif kind=='share-rights-curriculum-expansion':
            assert folder.name=='kernel-share-rights-review-02' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/read-versus-share-rights.md'}
        elif kind=='injection-trace-curriculum-expansion':
            assert folder.name=='kernel-injection-trace-review-01' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/injection-gate-traces.md'}
        elif kind=='rag-version-replay-curriculum':
            assert folder.name=='kernel-rag-replay-review-01' and set(changes)=={'path.yaml','library/ingestion-acl-freshness.md'} and not additions
        elif kind=='sql-boundaries-curriculum-expansion':
            assert folder.name=='kernel-sql-boundaries-review-01' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/sql-plans-and-tenant-boundaries.md'}
        elif kind=='sql-results-curriculum-expansion':
            assert folder.name=='kernel-sql-results-review-01' and set(changes)=={'path.yaml'}
            assert set(additions)=={'library/sql-result-contracts.md'}
        else:
            assert not additions and all(n.startswith('library/') and n.endswith('.md') for n in changes)
        for name,delta in changes.items():
            assert current[name]==delta['before']!=delta['after']
            assert sha(folder/copies[name])==delta['before'];current[name]=delta['after']
        for name,h in additions.items():assert name not in current;current[name]=h
        assert receipt['source_sha256']==current
        assert receipt['card_ID_changes']==receipt['question_ID_changes']==receipt['article_ID_changes']==0
        for name,h in receipt['evidence_sha256'].items():assert sha(folder/name)==h
        for name,h in receipt.get('pending_draft_bindings',{}).items():assert sha(R/name)==h
        for name,h in receipt.get('additional_helper_sha256',{}).items():
            assert Path(name).name==name and sha(R/'practice'/name)==h
        for name,h in receipt.get('additional_repo_file_sha256',{}).items():
            assert not Path(name).is_absolute() and '..' not in Path(name).parts and sha(R.parents[2]/name)==h
        native=read(folder/'native.json');render=read(folder/'render.json')
        assert native['passed'] and render['passed']
        assert native['helper_sha256']==sha(R/'practice'/entry['native_helper'])
        assert render['helper_sha256']==sha(R/'practice'/entry['render_helper'])
        expected={n:current[n] for n in changes}
        if kind=='mcp-oneof-curriculum-expansion':
            verify_mcp_oneof(folder,receipt,native,render,expected,additions)
        elif kind=='share-rights-curriculum-expansion':
            verify_share_rights(folder,receipt,native,render,expected,additions)
        elif kind=='injection-trace-curriculum-expansion':
            verify_injection_trace(folder,receipt,native,render,expected,additions)
        elif kind=='rag-version-replay-curriculum':
            verify_rag_replay(folder,receipt,native,render,expected)
        elif kind=='sql-boundaries-curriculum-expansion':
            verify_sql_boundary_expansion(folder,receipt,native,render,expected,additions,current)
        elif kind=='sql-results-curriculum-expansion':
            verify_sql_expansion(folder,receipt,native,render,expected,additions,current)
        elif kind=='rag-evidence-curriculum-expansion':
            assert native['source_sha256']=={**expected,**additions} and render['source_sha256']==additions
            assert native['old_path_lessons_preserved']==71 and native['new_path_lessons']==2
            focus=read(folder/'path-render.json');assert focus['passed'] and len(focus['cases'])==6 and not focus['page_errors']
            assert focus['path_sha256']==current['path.yaml'] and focus['real_database_writes']==0
            assert focus['article_sha256']==additions['library/evidence-units-and-conditions.md']
            assert focus['helper_sha256']==sha(R/'practice/render_rag_evidence_guides_v2.py')
            assert len(focus['sections'])==2 and focus['GETs_only']
            for row in focus['cases']:assert sha(folder/row['screenshot'])==row['sha256']
            for row in focus['sections']:assert sha(folder/row['screenshot'])==row['sha256']
            for n,h in focus['UI_sha256'].items():assert_ui_revision(n,h)
            assert receipt['added_article_IDs']==['evidence-units-and-conditions']
            assert set(receipt['added_path_IDs'])=={'rag-source-coverage','rag-claim-conditions'}
            assert read(folder/'node-ids-all.json')['total_proposed_IDs_verified']==77
            reused=read(folder/'proposal-prior-checks.json')
            assert reused['passed'] and reused['reused_not_rerun']
            prior=E/reused['phase'];assert prior.name=='kernel-rag-evidence-review-01'
            for n,h in reused['evidence_sha256'].items():assert sha(prior/n)==h
            grade=read(prior/'draft-worker-grading.json');question_ui=read(prior/'draft-render.json')
            assert grade['passed'] and grade['checks']==20 and len(question_ui['cases'])==12
            assert question_ui['passed'] and not question_ui['page_errors']
            assert grade['draft_sha256']==question_ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-03.json')
            assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
            for n,h in question_ui['ui_sha256'].items():assert_ui_revision(n,h)
            for n,h in question_ui['screenshots_sha256'].items():assert sha(prior/n)==h
        else:assert native['source_sha256']==render['source_sha256']==expected
        if kind=='kernel-nucleus-prerequisite-teaching':
            assert native['displayed_python_blocks_executed']==2 and native['old_block_preserved']
            assert receipt['added_python_blocks']==entry['python_blocks']==1 and receipt['preserved_existing_python_blocks']==1
            audit=read(folder/'current-node-ID-audit.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==75 and audit['live_ID_changes']==0
        else:
            assert len(native['python_blocks'])==entry['python_blocks']
            if kind not in ['rag-evidence-curriculum-expansion','sql-results-curriculum-expansion','sql-boundaries-curriculum-expansion','rag-version-replay-curriculum','injection-trace-curriculum-expansion','share-rights-curriculum-expansion','mcp-oneof-curriculum-expansion']:
                assert read(folder/'node-ids.json')==dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
        assert len(render['cases'])==entry['article_presentations'] and not render['page_errors']
        assert render['all_api_requests_intercepted'] and render['real_database_writes']==render['real_ai_requests']==0
        for n,h in render['ui_sha256'].items():assert_ui_revision(n,h)
        for n,h in render['screenshots_sha256'].items():assert sha(folder/n)==h
        assert read(folder/'commands.json')==dict(validate=0,content_check=0)
        assert not receipt['seeded'] and not receipt['deployed']
        previous=p;phases.append(dict(receipt=entry['receipt'],source_changes=len(changes),source_additions=len(additions)))
    if require_current:
        actual={'track.yaml','path.yaml'}
        for kind in ['decks','questions','library','learn']:
            actual.update(p.relative_to(R).as_posix() for p in (R/kind).iterdir() if p.suffix in ['.yaml','.md'])
        assert actual==set(current) and all(sha(R/n)==h for n,h in current.items())
        cards,questions=inventories();original=read(E/'b1-card-review/before.json')
        assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    return dict(passed=True,phases=phases,current_source_sha256=current,current_source_files=len(current),current_source_checked=require_current,historical_receipts_preserved=True,historical_UI_git_bases=list(_UI_BASES),archived_UI_bindings=sorted(_ARCHIVED_UI_USES),current_release_UI_hashes_checked=True,all_curriculum_UI_retested_after_release=False,full_track_review_complete=False,seeded=False,deployed=False)
if __name__=='__main__':
    result=verify();print(json.dumps({k:v for k,v in result.items() if k!='current_source_sha256'}))
