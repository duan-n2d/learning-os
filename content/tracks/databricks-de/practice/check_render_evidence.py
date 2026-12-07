"""Require current-source coverage of every step in every layout and the narrow reflow ledger."""
from pathlib import Path
import hashlib,json,yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    original=read('initial-inventory.json');change=read('auto-loader-inline-wrap-amendment.json')
    initial=read('initial-all-diagrams/render-results.json');final=read('final-all-diagrams/render-results.json')
    dark=read('final-dark-steps/render-results.json');library=read('initial-library-render/article-render-results.json')
    assert not initial['passed'] and final['passed'] and dark['passed'] and library['passed']
    files=list((R/'learn').glob('*.yaml'));hashes={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    assert hashes==final['source_sha256']==dark['source_sha256']
    assert len(files)==5 and len(final['animations'])==5 and all(a['moving_dot'] for a in final['animations'])
    rows={(s['lesson'],s['viewport'],s['step']):s for s in final['states']+dark['states']}
    want={(p.stem,m,i+1) for p in files for m in ['desktop','mobile','dark']
          for i in range(len(yaml.safe_load(p.read_text(encoding='utf-8'))['steps']))}
    assert set(rows)==want and len(rows)==114
    assert all(not s['issues'] and not s['pageOverflow'] and s['state_matches_source'] for s in rows.values())
    assert set(library['source_sha256'])=={p.stem for p in (R/'library').glob('*.md')}
    assert all(hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==sha for slug,sha in library['source_sha256'].items())
    assert len(library['source_sha256'])==12 and len(library['rows'])==36
    assert {(r['slug'],r['mode']) for r in library['rows']}=={(slug,mode) for slug in library['source_sha256'] for mode in ['desktop','mobile','dark']}
    assert not final['page_errors'] and not dark['page_errors'] and not library['page_errors']
    assert all(not r['page_overflow'] for r in library['rows'])
    assert all(c['method']=='GET' for c in library['api_calls'])
    assert all(c['method']=='GET' or c['method']=='PUT' and c['path'].endswith('/progress') for p in [final,dark] for c in p['api_calls'])
    changed=[]
    for f in original['files']:
        current=hashlib.sha256((R/f['path']).read_bytes()).hexdigest()
        if current!=f['sha256']:
            changed.append(f['path'])
            assert current==change['after_sha256'] and f['sha256']==change['before_sha256']
    assert changed==[change['path']]
    old=yaml.safe_load(change['before_text']);new=yaml.safe_load(change['after_text'])
    old['steps'][2]['body']=new['steps'][2]['body'];assert old==new
    screenshots=['final-dark-steps/mobile-auto-loader-step3.png','final-all-diagrams/sheets/mobile-auto-loader-ingestion.png']
    assert all((E/p).is_file() for p in screenshots)
    result=dict(passed=True,scope='Current-source render/geometry and presentation-only amendment;not technical-content or exam-readiness acceptance',
                learn=5,steps=38,unique_diagram_presentations=114,static_observations=119,motion_checks=5,geometry_issues=0,page_errors=0,
                library=12,library_presentations=36,
                initial_failed_states=[dict(lesson=s['lesson'],viewport=s['viewport'],step=s['step']) for s in initial['states'] if s['pageOverflow']],
                changed_source_files=changed,changed_fields=change['changed_fields'],card_ids_changed=0,question_ids_changed=0,lesson_ids_changed=0,
                manually_viewed=screenshots,source_sha256=hashes,api_fixture_only=True,real_writes=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['source_sha256','manually_viewed']}))

if __name__=='__main__':main()
