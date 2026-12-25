"""Execute optional-card Cypher on the dedicated Neo4j DB, plus RDFLib/SPARQL and SQL baseline."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import importlib.metadata
import json
import os
import site
import sqlite3
import uuid
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
site.addsitedir(str(Path(os.environ['TEMP'])/'ai-optional-rdf'))
from rdflib import Graph, BNode, Literal, Namespace, RDF, RDFS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/optional-card-review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    review=read(OUT/'review.json');cards={r['front']:r['after'] for r in review['rows']}
    assert len(cards)==25 and all(sha(ROOT/n)==h for n,h in review['source_sha256'].items())
    checks=[];run=str(uuid.uuid4());constraint='ai_optional_id_'+run.replace('-','')[:12]
    def check(name,actual,expected):
        checks.append(dict(name=name,actual=actual,expected=expected,passed=actual==expected))
        assert actual==expected,(name,actual,expected)
    with GraphDatabase.driver('bolt://127.0.0.1:17687',auth=None) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            def rows(query,**params):return session.run(query,params).values()
            assert rows('MATCH(n) RETURN count(n)')==[[0]],'Refuse to clear preexisting data'
            assert rows('SHOW CONSTRAINTS YIELD name RETURN name')==[],'Use the isolated empty DB with no preexisting constraints'
            engine=rows('CALL dbms.components() YIELD name,versions,edition RETURN name,versions,edition')
            try:
                rows('''CREATE (a:Person:Employee {id:'A',name:'An',tenant:'A',__ai_check_run:$run}),
                  (b:Person {id:'B',name:'Binh',tenant:'A',__ai_check_run:$run}),
                  (l1:Person {id:'L1',name:'Lan',tenant:'A',__ai_check_run:$run}),
                  (l2:Person {id:'L2',name:'Lan',tenant:'A',__ai_check_run:$run}),
                  (z:Person {id:'Z',name:'NoCompany',tenant:'A',__ai_check_run:$run}),
                  (u {id:'U',__ai_check_run:$run}),
                  (c:Company {id:'C',name:'Acme',tenant:'A',__ai_check_run:$run}),
                  (a)-[:WORKS_AT {since:2021,source:'d1:v3:span7',active:true}]->(c),
                  (a)-[:WORKS_AT {since:2022,source:'d2:v1:span9',active:true}]->(c),
                  (a)-[:KNOWS {eid:1,active:true}]->(b),
                  (b)-[:KNOWS {eid:2,active:true}]->(l1),
                  (a)-[:KNOWS {eid:3,active:true}]->(l1),
                  (l1)-[:KNOWS {eid:4,active:true}]->(a)''',run=run)
                check('node-multiple-labels',rows("MATCH(p {id:'A'}) RETURN labels(p)"),[[['Person','Employee']]])
                check('node-no-label',rows("MATCH(p {id:'U'}) RETURN labels(p)"),[[[]]])
                # Extract the query substring literally from the reviewed example, not a replacement query.
                literal_queries={}
                for front in ['Node, relationship, property','Cypher MATCH','Graph traversal']:
                    query=cards[front]['example'].split('. (',1)[0]
                    literal_queries[front]=query
                check('literal-card-relationship-properties',sorted(rows(literal_queries['Node, relationship, property'])),[['A',2021],['A',2022]])
                check('literal-card-match-preserves-duplicates',rows(literal_queries['Cypher MATCH']),[['A'],['A']])
                check('literal-card-traversal',sorted(rows(literal_queries['Graph traversal'],id='A')),[['A'],['B'],['L1']])
                check('projection-does-not-dedup',rows('MATCH(p:Person)-[:WORKS_AT]->(:Company) RETURN p.id'),[['A'],['A']])
                check('explicit-distinct',rows('MATCH(p:Person)-[:WORKS_AT]->(:Company) RETURN DISTINCT p.id'),[['A']])
                check('opposite-direction-no-match',rows('MATCH(:Company)-[:WORKS_AT]->(p:Person) RETURN p.id'),[])
                optional="MATCH(p:Person {id:'Z'}) OPTIONAL MATCH(p)-[:WORKS_AT]->(c:Company) WHERE c.name='Acme' RETURN p.id,c.name"
                afterwith="MATCH(p:Person {id:'Z'}) OPTIONAL MATCH(p)-[:WORKS_AT]->(c:Company) WITH p,c WHERE c.name='Acme' RETURN p.id,c.name"
                check('optional-pattern-where-retains-null-row',rows(optional),[['Z',None]])
                check('where-after-with-removes-null-row',rows(afterwith),[])
                attack="Lan'}) MATCH(n) DETACH DELETE n //"
                count_before=rows('MATCH(n) RETURN count(n)')
                query=cards['Cypher parameter']['example'].split(' treats ',1)[0]
                literal_queries['Cypher parameter']=query
                check('literal-card-parameter-attack-is-value',rows(query,name=attack),[])
                check('parameter-keeps-node-count',rows('MATCH(n) RETURN count(n)'),count_before)
                check('dynamic-property-supported',rows("MATCH(p:Person {id:'A'}) RETURN p[$key]",key='name'),[['An']])
                check('dynamic-label-supported-in-this-engine',rows('MATCH(p:$($label)) RETURN count(p)',label='Person'),[[5]])
                check('same-name-not-same-entity',rows("MATCH(p:Person {name:'Lan'}) RETURN p.id ORDER BY p.id"),[['L1'],['L2']])
                pathquery="MATCH p=(:Person {id:'A'})-[:KNOWS*1..3]->(b) RETURN b.id"
                graph_bag=sorted(x[0] for x in rows(pathquery))
                check('bounded-path-bag-with-cycle',graph_bag,['A','A','B','B','L1','L1'])
                check('one-output-row-can-aggregate-six-paths',rows("MATCH p=(:Person {id:'A'})-[:KNOWS*1..3]->() RETURN count(p) LIMIT 1"),[[6]])
                with sqlite3.connect(':memory:') as db:
                    db.execute('CREATE TABLE edge(eid INTEGER,source TEXT,target TEXT)')
                    db.executemany('INSERT INTO edge VALUES(?,?,?)',[(1,'A','B'),(2,'B','L1'),(3,'A','L1'),(4,'L1','A')])
                    sql='''WITH RECURSIVE path(node,depth,used) AS (
                      SELECT target,1,','||eid||',' FROM edge WHERE source='A'
                      UNION ALL SELECT e.target,p.depth+1,p.used||e.eid||',' FROM path p JOIN edge e ON e.source=p.node
                      WHERE p.depth<3 AND instr(p.used,','||e.eid||',')=0)
                      SELECT node FROM path ORDER BY node'''
                    sql_bag=[r[0] for r in db.execute(sql)]
                check('recursive-sql-same-path-multiplicity',sql_bag,graph_bag)
                rows("MATCH(a:Person {id:'A'}),(l:Person {id:'L1'}) CREATE (x:Person {id:'private',tenant:'B',__ai_check_run:$run}), (a)-[:KNOWS {active:true}]->(x),(x)-[:KNOWS {active:true}]->(l)",run=run)
                endpoint="MATCH p=(a:Person {id:'A'})-[:KNOWS*1..3]->(b:Person {id:'L1'}) WHERE a.tenant='A' AND b.tenant='A' RETURN [n IN nodes(p)|n.id]"
                exposed=rows(endpoint)
                check('endpoint-only-permission-leaks-intermediate',any('private' in r[0] for r in exposed),True)
                safe="MATCH p=(:Person {id:'A'})-[:KNOWS*1..3]->(:Person {id:'L1'}) WHERE all(n IN nodes(p) WHERE n.tenant=$tenant) AND all(r IN relationships(p) WHERE r.active) RETURN [n IN nodes(p)|n.id] ORDER BY [n IN nodes(p)|n.id]"
                check('all-nodes-and-active-edges-scope',rows(safe,tenant='A'),[[['A','B','L1']],[['A','L1']]])
                rows("MATCH(:Person {id:'B'})-[r:KNOWS]->(:Person {id:'L1'}) SET r.active=false")
                check('revoked-intermediate-edge-excluded',rows(safe,tenant='A'),[[['A','L1']]])
                check('edge-source-and-version',rows("MATCH(:Person {id:'A'})-[r:WORKS_AT {since:2021}]->() RETURN r.source"),[['d1:v3:span7']])
                rows("CREATE (:OptionalCardCheck {id:'same',__ai_check_run:$run}),(:OptionalCardCheck {id:'same',__ai_check_run:$run})",run=run)
                check('schema-description-not-enforcement',rows('MATCH(n:OptionalCardCheck) RETURN count(n)'),[[2]])
                rows('MATCH(n:OptionalCardCheck) WHERE n.__ai_check_run=$run DETACH DELETE n',run=run)
                rows('CREATE CONSTRAINT '+constraint+' FOR (n:OptionalCardCheck) REQUIRE n.id IS UNIQUE')
                rows("CREATE (:OptionalCardCheck {id:'same',__ai_check_run:$run})",run=run)
                try:rows("CREATE (:OptionalCardCheck {id:'same',__ai_check_run:$run})",run=run)
                except Neo4jError:blocked=True
                else:blocked=False
                check('actual-constraint-rejects-duplicate',blocked,True)
            finally:
                rows('DROP CONSTRAINT '+constraint+' IF EXISTS')
                rows('MATCH(n) WHERE n.__ai_check_run=$run DETACH DELETE n',run=run)
            check('scoped-cleanup-empty-database',rows('MATCH(n) RETURN count(n)'),[[0]])
            check('scoped-cleanup-no-constraints',rows('SHOW CONSTRAINTS YIELD name RETURN name'),[])

    # RDF 1.1 fixtures: actual parser and SPARQL, without remote URL loading or entailment plugins.
    g=Graph().parse(data='@prefix ex: <https://example.test/> . _:a ex:name "An"@vi . ex:An ex:worksAt ex:Acme .',format='turtle')
    ex=Namespace('https://example.test/')
    check('rdf-blank-subject-and-language-literal',any(isinstance(s,BNode) and isinstance(o,Literal) and o.language=='vi' for s,p,o in g),True)
    g.add((ex.An,ex.worksAt,ex.Acme));check('rdf-graph-set-not-bag',len(g),2)
    names=[(str(r.name),r.name.language) for r in g.query('SELECT ?name WHERE { ?s <https://example.test/name> ?name }')]
    check('actual-sparql-literal-result',names,[('An','vi')])
    check('iri-not-string-literal',ex.An==Literal(str(ex.An)),False)
    g.add((ex.An,RDF.type,ex.Employee));g.add((ex.Employee,RDFS.subClassOf,ex.Person))
    check('rdfs-not-automatically-materialized',list(g.triples((ex.An,RDF.type,ex.Person))),[])
    # Cost arithmetic is a deliberately priced fixture, not a GraphRAG pipeline run.
    vector=Decimal('3')+Decimal('2');graph=Decimal('3')+Decimal('4')+Decimal('2')+Decimal('3')
    maintenance=Decimal('4');successes=4
    check('cost-includes-maintenance',str((graph+maintenance)/successes),'4')
    check('baseline-cost-same-success-denominator',str(vector/successes),'1.25')
    old=ROOT/'practice/runtime-evidence/graph-question-review/native-references.json'
    prior=read(old);assert prior['passed'] and prior['lesson_source_sha256']==sha(ROOT/'library/cypher-worked-example.md')
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),engine=engine,
        checks=checks,check_count=len(checks),source_sha256=review['source_sha256'],literal_card_queries=literal_queries,
        helper_sha256=sha(Path(__file__)),rdflib_version=importlib.metadata.version('rdflib'),
        prior_graph_receipt_sha256=sha(old),project_database_writes=0,external_model_calls=0,
        scoped_nodes_and_constraint_cleaned=True,neo4j_server_lifecycle='Managed separately; must stop the private instance after checks.',
        limits=['Neo4j on dedicated unauthenticated loopback DB; WHERE checks do not prove database role or production authorization.',
          'RDFLib parser/SPARQL fixtures, no OWL/RDFS reasoner, Leiden or LLM extraction/community-report execution.',
          'GraphRAG workflow statements checked against official docs, not real provider/model quality.',
          'SQL matches tiny path bag semantics, not a speed/storage-engine benchmark; synthetic cost units are not current prices.',
          'Neo4j vendor telemetry/discovery logs observed; process-wide network behavior not audited.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,checks=len(checks),neo4j_version=engine[0][1][0],scoped_cleanup=True)))

if __name__=='__main__':main()
