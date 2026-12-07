"""Run four added course blocks and one explicitly revised cosine block."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys

from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-rag-prerequisite-review-03'
SECTIONS=[('retrieval-worked-example','## Vector đồ chơi để tính tay'),
          ('retrieval-worked-example','## nDCG giữ mức độ relevant và vị trí'),
          ('retrieval-worked-example','## Chọn bằng chứng theo coverage trong ngân sách'),
          ('structured-contracts-eval','## Exact-match cần giữ alignment theo record'),
          ('vector-search-and-rag-cheatsheet','## P95 gộp phải giữ population request')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(),'Preserve existing evidence before rerun'
    before=read(OUT/'before.json');selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count(heading+'\n')==1
        section=text.split(heading+'\n',1)[1].split('\n## ',1)[0]
        code=blocks(section);assert len(code)==1
        selected.append((slug,heading,code[0]))
    preserved=0;old_cosine=None
    for name,copy in before['before_copies'].items():
        old=blocks((OUT/copy).read_text(encoding='utf-8'))
        current=blocks((ROOT/name).read_text(encoding='utf-8'))
        additions=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        if name=='library/retrieval-worked-example.md':
            old_cosine=old[0];assert 'def cosine(a, b):' in old_cosine
            assert Counter(current)==Counter(old[1:])+Counter(additions)
            preserved+=len(old)-1
        else:
            assert Counter(current)==Counter(old)+Counter(additions)
            preserved+=len(old)
    assert old_cosine is not None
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
        except ValueError as exc:boundary(name,reason is None or str(exc)==reason)
        else:raise AssertionError(name)

    cosine=namespaces[SECTIONS[0][1]]['cosine']
    old_namespace={};exec(compile(old_cosine,'historical_cosine','exec'),old_namespace)
    boundary('historical_NaN_gap_reproduced',math.isnan(old_namespace['cosine']([1,0],[math.nan,1])))
    for name,a,b,reason in [('nan',[1,0],[math.nan,1],'non_finite_vector'),('infinity',[1,0],[math.inf,0],'non_finite_vector'),
                            ('negative_infinity',[1,0],[-math.inf,0],'non_finite_vector'),('zero',[1,0],[0,0],'zero_vector'),
                            ('empty',[],[],'empty_vector'),('dimension',[1],[1,0],'dimension_mismatch'),
                            ('bool',[True,0],[1,0],'numeric_coordinates_required'),('text',['1',0],[1,0],'numeric_coordinates_required'),
                            ('huge_integer',[10**1000,0],[1,0],'coordinate_out_of_float_range')]:
        rejects('cosine_rejects_'+name,lambda a=a,b=b:cosine(a,b),reason)
    boundary('large_finite_vector_keeps_cosine_one',math.isclose(cosine([1.7e308]*2,[1.7e308]*2),1))
    boundary('tiny_nonzero_vector_keeps_direction',cosine([5e-324,0],[1,0])==1)
    boundary('orthogonal_zero_score_valid',cosine([1,0],[0,1])==0)
    boundary('negative_score_valid',cosine([1,0],[-1,0])==-1)

    aligned=namespaces[SECTIONS[3][1]]['aligned_scores']
    for name,matrix in [('empty',[]),('empty_row',[[]]),('ragged',[[True],[True,False]]),('numeric_bool',[[1,0]])]:
        rejects('alignment_rejects_'+name,lambda matrix=matrix:aligned(matrix))
    boundary('single_field_alignment',aligned([[True],[False]])['exact']==Fraction(1,2))
    boundary('partial_record_not_exact',aligned([[True,True,False]])['exact']==0)
    example=namespaces[SECTIONS[3][1]]
    boundary('record_order_permutation_invariant',aligned(list(reversed(example['x'])))==example['sx'])

    ndcg=namespaces[SECTIONS[1][1]]['ndcg_at_k']
    boundary('cutoff_one_uses_full_ideal',math.isclose(ndcg({'H':3,'L':1},['L','H'],1),1/7))
    boundary('missing_high_grade_is_not_ideal',math.isclose(ndcg({'H':3,'L':1},['L'],1),1/7))
    boundary('zero_ideal_explicit_None',ndcg({'Z':0},['Z'],1) is None)
    boundary('same_grade_order_irrelevant',ndcg({'A':1,'B':1},['B','A'],2)==1)
    for name,grades,ranking,k in [('duplicate',{'H':2},['H','H'],2),('unknown',{'H':2},['X'],1),('negative_grade',{'H':-1},['H'],1),('bool_grade',{'H':True},['H'],1),('zero_cutoff',{'H':2},['H'],0)]:
        rejects('ndcg_rejects_'+name,lambda grades=grades,ranking=ranking,k=k:ndcg(grades,ranking,k))

    percentile=namespaces[SECTIONS[4][1]]['nearest_rank_latency']
    for name,values,p in [('empty',[],95),('negative',[-1],95),('nan',[math.nan],95),('infinity',[math.inf],95),('bool_latency',[True],95),('zero_percentile',[1],0),('fraction_percentile',[1],95.0)]:
        rejects('percentile_rejects_'+name,lambda values=values,p=p:percentile(values,p))
    boundary('percentile_100_is_max',percentile([2]*18+[80]*2,100)==dict(rank=20,latency_ms=80))
    boundary('one_more_slow_changes_p90',percentile([2]*18+[80]*3,90)==dict(rank=19,latency_ms=80))
    boundary('all_ties',percentile([7]*20,95)==dict(rank=19,latency_ms=7))

    pack=namespaces[SECTIONS[2][1]]['pack_by_coverage'];chunks=namespaces[SECTIONS[2][1]]['chunks']
    boundary('all_equal_coverage_optima_retained_at_budget_eight',[r['ids'] for r in pack(chunks,8)]==[['A','B'],['B','C']])
    repeated=[dict(c,claims=c['claims']*2) for c in chunks]
    boundary('duplicate_claim_no_extra_coverage',pack(repeated,6)==pack(chunks,6))
    boundary('empty_candidate_pool',pack([],6)==[dict(ids=[],cost=0,claims=[])])
    for name,data,budget in [('negative_budget',chunks,-1),('bool_budget',chunks,True),('zero_cost',[dict(chunks[0],cost=0)],6),('duplicate_id',[chunks[0]]*2,6),('large_example',[dict(chunks[0],id=str(i)) for i in range(13)],6)]:
        rejects('packing_rejects_'+name,lambda data=data,budget=budget:pack(data,budget))

    for draft in read(ROOT/'question-cross-bank-drafts-03.json')['drafts']:
        oracle=draft['oracle'];kind=oracle['kind']
        if kind=='record_vs_field_alignment':
            actual={name:aligned(oracle[name]) for name in ['X','Y']}
            for name,result in actual.items():
                assert [float(v) for v in result['fields']]==oracle['expected_field_accuracy']
                assert float(result['micro'])==oracle['expected_micro'] and float(result['exact'])==oracle['expected_exact'][name]
            result={name:dict(fields=[str(v) for v in r['fields']],micro=str(r['micro']),exact=str(r['exact'])) for name,r in actual.items()}
        elif kind=='finite_zero_orthogonal_vectors':
            scores={};errors={}
            for name,vector in oracle['vectors'].items():
                try:scores[name]=cosine(oracle['query'],[math.nan if x=='NaN' else x for x in vector])
                except ValueError as exc:errors[name]=str(exc)
            assert scores==oracle['expected_score'] and errors==oracle['expected_rejections']
            result=dict(scores=scores,rejections=errors)
        elif kind=='pooled_nearest_rank_p95':
            values=[batch['latency_ms'] for batch in oracle['batches'] for _ in range(batch['count'])]
            result=percentile(values,oracle['percentile'])
            assert result==dict(rank=oracle['expected_rank'],latency_ms=oracle['expected_ms'])
            boundary('proposal_one_extra_slow_changes_p95',percentile(values+[100],95)==dict(rank=191,latency_ms=100))
        elif kind=='graded_ndcg_vs_first_hit':
            result={name:ndcg(oracle['grades'],ranking,oracle['k']) for name,ranking in oracle['rankings'].items()}
            assert all(math.isclose(result[name],expected,abs_tol=1e-12) for name,expected in oracle['expected_ndcg'].items())
            rr={name:next((Fraction(1,i+1) for i,doc in enumerate(ranking[:oracle['k']]) if oracle['grades'][doc]>0),Fraction(0)) for name,ranking in oracle['rankings'].items()}
            assert all(rr[name]==score for name,score in oracle['expected_rr'].items())
        elif kind=='budgeted_claim_coverage':
            result=pack(oracle['chunks'],oracle['budget'])
            assert [r['ids'] for r in result]==oracle['expected_best']
            assert result[0]['cost']==oracle['expected_cost'] and result[0]['claims']==oracle['expected_claims']
        else:raise AssertionError(kind)
        transfers.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))

    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids']
    assert len(cards)==324 and len(questions)==350
    result=dict(passed=True,python_blocks=rows,added_python_blocks=4,revised_python_blocks=1,
                explicitly_replaced_block_before_sha256=hashlib.sha256(old_cosine.encode()).hexdigest(),
                preserved_existing_python_blocks=preserved,unchanged_blocks_reexecuted=False,
                draft_fixture_transfers=transfers,boundary_cases=boundaries,python=sys.version,
                source_sha256=changed,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                five_additional_prerequisite_topics_taught=True,live_card_ID_changes=0,live_question_ID_changes=0,
                real_model_embedding_ANN_or_tokenizer_tested=False,production_or_app_database_writes=0,
                applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=5,added=4,revised=1,preserved=preserved,transfers=len(transfers),boundary_cases=len(boundaries))))


if __name__=='__main__':main()
