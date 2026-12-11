"""Execute current RAG article blocks and boundary cases; no real encoder/ANN."""
from pathlib import Path
from contextlib import redirect_stdout
from fractions import Fraction
import copy
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b3-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not (OUT/'native.json').exists(), 'Preserve previous runtime receipt'
    rows, namespaces, cases = [], {}, []
    for slug,count in [('retrieval-worked-example',5),('ingestion-acl-freshness',1)]:
        blocks = re.findall(r'^```python\n(.*?)^```',(ROOT/f'library/{slug}.md').read_text(encoding='utf-8'),re.M|re.S)
        assert len(blocks) == count
        for number,block in enumerate(blocks,1):
            namespace,output = {'__name__':'__main__'},io.StringIO()
            with redirect_stdout(output):
                exec(compile(block,slug+f':block-{number}','exec'),namespace)
            namespaces[slug,number] = namespace
            rows.append(dict(slug=slug,block=number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))

    def rejects(name, callback, expected):
        try:
            callback()
        except ValueError as exc:
            assert str(exc) == expected, (name,str(exc))
            cases.append(dict(name=name,expected_error=expected,passed=True))
        else:
            raise AssertionError(name)

    cosine = namespaces['retrieval-worked-example',1]['cosine']
    rejects('cosine_dimension_mismatch',lambda:cosine([1,0],[1]),'dimension_mismatch')
    rejects('cosine_zero_vector',lambda:cosine([0,0],[1,0]),'zero_vector')
    encoder = namespaces['retrieval-worked-example',2]['EncoderSpy']()
    rejects('encoder_unknown_role',lambda:encoder.embed(['fixture'],input_type='typo'),'unknown_encoder_role')
    assert encoder.calls == []
    rrf = namespaces['retrieval-worked-example',3]['rrf']
    rejects('rrf_duplicate_id',lambda:rrf([['A','A']],60),'duplicate_rank_id')
    rejects('rrf_negative_constant',lambda:rrf([['A']],-1),'negative_c')
    assert rrf([['A'],['B']],60) == {'A':Fraction(1,61),'B':Fraction(1,61)}
    cases.append(dict(name='rrf_missing_branch_contribution_zero_and_equal_score',passed=True))
    metric = namespaces['retrieval-worked-example',5]
    rr = metric['reciprocal_rank_at_k']
    assert sum((rr(r,g,2) for r,g in metric['cases']),Fraction(0))/3 == Fraction(1,3)
    cases.append(dict(name='mrr_cutoff_two',expected='1/3',passed=True))
    rejects('mrr_zero_cutoff',lambda:rr(['A'],{'A'},0),'invalid_metric_scope')
    rejects('mrr_no_relevant_oracle',lambda:rr(['A'],set(),3),'invalid_metric_scope')
    rejects('mrr_duplicate_id',lambda:rr(['A','A'],{'A'},3),'duplicate_rank_id')
    assert rr([],{'A'},3) == 0
    cases.append(dict(name='empty_ranking_for_answerable_query_is_no_hit',passed=True))
    citation = namespaces['ingestion-acl-freshness',1]
    extract,text,ref = citation['extract_span'],citation['source_v1'],citation['citation']
    rejects('changed_source_id',lambda:extract(text,'other','v1',ref),'source_version_mismatch')
    rejects('changed_version',lambda:extract(text,'code-list','v2',ref),'source_version_mismatch')
    rejects('normalization_changed',lambda:extract(citation['source_nfd'],'code-list','v1',ref),'content_mismatch')
    for name,updates,error in [
        ('byte_unit',{'offset_unit':'utf8_byte'},'offset_unit_mismatch'),
        ('negative_start',{'start':-1},'invalid_span'),
        ('past_end',{'end':7},'invalid_span'),
        ('empty_span',{'start':3,'end':3},'invalid_span'),
        ('bool_start',{'start':True},'invalid_span'),
        ('float_end',{'end':6.0},'invalid_span')]:
        changed = copy.deepcopy(ref)
        changed.update(updates)
        rejects('citation_'+name,lambda changed=changed:extract(text,'code-list','v1',changed),error)
    result = dict(passed=True,python_blocks=rows,boundary_cases=cases,
                  source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['retrieval-worked-example','ingestion-acl-freshness']},
                  helper_sha256=sha(Path(__file__)),real_encoder_or_ann_index=False,
                  real_retrieval_or_generation_quality_measured=False,
                  external_api_requests=0,database_writes=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(rows),boundary_cases=len(cases),real_encoder_or_ann=False)))


if __name__ == '__main__':
    main()
