"""B2 references: actual Pydantic validation, attention arithmetic and bound extraction replay."""
from pathlib import Path
from datetime import date,datetime,timezone
from importlib.metadata import version
from typing import Literal
import copy
import hashlib
import json
import math
from pydantic import BaseModel,ConfigDict,ValidationError,model_validator
from jsonschema import Draft202012Validator
from reference import Implementation
from run_offline import BoundReplay,ReplayMismatch,Trace,digest,run_suite

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b2-card-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def stable_softmax(scores):
    maximum=max(scores);numerators=[math.exp(x-maximum) for x in scores]
    return [x/sum(numerators) for x in numerators]


class RequiredNullable(BaseModel):code:str|None
class OptionalNullable(BaseModel):code:str|None=None
class Quantity(BaseModel):qty:int
class StrictQuantity(BaseModel):
    model_config=ConfigDict(strict=True)
    qty:int
class ForbidQuantity(BaseModel):
    model_config=ConfigDict(extra='forbid')
    qty:int
class AllowQuantity(BaseModel):
    model_config=ConfigDict(extra='allow')
    qty:int
class Category(BaseModel):category:Literal['billing','technical']
class DateValue(BaseModel):when:date
class DatePair(BaseModel):
    start:date
    end:date
class OrderedDatePair(DatePair):
    @model_validator(mode='after')
    def ordered(self):
        if self.end<self.start:raise ValueError('end precedes start')
        return self


def rejected(model,payload,**options):
    try:model.model_validate(payload,**options)
    except ValidationError:return True
    return False


def main():
    results={}
    assert rejected(RequiredNullable,{}) and RequiredNullable.model_validate({'code':None}).code is None
    assert OptionalNullable.model_validate({}).code is None
    results['required_nullable_default_axes']=dict(required_missing_rejected=True,required_explicit_null_allowed=True,
        missing_allowed_only_with_declared_default=True)
    schema={'type':'object','properties':{'code':{'type':['string','null']}},'required':['code']}
    validator=Draft202012Validator(schema)
    assert not validator.is_valid({}) and validator.is_valid({'code':None})
    results['json_schema_presence_vs_null']=dict(missing_invalid=True,present_null_valid=True)
    assert Quantity.model_validate({'qty':'3'}).qty==3 and rejected(StrictQuantity,{'qty':'3'})
    assert Quantity.model_validate({'qty':'0012'}).qty==12
    results['pydantic_quantity_coercion']=dict(default_string_to_integer=True,strict_integer_rejects_string=True,
        coercion_of_numeric_identifier_can_lose_form=True)
    assert rejected(DateValue,{'when':'2028-02-29'},strict=True)
    assert DateValue.model_validate_json('{"when":"2028-02-29"}',strict=True).when==date(2028,2,29)
    results['strict_behavior_depends_on_input_type']=dict(strict_python_date_string_rejected=True,strict_json_date_string_accepted=True)
    assert Quantity.model_validate({'qty':3,'unexpected':'ignored'}).model_dump()=={'qty':3}
    assert rejected(ForbidQuantity,{'qty':3,'unexpected':'forbidden'})
    assert AllowQuantity.model_validate({'qty':3,'unexpected':'kept'}).model_extra=={'unexpected':'kept'}
    results['extra_field_modes']=dict(default_ignore=True,configured_forbid=True,configured_allow_keeps_value=True)
    assert rejected(Category,{'category':'critical'})
    allowed=Category.model_validate({'category':'billing'})
    assert allowed.category!='technical'  # This fixture's evidence requires technical.
    results['enum_pass_not_semantic_truth']=dict(unlisted_rejected=True,allowed_wrong_label_can_pass=True)
    inverted={'start':'2028-03-01','end':'2028-02-29'}
    assert DatePair.model_validate(inverted).end<DatePair.model_validate(inverted).start
    assert rejected(OrderedDatePair,inverted)
    assert OrderedDatePair.model_validate({'start':'2028-02-29','end':'2028-03-01'}).end==date(2028,3,1)
    results['cross_field_business_rule']=dict(individually_valid_dates_can_form_bad_range=True,custom_rule_rejects_inversion=True)
    # Deliberately synthetic marker. Do not retain raw input in the report's error export.
    marker='fake-person@example.invalid'
    try:Quantity.model_validate({'qty':marker})
    except ValidationError as error:
        default_includes=marker in json.dumps(error.errors())
        safe=[dict(field=list(e['loc']),type=e['type']) for e in error.errors(include_input=False,include_context=False,include_url=False)]
    else:raise AssertionError('Invalid integer accepted')
    assert default_includes and marker not in json.dumps(safe)
    results['validation_error_export']=dict(default_error_contains_submitted_value=True,whitelist_export=safe,
        full_pii_sanitizer_claim=False)

    assert .25*2+.75*6==5
    mixed=[.25*a+.75*b for a,b in zip([2,0],[6,4])]
    assert mixed==[5,3]
    query=[1,0];keys=[[1,0],[0,1]]
    scores=[sum(q*k for q,k in zip(query,key)) for key in keys]
    assert scores==[1,0]
    probabilities=stable_softmax([2,1])
    assert math.isclose(probabilities[0],.7310585786300049)
    assert stable_softmax([1000,1000])==[.5,.5]
    assert math.isclose(sum(probabilities),1)
    results['attention_and_softmax_arithmetic']=dict(chosen_weight_scalar=5,chosen_weight_vector=mixed,
        query_key_unscaled_dot_scores=scores,token_logit_softmax=probabilities,
        large_finite_logits_stable=[.5,.5],different_toys_not_one_full_transformer_forward_pass=True)
    positions=[0,1,2,3];allowed=[i for i in positions if i<=2]
    assert allowed==[0,1,2]
    results['causal_mask_index_reference']=dict(zero_based_query_position=2,allowed_keys=allowed,blocked_future=[3],
        actual_model_or_attention_kernel_run=False)

    impl=Implementation();request={'id':'b2-card-fixture','prompt_version':'v1','tenant':'A'}
    body=json.dumps(dict(ticket_id='T001',category='technical',priority='normal',due_date=None))
    def exercise(attempts):
        replay=BoundReplay(dict(request_sha256=digest(request),attempts=attempts))
        return impl.extract(request,replay,Trace())
    response=dict(kind='response',body=body)
    refusal=exercise([dict(kind='refusal',body=body)])
    truncated=exercise([dict(kind='truncated',body=body)])
    assert refusal['status']=='refusal' and refusal['fields'] is None
    assert truncated['status']=='error' and truncated['fields'] is None
    attempts=exercise([dict(kind='rate_limit'),dict(kind='rate_limit'),response])
    assert attempts['status']=='success' and attempts['attempts']==3
    exhausted=exercise([dict(kind='rate_limit')]*3+[response])
    assert exhausted['status']=='error' and exhausted['attempts']==3
    results['actual_reference_state_and_attempt_gates']=dict(valid_body_refusal_not_success=True,
        valid_body_truncated_not_success=True,two_rate_limits_then_success_attempts=3,
        fourth_attempt_not_used=True,provider_wire_status_names_not_tested=True)
    recorded=BoundReplay(dict(request_sha256=digest(request),attempts=[response]))
    try:recorded.call(dict(request,prompt_version='v2'))
    except ReplayMismatch:pass
    else:raise AssertionError('Reused capture for changed request')
    results['actual_bound_replay_mismatch']=dict(changed_prompt_version_rejected=True)
    suite=run_suite(stage='b2');assert suite['passed']
    (OUT/'bound-extraction-suite.json').write_text(json.dumps(suite,indent=2)+'\n',encoding='utf-8')
    results['existing_extraction_suite']=dict(checks=len(suite['checks']),passed=True,scope='Synthetic bound responses, not a live extraction model')
    # Two deliberately different fake SDK envelopes normalized into one local app contract.
    def adapter_a(raw):
        status={'complete':'success','refused':'refusal','length':'incomplete'}[raw['finish']]
        return dict(status=status,text=raw['text'],usage=raw['usage'])
    def adapter_b(raw):
        status={'done':'success','denied':'refusal','partial':'incomplete'}[raw['state']]
        return dict(status=status,text=raw['output'],usage=raw['meter'])
    for a,b in [('complete','done'),('refused','denied'),('length','partial')]:
        assert adapter_a(dict(finish=a,text=body,usage=12))==adapter_b(dict(state=b,output=body,meter=12))
    results['synthetic_adapter_contract']=dict(statuses=['success','refusal','incomplete'],usage_preserved=True,
        actual_provider_sdk_or_quality_tested=False)

    truth=[{'id':'T001','category':'billing'},{'id':'T002','category':'technical'},{'id':'T003','category':'billing'}]
    predictions=[dict(row,category='wrong') for row in truth]
    field_hits=sum(field in pred and pred[field]==value for row,pred in zip(truth,predictions) for field,value in row.items())
    record_hits=sum(pred==row for row,pred in zip(truth,predictions))
    assert field_hits==3 and record_hits==0
    assert 'due_date' not in {} and {'due_date':None}!={}
    normalized=lambda row:{key:value.casefold() if key=='category' else value for key,value in row.items()}
    assert {'id':'0012','category':'Billing'}!={'id':'0012','category':'billing'}
    assert normalized({'id':'0012','category':'Billing'})==normalized({'id':'0012','category':'billing'})
    assert normalized({'id':'0012','category':'billing'})!=normalized({'id':'12','category':'billing'})
    results['field_vs_record_scoring']=dict(field_hits=field_hits,field_total=6,micro_field_accuracy=.5,
        record_hits=record_hits,record_total=3,record_exact_match=0,
        missing_not_same_as_present_null=True,category_normalization_does_not_rewrite_identity=True)
    review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
    assert review['rows'][24]['after']['example'].startswith('Three of six fields')
    receipt=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),versions=dict(pydantic=version('pydantic'),jsonschema=version('jsonschema')),
        observations=results,source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),
        reference_sha256=sha(ROOT/'practice/reference.py'),replay_suite_sha256=sha(OUT/'bound-extraction-suite.json'),
        network_calls=0,external_model_calls=0,project_database_writes=0,
        limits=['Small attention/softmax references, not model inference, training, embedding quality or causal interpretability proof.',
                'Validation exercised with the recorded Pydantic version; provider structured-output enforcement was not called.',
                'SDK adapter envelopes are explicit toys; real SDK wire formats, billing and latency are not verified by them.',
                'Whitelisted fake error export is not a general PII detector; real payload retention and permissions remain separate.'])
    (OUT/'native-references.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,observation_groups=len(results),bound_extraction_checks=len(suite['checks']),external_model_calls=0)))


if __name__=='__main__':main()
