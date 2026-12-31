"""Execute six added course blocks; preserve nine previously reviewed blocks."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from importlib.metadata import version
import io
import json
import hashlib
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/cross-bank-prerequisite-review-01'
SECTIONS = [
    ('python-for-ai-engineers','### Truyền environment cho process con'),
    ('baseline-and-metrics','## Hợp đồng nhãn trước khi kết luận về gap'),
    ('structured-contracts-eval','## Byte chunk chưa phải ký tự hoặc JSON hoàn chỉnh'),
    ('structured-contracts-eval','## Key JSON lặp phải kiểm trước khi mất bằng chứng'),
    ('structured-contracts-eval','## Coverage và độ đúng trên phần đã trả lời'),
    ('ticket-schema-worked-example','## Đọc đường dẫn lỗi trong batch lồng nhau'),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def blocks(text):
    return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(), 'Keep any previous evidence before rerunning'
    before=read(OUT/'before.json')
    selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count(heading+'\n')==1
        section=text.split(heading+'\n',1)[1].split('\n## ',1)[0]
        code=blocks(section)
        assert len(code)==1
        selected.append((slug,heading,code[0]))
    old_block_count=0
    for name,copy in before['before_copies'].items():
        old=blocks((OUT/copy).read_text(encoding='utf-8'))
        current=blocks((ROOT/name).read_text(encoding='utf-8'))
        added=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(added),name
        old_block_count+=len(old)
    assert old_block_count==9
    rows,namespaces,boundaries=[],{},[]
    for slug,heading,code in selected:
        output=io.StringIO();namespace={'__name__':'course_block'}
        with redirect_stdout(output):
            exec(compile(code,f'{slug}:{heading}','exec'),namespace)
        rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
        namespaces[heading]=namespace

    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))

    def rejects(name,function,exception=ValueError):
        try: function()
        except exception: boundary(name,True)
        else: raise AssertionError(name)

    env=namespaces[SECTIONS[0][1]]
    boundary('allowlist_keeps_mode',env['probe'](env['allowed'])==dict(has_key=False,mode='offline'))
    without_mode={key:value for key,value in env['allowed'].items() if key!='MODE'}
    boundary('missing_mode_visible',env['probe'](without_mode)==dict(has_key=False,mode=None))
    parent_code=('import subprocess,sys; r=subprocess.run([sys.executable,"-I","-c",'
                 +repr(env['child_code'])+'],env=None,capture_output=True,text=True,check=True,timeout=10); print(r.stdout,end="")')
    inherited=subprocess.run([sys.executable,'-I','-c',parent_code],env=env['fake_parent'],capture_output=True,text=True,timeout=15,check=True)
    boundary('env_none_inherits_only_in_synthetic_parent',json.loads(inherited.stdout)==dict(has_key=True,mode='offline'))
    boundary('no_key_in_allowlist','APP_KEY' not in env['allowed'])

    metric=namespaces[SECTIONS[1][1]]; f1=metric['binary_f1'];truth=metric['validation_normalized']
    boundary('wrong_prediction_not_fixed_by_label_mapping',f1([0,0,1,0],truth)==Fraction(2,3))
    boundary('all_negative_f1_undefined',f1([0,0],[0,0]) is None)
    rejects('mismatched_lengths_rejected',lambda:f1([1],[1,0]))
    rejects('empty_metric_rejected',lambda:f1([],[]))
    rejects('unknown_binary_code_rejected',lambda:f1([2],[1]))
    rejects('boolean_not_a_label_code',lambda:f1([True],[1]))
    boundary('unchanged_predictions',metric['predicted']==[1,0,1,0])
    boundary('trusted_label_mapping_used',metric['validation_normalized']==[1,0,1,0])

    utf8=namespaces[SECTIONS[2][1]]['decode_utf8'];payload='Mã T1'.encode()
    for index in range(len(payload)+1):
        boundary('utf8_every_split_'+str(index),utf8([payload[:index],payload[index:]])=='Mã T1')
    rejects('utf8_invalid_byte_not_pending',lambda:utf8([b'\xff']),UnicodeDecodeError)
    rejects('utf8_final_incomplete_rejected',lambda:utf8([b'\xc3']),UnicodeDecodeError)
    boundary('four_byte_character_split',utf8([bytes.fromhex(x) for x in ['f0','9f','98','80']])=='😀')
    boundary('empty_stream_valid_text',utf8([])=='')
    boundary('independent_responses_use_fresh_decoder',utf8([b'A'])=='A' and utf8([b'B'])=='B')

    parse=namespaces[SECTIONS[3][1]]['parse_unambiguous_json']
    for name,raw in [('same_value','{"x":1,"x":1}'),('nested','{"a":{"x":1,"x":2}}'),('escaped',r'{"x":1,"\u0078":2}')]:
        rejects('duplicate_json_'+name,lambda raw=raw:parse(raw))
    boundary('repeated_field_in_separate_objects_allowed',parse('[{"x":1},{"x":2}]')==[{'x':1},{'x':2}])
    boundary('text_is_not_key',parse('{"text":"x x x"}')=={'text':'x x x'})
    rejects('syntax_error_not_schema_pass',lambda:parse('{'))
    boundary('object_scope_resets',parse('{"x":1}')==parse('{"x":1}'))

    summary=namespaces[SECTIONS[4][1]]['policy_summary']
    boundary('dual_threshold_equal_passes',summary(20,15,12)['passed'])
    boundary('one_correct_below_threshold_fails',not summary(20,15,11)['passed'])
    boundary('high_accuracy_low_coverage_fails',not summary(20,14,14)['passed'])
    boundary('no_answers_accuracy_undefined',summary(20,0,0)==dict(coverage=Fraction(0),accuracy_answered=None,passed=False))
    for name,args in [('zero_total',(0,0,0)),('correct_exceeds_answers',(20,10,11)),('answers_exceed_total',(20,21,20)),('negative_correct',(20,10,-1)),('boolean_count',(20,True,1))]:
        rejects('selective_'+name,lambda args=args:summary(*args))

    location=namespaces[SECTIONS[5][1]]['batch_errors']
    boundary('first_invalid_index_zero',location(['urgent','low'])==[dict(loc=('items',0,'priority'),type='literal_error')])
    boundary('second_invalid_index_one',location(['low','urgent'])==[dict(loc=('items',1,'priority'),type='literal_error')])
    boundary('two_invalid_locations',location(['urgent','critical'])==[dict(loc=('items',0,'priority'),type='literal_error'),dict(loc=('items',1,'priority'),type='literal_error')])
    boundary('valid_batch_empty_error_list',location(['low','normal','high'])==[])
    boundary('selected_error_omits_synthetic_input','sensitive-fixture-only' not in repr(location(['sensitive-fixture-only'])))

    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    changes={name:sha(ROOT/name) for name in before['before_copies']}
    actual={name:sha(ROOT/name) for name in before['source_sha256']}
    assert {name for name,digest in actual.items() if digest!=before['source_sha256'][name]}==set(changes)
    result=dict(passed=True,python_blocks=rows,boundary_cases=boundaries,
                preserved_existing_python_blocks=9,unchanged_blocks_reexecuted_in_this_batch=False,
                python=sys.version,pydantic=version('pydantic'),source_sha256=changes,
                helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                six_draft_prerequisite_topics_taught=True,actual_child_process_environment_checked=True,
                real_network_stream_sse_or_provider_tested=False,real_model_training_or_statistical_generalization_tested=False,
                sandbox_or_all_secret_paths_tested=False,production_or_app_database_writes=0,
                question_replacements_applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,added_python_blocks=6,preserved_python_blocks=9,boundary_cases=len(boundaries))))


if __name__=='__main__':main()
