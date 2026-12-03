"""Require current-source browser evidence for every French learn/library file."""
from pathlib import Path
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'
def main():
    seen={'learn':{},'library':{}};states={'learn':0,'library':0};motion=0
    split_path=E/'library-split-map.json'
    replaced={x['original'] for x in json.loads(split_path.read_text(encoding='utf-8'))['items']} if split_path.exists() else set()
    reports=[
        ('a1/diagrams/render-results.json','learn',None),
        ('a2/final-first-diagrams/render-results.json','learn',None),
        ('a2/second-diagrams/render-results.json','learn',{'pronoms-cod-coi'}),
        ('a2/final-writing-diagram/render-results.json','learn',None),
        ('a1/library/article-render-results.json','library',None),
        ('a1/preparation-library/article-render-results.json','library',None),
        ('a1/method-library/article-render-results.json','library',None),
        ('a2/first-library/article-render-results.json','library',None),
        ('a2/second-library/article-render-results.json','library',None),
        ('a2/imparfait-library/article-render-results.json','library',None),
        ('a2/future-relative-library/article-render-results.json','library',None),
        ('a2/final-project-library/article-render-results.json','library',None),
        ('b1/foundation-diagrams/render-results.json','learn',None),
        ('b1/foundation-library/article-render-results.json','library',{'plus-que-parfait-et-anteriorite-b1','conditionnel-et-hypotheses-b1','relatives-dont-et-reference-b1','connecteurs-et-proposition-b1'}),
        ('b1/final-reporting-library/article-render-results.json','library',None),
        ('b1/project-library/article-render-results.json','library',None),
        ('b2/final-first-diagram/render-results.json','learn',None),
        ('b2/first-library/article-render-results.json','library',None),
        ('b2/second-library/article-render-results.json','library',None),
        ('b2/project-library/article-render-results.json','library',None),
        ('b2/proposal-diagram/render-results.json','learn',None),
        ('final-split-library/article-render-results.json','library',None),
    ]
    for name,kind,only in reports:
        d=json.loads((E/name).read_text(encoding='utf-8-sig'));assert d['passed'],name
        selected={k:v for k,v in d['source_sha256'].items() if (only is None or k in only) and not (kind=='library' and k in replaced and name!='final-split-library/article-render-results.json')}
        for slug,sha in selected.items():
            assert slug not in seen[kind],(name,slug)
            p=ROOT/kind/(slug+('.yaml' if kind=='learn' else '.md'))
            assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,(name,slug)
            seen[kind][slug]=name
        if kind=='learn':
            rows=[r for r in d['states'] if r['lesson'] in selected]
            assert not d['page_errors'] and all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in rows),name
            for slug in selected:
                lesson=yaml.safe_load((ROOT/'learn'/(slug+'.yaml')).read_text(encoding='utf-8'))
                n=len(lesson['steps'])
                expected={(v,i) for v in ['desktop','mobile'] for i in range(1,n+1)}|{('dark',n)}
                actual=[(r['viewport'],r['step']) for r in rows if r['lesson']==slug]
                assert len(actual)==len(expected) and set(actual)==expected,(name,slug)
            animations=[a for a in d['animations'] if a['lesson'] in selected]
            assert len(animations)==len(selected) and all(a['moving_dot'] for a in animations)
            motion+=len(animations)
        else:
            rows=[r for r in d['rows'] if r['slug'] in selected]
            assert all(not r['page_overflow'] for r in rows),name
            for slug in selected:
                actual=[r['mode'] for r in rows if r['slug']==slug]
                assert len(actual)==3 and set(actual)=={'desktop','mobile','dark'},(name,slug)
        states[kind]+=len(rows)
    for kind in ['learn','library']:
        suffix='*.yaml' if kind=='learn' else '*.md'
        assert set(seen[kind])=={p.stem for p in (ROOT/kind).glob(suffix)},kind
    expected_states=sum(2*len(yaml.safe_load(p.read_text(encoding='utf-8'))['steps'])+1 for p in (ROOT/'learn').glob('*.yaml'))
    assert states['learn']==expected_states and motion==len(seen['learn'])
    assert states['library']==3*len(seen['library'])
    writing=yaml.safe_load((ROOT/'learn/ecrire-message-delf-a2.yaml').read_text(encoding='utf-8'))
    model=re.search(r'"(Salut Léa,.*?Linh)"',writing['steps'][-1]['body']).group(1)
    words=[w for w in model.split() if any(c.isalnum() for c in w)]
    assert len(words)==68
    # Independently solve the original comparison fixture, not a market-price claim.
    text=(ROOT/'library/comparatif.md').read_text(encoding='utf-8')
    offers=[dict(room=room,price=int(price),capacity=int(capacity),walk=int(walk)) for room,price,capacity,walk in re.findall(r'\| ([ABC]) \| (\d+) € \| (\d+) người \| (\d+) phút \|',text)]
    assert len(offers)==3
    eligible=[o['room'] for o in offers if o['price']<=25 and o['capacity']>=10]
    assert eligible==['C'] and offers[0]['price']<offers[1]['price'] and offers[0]['walk']==offers[1]['walk']
    result={'scope':'Every current French learn and library file;all source hashes and exact viewport/step coverage checked','learn':len(seen['learn']),'diagram_states':states['learn'],'motion_checks':motion,'library':len(seen['library']),'library_states':states['library'],'writing_model_word_groups':68,'comparison_fixture_eligible_rooms':eligible,'evidence_sources':seen,'limitations':['Browser fixtures supply file content and intercept progress writes;no D1 writes.','This verifies rendering, model length and fixture arithmetic;French semantic accuracy is reviewed manually.','Learner listening/speaking performance has not been assessed;later-stage status is checked in separate stage reports.'],'passed':True}
    (E/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='evidence_sources'},ensure_ascii=False))
if __name__=='__main__':main()
