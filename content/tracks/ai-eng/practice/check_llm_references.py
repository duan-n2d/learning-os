"""Run local schema/vector references, without invoking any language model."""
from pathlib import Path
from datetime import date, datetime, timezone
from importlib.metadata import version
import hashlib
import json
import math
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/llm-question-review'


class RequiredNullable(BaseModel):
    code:str|None


class Coercing(BaseModel):
    qty:int


class Strict(BaseModel):
    model_config=ConfigDict(strict=True)
    qty:int


class DateValue(BaseModel):
    when:date


def main():
    results={}
    for name,payload,expected in [('missing',{},False),('null',{'code':None},True),('value',{'code':'INV-12'},True)]:
        try:
            RequiredNullable.model_validate(payload);accepted=True
        except ValidationError:accepted=False
        assert accepted==expected
        results['required_nullable_'+name]=accepted
    assert Coercing.model_validate({'qty':'3'}).qty==3
    try:
        Strict.model_validate({'qty':'3'});raise AssertionError('strict model accepted string quantity')
    except ValidationError:results['strict_rejects_string_integer']=True
    results['default_coerces_string_integer']=True
    schema={'type':'object','properties':{'code':{'type':['string','null']}},'required':['code'],'additionalProperties':False}
    validator=Draft202012Validator(schema)
    assert not validator.is_valid({}) and validator.is_valid({'code':None})
    results['json_schema_required_and_nullable_independent']=True
    enum=Draft202012Validator({'enum':['low','normal','high']})
    assert enum.is_valid('high') and not enum.is_valid('critical')
    results['enum_rejects_unlisted_priority']=True
    day={'type':'string','format':'date'};invalid='2027-02-31'
    assert Draft202012Validator(day).is_valid(invalid)
    assert not Draft202012Validator(day,format_checker=FormatChecker()).is_valid(invalid)
    results['date_annotation_without_checker_accepts_invalid_calendar_day']=True
    results['date_format_checker_rejects_invalid_calendar_day']=True
    try:
        DateValue.model_validate({'when':invalid});raise AssertionError('invalid day accepted')
    except ValidationError:results['pydantic_date_rejects_invalid_calendar_day']=True
    assert DateValue.model_validate({'when':'2028-02-29'}).when==date(2028,2,29)
    results['valid_leap_day_accepted']=True
    weighted=.25*2+.75*6;assert weighted==5
    results['attention_scalar_reference']=weighted
    query=[1.,0.];documents=[[.6,.8],[-1.,0.],[1.,0.]]
    dots=[sum(a*b for a,b in zip(query,v)) for v in documents]
    cos=[d/(math.sqrt(sum(x*x for x in query))*math.sqrt(sum(x*x for x in v))) for d,v in zip(dots,documents)]
    assert all(math.isclose(a,b) for a,b in zip(dots,cos))
    results['unit_vector_dot_scores']=dots;results['unit_vector_cosine_scores']=cos
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),results=results,
        versions=dict(pydantic=version('pydantic'),jsonschema=version('jsonschema')),
        source_sha256=hashlib.sha256((ROOT/'questions/llm-basics.yaml').read_bytes()).hexdigest(),
        helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        external_model_calls=0,embedding_model_tested=False,ann_backend_tested=False,
        provider_structured_output_tested=False,source_edits=0,database_writes=0)
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reference_observations=len(results),external_model_calls=0)))


if __name__=='__main__':main()
