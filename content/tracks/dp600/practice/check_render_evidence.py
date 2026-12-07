"""Verify complete current-source renders and exact, recorded presentation amendments."""
from pathlib import Path
import argparse,hashlib,json
from census import census

TRACKS=Path(__file__).resolve().parents[2]
def read(path):return json.loads(path.read_text(encoding='utf-8'))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--track',choices=['dp600','kafka'],required=True)
    tid=parser.parse_args().track;root=TRACKS/tid;e=root/'practice/runtime-evidence';current=census(tid)
    baseline=read(e/'initial-inventory.json');initial=read(e/'initial-all-diagrams/render-results.json')
    final=read(e/'final-all-diagrams/render-results.json')
    library_dir='final-library-render-xmla' if tid=='dp600' else 'initial-library-render'
    library=read(e/library_dir/'article-render-results.json')
    assert not initial['passed'] and final['passed'] and final['all_dark_steps'] and library['passed']
    assert not final['page_errors'] and not library['page_errors'] and final['geometry_issue_count']==0
    hashes={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'learn').glob('*.yaml')}
    assert set(hashes)=={l['id'] for l in current['learn']} and final['source_sha256']==hashes
    states={(r['lesson'],r['viewport'],r['step']):r for r in final['states']}
    wanted={(l['id'],mode,i+1) for l in current['learn'] for mode in ['desktop','mobile','dark'] for i in range(l['steps'])}
    assert set(states)==wanted and len(states)==len(final['states'])
    assert all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in states.values())
    assert {a['lesson'] for a in final['animations']}==set(hashes)
    assert all(a['moving_dot'] for a in final['animations'])
    articles={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'library').glob('*.md')}
    assert library['source_sha256']==articles
    wanted_articles={(slug,mode) for slug in articles for mode in ['desktop','mobile','dark']}
    assert len(library['rows'])==len(wanted_articles) and {(r['slug'],r['mode']) for r in library['rows']}==wanted_articles
    assert all(not r['page_overflow'] for r in library['rows'])
    assert all(c['method']=='GET' for c in library['api_calls'])
    assert all(c['method']=='GET' or c['method']=='PUT' and c['path'].endswith('/progress') for c in final['api_calls'])
    if tid=='dp600':
        mobile=read(e/'reflowed-article-mobile/check.json')
        assert mobile['passed'] and not mobile['page_errors']
        assert all(articles[slug]==sha for slug,sha in mobile['source_sha256'].items())
        assert all(not r['page_overflow'] and r['displayed_code_matches_source'] and (e/r['screenshot']).is_file() for r in mobile['rows'])
    changes=[]
    for name in ['presentation-amendment.json','diagram-geometry-amendments.json','xmla-inline-wrap-amendment.json']:
        if (e/name).exists():
            log=read(e/name);changes+=log.get('rows',[log])
    actual={f['path']:f for f in current['source_files']};old={f['path']:f for f in baseline['source_files']}
    changed={name for name in old if old[name]['sha256']!=actual[name]['sha256']}
    assert changed=={c['path'] for c in changes}
    for c in changes:
        assert old[c['path']]['sha256']==c['before_sha256'] and actual[c['path']]['sha256']==c['after_sha256']
        assert old[c['path']]['text']==c['before_text'] and actual[c['path']]['text']==c['after_text']
    assert baseline['cards']==current['cards'] and baseline['questions']==current['questions']
    result=dict(passed=True,scope='Complete existing learn/library rendering with exact presentation-only amendment ledger;not full content or practice acceptance',
                track=tid,learn=len(hashes),steps=current['totals']['learn_steps'],diagram_states=len(states),motion_checks=len(final['animations']),
                library=len(articles),library_states=len(library['rows']),geometry_issues=0,page_errors=0,
                initial_geometry_issues=initial['geometry_issue_count'],changed_source_files=sorted(changed),
                cards_compared=len(current['cards']),questions_compared=len(current['questions']),card_ids_changed=0,question_ids_changed=0,
                lesson_ids_changed=0,source_hashes_current=True,real_database_writes=0,api_source='Browser route interception from current files',
                seed_content_technical_review_complete=False,live_platform_practice_verified=False,seeded=False,deployed=False,full_track_complete=False)
    (e/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
