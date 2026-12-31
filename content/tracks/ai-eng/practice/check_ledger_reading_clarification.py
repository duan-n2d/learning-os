"""Guard a prose-only prerequisite addition; reuse exact unchanged runtime code."""
import hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'ledger-reading-clarification-01'
SECTIONS=[('http-api-failures','B1: SQL tối thiểu để chạy ledger')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert not (OUT/'native.json').exists()
before=read(OUT/'before.json');old=(OUT/'http-api-failures.before.md').read_text(encoding='utf-8')
name='library/http-api-failures.md';text=(ROOT/name).read_text(encoding='utf-8');heading=SECTIONS[0][1]
start=text.index('\n## '+heading+'\n');end=text.find('\n## ',start+len('\n## '+heading+'\n'))
assert end>start and text[:start]+text[end:]==old
assert start<text.index('\ndef open_ledger():')
codes=lambda s:re.findall(r'^```python\n(.*?)^```',s,re.M|re.S)
assert Counter(codes(text))==Counter(codes(old)) and len(codes(text))==3
prior=E/'kernel-foundations-prerequisite-review-01/native.json';runtime=read(prior)
expected=[r['code_sha256'] for r in runtime['python_blocks'] if r['slug']=='http-api-failures']
expected += [r['code_sha256'] for r in runtime['preserved_blocks_reexecuted'] if r['article']==name]
assert Counter(hashlib.sha256(c.encode()).hexdigest() for c in codes(text))==Counter(expected)
assert runtime['passed'] and len(runtime['boundary_cases'])==47
assert all(sha(ROOT/n)==h for n,h in before['source_sha256'].items() if n!=name)
assert all(sha(ROOT/n)==h for n,h in before['pending_draft_sha256'].items())
result=dict(passed=True,python_blocks=[],preserved_existing_python_blocks=3,new_executable_blocks=0,runtime_tests_rerun=False,
    exact_code_hashes=expected,previous_runtime_receipt_sha256=sha(prior),previous_runtime_boundary_cases=47,
    source_sha256={name:sha(ROOT/name)},helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
    source_guards=['all_prior_prose_preserved','primer_before_SQL_code','all_three_displayed_python_blocks_unchanged','all_other_87_sources_unchanged','all_74_proposals_unchanged'],
    production_or_app_database_writes=0,real_ai_requests=0,seeded=False,deployed=False)
(OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,new_code_blocks=0,unchanged_code_blocks=3,reused_previous_runtime_checks=47,runtime_rerun=False)))
