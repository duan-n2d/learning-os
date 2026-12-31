"""Execute Python and displayed SQL from the current B4 articles in SQLite memory."""
from pathlib import Path
from contextlib import redirect_stdout, closing
import ast
import hashlib
import io
import json
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b4-prerequisite-review'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def literal_calls(block,method):
    return [node.args[0].value for node in ast.walk(ast.parse(block))
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
            and node.func.attr == method and node.args and isinstance(node.args[0],ast.Constant)
            and isinstance(node.args[0].value,str)]


def main():
    assert not (OUT/'native.json').exists(), 'Preserve runtime receipts'
    python_rows,sql_rows,cases = [],[],[]
    namespaces,source_blocks = {},{}
    for slug,expected in [('sql-minimum',1),('sqlite-ticket-lab',3)]:
        text = (ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        blocks = re.findall(r'^```(python|sql)\n(.*?)^```',text,re.M|re.S)
        namespace = {'__name__':'__main__'}
        py_number = sql_number = 0
        try:
            for language,block in blocks:
                if language == 'python':
                    py_number += 1
                    output = io.StringIO()
                    with redirect_stdout(output):
                        exec(compile(block,slug+f':block-{py_number}','exec'),namespace)
                    python_rows.append(dict(slug=slug,block=py_number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))
                    source_blocks[slug,py_number] = block
                else:
                    assert slug == 'sqlite-ticket-lab'
                    statements = [sql.strip() for sql in re.sub(r'--[^\n]*','',block).split(';') if sql.strip()]
                    for sql in statements:
                        result = namespace['db'].execute(sql).fetchall()
                        expected_sql = [[('T001',100),('T002',200)],[('A',2,300),('B',1,900)],[('T002',),('T003',)],[(4,500)]][sql_number]
                        assert result == expected_sql,(sql,result)
                        sql_rows.append(dict(sql=sql,rows=result,passed=True))
                        sql_number += 1
            assert py_number == expected
            namespaces[slug] = namespace
            if slug == 'sqlite-ticket-lab':
                assert sql_number == 4
                db = namespace['db']
                queries = literal_calls(source_blocks[slug,3],'execute')
                assert len(queries) == 3
                for event,expected_on,expected_where,expected_or in [
                    ('E4',[('T001',None),('T002','E4'),('T003',None)],[('T002','E4')],[('T002','E4'),('T003',None)]),
                    ('absent',[('T001',None),('T002',None),('T003',None)],[],[('T003',None)])]:
                    for label,sql,gold in zip(['on','where','or_null'],queries,[expected_on,expected_where,expected_or]):
                        actual = db.execute(sql,(event,)).fetchall()
                        assert actual == gold,(event,label,actual)
                        cases.append(dict(name='left_join_'+label,event=event,rows=actual,passed=True))
                assert db.execute("SELECT SUM(amount) FROM tickets WHERE customer_id='A'").fetchone() == (300,)
                cases.append(dict(name='amount_fixture_restored_after_distinct_experiment',passed=True))
                db.execute("INSERT INTO tickets VALUES ('T004','A',100,NULL)")
                assert db.execute("SELECT SUM(amount) FROM tickets WHERE customer_id='A'").fetchone() == (400,)
                exists_query = next(sql for sql in literal_calls(source_blocks[slug,2],'execute')
                                    if 'WHERE t.customer_id=? AND EXISTS' in sql)
                assert db.execute(exists_query,('A',)).fetchone() == (300,)
                assert db.execute(queries[0],('E1',)).fetchall()[-1] == ('T004',None)
                cases.append(dict(name='new_ticket_without_event_included_only_in_all_ticket_metric',passed=True))
        finally:
            # sql-minimum explicitly closed its own connection inside the article.
            if slug == 'sqlite-ticket-lab' and 'db' in namespace:
                namespace['db'].close()

    minimum = source_blocks['sql-minimum',1]
    ddl = literal_calls(minimum,'executescript')
    queries = literal_calls(minimum,'execute')
    assert len(ddl) == 1 and len(queries) == 4
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript(ddl[0])
        for state,golds in [
            ('with_null',[[],[('B',)],[('B',)]]),
            ('without_null',[[('B',)],[('B',)],[('B',)]]),
            ('empty',[[(None,),('A',),('B',)],[('A',),('B',)],[('A',),('B',)]])]:
            if state == 'without_null':
                db.execute('DELETE FROM excluded WHERE id IS NULL')
            if state == 'empty':
                db.execute('DELETE FROM excluded')
            for label,sql,gold in zip(['not_in','not_exists_nonnull','filtered_not_in'],queries[1:],golds):
                actual = db.execute(sql).fetchall()
                assert actual == gold,(state,label,actual,gold)
                cases.append(dict(name=label,excluded_state=state,rows=actual,passed=True))
        # Explicitly demonstrate the separate policy for a NULL outer candidate.
        db.execute("INSERT INTO excluded VALUES ('A'),(NULL)")
        unguarded = queries[2].replace('c.id IS NOT NULL AND ','')
        actual = db.execute(unguarded).fetchall()
        assert actual == [(None,),('B',)]
        cases.append(dict(name='not_exists_without_nonnull_outer_policy',rows=actual,passed=True))
    result = dict(passed=True,sqlite_version=sqlite3.sqlite_version,
                  python_blocks=python_rows,displayed_sql_statements=sql_rows,boundary_cases=cases,
                  source_sha256={f'library/{slug}.md':sha(ROOT/f'library/{slug}.md') for slug in ['sql-minimum','sqlite-ticket-lab']},
                  helper_sha256=sha(Path(__file__)),database_scope='SQLite :memory: synthetic fixtures only',
                  real_warehouse_or_model_tested=False,external_api_requests=0,
                  production_or_app_database_writes=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(python_rows),displayed_sql_statements=len(sql_rows),boundary_cases=len(cases),sqlite=sqlite3.sqlite_version)))


if __name__ == '__main__':
    main()
