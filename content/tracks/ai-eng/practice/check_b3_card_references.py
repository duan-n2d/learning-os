"""RAG-card references with local math, actual lexical baseline and SQLite lifecycle guards."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
from fractions import Fraction
import hashlib
import json
import math
import sqlite3
from reference import Implementation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b3-card-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    results={};cfg=json.loads((ROOT/'b3-card-review-config.json').read_text(encoding='utf-8'))
    pg=json.loads((OUT/'pgvector-real.json').read_text(encoding='utf-8'))
    assert pg['passed'] and pg['private_server_stopped']
    assert pg['helper_sha256']==sha(ROOT/'practice/run_pgvector_card_reference.py')
    query=cfg['decks']['ai-llm-rag'][26]['example'].split(';',1)[0]+';'
    executed=next(c for c in pg['checks'] if c['name']=='actual-card-query')
    assert executed['sql']==query and executed['actual']==['A','B']
    results['real_pgvector_sql_binding']=dict(receipt_sha256=sha(OUT/'pgvector-real.json'),
        postgresql_version=pg['postgresql_version'],pgvector_version=pg['pgvector_version'],checks=len(pg['checks']),
        exact_card_sql_unchanged_after_draft_copyedit=True,
        source_note='PG receipt predates spacing edits to other card text; the executed SQL and helper match exactly. It verifies the SQL/index cases, not every bank definition.',
        newer_features_not_executed=pg['version_specific_limits'])
    q=[1,0];vectors=[[1,0],[.6,.8],[-1,0]]
    dot=lambda a,b:sum(x*y for x,y in zip(a,b))
    def cosine(a,b):
        denominator=math.sqrt(dot(a,a)*dot(b,b))
        if denominator==0:raise ValueError('cosine undefined for zero vector')
        return dot(a,b)/denominator
    scores=[dot(q,v) for v in vectors]
    assert all(math.isclose(dot(q,v),cosine(q,v)) for v in vectors)
    assert cosine([1,0],[-1,0])==-1
    assert all(math.isclose(sum((a-b)**2 for a,b in zip(q,v)),2-2*dot(q,v)) for v in vectors)
    try:cosine(q,[0,0])
    except ValueError:pass
    else:raise AssertionError('Zero-vector cosine unexpectedly accepted')
    assert dot(q,[10,1])>dot(q,[1,0]) and cosine(q,[10,1])<cosine(q,[1,0])
    results['vector_metric_reference']=dict(unit_dot_scores=scores,negative_cosine=-1,zero_vector_rejected=True,
        unit_squared_l2_identity=True,non_unit_order_can_differ=True)
    docs={'A':[1,0],'B':[0,1]}
    original=max(docs,key=lambda k:dot([1,0],docs[k]));rotated=max(docs,key=lambda k:dot([0,1],docs[k]))
    assert original=='A' and rotated=='B'
    results['same_dimension_not_same_space']=dict(original_top='A',uncoordinated_rotated_query_top='B',dimensions_both=2,
        real_embedding_encoder_tested=False)
    exact={'A','B','C','D','E'};approx={'A','B','C','D','X'}
    assert Fraction(len(exact&approx),len(exact))==Fraction(4,5)
    gold=[{'a','b'},{'c','d'}];found=[{'a'},{'c'}]
    hits=[int(bool(g&r)) for g,r in zip(gold,found)]
    recalls=[Fraction(len(g&r),len(g)) for g,r in zip(gold,found)]
    assert hits==[1,1] and recalls==[Fraction(1,2),Fraction(1,2)]
    results['three_different_retrieval_metrics']=dict(ann_neighbor_recall='4/5',relevance_macro_recall='1/2',query_hit_rate=1.0,
        precision_when_two_of_five_relevant='2/5',gold_sets_are_hand_labeled=True)
    rankings=[['A','B','C'],['B','C','A']];fused=defaultdict(float)
    for ranking in rankings:
        for rank,item in enumerate(ranking,1):fused[item]+=1/(60+rank)
    fused_order=sorted(fused,key=lambda k:(-fused[k],k));assert fused_order==['B','A','C']
    results['rank_fusion']=dict(constant=60,rank_one_contribution=1/61,rank_two_contribution=1/62,order=fused_order,
        constant_is_not_top_k=True)
    probabilities=[.6,.3,.1];total=0;selected=[]
    for i,p in enumerate(probabilities):
        selected.append(i);total+=p
        if total>=.8:break
    assert selected==[0,1]
    results['nucleus_set_reference']=dict(probabilities=probabilities,p=.8,selected_positions=selected,actual_model_sampling=False)
    corpus=[dict(id='allow',tenant='A',text='refund policy'),dict(id='foreign',tenant='B',text='refund policy')]
    found=Implementation().retrieve('refund','A',corpus)
    assert [d['id'] for d in found]==['allow']
    results['actual_lexical_tenant_reference']=dict(returned=['allow'],embedding_bm25_reranker_or_full_per_user_acl_tested=False)

    with sqlite3.connect(':memory:') as db:
        db.executescript('''
          CREATE TABLE docs(id TEXT PRIMARY KEY,tenant TEXT,version INTEGER,deleted INTEGER,parent TEXT,text TEXT);
          CREATE TABLE grants(principal TEXT,source TEXT,PRIMARY KEY(principal,source));
          CREATE TABLE cache(query TEXT,principal TEXT,source TEXT,version INTEGER,answer TEXT);
        ''')
        db.executemany('INSERT INTO docs VALUES(?,?,?,?,?,?)',[
            ('own','A',1,0,None,'refund v1'),('foreign','B',1,0,None,'foreign private'),
            ('child','A',1,0,'parent','public child'),('parent','A',1,0,None,'private parent')])
        db.executemany('INSERT INTO grants VALUES(?,?)',[('user-A','own'),('user-A','child'),('user-B','foreign')])
        db.executemany('INSERT INTO cache VALUES(?,?,?,?,?)',[
            ('refund','user-B','foreign',1,'foreign answer'),('own-query','user-A','own',1,'old own answer')])
        guard='''SELECT c.answer FROM cache c JOIN docs d ON d.id=c.source AND d.version=c.version
          JOIN grants g ON g.source=d.id AND g.principal=?
          WHERE c.query=? AND c.principal=g.principal AND d.tenant=? AND d.deleted=0'''
        assert db.execute("SELECT answer FROM cache WHERE query='refund'").fetchone()==('foreign answer',)
        assert db.execute(guard,('user-A','refund','A')).fetchall()==[]
        assert db.execute(guard,('user-A','own-query','A')).fetchall()==[('old own answer',)]
        db.execute("DELETE FROM grants WHERE principal='user-A' AND source='own'")
        assert db.execute(guard,('user-A','own-query','A')).fetchall()==[]
        results['cache_current_authorization']=dict(query_only_key_can_leak=True,current_principal_scope_guard_denies=True,
            permission_revocation_denies_old_entry_without_content_change=True)
        db.execute("INSERT INTO grants VALUES('user-A','own')")
        db.execute("UPDATE docs SET version=2,text='refund v2' WHERE id='own'")
        assert db.execute(guard,('user-A','own-query','A')).fetchall()==[]
        db.execute("UPDATE cache SET version=2,answer='current own answer' WHERE source='own'")
        assert db.execute(guard,('user-A','own-query','A')).fetchall()==[('current own answer',)]
        db.execute("UPDATE docs SET version=3,deleted=1 WHERE id='own'")
        assert db.execute(guard,('user-A','own-query','A')).fetchall()==[]
        assert db.execute("SELECT count(*) FROM cache WHERE source='own'").fetchone()==(1,)
        db.execute("DELETE FROM cache WHERE source='own'")
        results['freshness_and_deletion']=dict(old_version_cache_denied=True,new_version_entry_allowed=True,
            tombstone_denies_serving_but_raw_cache_row_remains=True,explicit_fixture_cache_delete_executed=True,
            all_backups_or_exports_deleted_not_proved=True)
        naive_parent=db.execute("SELECT p.text FROM docs c JOIN docs p ON p.id=c.parent WHERE c.id='child'").fetchall()
        safe_parent=db.execute("SELECT p.text FROM docs c JOIN docs p ON p.id=c.parent JOIN grants g ON g.source=p.id AND g.principal=? WHERE c.id='child' AND p.deleted=0 AND p.tenant=?",('user-A','A')).fetchall()
        assert naive_parent==[('private parent',)] and safe_parent==[]
        results['parent_expansion_boundary']=dict(child_authorized=True,parent_not_authorized=True,
            naive_parent_can_expose_private_text=True,independent_parent_guard_denies=True)
        db.execute('CREATE TABLE lifecycle(id TEXT PRIMARY KEY,version INTEGER,deleted INTEGER)')
        db.execute("INSERT INTO lifecycle VALUES('A',2,1)")
        db.execute("INSERT INTO lifecycle VALUES('A',1,0) ON CONFLICT(id) DO UPDATE SET version=excluded.version,deleted=excluded.deleted WHERE excluded.version>lifecycle.version")
        assert db.execute('SELECT version,deleted FROM lifecycle').fetchone()==(2,1)
        results['out_of_order_source_event']=dict(new_tombstone_version=2,stale_upsert_version=1,newer_deletion_preserved=True,
            globally_ordered_version_assumption=True)
    records=[dict(tenant='A',scope='public',content_hash='same'),dict(tenant='A',scope='private',content_hash='same'),dict(tenant='B',scope='private',content_hash='same')]
    assert len({r['content_hash'] for r in records})==1
    assert len({(r['tenant'],r['scope'],r['content_hash']) for r in records})==3
    results['dedup_acl_negative_control']=dict(text_hash_group_count=1,identity_scope_aware_group_count=3,
        full_canonical_source_policy_not_implemented=True)
    complete='Refunds: 30 days. Exception: clearance excluded.'
    budget=20;naive=complete[:budget]
    assert 'Exception' not in naive and len(complete)>budget
    results['packing_unit_and_budget']=dict(complete_clause_characters=len(complete),budget_characters=budget,
        naive_cut_loses_exception=True,decision='request more budget, select other complete evidence or abstain',
        actual_tokenizer_or_model_not_called=True)
    answerable=[True,True,True,False,False];all_refuse=[True]*5
    successes=sum(refuse==(not supported) for supported,refuse in zip(answerable,all_refuse))
    assert successes==2
    results['no_answer_negative_control']=dict(all_refuse_successes=2,tasks=5,answerable_failures=3,correct_no_answer_cases=2,
        actual_classifier_or_judge_tested=False)
    claims=['fee','window','owner'];supported={'fee','window'}
    assert Fraction(len(supported),len(claims))==Fraction(2,3)
    results['claim_coverage_reference']=dict(supported_claims=2,total_claims=3,unweighted_coverage='2/3',
        manual_fixture_oracle_not_automated_free_text_entailment=True)

    review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
    def card(deck,number):return next(r for r in review['rows'] if r['deck']==deck and r['number']==number)
    pending=[]
    for number,proposed,reason in [
        (15,'Có cần cùng embedding model cho tài liệu và câu hỏi không?','Bỏ tiền đề bắt buộc cùng model; back hiện tại đã nói đúng cặp encoder tương thích.'),
        (20,'Hợp đồng dịch vụ embedding cần kiểm gì?','Cân nhắc thay câu danh mục provider mau cũ bằng năng lực kiểm hợp đồng; đây là đổi ý thẻ, cần quyết định về lịch sử SRS.')]:
        old=card('ai-llm-rag',number)
        new_id='s_'+hashlib.sha1(('ai-llm-rag\0'+proposed).encode()).hexdigest()[:16]
        pending.append(dict(old_front=old['front'],old_id=old['id'],proposed_front=proposed,new_id_if_approved=new_id,
            reason=reason,approval_received=False,applied=False))
    (OUT/'pending-fronts.json').write_text(json.dumps(dict(rows=pending,front_changes_applied=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pairs=[]
    for keep,replace,reason in [
        (card('ai-llm-rag',7),card('ai-llm-rag',8),'Temperature definition already covers the no-determinism guarantee; separate question repeats that decision.'),
        (card('ai-llm-rag',15),card('ai-rag-data',12),'Both center on compatible query/document encoders; consider one canonical card and a genuinely different runtime-migration exercise.')]:
        pairs.append(dict(keep=dict(deck=keep['deck'],id=keep['id'],front=keep['front']),candidate=dict(deck=replace['deck'],id=replace['id'],front=replace['front']),
            reason=reason,approval_received=False,applied=False))
    (OUT/'semantic-candidates.json').write_text(json.dumps(dict(rows=pairs,fully_duplicate_free=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),observations=results,
        source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),reference_sha256=sha(ROOT/'practice/reference.py'),
        pg_receipt_sha256=sha(OUT/'pgvector-real.json'),project_database_writes=0,external_model_calls=0,
        limits=['Vector/ranking/metric formulas use synthetic geometry or manual relevance labels, not real semantic encoders or model quality.',
                'SQLite guard examples and the existing lexical reference are not an audit of all production authorization paths.',
                'No live tokenizer, embedding/reranking/Anthropic/Databricks endpoint, BM25 engine or deletion of all replicas/backups was tested.',
                'Real pgvector checks use 0.6.0 on a tiny private cluster; newer features and production recall/latency remain unmeasured.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,observation_groups=len(results),pgvector_checks=len(pg['checks']),pending_fronts=2,semantic_candidate_groups=2)))


if __name__=='__main__':main()
