"""Five unapplied metric/input proposals: native oracles and frozen identity guards."""
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

import yaml
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-03'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]


def aligned_metrics(matrix):
    if not matrix or not matrix[0]:raise ValueError('empty_matrix')
    width=len(matrix[0])
    if any(len(row)!=width or any(type(v) is not bool for v in row) for row in matrix):raise ValueError('invalid_matrix')
    return dict(field=[Fraction(sum(row[i] for row in matrix),len(matrix)) for i in range(width)],
                micro=Fraction(sum(sum(row) for row in matrix),len(matrix)*width),
                exact=Fraction(sum(all(row) for row in matrix),len(matrix)))


def unit_vector(vector):
    if not vector:raise ValueError('empty_vector')
    if any(type(v) not in (int,float) for v in vector):raise ValueError('invalid_coordinate')
    if any(not math.isfinite(v) for v in vector):raise ValueError('non_finite_vector')
    scale=max(abs(v) for v in vector)
    if scale==0:raise ValueError('zero_vector')
    scaled=[v/scale for v in vector]
    norm=math.hypot(*scaled)
    return [v/norm for v in scaled]


def guarded_cosine(a,b):
    if len(a)!=len(b):raise ValueError('dimension_mismatch')
    x,y=unit_vector(a),unit_vector(b)
    return math.fsum(u*v for u,v in zip(x,y))


def nearest_rank(values,percentile):
    if not values or type(percentile) is not int or not 1<=percentile<=100:raise ValueError('invalid_percentile_input')
    if any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in values):raise ValueError('invalid_latency')
    rank=(percentile*len(values)+99)//100
    return rank,sorted(values)[rank-1]


def ranking_metrics(grades,ranking,k):
    if type(k) is not int or k<1:raise ValueError('invalid_cutoff')
    if any(type(g) is not int or g<0 for g in grades.values()):raise ValueError('invalid_grade')
    if len(ranking)!=len(set(ranking)) or any(doc not in grades for doc in ranking):raise ValueError('invalid_ranking')
    def dcg(sequence):return math.fsum((2**g-1)/math.log2(i+2) for i,g in enumerate(sequence[:k]))
    ideal=dcg(sorted(grades.values(),reverse=True))
    actual=dcg([grades[doc] for doc in ranking])
    rr=next((Fraction(1,i+1) for i,doc in enumerate(ranking[:k]) if grades[doc]>0),Fraction(0))
    return dict(rr=rr,dcg=actual,idcg=ideal,ndcg=actual/ideal if ideal else None)


def packing(chunks,budget):
    if type(budget) is not int or budget<0:raise ValueError('invalid_budget')
    if len({c['id'] for c in chunks})!=len(chunks):raise ValueError('duplicate_chunk')
    if any(type(c['cost']) is not int or c['cost']<=0 for c in chunks):raise ValueError('invalid_cost')
    rows=[]
    for size in range(len(chunks)+1):
        for group in itertools.combinations(chunks,size):
            cost=sum(c['cost'] for c in group)
            claims=sorted(set().union(*(set(c['claims']) for c in group)))
            rows.append(dict(ids=[c['id'] for c in group],cost=cost,claims=claims,feasible=cost<=budget))
    best_score=max(len(row['claims']) for row in rows if row['feasible'])
    return rows,[row for row in rows if row['feasible'] and len(row['claims'])==best_score]


def main():
    OUT.mkdir(exist_ok=True)
    assert not (OUT/'native.json').exists(),'Preserve historical receipt before rerunning'
    source=verify()['current_source_sha256']
    doc=read(ROOT/'question-cross-bank-drafts-03.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    originals={(q['bank'],q['number']):q for q in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,bank_doc in banks.items():
        for number,question in enumerate(bank_doc['questions'],1):assert question==originals[bank,number]['question']
    live={q['id'] for q in ledger['questions']};assert len(live)==350
    previous_files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,3)]
    previous_sha={name:sha(ROOT/name) for name in previous_files}
    previous_ids=set();previous_targets=set()
    for name in previous_files:
        for draft in read(ROOT/name)['drafts']:
            bank=banks[draft['bank']]
            previous_ids.add(qid(bank['domain'],draft['question']['stem']))
            previous_targets.add(qid(bank['domain'],bank['questions'][draft['number']-1]['stem']))
    assert len(previous_ids)==len(previous_targets)==42
    pending=read(ROOT/'question-cross-bank-draft-progress-04.json')
    allowed={(row['bank'],row['number']):row for row in pending['targets'] if not row['full_draft_written']}
    mappings,observations,boundaries=[],[],[];new_ids=set()
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as exc:boundary(name,reason is None or str(exc)==reason)
        else:raise AssertionError(name)

    for draft in doc['drafts']:
        target=(draft['bank'],draft['number']);assert target in allowed
        old=originals[target]['id'];question=draft['question'];oracle=draft['oracle'];kind=oracle['kind']
        new=qid(banks[draft['bank']]['domain'],question['stem'])
        assert old not in previous_targets and new not in live|previous_ids|new_ids
        assert len(question['options'])==len(set(question['options']))==4
        new_ids.add(new)
        if kind=='record_vs_field_alignment':
            results={name:aligned_metrics(oracle[name]) for name in ['X','Y']}
            for name,result in results.items():
                assert [float(v) for v in result['field']]==oracle['expected_field_accuracy']
                assert float(result['micro'])==oracle['expected_micro'] and float(result['exact'])==oracle['expected_exact'][name]
            boundary('field_marginals_same_joint_different',results['X']['field']==results['Y']['field'] and results['X']['exact']!=results['Y']['exact'])
            boundary('same_record_order_permutation_preserves_scores',aligned_metrics(list(reversed(oracle['X'])))==results['X'])
            boundary('perfect_joint_score',aligned_metrics([[True,True]])['exact']==1)
            boundary('all_fail_joint_score',aligned_metrics([[False,False]])['exact']==0)
            for name,matrix in [('empty',[]),('empty_row',[[]]),('ragged',[[True],[True,False]]),('numeric_bool',[[1,0]])]:
                rejects('alignment_rejects_'+name,lambda matrix=matrix:aligned_metrics(matrix))
            result={name:{key:[str(v) for v in value] if isinstance(value,list) else str(value) for key,value in r.items()} for name,r in results.items()}
            assert question['answer']==2
        elif kind=='finite_zero_orthogonal_vectors':
            scores={};errors={}
            for name,vector in oracle['vectors'].items():
                decoded=[math.nan if x=='NaN' else x for x in vector]
                try:scores[name]=guarded_cosine(oracle['query'],decoded)
                except ValueError as exc:errors[name]=str(exc)
            assert sorted(scores)==oracle['expected_valid'] and scores==oracle['expected_score'] and errors==oracle['expected_rejections']
            # Observe the actual current course gap; do not claim it implements this new guard.
            text=(ROOT/'library/retrieval-worked-example.md').read_text(encoding='utf-8')
            code=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)[0]
            namespace={};exec(compile(code,'current_course_cosine','exec'),namespace)
            gap=namespace['cosine']([1,0],[math.nan,1]);assert math.isnan(gap)
            boundary('current_course_NaN_is_gap_not_valid_score',math.isnan(gap))
            for tag,vector in [('nan',[math.nan,1]),('positive_infinity',[math.inf,0]),('negative_infinity',[-math.inf,0])]:
                rejects('vector_rejects_'+tag,lambda vector=vector:guarded_cosine([1,0],vector),'non_finite_vector')
            for name,a,b in [('dimension',[1],[1,0]),('empty',[],[]),('bool',[True,0],[1,0]),('text',['1',0],[1,0]),('zero',[0,0],[1,0])]:
                rejects('vector_rejects_'+name,lambda a=a,b=b:guarded_cosine(a,b))
            boundary('negative_score_valid',guarded_cosine([1,0],[-1,0])==-1)
            boundary('large_finite_values_scaled_without_overflow',math.isclose(guarded_cosine([1.7e308,1.7e308],[1.7e308,1.7e308]),1))
            boundary('tiny_nonzero_values_not_zero',guarded_cosine([5e-324,0],[1,0])==1)
            result=dict(scores=scores,rejections=errors,current_course_nonfinite_guard_missing=True,validated_oracle_separate_from_current_course=True)
            assert question['answer']==0
        elif kind=='pooled_nearest_rank_p95':
            batches=[[batch['latency_ms']]*batch['count'] for batch in oracle['batches']]
            values=list(itertools.chain.from_iterable(batches));rank,value=nearest_rank(values,oracle['percentile'])
            assert (rank,value)==(oracle['expected_rank'],oracle['expected_ms'])
            boundary('pooled_order_invariant',nearest_rank(list(reversed(values)),95)==(rank,value))
            boundary('one_more_slow_request_changes_p95',nearest_rank(values+[100],95)==(191,100))
            boundary('percentile_100_is_max',nearest_rank(values,100)==(200,100))
            boundary('all_ties',nearest_rank([7]*20,95)==(19,7))
            boundary('unweighted_batch_p95_average_wrong',sum(nearest_rank(b,95)[1] for b in batches)/2==50.5!=value)
            boundary('weighted_batch_p95_average_wrong',sum(nearest_rank(b,95)[1]*len(b) for b in batches)/len(values)==5.95!=value)
            for name,v,p in [('empty',[],95),('negative',[-1],95),('nan',[math.nan],95),('infinity',[math.inf],95),('zero_percentile',[1],0),('fraction_percentile',[1],95.0)]:
                rejects('percentile_rejects_'+name,lambda v=v,p=p:nearest_rank(v,p))
            result=dict(population=len(values),rank=rank,p95_ms=value,slow_requests=10,max_ms=max(values),actual_benchmark=False)
            assert question['answer']==2
        elif kind=='graded_ndcg_vs_first_hit':
            results={name:ranking_metrics(oracle['grades'],ranking,oracle['k']) for name,ranking in oracle['rankings'].items()}
            for name,r in results.items():
                assert r['rr']==oracle['expected_rr'][name] and math.isclose(r['ndcg'],oracle['expected_ndcg'][name],abs_tol=1e-12)
            boundary('both_first_hits_same',results['A']['rr']==results['B']['rr']==1)
            boundary('graded_order_distinguishes',0<results['A']['ndcg']<results['B']['ndcg']==1)
            boundary('cutoff_one_compares_top_gain',math.isclose(ranking_metrics(oracle['grades'],['L','H'],1)['ndcg'],1/3))
            boundary('zero_ideal_has_explicit_undefined_policy',ranking_metrics({'Z':0},['Z'],1)['ndcg'] is None)
            boundary('empty_ranking_positive_ideal_scores_zero',ranking_metrics(oracle['grades'],[],2)['ndcg']==0)
            boundary('equal_grades_order_invariant',ranking_metrics({'H':1,'L':1},['L','H'],2)['ndcg']==1)
            for name,grades,ranking,k in [('duplicate',{'H':2},['H','H'],2),('unknown',{'H':2},['X'],1),('negative_grade',{'H':-1},['H'],1),('zero_cutoff',{'H':2},['H'],0)]:
                rejects('ranking_rejects_'+name,lambda grades=grades,ranking=ranking,k=k:ranking_metrics(grades,ranking,k))
            result={name:{**r,'rr':str(r['rr'])} for name,r in results.items()};assert question['answer']==0
        elif kind=='budgeted_claim_coverage':
            all_rows,best=packing(oracle['chunks'],oracle['budget'])
            assert len(all_rows)==8 and [r['ids'] for r in best]==oracle['expected_best']
            assert best[0]['cost']==oracle['expected_cost'] and best[0]['claims']==oracle['expected_claims']
            boundary('greedy_highest_score_only_covers_one',next(r for r in all_rows if r['ids']==['A'])['claims']==['price'])
            boundary('AB_infeasible',not next(r for r in all_rows if r['ids']==['A','B'])['feasible'])
            boundary('zero_budget_only_empty',packing(oracle['chunks'],0)[1][0]['ids']==[])
            boundary('budget_four_has_two_equal_optima',[r['ids'] for r in packing(oracle['chunks'],4)[1]]==[['B'],['C']])
            boundary('budget_ten_does_not_force_minimum_cost',[r['ids'] for r in packing(oracle['chunks'],10)[1]]==[['A','B'],['B','C']])
            repeated=[dict(c,claims=c['claims']*2) for c in oracle['chunks']]
            boundary('repeated_claim_not_extra_coverage',packing(repeated,8)[1]==best)
            for name,chunks,budget in [('negative_budget',oracle['chunks'],-1),('bool_budget',oracle['chunks'],True),('zero_cost',[dict(oracle['chunks'][0],cost=0)],8),('duplicate_id',[oracle['chunks'][0]]*2,8)]:
                rejects('packing_rejects_'+name,lambda chunks=chunks,budget=budget:packing(chunks,budget))
            result=dict(enumerated_subsets=all_rows,best=best,real_tokenizer_or_permission_enforcement_tested=False)
            assert question['answer']==1
        else:raise AssertionError(kind)
        observations.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,passed=True,result=result))
        mappings.append(dict(bank=draft['bank'],number=draft['number'],old_id=old,proposed_new_id=new,
                             old_difficulty=originals[target]['question']['difficulty'],proposed_difficulty=question['difficulty'],applied=False))
    assert len(observations)==len(new_ids)==5
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    assert all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    result=dict(passed=True,drafts_checked=5,mappings=mappings,oracles=observations,boundary_cases=boundaries,
                python=sys.version,source_sha256=source,previous_draft_sha256=previous_sha,
                draft_sha256=sha(ROOT/'question-cross-bank-drafts-03.json'),helper_sha256=sha(Path(__file__)),
                current_questions_compared=350,previous_proposed_IDs_compared=42,live_question_ID_changes=0,
                prerequisite_teaching_complete=False,all_pair_semantic_review_complete=False,
                real_model_or_embedding_or_ANN_quality_tested=False,production_or_app_database_writes=0,
                approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=5,boundary_cases=len(boundaries),live_ID_changes=0)))


if __name__=='__main__':main()
