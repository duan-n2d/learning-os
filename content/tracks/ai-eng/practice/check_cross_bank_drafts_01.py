"""Execute six proposed-question oracles without changing any study content."""
from pathlib import Path
import codecs
from fractions import Fraction
import hashlib
import json
import os
import subprocess
import sys

import yaml
from pydantic import BaseModel, ValidationError
from typing import Literal
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/question-cross-bank-drafts-01'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    assert not (OUT/'native.json').exists(), 'Preserve an earlier receipt before rerunning'
    OUT.mkdir(exist_ok=True)
    doc = read(ROOT/'question-cross-bank-drafts-01.json')
    ledger = read(ROOT/'practice/runtime-evidence/question-semantic-review/cross-bank-ledger-01.json')
    targets = {(x['bank'],x['number']):x for field in ['additional_duplicate_question_targets','additional_assessment_scope_targets'] for x in ledger[field]}
    original = read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    original = {(x['bank'],x['number']):x for x in original['questions']}
    banks = {p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    source = {name:sha(ROOT/name) for name in read(ROOT/'practice/runtime-evidence/optional-graph-prerequisite-review/transition.json')['source_sha256']}
    assert source == read(ROOT/'practice/runtime-evidence/optional-graph-prerequisite-review/transition.json')['source_sha256']
    current_ids = set()
    for bank, data in banks.items():
        for number, q in enumerate(data['questions'],1):
            row = original[bank,number]
            assert q == row['question']
            current_ids.add(row['id'])
    assert len(current_ids) == 350
    previous_new = set()
    for i in range(1,5):
        for d in read(ROOT/f'question-replacement-drafts-{i:02}.json')['drafts']:
            domain = banks[d['bank']]['domain']
            previous_new.add('s_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+d['question']['stem'].strip()).encode()).hexdigest()[:16])
    observations, boundaries, mappings = [], [], []

    def boundary(name, passed):
        assert passed, name
        boundaries.append(dict(name=name,passed=True))

    class Ticket(BaseModel):
        priority: Literal['low','high']

    class Batch(BaseModel):
        items: list[Ticket]

    def error_location(values):
        try:
            Batch.model_validate({'items':[{'priority':v} for v in values]})
        except ValidationError as error:
            # Do not serialize input/ctx from the full error object.
            return [list(row['loc']) for row in error.errors(include_url=False)]
        return []

    def no_duplicate_pairs(pairs):
        result = {}
        for key,value in pairs:
            if key in result:
                raise ValueError('duplicate_key:'+key)
            result[key] = value
        return result

    def decode_chunks(chunks):
        decoder = codecs.getincrementaldecoder('utf-8')(errors='strict')
        pieces = [decoder.decode(chunk,final=False) for chunk in chunks]
        pieces.append(decoder.decode(b'',final=True))
        return ''.join(pieces),pieces

    def f1(predicted,labels):
        assert len(predicted)==len(labels) and predicted
        tp = sum(p==y==1 for p,y in zip(predicted,labels))
        fp = sum(p==1 and y==0 for p,y in zip(predicted,labels))
        fn = sum(p==0 and y==1 for p,y in zip(predicted,labels))
        return Fraction(2*tp,2*tp+fp+fn) if 2*tp+fp+fn else None

    proposed = set()
    for d in doc['drafts']:
        key = d['bank'],d['number']
        assert key in targets
        domain = banks[d['bank']]['domain']
        old = original[key]['id']
        assert old == targets[key]['id']
        question = d['question']
        assert question['type']=='single' and len(question['options'])==len(set(question['options']))==4
        assert 0<=question['answer']<4 and question['difficulty'] in [1,2,3]
        new = 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+question['stem'].strip()).encode()).hexdigest()[:16]
        assert new not in current_ids|previous_new|proposed
        proposed.add(new)
        oracle = d['oracle']; kind=oracle['kind']; result = {}
        if kind == 'selective_policy_gate':
            def gate(total,answered,correct):
                if total<=0 or not 0<=correct<=answered<=total:
                    raise ValueError('invalid_counts')
                coverage=Fraction(answered,total)
                accuracy=Fraction(correct,answered) if answered else None
                passed=coverage>=Fraction(*oracle['coverage_min']) and accuracy is not None and accuracy>=Fraction(*oracle['accuracy_answered_min'])
                return coverage,accuracy,passed
            actual={name:gate(oracle['total'],*counts) for name,counts in oracle['policies'].items()}
            accepted=[name for name,value in actual.items() if value[2]]
            assert accepted==oracle['expected_pass']==['P3'] and question['answer']==2
            boundary('zero_answers_accuracy_undefined',gate(10,0,0)==(Fraction(0),None,False))
            boundary('exact_both_thresholds_pass',gate(100,80,72)[2])
            boundary('one_correct_below_threshold_fails',not gate(100,80,71)[2])
            for bad in [(0,0,0),(10,11,9),(10,5,6)]:
                try: gate(*bad)
                except ValueError: boundary('invalid_counts_'+str(bad),True)
                else: raise AssertionError('Invalid selective counts accepted')
            result=dict(policies={name:dict(coverage=str(v[0]),accuracy_answered=str(v[1]),passed=v[2]) for name,v in actual.items()},accepted=accepted)
        elif kind == 'duplicate_json_keys':
            assert json.loads(oracle['raw'])['priority']==oracle['default_priority']=='high'
            try: json.loads(oracle['raw'],object_pairs_hook=no_duplicate_pairs)
            except ValueError as error: assert str(error)=='duplicate_key:'+oracle['reject_duplicate_key']
            else: raise AssertionError('Duplicate JSON key accepted')
            for raw in ['{"x":1,"x":1}','{"outer":{"x":1,"x":2}}','{"x":1,"\\u0078":2}']:
                try: json.loads(raw,object_pairs_hook=no_duplicate_pairs)
                except ValueError: boundary('duplicate_same_nested_or_escaped_'+raw,True)
                else: raise AssertionError('Duplicate variant accepted')
            for raw in ['{"a":{"x":1},"b":{"x":2}}','{"text":"priority priority"}','{}']:
                boundary('separate_scope_or_text_'+raw,isinstance(json.loads(raw,object_pairs_hook=no_duplicate_pairs),dict))
            assert question['answer']==2
            result=dict(default_last_priority='high',application_policy_rejected=True)
        elif kind == 'incremental_utf8':
            chunks=[bytes.fromhex(value) for value in oracle['chunks_hex']]
            text,pieces=decode_chunks(chunks)
            assert text==oracle['expected_text']=='ã' and pieces==['','ã','']
            for i,chunk in enumerate(chunks):
                try: chunk.decode('utf-8',errors='strict')
                except UnicodeDecodeError: boundary('independent_chunk_fails_'+str(i),True)
                else: raise AssertionError('Individual partial byte sequence decoded')
            try: decode_chunks([bytes.fromhex(oracle['incomplete_hex'])])
            except UnicodeDecodeError: boundary('real_end_flush_rejects_incomplete',True)
            else: raise AssertionError('Incomplete stream accepted')
            boundary('ignore_loses_character',''.join(chunk.decode('utf-8',errors='ignore') for chunk in chunks)!=text)
            boundary('replace_changes_character',''.join(chunk.decode('utf-8',errors='replace') for chunk in chunks)!=text)
            boundary('whole_and_empty_chunk_match',decode_chunks([b'',b''.join(chunks),b''])[0]==text)
            boundary('four_byte_character_split',decode_chunks([bytes.fromhex(x) for x in ['f0','9f','98','80']])[0]=='😀')
            assert question['answer']==1
            result=dict(decoded=text,pieces=pieces,full_stream_decoder_flush_checked=True)
        elif kind == 'pydantic_error_location':
            actual=error_location(oracle['priorities'])
            assert actual==[oracle['expected_loc']]==[['items',1,'priority']]
            boundary('first_index_is_zero',error_location(['bad','low'])==[['items',0,'priority']])
            boundary('third_index_is_two',error_location(['low','high','bad'])==[['items',2,'priority']])
            boundary('two_invalid_locations',error_location(['bad','bad'])==[['items',0,'priority'],['items',1,'priority']])
            boundary('valid_batch_no_errors',error_location(['low','high'])==[])
            assert question['answer']==0
            result=dict(locations=actual,pydantic=version('pydantic'),input_or_context_exported=False)
        elif kind == 'child_environment_allowlist':
            # Only synthetic credentials enter these child processes.
            runtime={'SystemRoot':os.environ['SystemRoot']} if os.name=='nt' else {}
            fake_parent=dict(runtime,APP_KEY=oracle['fake_secret'],MODE=oracle['required_mode'])
            child_code="import os,json;print(json.dumps({'has_key':'APP_KEY' in os.environ,'mode':os.environ.get('MODE')}))"
            def probe(env):
                proc=subprocess.run([sys.executable,'-I','-c',child_code],env=env,capture_output=True,text=True,timeout=10,check=True)
                return json.loads(proc.stdout)
            copied=probe(dict(fake_parent,MODE='offline'))
            allowed={key:value for key,value in fake_parent.items() if key in {'SystemRoot','MODE'}}
            limited=probe(allowed)
            assert copied==dict(has_key=True,mode='offline') and limited==dict(has_key=False,mode='offline')
            parent_code='import subprocess,sys; r=subprocess.run([sys.executable,"-I","-c",'+repr(child_code)+'],env=None,capture_output=True,text=True,check=True,timeout=10); print(r.stdout,end="")'
            inherited=json.loads(subprocess.run([sys.executable,'-I','-c',parent_code],env=fake_parent,capture_output=True,text=True,timeout=15,check=True).stdout)
            boundary('env_none_inherits_in_synthetic_parent',inherited==dict(has_key=True,mode='offline'))
            boundary('runtime_variables_retained',all(key in allowed for key in runtime))
            boundary('no_key_before_spawn','APP_KEY' not in allowed)
            boundary('full_mapping_still_has_key','APP_KEY' in fake_parent)
            assert question['answer']==3
            result=dict(copied=copied,allowlisted=limited,inherited=inherited,synthetic_parent_only=True,subprocesses_waited=True,real_parent_environment_modified=False)
        elif kind == 'label_contract_differential':
            predicted=oracle['predictions']; raw=oracle['validation_labels_raw']
            normalize=lambda labels:[oracle['prediction_encoding'][oracle['validation_meaning'][str(v)]] for v in labels]
            fixed=normalize(raw)
            train,before,after=f1(predicted,oracle['train_labels']),f1(predicted,raw),f1(predicted,fixed)
            assert (train,before,after)==(Fraction(1),Fraction(*oracle['expected_f1_before']),Fraction(*oracle['expected_f1_after']))
            boundary('predictions_not_modified',predicted==[1,0,1,0])
            boundary('semantic_label_inverse',[oracle['validation_meaning'][str(v)] for v in raw]==['urgent','normal','urgent','normal'])
            boundary('corrupt_mapping_does_not_repair',f1(predicted,[oracle['prediction_encoding'][oracle['validation_meaning'][str(v)]] for v in fixed])==0)
            boundary('real_error_remains_after_contract_fix',f1([0,0,1,0],fixed)==Fraction(2,3))
            assert question['answer']==2
            result=dict(train_f1=str(train),validation_f1_before=str(before),validation_f1_after=str(after),normalized_labels=fixed,model_training_performed=False)
        else:
            raise AssertionError(kind)
        observations.append(dict(bank=d['bank'],number=d['number'],kind=kind,passed=True,result=result))
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=old,proposed_new_id=new,old_difficulty=banks[d['bank']]['questions'][d['number']-1]['difficulty'],proposed_difficulty=question['difficulty'],applied=False))
    assert len(proposed)==len(observations)==6
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    result=dict(passed=True,drafts_checked=6,mappings=mappings,oracles=observations,boundary_cases=boundaries,
                source_sha256=source,draft_sha256=sha(ROOT/'question-cross-bank-drafts-01.json'),helper_sha256=sha(Path(__file__)),
                previous_draft_files_preserved=True,current_questions_compared=350,current_question_ID_changes=0,
                python=sys.version,pydantic=version('pydantic'),actual_child_process_environment_checked=True,
                statistical_generalization_or_live_model_or_network_stream_tested=False,
                all_350_pair_semantic_review_completed=False,prerequisite_teaching_complete=False,
                approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=6,boundary_cases=len(boundaries),current_question_ID_changes=0)))


if __name__=='__main__':
    main()
