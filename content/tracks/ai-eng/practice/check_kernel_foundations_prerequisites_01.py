"""Execute the three displayed modules, preserved blocks and draft transfers."""
from collections import Counter
from contextlib import redirect_stdout
import hashlib
import io
import itertools
import json
from pathlib import Path
import re
import socket
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/kernel-foundations-prerequisite-review-01'
SECTIONS=[('http-api-failures','B1: timeout, ledger và kết quả đã lưu'),
          ('baseline-and-metrics','B1: liên kết trùng bắc cầu trước khi chia tập'),
          ('baseline-and-metrics','B1: số fold khả thi phụ thuộc nhãn theo nhóm')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)

def main():
    assert not (OUT/'native.json').exists(),'Preserve earlier receipts'
    before=read(OUT/'before.json');selected=[];rows=[];spaces=[];preserved=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count('\n## '+heading+'\n')==1
        section=text.split('\n## '+heading+'\n',1)[1].split('\n## ',1)[0]
        code=blocks(section);assert len(code)==1;selected.append((slug,heading,code[0]))
    for name,copy in before['before_copies'].items():
        old=(OUT/copy).read_text(encoding='utf-8');text=(ROOT/name).read_text(encoding='utf-8')
        additions=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(blocks(text))==Counter(blocks(old))+Counter(additions)
        restored=text
        for slug,heading,code in selected:
            if name!=f'library/{slug}.md':continue
            start=restored.index('\n## '+heading+'\n');end=restored.find('\n## ',start+len('\n## '+heading+'\n'))
            assert end>start;restored=restored[:start]+restored[end:]
        restored=re.sub(r'^minutes: \d+$','minutes: 25',restored,count=1,flags=re.M)
        assert restored==old,'Preserve all existing prose/code apart from reading-minute metadata'
        for index,code in enumerate(blocks(old)):
            output=io.StringIO();ns={'__name__':'course_preserved_module'}
            with redirect_stdout(output):exec(compile(code,name+':preserved','exec'),ns)
            if 'thread' in ns:assert not ns['thread'].is_alive()
            if 'server' in ns:
                with socket.socket() as probe:
                    probe.settimeout(.2);assert probe.connect_ex(ns['server'].server_address)!=0
            preserved.append(dict(article=name,block=index+1,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
    for slug,heading,code in selected:
        output=io.StringIO();ns={'__name__':'course_added_module'}
        with redirect_stdout(output):exec(compile(code,slug+':'+heading,'exec'),ns)
        rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True));spaces.append(ns)
    checks=[];transfers=[]
    def check(name,condition):assert condition,name;checks.append(dict(name=name,passed=True))
    def rejects(name,fn,reason=None):
        try:fn()
        except ValueError as error:check(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    drafts=read(ROOT/'question-kernel-replacement-drafts-01.json')['drafts'];by_number={d['number']:d for d in drafts}
    db,handle=spaces[0]['open_ledger']()
    try:
        result=[handle('A','p1'),handle('B','p2'),handle('C','p3')]
        oracle=by_number[36]['oracle']
        check('ledger_three_states_map_to_three_actions',[r[0] for r in result]==oracle['expected_statuses'])
        check('committed_original_result_returned',result[1][1]==oracle['B_result'])
        check('pending_not_executed',db.execute("SELECT count(*) FROM effect WHERE key='A'").fetchone()[0]==0)
        check('effects_only_B_C',[r[0] for r in db.execute('SELECT key FROM effect ORDER BY key')]==oracle['effect_keys_after'])
        check('C_replay_preserves_exact_result',handle('C','p3')==('replayed','R-C'))
        check('C_replay_has_one_effect',db.execute("SELECT count(*) FROM effect WHERE key='C'").fetchone()[0]==1)
        rejects('payload_conflict_before_effect',lambda:handle('B','changed'),'payload_conflict')
        check('conflict_does_not_change_B_result',handle('B','p2')==('replayed','R7'))
        rejects('injected_transaction_failure',lambda:handle('D','p4',True),'injected_failure')
        check('failed_operation_row_rolled_back',db.execute("SELECT count(*) FROM operation WHERE key='D'").fetchone()[0]==0)
        check('failed_effect_row_rolled_back',db.execute("SELECT count(*) FROM effect WHERE key='D'").fetchone()[0]==0)
        check('retry_after_rollback_executes_once',handle('D','p4')==('executed','R-D') and handle('D','p4')==('replayed','R-D'))
        for name,key,payload in [('empty_key','','p'),('blank_key',' ','p'),('wrong_key',1,'p'),('empty_payload','E','')]:rejects('ledger_'+name,lambda k=key,p=payload:handle(k,p),'nonempty_key_and_payload_required')
    finally:db.close()
    transfers.append(dict(bank='foundations',number=36,result=result,answer_index=by_number[36]['question']['answer'],passed=True))
    component=spaces[1]['duplicate_components'];split=spaces[1]['split_is_group_disjoint'];o=by_number[43]['oracle']
    records,links=o['records'],o['links'];groups=component(records,links)
    check('transitive_component_expected',groups==o['expected_components'])
    valid=[i for i,t in enumerate(o['candidate_train_sets']) if split(records,links,t,sorted(set(records)-set(t)))]
    check('only_option_C_preserves_components',valid==o['valid_option_indices']==[by_number[43]['question']['answer']])
    check('reversed_link_directions_preserve_groups',component(records,[(b,a) for a,b in links])==groups)
    check('duplicate_and_self_edges_preserve_groups',component(records,links+[links[0],['e4','e4']])==groups)
    check('empty_link_list_keeps_singletons',component(records,[])==[[r] for r in records])
    check('cycle_terminates',component(records,links+[['e3','e1']])==groups)
    check('joining_e4_forms_single_component',component(records,links+[['e3','e4']])==[records])
    check('single_component_cannot_split_nonempty',not split(records,links+[['e3','e4']],['e1','e2','e3'],['e4']))
    check('record_overlap_rejected',not split(records,links,records,['e4']))
    check('missing_record_rejected',not split(records,links,['e1','e2','e3'],[]))
    check('duplicate_record_in_split_rejected',not split(records,links,['e1','e2','e3'],['e4','e4']))
    rejects('duplicate_manifest_record',lambda:component(records+['e1'],links),'duplicate_record_id')
    rejects('unknown_link_endpoint',lambda:component(records,[['e1','unknown']]),'unknown_endpoint')
    rejects('link_shape_invalid',lambda:component(records,[['e1']]),'two_endpoints_required')
    rejects('nonstring_record_id',lambda:component(['e1',1],[]),'string_record_ids_required')
    transfers.append(dict(bank='foundations',number=43,result=dict(components=groups,valid_options=valid),answer_index=valid[0],passed=True))
    counts=spaces[2]['checked_counts'];folds=spaces[2]['folds_have_both_classes'];o=by_number[49]['oracle'];data=o['groups']
    counts(data);check('two_positive_groups_not_41_rows',sum(p>0 for p,n in data.values())==2)
    check('three_negative_groups',sum(n>0 for p,n in data.values())==3)
    check('given_witness_valid',folds(data,o['witness']))
    assignment_counts={}
    for k in [2,3]:
        found=0
        for assignment in itertools.product(range(k),repeat=len(data)):
            candidate=[[g for g,f in zip(data,assignment) if f==index] for index in range(k)]
            found+=folds(data,candidate)
        assignment_counts[str(k)]=found
    check('exhaustive_32_two_fold_assignments_have_witness',assignment_counts['2']>0)
    check('all_243_three_fold_assignments_fail',assignment_counts['3']==0)
    check('missing_group_fails',not folds(data,[['G1','G3'],['G2','G4']]))
    check('duplicated_group_fails',not folds(data,[['G1','G3'],['G1','G2','G4','G5']]))
    check('unknown_group_fails',not folds(data,[['G1','G3'],['G2','G4','G5','X']]))
    check('one_fold_fails',not folds(data,[list(data)]))
    check('empty_fold_fails',not folds(data,[list(data),[]]))
    check('mixed_label_groups_can_pass',folds({'A':[1,1],'B':[1,1]},[['A'],['B']]))
    check('no_positive_cannot_pass',not folds({'A':[0,1],'B':[0,2]},[['A'],['B']]))
    for label,pair in [('negative',[-1,2]),('boolean',[True,1]),('zero',[0,0])]:rejects('counts_'+label,lambda pair=pair:counts({'A':pair}),'nonnegative_counts_nonempty_group_required')
    rejects('empty_count_manifest',lambda:counts({}),'nonempty_group_counts_required')
    assert o['max_k']==2 and by_number[49]['question']['answer']==3
    transfers.append(dict(bank='foundations',number=49,result=dict(max_k=2,valid_assignment_counts=assignment_counts),answer_index=3,passed=True))
    source={n:sha(ROOT/n) for n in before['before_copies']}
    assert all(sha(ROOT/n)==h for n,h in before['source_sha256'].items() if n not in source)
    assert all(sha(ROOT/n)==h for n,h in before['pending_draft_sha256'].items())
    result=dict(passed=True,python_blocks=rows,preserved_existing_python_blocks=len(preserved),preserved_blocks_reexecuted=preserved,
        boundary_cases=checks,draft_fixture_transfers=transfers,selected_targets=before['selected_targets'],
        all_batch_topics_taught_cumulatively=True,source_sha256=source,pending_draft_sha256=before['pending_draft_sha256'],
        helper_sha256=sha(Path(__file__)),python=sys.version,sqlite_version=sqlite3.sqlite_version,
        preserved_HTTP_fixture_threads_remaining=0,preserved_HTTP_fixture_ports_closed=True,
        local_SQLite_fixture_writes=True,production_or_app_database_writes=0,real_ai_requests=0,
        external_side_effect_exactly_once_or_ML_model_quality_tested=False,applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,added_blocks=3,preserved_blocks=len(preserved),boundary_cases=len(checks),transfers=3,HTTP_fixture_threads_remaining=0)))

if __name__=='__main__':main()
