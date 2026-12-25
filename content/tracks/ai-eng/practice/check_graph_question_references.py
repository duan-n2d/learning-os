"""Real Neo4j paths and SQLite relation baseline on a dedicated, empty test DB."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sqlite3
import uuid
import yaml
from neo4j import GraphDatabase

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/graph-question-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    bank=ROOT/'questions/graph.yaml';doc=yaml.safe_load(bank.read_text(encoding='utf-8'))
    # Query text comes from the reviewed stem. Do not replace bag semantics with DISTINCT.
    query=doc['questions'][3]['stem'].split('Cypher ',1)[1].split(' trả về',1)[0]
    assert query=="MATCH (a:Person)-[:KNOWS*1..3]->(b:Person {name: 'Lan'}) RETURN a"
    run_id=str(uuid.uuid4());checks=[]
    with GraphDatabase.driver('bolt://127.0.0.1:17687',auth=None) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            def rows(cypher,**params):return session.run(cypher,params).values()
            def check(name,actual,expected):
                checks.append(dict(name=name,actual=actual,expected=expected,passed=actual==expected))
                assert actual==expected,(name,actual,expected)
            assert rows('MATCH(n) RETURN count(n)')==[[0]],'Never clear a preexisting database'
            engine=rows('CALL dbms.components() YIELD name,versions,edition RETURN name,versions,edition')
            try:
                rows('''CREATE (a:Person {id:'A',name:'An',tenant:'A',__ai_check_run:$run}),
                    (b:Person {id:'B',name:'Binh',tenant:'A',__ai_check_run:$run}),
                    (d:Person {id:'D',name:'Dung',tenant:'A',__ai_check_run:$run}),
                    (l:Person {id:'L',name:'Lan',tenant:'A',__ai_check_run:$run}),
                    (x:Person {id:'X',name:'Other',tenant:'A',__ai_check_run:$run}),
                    (a)-[:KNOWS {eid:1,active:true,source:'v1'}]->(b),
                    (b)-[:KNOWS {eid:2,active:true,source:'v1'}]->(l),
                    (a)-[:KNOWS {eid:3,active:true,source:'v1'}]->(d),
                    (d)-[:KNOWS {eid:4,active:true,source:'v1'}]->(l),
                    (l)-[:KNOWS {eid:5,active:true,source:'v1'}]->(a),
                    (x)-[:OTHER]->(l)''',run=run_id)
                actual=sorted(r['a']['id'] for r in session.run(query))
                check('actual-stem-path-bag-with-cycle',actual,['A','A','B','D','L','L'])
                check('node-can-repeat-via-cycle','L' in actual,True)
                check('return-is-not-distinct',actual.count('A'),2)
                check('relationship-type-excludes-other','X' in actual,False)
                distinct=rows("MATCH(a:Person)-[:KNOWS*1..3]->(:Person {name:'Lan'}) RETURN DISTINCT a.id ORDER BY a.id")
                check('explicit-distinct',distinct,[['A'],['B'],['D'],['L']])
                incoming=rows("MATCH(a:Person)-[:KNOWS]->(:Person {name:'Lan'}) RETURN a.id ORDER BY a.id")
                outgoing=rows("MATCH(:Person {name:'Lan'})-[:KNOWS]->(a:Person) RETURN a.id ORDER BY a.id")
                check('one-hop-incoming',incoming,[['B'],['D']])
                check('reversed-direction-is-different',outgoing,[['A']])

                with sqlite3.connect(':memory:') as db:
                    db.execute('CREATE TABLE edges(eid INTEGER PRIMARY KEY,source TEXT,target TEXT)')
                    db.executemany('INSERT INTO edges VALUES(?,?,?)',[(1,'A','B'),(2,'B','L'),(3,'A','D'),(4,'D','L'),(5,'L','A')])
                    sql='''WITH RECURSIVE path(start,node,depth,used) AS (
                      SELECT source,target,1,','||eid||',' FROM edges
                      UNION ALL
                      SELECT p.start,e.target,p.depth+1,p.used||e.eid||',' FROM path p JOIN edges e ON e.source=p.node
                      WHERE p.depth<3 AND instr(p.used,','||e.eid||',')=0)
                      SELECT start FROM path WHERE node='L' ORDER BY start'''
                    sql_actual=[r[0] for r in db.execute(sql)]
                check('sqlite-recursive-relationship-unique-baseline',sql_actual,actual)

                active_query="MATCH p=(a:Person)-[:KNOWS*1..3]->(:Person {name:'Lan'}) WHERE all(r IN relationships(p) WHERE r.active AND r.source='v1') RETURN a.id ORDER BY a.id"
                rows("MATCH(:Person {id:'B'})-[r:KNOWS]->(:Person {id:'L'}) SET r.active=false")
                check('all-edge-active-filter',rows(active_query),[['A'],['D'],['L']])
                check('raw-pattern-does-not-check-active',sorted(r['a']['id'] for r in session.run(query)),actual)
                rows("MATCH(:Person {id:'B'})-[r:KNOWS]->(:Person {id:'L'}) SET r.active=true")
                check('restored-active-paths',rows(active_query),[[x] for x in actual])

                before=rows('MATCH(n) RETURN count(n)')
                hostile="Lan'}) MATCH(n) DETACH DELETE n //"
                check('driver-value-parameter-is-data',rows('MATCH(p:Person {name:$name}) RETURN p.id',name=hostile),[])
                check('parameter-did-not-change-nodes',rows('MATCH(n) RETURN count(n)'),before)

                rows("MATCH(a:Person {id:'A'}),(l:Person {id:'L'}) CREATE (p:Person {id:'private',name:'Private',tenant:'B',__ai_check_run:$run}), (a)-[:KNOWS {active:true,source:'v1'}]->(p),(p)-[:KNOWS {active:true,source:'v1'}]->(l)",run=run_id)
                paths=rows("MATCH p=(a:Person {id:'A'})-[:KNOWS*1..3]->(l:Person {id:'L'}) WHERE a.tenant='A' AND l.tenant='A' RETURN [n IN nodes(p)|n.id] ORDER BY [n IN nodes(p)|n.id]")
                check('endpoints-only-filter-leaks-private-intermediate',any('private' in path[0] for path in paths),True)
                safe=rows("MATCH p=(:Person {id:'A'})-[:KNOWS*1..3]->(:Person {id:'L'}) WHERE all(n IN nodes(p) WHERE n.tenant=$tenant) RETURN [n IN nodes(p)|n.id] ORDER BY [n IN nodes(p)|n.id]",tenant='A')
                check('all-nodes-trusted-scope',safe,[[['A','B','L']],[['A','D','L']]])

                rows("CREATE (p:Person {id:'L2',name:'Lan',tenant:'A',__ai_check_run:$run})",run=run_id)
                check('same-name-not-identity',rows("MATCH(p:Person {name:'Lan'}) RETURN p.id ORDER BY p.id"),[['L'],['L2']])
                rows("MATCH(a:Person {id:'A'}) CREATE (c:Company {id:'company',__ai_check_run:$run}), (a)-[:WORKS_AT {since:2021,source:'employment-v1'}]->(c)",run=run_id)
                check('relationship-property-since',rows("MATCH(:Person {id:'A'})-[r:WORKS_AT]->(:Company) RETURN r.since"),[[2021]])
            finally:
                rows('MATCH(n) WHERE n.__ai_check_run=$run DETACH DELETE n',run=run_id)
            check('scoped-cleanup',rows('MATCH(n) RETURN count(n)'),[[0]])
    lesson_receipt=json.loads((OUT/'lesson-cypher-real.json').read_text(encoding='utf-8'))
    assert lesson_receipt['passed'] and len(lesson_receipt['checks'])==15
    receipt=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),engine=engine,transport='Bolt TCP loopback',
        actual_question_query=query,checks=checks,existing_lesson_checks=15,lesson_receipt_sha256=sha(OUT/'lesson-cypher-real.json'),
        lesson_source_sha256=sha(ROOT/'library/cypher-worked-example.md'),source_sha256=sha(bank),helper_sha256=sha(Path(__file__)),
        project_database_writes=0,synthetic_nodes_scoped_and_cleaned=True,external_model_calls=0,
        limits=['Dedicated unauthenticated test instance with synthetic data; trusted-scope WHERE examples do not prove database-role security.',
                'No GraphRAG LLM extraction, actual Leiden run, SPARQL engine, vector search or production performance benchmark.',
                'SQL comparison checks the same tiny relation/path semantics, not superiority of either storage engine.',
                'Engine startup has vendor default telemetry/discovery behavior; no claim that all process network activity was audited.'])
    (OUT/'native-references.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,neo4j_question_checks=len(checks),existing_lesson_checks=15,scoped_cleanup=True)))


if __name__=='__main__':main()
