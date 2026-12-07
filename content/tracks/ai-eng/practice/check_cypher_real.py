"""Execute the actual lesson queries against a fresh, isolated local Neo4j DB."""
import argparse
import json
import re
import uuid
from pathlib import Path

from neo4j import GraphDatabase


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--uri', default='bolt://127.0.0.1:17687')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.uri != 'bolt://127.0.0.1:17687':
        raise ValueError('This check is scoped to the dedicated local test instance on port 17687')
    article = Path(__file__).resolve().parents[1] / 'library/cypher-worked-example.md'
    blocks = re.findall(r'```cypher\n(.*?)```', article.read_text(encoding='utf-8'), re.S)
    assert len(blocks) == 13
    run_id = str(uuid.uuid4())
    checks = []
    with GraphDatabase.driver(args.uri, auth=None) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            def rows(query, **parameters):
                return session.run(query, parameters).values()

            def check(name, query, expected, **parameters):
                actual = rows(query, **parameters)
                checks.append({'id': name, 'query': query.strip(), 'parameters': parameters,
                               'expected': expected, 'actual': actual, 'passed': actual == expected})
                assert actual == expected, (name, actual, expected)

            if rows('MATCH (n) RETURN count(n)') != [[0]]:
                raise RuntimeError('Use a fresh empty test DB; the checker will not clear preexisting data')
            version = rows('CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition')
            try:
                rows(blocks[0])
                rows('MATCH (p:Person) SET p.__ai_check_run=$run_id', run_id=run_id)
                check('created-3-nodes', 'MATCH (p:Person) RETURN count(p)', [[3]])
                check('created-2-edges', 'MATCH ()-[r:MANAGES]->() RETURN count(r)', [[2]])
                check('lesson-1-list', blocks[1], [['A'], ['B'], ['C']])
                check('lesson-2-direct', blocks[2], [['B']])
                check('lesson-3-two-hop', blocks[3], [['A']])
                check('lesson-4-source-active', blocks[4], [['B', 'org-v1']])
                check('lesson-5-missing-parameter', blocks[5], [], person_id='Z')
                check('lesson-5-present-parameter', blocks[5], [['B']], person_id='C')
                rows("MATCH (:Person {id:'B'})-[r:MANAGES]->(:Person {id:'C'}) SET r.active=false")
                check('revoked-edge', blocks[4], [])
                active_path = "MATCH (p:Person)-[a:MANAGES]->(:Person)-[b:MANAGES]->(:Person {id:'C'}) WHERE a.active AND b.active RETURN p.id"
                check('all-edges-need-active', active_path, [])
                rows("MATCH (:Person {id:'B'})-[r:MANAGES]->(:Person {id:'C'}) SET r.active=true")
                check('restored-active-path', active_path, [['A']])
                rows("CREATE (:Person {id:'A2', name:'An', __ai_check_run:$run_id})", run_id=run_id)
                check('same-name-different-id', "MATCH (p:Person {name:'An'}) RETURN p.id ORDER BY p.id", [['A'], ['A2']])
                rows("CREATE (p:Person {id:'alice',name:'Alice',__ai_check_run:$run_id}), (c:Company {name:'Acme',__ai_check_run:$run_id}), (city:City {name:'Hanoi',__ai_check_run:$run_id}), (p)-[:WORKS_AT]->(c), (c)-[:LOCATED_IN]->(city)", run_id=run_id)
                check('knowledge-graph-lesson-inline', "MATCH (p:Person)-[:WORKS_AT]->(c:Company)-[:LOCATED_IN]->(:City {name: 'Hanoi'}) RETURN p.name", [['Alice']])
                rows(blocks[6])
                rows('MATCH (n:RouteDemo) SET n.__ai_check_run=$run_id', run_id=run_id)
                check('two-paths-retain-bag-rows', blocks[7], [['T'], ['T']])
                check('distinct-target', blocks[8], [['T']])
                check('route-paths', blocks[9], [[['S', 'L', 'T']], [['S', 'R', 'T']]])
                rows(blocks[10])
                check('literal-property', blocks[11], [['literal-property']])
                check('dynamic-property', blocks[12], [['An']], field='name')
                before = rows('MATCH (p:Person) RETURN count(p)')[0][0]
                rows(blocks[0])
                rows('MATCH (p:Person) WHERE p.__ai_check_run IS NULL SET p.__ai_check_run=$run_id', run_id=run_id)
                check('create-is-not-idempotent', 'MATCH (p:Person) RETURN count(p)', [[before + 3]])
            finally:
                rows('MATCH (n) WHERE n.__ai_check_run=$run_id DETACH DELETE n', run_id=run_id)
            check('scoped-cleanup', 'MATCH (n) RETURN count(n)', [[0]])
    report = {'engine': version, 'transport': 'Bolt TCP', 'uri': args.uri,
              'source': str(article), 'checks': checks, 'passed': all(c['passed'] for c in checks)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Neo4j real engine: {len(checks)}/{len(checks)} checks passed")


if __name__ == '__main__':
    main()
