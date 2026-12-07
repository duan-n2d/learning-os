"""Require current-source browser coverage for every existing Chinese learn/library file."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    d=json.loads((E/'final-learn-corrected-render/render-results.json').read_text(encoding='utf-8'))
    assert d['passed'] and not d['page_errors']
    slugs={p.stem for p in (R/'learn').glob('*.yaml')};assert set(d['source_sha256'])==slugs
    for slug,sha in d['source_sha256'].items():
        p=R/'learn'/(slug+'.yaml');assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,slug
        lesson=yaml.safe_load(p.read_text(encoding='utf-8'));n=len(lesson['steps'])
        rows=[s for s in d['states'] if s['lesson']==slug]
        expected={(v,i) for v in ['desktop','mobile'] for i in range(1,n+1)}|{('dark',n)}
        assert len(rows)==len(expected) and {(s['viewport'],s['step']) for s in rows}==expected,slug
        assert all(not s['issues'] and not s['pageOverflow'] and s['state_matches_source'] for s in rows)
    assert len(d['animations'])==len(slugs) and all(a['moving_dot'] for a in d['animations'])
    library={};states=0
    for filename,excluded in [('first-corrected-tone-library/article-render-results.json',set()),('measure-library-render/article-render-results.json',set()),('character-library-render/article-render-results.json',set()),('grammar-library-render/article-render-results.json',set()),('final-library-render/article-render-results.json',{'ba-sentences'}),('2026-12-06-ba-sentences-current-render/article-render-results.json',set())]:
        report=json.loads((E/filename).read_text(encoding='utf-8'));assert report['passed']
        for slug,sha in report['source_sha256'].items():
            if slug in excluded:continue
            assert slug not in library and hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==sha
            rows=[s for s in report['rows'] if s['slug']==slug]
            assert len(rows)==3 and {s['mode'] for s in rows}=={'desktop','mobile','dark'}
            assert all(not s['page_overflow'] for s in rows)
            library[slug]=filename;states+=len(rows)
    assert set(library)=={p.stem for p in (R/'library').glob('*.md')}
    result={'scope':'All current Chinese learn and library files;source hashes and exact viewport/step coverage checked','learn':len(slugs),'diagram_states':len(d['states']),'motion_checks':len(d['animations']),'library':len(library),'library_states':states,'library_evidence':library,'passed':True,'limits':['Rendering coverage only;this report does not establish linguistic correctness,HSK mapping or learner performance.See separate content review reports.','Browser fixtures intercept progress writes;no D1 writes or seed.','No learner pronunciation/listening test or AI grading.']}
    (E/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='library_evidence'},ensure_ascii=False))
if __name__=='__main__':main()
