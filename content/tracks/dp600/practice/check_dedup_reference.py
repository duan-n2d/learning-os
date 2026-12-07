"""SQL data reference for pending mapping question;explicit WHERE is not a security policy test."""
from pathlib import Path
from contextlib import closing
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def main():
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript('''CREATE TABLE facts(region text,amount integer);
CREATE TABLE mapping(username text,region text);
INSERT INTO facts VALUES('EU',100),('APAC',50),('US',30);
INSERT INTO mapping VALUES('A','EU'),('A','APAC'),('A','EU');''')
        predicate='SELECT SUM(f.amount) FROM facts f WHERE EXISTS(SELECT 1 FROM mapping m WHERE m.username=? AND m.region=f.region)'
        a=db.execute(predicate,('A',)).fetchone()[0]
        unknown=db.execute(predicate,('unknown',)).fetchone()[0]
        wrong_join=db.execute('SELECT SUM(f.amount) FROM facts f JOIN mapping m ON m.region=f.region WHERE m.username=?',('A',)).fetchone()[0]
        raw=db.execute('SELECT SUM(amount) FROM facts').fetchone()[0]
        assert (a,unknown,wrong_join,raw)==(150,None,250,180)
    delta=json.loads((E/'delta-compaction-check.json').read_text(encoding='utf-8'))
    assert delta['passed'] and delta['compaction']['amount_before']==delta['compaction']['amount_after']==78
    assert delta['cross_table']['mixed']==dict(orders=150,lines=100)
    assert delta['cross_table']['aligned']==dict(orders=150,lines=150)
    result=dict(passed=True,scope='SQLite predicate/multiplicity data reference and reuse of recorded native Delta lab;not Fabric/DAX/RLS policy runtime',
        sql_user_a_total=a,sql_unknown_total=unknown,naive_mapping_join_total=wrong_join,raw_total=raw,
        sqlite_closed=True,fixture_in_memory=True,
        reused_delta_receipt='practice/runtime-evidence/delta-compaction-check.json',
        reused_delta_receipt_sha256=hashlib.sha256((E/'delta-compaction-check.json').read_bytes()).hexdigest(),
        delta_rerun=False,dax_engine_tested=False,fabric_tested=False,rls_policy_engine_tested=False,
        source_edits=0,project_database_writes=0,seeded=False,deployed=False)
    (E/'dedup-reference-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
