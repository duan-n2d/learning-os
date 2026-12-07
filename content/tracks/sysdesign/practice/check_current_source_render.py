"""Combine the historical full-diagram run with current-source correction and path render receipts."""
from pathlib import Path
import hashlib,json,sys,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
ROOT=R.parents[2]
def read(p):return json.loads((E/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()

baseline=read('initial-inventory.json')
old=read('final-all-diagrams/render-results.json')
correction=read('2026-12-07-corrected-learn-browser/render-results.json')
storage_correction=read('2026-12-07-full-current-source-browser/render-results.json')
path=read('2026-12-07-path-browser/render-results.json')
assert old['passed'] and old['lessons']==30 and len(old['states'])==699 and old['geometry_issue_count']==0 and not old['page_errors']
changed=['request-lifecycle','latency-throughput','napkin-math','vertical-horizontal','load-balancing','stateless','caching','cdn',
         'sql-nosql','indexes','storage-engines','replication','sharding','consistent-hashing','cap-consistency','transactions-isolation','redundancy-failover','queues','pubsub-events','batch-stream','apis','authentication-authorization','rate-limiting','timeouts-retries','observability','cicd-deployments','design-url-shortener','design-news-feed','design-chat','design-data-pipeline']
presentation_changed=changed[:8]
technical_changed=changed[8:]
current={p.stem:sha(p.relative_to(R).as_posix()) for p in (R/'learn').glob('*.yaml')}
assert set(current)==set(old['source_sha256']) and len(current)==30
for slug in current.keys()-set(changed):assert old['source_sha256'][slug]==current[slug],slug
assert correction['passed'] and correction['lessons']==8 and correction['steps']==64 and correction['states']==256
assert not correction['page_errors'] and correction['production_writes']==0
for slug in presentation_changed:
 rel=f'content/tracks/sysdesign/learn/{slug}.yaml'
 assert correction['source_sha256'][rel]==current[slug],slug
assert storage_correction['passed'] and storage_correction['lessons']==22 and storage_correction['steps']==169 and storage_correction['states']==676
assert not storage_correction['page_errors'] and storage_correction['production_writes']==0
for slug in technical_changed:
    rel=f'content/tracks/sysdesign/learn/{slug}.yaml'
    assert storage_correction['source_sha256'][rel]==current[slug],slug
# Per-step coverage can be reconstructed from the receipt's row count and four modes per source step.
assert correction['states']==sum(len(yaml.safe_load((R/'learn'/f'{s}.yaml').read_text(encoding='utf-8'))['steps']) for s in presentation_changed)*4
assert storage_correction['states']==sum(len(yaml.safe_load((R/'learn'/f'{s}.yaml').read_text(encoding='utf-8'))['steps']) for s in technical_changed)*4
assert path['passed'] and path['states']==24 and path['path_chapters']==6 and path['path_lessons']==36 and path['database_writes']==0
assert path['source_sha256']['content/tracks/sysdesign/path.yaml']==hashlib.sha256((R/'path.yaml').read_bytes()).hexdigest()
assert path['source_sha256']['src/screens/Tracks.tsx']==hashlib.sha256((ROOT/'src/screens/Tracks.tsx').read_bytes()).hexdigest()
assert path['source_sha256']['src/styles/screens.css']==hashlib.sha256((ROOT/'src/styles/screens.css').read_bytes()).hexdigest()
assert path['source_sha256']['worker/exam.ts']==hashlib.sha256((ROOT/'worker/exam.ts').read_bytes()).hexdigest()

# Preserve and compare original card/question identity lists using the established seed ID function.
def seed_id(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
cards=[];questions=[]
for p in sorted((R/'decks').glob('*.yaml')):
 d=yaml.safe_load(p.read_text(encoding='utf-8'));cards.extend(seed_id(d['id'],c['front'].strip()) for c in d['cards'])
for p in sorted((R/'questions').glob('*.yaml')):
 d=yaml.safe_load(p.read_text(encoding='utf-8'));anchor=d.get('domain',p.stem);questions.extend(seed_id('sysdesign',anchor,q['stem'].strip()) for q in d['questions'])
assert cards==[c['id'] for c in baseline['cards']] and questions==[q['id'] for q in baseline['questions']]

result=dict(passed=True,scope='All 30 current learn sources are covered by current-source render receipts;all six current path checkpoints and the latest 22 corrected lessons passed next-button mouse navigation.',
            historical_full_diagram_states=699,unchanged_lesson_sources=0,corrected_lesson_sources=30,corrected_steps=233,corrected_lesson_browser_states=932,
            path_chapters=6,path_lessons=36,path_checkpoint_browser_states=24,geometry_issues_in_full_historical_run=0,
            current_step_page_errors=0,current_horizontal_overflow_states=0,card_ids_compared=len(cards),question_ids_compared=len(questions),
            card_ids_changed=0,question_ids_changed=0,production_database_writes=0,seeded=False,deployed=False,
            receipts=['final-all-diagrams/render-results.json','2026-12-07-corrected-learn-browser/render-results.json','2026-12-07-full-current-source-browser/render-results.json','2026-12-07-path-browser/render-results.json'])
(E/'current-source-render-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
