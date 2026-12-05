"""Execute the displayed examples, not a second handwritten oracle implementation.
Requires the dedicated empty Neo4j lab on 127.0.0.1:17688 for three Cypher targets.
All other examples use synthetic data and Python stdlib. No LLM or D1 calls.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import site
import time

site.addsitedir(str(Path(os.environ['TEMP']) / 'ai-runtime-check' / 'deps'))
ROOT = Path(__file__).resolve().parents[1]
FILES = {
    'agent-authority-and-repair': {'A17','A22','A43'},
    'agent-durability-and-reservations': {'A26','A49'},
    'ops-change-and-compatibility-contracts': {'O11','O28','O42'},
    'ops-evaluation-contrasts-and-mutants': {'O23','O36','O41','O44'},
    'ops-evidence-and-private-traces': {'O13','O17','O39'},
    'cypher-paths-null-and-retry': {'G8','G16','G25'},
    'graph-provenance-repair-and-invalidation': {'G20','G23','G26'},
    'graph-cost-workload-and-edge-quality': {'G7','G18','G29'},
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    assert os.environ.get('NEO4J_URI', 'bolt://127.0.0.1:17688') == 'bolt://127.0.0.1:17688'
    started = time.monotonic()
    results, source_hashes, checks = {}, {}, 0
    for slug, expected in FILES.items():
        path = ROOT / 'library' / (slug + '.md')
        raw = path.read_bytes()
        source_hashes['library/' + path.name] = hashlib.sha256(raw).hexdigest()
        blocks = re.findall(r'```python\n(# kernel-completion-example\n.*?)```', raw.decode('utf-8'), re.S)
        assert len(blocks) == 1, slug
        tree = ast.parse(blocks[0])
        checks += sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
        ns = {'__name__': '__main__'}
        exec(compile(tree, str(path), 'exec'), ns)
        assert set(ns['RESULTS']) == expected, slug
        assert not results.keys() & ns['RESULTS'].keys()
        results.update(ns['RESULTS'])
    assert len(results) == 24
    receipt = {
        'passed': True, 'displayed_python_blocks_executed': len(FILES),
        'explicit_assert_statements': checks, 'target_count': len(results),
        'source_sha256': source_hashes, 'results': results,
        'real_runtime': ['SQLite transactions', 'Python child processes', 'concurrent reservation threads',
                         'Neo4j typed paths, null predicates, uniqueness, commit/rollback'],
        'pure_fixture_oracles': 'All other targets are deterministic synthetic-data computations, not model quality or production benchmarks.',
        'real_LLM_calls': 0, 'production_writes': 0, 'seeded': False,
        'seconds': round(time.monotonic() - started, 2),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': True, 'targets': len(results), 'blocks': len(FILES), 'asserts': checks}))


if __name__ == '__main__':
    main()
