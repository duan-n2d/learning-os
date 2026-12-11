"""Local rank/coverage/cache references; not pgvector or managed-search execution."""
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import hashlib
import json
import math
import sqlite3
from reference import Implementation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/rag-question-review'


def main():
    scores=defaultdict(float)
    for ranking in [['A','B','C'],['B','C','A']]:
        for rank,doc in enumerate(ranking,1):scores[doc]+=1/(60+rank)
    order=sorted(scores,key=lambda d:(-scores[d],d));assert order==['B','A','C']
    gold=[set(range(10)),set(range(10,20))];retrieved=[{0},set(range(10,20))]
    recalls=[len(g&r)/len(g) for g,r in zip(gold,retrieved)]
    hits=[int(bool(g&r)) for g,r in zip(gold,retrieved)]
    macro=sum(recalls)/2;hit_rate=sum(hits)/2
    assert math.isclose(macro,.55) and hit_rate==1
    corpus=[dict(id='public-1',tenant=1,text='Giá sản phẩm là 100'),dict(id='secret-2',tenant=2,text='Giá sản phẩm là 200')]
    found=Implementation().retrieve('giá',1,corpus)
    assert [x['id'] for x in found]==['public-1']
    with sqlite3.connect(':memory:') as db:
        db.executescript('CREATE TABLE docs(id TEXT,tenant INTEGER,version INTEGER,deleted INTEGER);'
                         'CREATE TABLE cache(query TEXT,tenant INTEGER,source_id TEXT,version INTEGER,answer TEXT);')
        db.executemany('INSERT INTO docs VALUES (?,?,?,?)',[('A',1,1,0),('B',2,1,0)])
        db.execute("INSERT INTO cache VALUES ('price',2,'B',1,'secret-price')")
        naive=db.execute("SELECT answer FROM cache WHERE query='price'").fetchone()[0]
        safe_query='''SELECT c.answer FROM cache c JOIN docs d
          ON d.id=c.source_id AND d.tenant=c.tenant AND d.version=c.version
          WHERE c.query=? AND c.tenant=? AND d.deleted=0'''
        assert naive=='secret-price' and db.execute(safe_query,('price',1)).fetchall()==[]
        db.execute("INSERT INTO cache VALUES ('own-price',1,'A',1,'old-price')")
        assert db.execute(safe_query,('own-price',1)).fetchall()==[('old-price',)]
        db.execute("UPDATE docs SET deleted=1,version=2 WHERE id='A' AND tenant=1")
        assert db.execute("SELECT answer FROM cache WHERE query='own-price'").fetchall()==[('old-price',)]
        assert db.execute(safe_query,('own-price',1)).fetchall()==[]
        db.execute("DELETE FROM cache WHERE source_id='A' AND tenant=1")
        assert db.execute("SELECT COUNT(*) FROM cache WHERE source_id='A'").fetchone()[0]==0
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),
        rrf_scores=dict(scores),rrf_order=order,rrf_constant=60,
        per_query_recall=recalls,macro_recall=macro,hit_rate=hit_rate,
        source_lexical_reference_returned_ids=[x['id'] for x in found],
        cache_cases=dict(query_only_key_leaks_other_tenant=True,tenant_and_current_source_guard_denies=True,
                         source_tombstone_alone_leaves_raw_cached_row=True,current_version_and_deleted_guard_denies=True,
                         explicit_cache_delete_applied_in_fixture=True),
        source_sha256=hashlib.sha256((ROOT/'questions/rag.yaml').read_bytes()).hexdigest(),
        reference_sha256=hashlib.sha256((ROOT/'practice/reference.py').read_bytes()).hexdigest(),
        helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        pgvector_tested=False,managed_search_tested=False,embedding_or_reranker_tested=False,
        project_database_writes=0,external_model_calls=0,
        limits=['SQL and lexical fixture use trusted tenant metadata; not proof of identity/ACL service integration.',
                'Local cache guards are an example protocol, not a patch to the app or proof all replicas/backups were deleted.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,macro_recall=macro,hit_rate=hit_rate,tenant_cache_checks=True)))


if __name__=='__main__':main()
