"""Inspect actual source snippets and installed APIs, without executing Lakeflow."""
from pathlib import Path
import ast
import hashlib
import importlib.metadata
import inspect
import json
import re
from datetime import datetime, timezone

import yaml
from pyspark import pipelines as dp

ROOT = Path(__file__).resolve().parents[1]


def main():
    deck_path = ROOT / 'decks/dbx-ingestion-pipelines.yaml'
    doc = yaml.safe_load(deck_path.read_text(encoding='utf-8'))
    metadata = doc['cards'][9]
    assert metadata['front'].endswith('(_metadata)')
    original = metadata['example']
    error = None
    try:
        ast.parse(original)
    except SyntaxError as exc:
        error = dict(type=type(exc).__name__, line=exc.lineno, message=exc.msg)
    assert error is not None, 'Expected current unparenthesized multiline snippet to fail'
    corrected = '(' + original.strip() + ')\n'
    ast.parse(corrected)
    library_path = ROOT / 'library/lakeflow-declarative-pipelines.md'
    blocks = re.findall(r'```python\s*\n(.*?)```', library_path.read_text(encoding='utf-8'), re.S)
    assert len(blocks) == 1
    for block in blocks:
        ast.parse(block)
    names = ['table', 'materialized_view', 'expect', 'expect_or_drop',
             'expect_or_fail', 'create_auto_cdc_flow']
    apis = {name: hasattr(dp, name) for name in names}
    assert apis['table'] and apis['materialized_view']
    assert all(not apis[name] for name in ['expect', 'expect_or_drop', 'expect_or_fail'])
    result = dict(
        checked_at_utc=datetime.now(timezone.utc).isoformat(), passed=True,
        scope='Source AST and installed API inspection only; no pipeline execution',
        pyspark_version=importlib.metadata.version('pyspark'), apis=apis,
        api_module_sha256=hashlib.sha256(Path(inspect.getfile(dp)).read_bytes()).hexdigest(),
        metadata_example_original=original, metadata_example_error=error,
        proposed_parenthesized_example=corrected, corrected_ast_valid=True,
        library_python_blocks_ast_valid=len(blocks),
        source_sha256={str(p.relative_to(ROOT)).replace('\\', '/'):
                       hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in [deck_path, library_path]},
        actual_lakeflow_execution=False, actual_auto_cdc_execution=False,
        sql_snippets_executed=False, source_edits=0, ids_changed=0,
        seeded=False, deployed=False,
        limits=['Importable create_auto_cdc_flow is not proof of server/runtime support.',
                'No claim that every other deck fragment is a standalone Python program.',
                'AST validity does not establish Spark schema, dependency or runtime validity.'])
    target = ROOT / 'practice/runtime-evidence/pipeline-snippet-inspection.json'
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'pyspark_version', 'apis',
                       'corrected_ast_valid', 'actual_lakeflow_execution']}))


if __name__ == '__main__':
    main()
