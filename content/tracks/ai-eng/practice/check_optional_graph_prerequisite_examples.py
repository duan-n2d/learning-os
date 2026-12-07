"""Run every displayed Cypher query and Python block on private graph fixtures."""
from pathlib import Path
from contextlib import redirect_stdout
import hashlib
import importlib.metadata
import io
import json
import os
import re
import site
import subprocess
import sys
import uuid

site.addsitedir(str(Path(os.environ['TEMP'])/'ai-optional-rdf'))
from neo4j import GraphDatabase
from rdflib import Graph, BNode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/optional-graph-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def blocks(slug,kind):
    return re.findall(r'^```'+kind+r'\n(.*?)^```',(ROOT/f'library/{slug}.md').read_text(encoding='utf-8'),re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(), 'Preserve runtime receipts'
    cypher=blocks('cypher-worked-example','cypher')
    driver_code=blocks('cypher-worked-example','python')
    rdf_code=blocks('graph-decision','python')
    assert len(cypher)==13 and len(driver_code)==len(rdf_code)==1
    uri='bolt://127.0.0.1:17687'
    run=str(uuid.uuid4())
    python_rows,query_rows,cases=[],[],[]
    with GraphDatabase.driver(uri,auth=None,connection_timeout=5) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            def rows(query,**params):return session.run(query,params).values()
            assert rows('MATCH(n) RETURN count(n)')==[[0]], 'Require empty dedicated exercise database'
            assert rows('SHOW CONSTRAINTS YIELD name RETURN name')==[], 'Do not alter preexisting constraints'
            engine=rows('CALL dbms.components() YIELD name,versions,edition RETURN name,versions,edition')
            expected=[[],[['A'],['B'],['C']],[['B']],[['A']],[['B','org-v1']],[],
                      [],[['T'],['T']],[['T']],[[['S','L','T']],[['S','R','T']]],[],[['literal-property']],[['An']]]
            try:
                for number,query in enumerate(cypher,1):
                    params = {'person_id':'Z'} if number==6 else {'field':'name'} if number==13 else {}
                    actual=rows(query,**params)
                    assert actual==expected[number-1],(number,actual,expected[number-1])
                    query_rows.append(dict(number=number,query=query,parameters=params,rows=actual,passed=True))
                    if number==1:
                        rows("MATCH(n:Person) WHERE n.id IN ['A','B','C'] SET n.exercise_run=$run",run=run)
                    if number==7:
                        rows("MATCH(n:RouteDemo) WHERE n.id IN ['S','L','R','T'] SET n.exercise_run=$run",run=run)
                assert rows(cypher[5],person_id='C')==[['B']]
                cases.append(dict(name='parameter_found_person',passed=True))
                assert rows(cypher[12],field='absent')==[[None]]
                assert rows(cypher[12],field='name] RETURN 99')==[[None]]
                cases.extend([dict(name='missing_dynamic_property_is_null',passed=True),dict(name='parameter_remains_literal_property_name',passed=True)])
                session.run("MATCH (:Person {id:'B'})-[r:MANAGES]->(:Person {id:'C'}) SET r.active=false").consume()
                assert rows(cypher[4])==[]
                session.run("MATCH (:Person {id:'B'})-[r:MANAGES]->(:Person {id:'C'}) SET r.active=true").consume()
                session.run("MATCH (:Person {id:'A'})-[r:MANAGES]->(:Person {id:'B'}) SET r.active=false").consume()
                assert rows(cypher[4])==[['B','org-v1']]
                assert rows("MATCH p=(:Person {id:'A'})-[:MANAGES*2]->(:Person {id:'C'}) WHERE all(r IN relationships(p) WHERE r.active=true) RETURN length(p)")==[]
                session.run("MATCH (:Person {id:'A'})-[r:MANAGES]->(:Person {id:'B'}) SET r.active=true").consume()
                cases.extend([dict(name='last_edge_inactive_removes_direct_result',passed=True),dict(name='active_last_edge_does_not_prove_entire_path_active',passed=True)])
                namespace={'__name__':'graph_article'}
                exec(compile(driver_code[0],'cypher-worked-example:python','exec'),namespace)

                class CountedSession:
                    def __init__(self):self.calls=0
                    def run(self,*args,**kwargs):
                        self.calls+=1
                        return session.run(*args,**kwargs)

                counted=CountedSession()
                assert namespace['read_field'](counted,'name')==['An'] and counted.calls==1
                for value in ['field','secret']:
                    try:namespace['read_field'](counted,value)
                    except ValueError as exc:assert str(exc)=='field_not_allowed'
                    else:raise AssertionError('Unapproved field allowed')
                    assert counted.calls==1
                    cases.append(dict(name='allowlist_denies_before_driver',field=value,passed=True))
                script=OUT/'read_graph_field.py'
                assert not script.exists()
                script.write_text(driver_code[0],encoding='utf-8')
                env=dict(os.environ,NEO4J_URI=uri,NEO4J_USER='demo-user',NEO4J_PASSWORD='demo-only',PYTHONIOENCODING='utf-8')
                result=subprocess.run([sys.executable,str(script.resolve())],env=env,capture_output=True,timeout=20)
                (OUT/'driver.stdout.log').write_bytes(result.stdout)
                (OUT/'driver.stderr.log').write_bytes(result.stderr)
                assert result.returncode==0 and result.stdout.decode('utf-8').strip()=="['An']",result.stderr.decode(errors='replace')
                python_rows.append(dict(slug='cypher-worked-example',block=1,code_sha256=hashlib.sha256(driver_code[0].encode()).hexdigest(),passed=True,real_driver_main_executed=True))
                rows("CREATE (:Person {id:'D',name:'SharedName',exercise_run:$run}),(:Person {id:'E',name:'SharedName',exercise_run:$run})",run=run)
                named=rows("MATCH(p:Person {name:'SharedName'}) RETURN p.id ORDER BY p.id")
                assert named==[['D'],['E']]
                cases.append(dict(name='same_name_different_ids_remain_two_nodes',passed=True))
                rows(cypher[6])
                rows("MATCH(n:RouteDemo) WHERE n.id IN ['S','L','R','T'] AND n.exercise_run IS NULL SET n.exercise_run=$run",run=run)
                assert rows('MATCH(n:RouteDemo) RETURN count(n),count(DISTINCT n.id)')==[[8,4]]
                assert rows(cypher[7])==[['T'],['T'],['T'],['T']]
                assert rows(cypher[8])==[['T']]
                cases.append(dict(name='distinct_endpoint_can_hide_duplicate_ingest_but_does_not_fix_nodes',passed=True))
            finally:
                rows('MATCH(n {exercise_run:$run}) DETACH DELETE n',run=run)
                assert rows('MATCH(n) RETURN count(n)')==[[0]]
                assert rows('SHOW CONSTRAINTS YIELD name RETURN name')==[]
    rdf,output={'__name__':'__main__'},io.StringIO()
    with redirect_stdout(output):exec(compile(rdf_code[0],'graph-decision:python','exec'),rdf)
    python_rows.append(dict(slug='graph-decision',block=1,stdout=output.getvalue(),code_sha256=hashlib.sha256(rdf_code[0].encode()).hexdigest(),passed=True))
    renamed=Graph().parse(data=rdf['prefix']+rdf['right_body'].replace('_:item','_:other'),format='turtle')
    assert len(set((rdf['left']+renamed).subjects()))==2
    cases.append(dict(name='independent_blank_label_rename_does_not_merge_subjects',passed=True))
    unsafe=Graph()
    for _,predicate,value in rdf['merged']:unsafe.add((BNode('same'),predicate,value))
    assert len(set(unsafe.subjects()))==1 and len(unsafe)==2
    cases.append(dict(name='manual_bnode_relabel_can_collapse_subjects',passed=True))
    first=Graph().parse(data=rdf['prefix']+'ex:person7 ex:name "Alpha" .',format='turtle')
    second=Graph().parse(data=rdf['prefix']+'ex:person7 ex:name "Beta" .',format='turtle')
    assert len(first+second)==2 and len(set((first+second).subjects()))==1
    cases.append(dict(name='same_explicit_iri_is_one_rdf_term_not_business_identity_proof',passed=True))
    result=dict(passed=True,python_blocks=python_rows,displayed_cypher_queries=query_rows,boundary_cases=cases,
                engine=engine,neo4j_driver=importlib.metadata.version('neo4j'),rdflib=importlib.metadata.version('rdflib'),
                rdf_subject_counts=dict(independent_merge=2,raw_concatenated_document=1,manual_relabel=1,same_iri=1),
                cleanup_remaining_nodes=0,cleanup_remaining_constraints=0,
                private_runtime_authentication_disabled=True,real_authorization_or_graphRAG_extraction_or_reasoner_tested=False,
                source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['cypher-worked-example','graph-decision']},
                helper_sha256=sha(Path(__file__)),course_driver_script_sha256=sha(script),
                production_database_writes=0,real_model_calls=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=2,displayed_cypher_queries=len(query_rows),boundary_cases=len(cases),engine=engine,rdflib=result['rdflib'],remaining_nodes=0)))


if __name__=='__main__':
    main()
