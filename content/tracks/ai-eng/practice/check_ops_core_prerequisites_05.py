"""Execute four added B6 course blocks and transfer four selected batch05 fixtures."""
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import time

from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-ops-core-prerequisite-review-05'
SECTIONS=[('cache-cost-worked-example','## TTL local dùng cùng miền đồng hồ elapsed'),
          ('cache-cost-worked-example','## Phí xác nhận khác quote và unknown billing'),
          ('evaluation-rubric-lab','## B6: cùng target mix khác với gộp theo mẫu quan sát'),
          ('evaluation-rubric-lab','## B6: kappa dùng marginal của hai rater, không tạo ground truth')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(),'Preserve earlier receipt before rerunning'
    before=read(OUT/'before.json');selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count(heading+'\n')==1
        code=blocks(text.split(heading+'\n',1)[1].split('\n## ',1)[0]);assert len(code)==1
        selected.append((slug,heading,code[0]))
    preserved=0
    for name,copy in before['before_copies'].items():
        old=blocks((OUT/copy).read_text(encoding='utf-8'))
        current=blocks((ROOT/name).read_text(encoding='utf-8'))
        additions=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(additions)
        preserved+=len(old)
    assert preserved==3
    rows=[];namespaces={}
    for slug,heading,code in selected:
        output=io.StringIO();namespace={'__name__':'course_block'}
        with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),namespace)
        rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
        namespaces[heading]=namespace
    boundaries=[];transfers=[]
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    ttl=namespaces[SECTIONS[0][1]]['ttl_valid']
    boundary('TTL_boundary_is_exclusive',not ttl(10,5,15))
    boundary('TTL_before_boundary_is_valid',ttl(10,5,14))
    boundary('TTL_zero_expires_at_creation',not ttl(10,0,10))
    for name,c,t,n in [('negative_ttl',10,-1,10),('negative_elapsed',10,2,9),('bool',True,2,10),('NaN',10,2,float('nan')),('infinite',10,2,float('inf')),('deadline_overflow',1e308,1e308,1e308)]:
        rejects('TTL_rejects_'+name,lambda c=c,t=t,n=n:ttl(c,t,n))
    clock=time.get_clock_info('monotonic');boundary('runtime_monotonic_clock_info',clock.monotonic and not clock.adjustable)
    bill=namespaces[SECTIONS[1][1]]['billing_summary']
    boundary('Decimal_small_amounts_exact',bill([dict(id='1',charged=True,units='0.1'),dict(id='2',charged=True,units='0.2')],1)['known_units']==Decimal('0.3'))
    boundary('zero_success_ratio_undefined',bill([],0)['known_ratio'] is None)
    boundary('noncharged_quote_not_added',bill([dict(id='1',charged=False,units='999')],1)['known_units']==0)
    boundary('charged_missing_amount_unresolved',bill([dict(id='1',charged=True,units=None)],1)['unresolved']==['1'])
    boundary('unknown_chargeability_not_zero_fee',not bill([dict(id='1',charged=None,units='0')],1)['total_complete'])
    for name,data,success in [('duplicate_id',[dict(id='1',charged=True,units='1')]*2,1),('negative_fee',[dict(id='1',charged=True,units='-1')],1),('nan_fee',[dict(id='1',charged=True,units='NaN')],1),('infinite_fee',[dict(id='1',charged=True,units='Infinity')],1),('bad_decimal',[dict(id='1',charged=True,units='not-money')],1),('integer_amount',[dict(id='1',charged=True,units=1)],1),('integer_chargeability',[dict(id='1',charged=1,units='1')],1),('bool_success',[],True)]:
        rejects('billing_rejects_'+name,lambda data=data,success=success:bill(data,success))
    weighted=namespaces[SECTIONS[2][1]]['weighted_score'];weights=dict(easy=Fraction(1,2),hard=Fraction(1,2))
    boundary('standardized_scores_not_raw_pooled',weighted(dict(easy=[8,10],hard=[2,10]),weights)==Fraction(1,2))
    boundary('slice_order_does_not_change_weighting',weighted(dict(hard=[2,10],easy=[8,10]),weights)==Fraction(1,2))
    for name,counts,w in [('missing_slice',dict(easy=[1,2]),weights),('zero_denominator',dict(easy=[0,0],hard=[1,2]),weights),('too_many_correct',dict(easy=[3,2],hard=[1,2]),weights),('bool_correct',dict(easy=[True,2],hard=[1,2]),weights),('weight_sum',dict(easy=[1,2],hard=[1,2]),dict(easy=Fraction(1,3),hard=Fraction(1,3))),('negative_weight',dict(easy=[1,2],hard=[1,2]),dict(easy=Fraction(-1),hard=Fraction(2)))]:
        rejects('standardization_rejects_'+name,lambda counts=counts,w=w:weighted(counts,w))
    agreement=namespaces[SECTIONS[3][1]]['rater_agreement'];zero={name:0 for name in ['both_positive','A_positive_B_negative','A_negative_B_positive','both_negative']}
    boundary('constant_raters_kappa_undefined',agreement(dict(zero,both_negative=10))['kappa'] is None)
    boundary('opposite_balanced_raters_kappa_negative',agreement(dict(zero,A_positive_B_negative=5,A_negative_B_positive=5))['kappa']==-1)
    boundary('perfect_nonconstant_raters_kappa_one',agreement(dict(zero,both_positive=5,both_negative=5))['kappa']==1)
    base=dict(zero,both_positive=2,A_positive_B_negative=1,A_negative_B_positive=3,both_negative=4)
    swapped=dict(base,A_positive_B_negative=3,A_negative_B_positive=1)
    boundary('swapping_raters_preserves_agreement',agreement(base)==agreement(swapped))
    for name,counts in [('empty',zero),('negative',dict(base,both_positive=-1)),('bool',dict(base,both_positive=True)),('missing_field',dict(both_positive=1))]:
        rejects('kappa_rejects_'+name,lambda counts=counts:agreement(counts))
    selected_targets={tuple(key) for key in before['selected_targets']}
    all_drafts=read(ROOT/'question-cross-bank-drafts-05.json')['drafts']
    for draft in all_drafts:
        if (draft['bank'],draft['number']) not in selected_targets:continue
        oracle=draft['oracle'];kind=oracle['kind']
        if kind=='local_monotonic_TTL':
            valid=ttl(oracle['created_mono'],oracle['ttl'],oracle['now_mono']);age=oracle['now_mono']-oracle['created_mono']
            assert valid==oracle['expected_valid'] and age==oracle['expected_age']
            result=dict(valid=valid,age=age)
        elif kind=='billing_chargeability_unknown':
            actual=bill(oracle['attempts'],oracle['successful_tasks'])
            assert actual['known_units']==Decimal(oracle['expected_known_units']) and actual['known_ratio']==Decimal(oracle['expected_known_ratio'])
            assert actual['unresolved']==oracle['expected_unresolved'] and not actual['total_complete']
            result={**actual,'known_units':str(actual['known_units']),'known_ratio':str(actual['known_ratio'])}
        elif kind=='slice_mix_standardization':
            weights={name:Fraction(*value) for name,value in oracle['weights'].items()}
            scores={label:weighted(oracle[label],weights) for label in ['A','B']}
            pooled={label:Fraction(sum(c for c,n in oracle[label].values()),sum(n for c,n in oracle[label].values())) for label in ['A','B']}
            assert all(scores[label]==Fraction(*oracle['expected_standardized'][label]) and pooled[label]==Fraction(*oracle['expected_pooled'][label]) for label in ['A','B'])
            boundary('proposal_aggregate_reversal_reproduced',scores['B']>scores['A'] and pooled['B']<pooled['A'])
            result=dict(standardized={key:str(value) for key,value in scores.items()},pooled={key:str(value) for key,value in pooled.items()})
        elif kind=='binary_rater_kappa':
            actual=agreement(oracle['counts'])
            assert actual['observed']==Fraction(*oracle['expected_observed']) and actual['chance']==Fraction(*oracle['expected_chance']) and actual['kappa']==Fraction(*oracle['expected_kappa'])
            result={key:str(value) for key,value in actual.items()}
        else:raise AssertionError(kind)
        transfers.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))
    assert {(row['bank'],row['number']) for row in transfers}==selected_targets and len(transfers)==4
    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    result=dict(passed=True,python_blocks=rows,added_python_blocks=4,preserved_existing_python_blocks=3,unchanged_blocks_reexecuted=False,
                selected_targets=before['selected_targets'],draft_fixture_transfers=transfers,boundary_cases=boundaries,
                all_eight_batch_topics_taught=False,remaining_untaught_batch_targets=[['llmops',15],['llmops',33],['llmops',46],['llmops',9]],
                python=sys.version,source_sha256=changed,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                background_course_services_started=False,real_system_clock_changed=False,real_provider_invoice_or_model_quality_tested=False,
                live_card_ID_changes=0,live_question_ID_changes=0,production_or_app_database_writes=0,real_ai_requests=0,
                applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=4,preserved=3,transfers=4,boundary_cases=len(boundaries),batch_topics_remaining=4)))


if __name__=='__main__':main()
