"""Require every current German diagram and library render source."""
from pathlib import Path
import hashlib,importlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
PREPARATION_AMENDMENTS={
    'present-sein-haben':('grammar_prep_state','b6-grammar-prep-amendment.json','b6-grammar-prep-render'),
    'clause-meaning-and-practice':('question_word_prep_state','b6-grammar-b-prep-amendment.json','b6-grammar-b-prep-render'),
}
def main():
    render=json.loads((E/'final-all-diagrams/render-results.json').read_text(encoding='utf-8'))
    assert render['passed'] and not render['page_errors']
    files={p.stem:p for p in (R/'learn').glob('*.yaml')};assert set(files)==set(render['source_sha256'])
    steps=0
    for slug,p in files.items():
        assert hashlib.sha256(p.read_bytes()).hexdigest()==render['source_sha256'][slug]
        d=yaml.safe_load(p.read_text(encoding='utf-8'));n=len(d['steps']);steps+=n
        rows=[s for s in render['states'] if s['lesson']==slug]
        want={(m,i) for m in ['desktop','mobile'] for i in range(1,n+1)}|{('dark',n)}
        assert len(rows)==len(want) and {(s['viewport'],s['step']) for s in rows}==want
        assert all(not s['issues'] and not s['pageOverflow'] and s['state_matches_source'] for s in rows)
        assert all(isinstance(goal,str) for goal in d['learn'])
    assert len(files)==14 and steps==110 and len(render['states'])==234
    assert len(render['animations'])==14 and all(a['moving_dot'] for a in render['animations'])
    refreshed=json.loads((E/'2026-12-06-stale-library-refresh/article-render-results.json').read_text(encoding='utf-8'))
    refreshed_slugs={'perfekt','reading-evidence-and-short-texts','clause-meaning-and-practice','subordinate-clause-wer-wem-practice','integrated-self-check','integrated-self-check-cases','integrated-self-check-answer-key','integrated-self-check-revision-project','b6-vocabulary-perspective-and-process','b6-vocabulary-perspective-and-process-roles','b6-vocabulary-perspective-and-process-time'}
    assert refreshed['passed'] and not refreshed['page_errors'] and set(refreshed['source_sha256'])==refreshed_slugs
    reviewed_slugs=set();library_states=0
    for batch in ['foundation','cases','verbs','final']:
        library=json.loads((E/(batch+'-library-render/article-render-results.json')).read_text(encoding='utf-8'));assert library['passed'] and not library['page_errors']
        review=json.loads((E/(batch+'-library-review.json')).read_text(encoding='utf-8'));expected={o['slug'] for row in review['rows'] for o in row['outputs']}
        if batch=='final':expected.add('a2-writing-and-messages')
        assert expected==set(library['source_sha256']) and len(expected)==(7 if batch=='final' else 8) and not reviewed_slugs&expected
        for slug in expected:
            evidence=library
            if slug in refreshed['source_sha256']:evidence=refreshed
            amendment=PREPARATION_AMENDMENTS.get(slug)
            if amendment and slug not in refreshed['source_sha256'] and (E/amendment[1]).exists():
                before,after,sha=importlib.import_module(amendment[0]).verified_article()
                assert hashlib.sha256(before.encode()).hexdigest()==library['source_sha256'][slug]
                evidence=json.loads((E/amendment[2]/'article-render-results.json').read_text(encoding='utf-8'))
                assert evidence['passed'] and not evidence['page_errors'] and set(evidence['source_sha256'])=={slug}
                assert evidence['source_sha256'][slug]==sha
            assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==evidence['source_sha256'][slug]
            rows=[row for row in evidence['rows'] if row['slug']==slug];assert len(rows)==3 and {row['mode'] for row in rows}=={'desktop','mobile','dark'}
            assert all(not row['page_overflow'] for row in rows);library_states+=len(rows)
        reviewed_slugs|=expected
    added=json.loads((E/'numbers-library-render/article-render-results.json').read_text(encoding='utf-8'))
    assert added['passed'] and not added['page_errors'] and set(added['source_sha256'])=={'numbers-time-and-schedules'}
    assert hashlib.sha256((R/'library/numbers-time-and-schedules.md').read_bytes()).hexdigest()==added['source_sha256']['numbers-time-and-schedules']
    assert len(added['rows'])==3 and {r['mode'] for r in added['rows']}=={'desktop','mobile','dark'}
    assert all(not r['page_overflow'] for r in added['rows'])
    reviewed_slugs.add('numbers-time-and-schedules');library_states+=3
    b3=json.loads((E/'b3-library-render/article-render-results.json').read_text(encoding='utf-8'))
    b3review=json.loads((E/'b3-path-review.json').read_text(encoding='utf-8'))
    expected={r['slug'] for r in b3review['new_library']};assert len(expected)==6 and not expected&reviewed_slugs
    assert b3['passed'] and not b3['page_errors'] and set(b3['source_sha256'])==expected
    for slug in expected:
        assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==b3['source_sha256'][slug]
        rows=[r for r in b3['rows'] if r['slug']==slug];assert len(rows)==3 and {r['mode'] for r in rows}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in rows)
    reviewed_slugs|=expected;library_states+=18
    b5=json.loads((E/'b5-library-render/article-render-results.json').read_text(encoding='utf-8'))
    slug='reading-evidence-and-short-texts';assert slug not in reviewed_slugs
    assert b5['passed'] and not b5['page_errors'] and set(b5['source_sha256'])=={slug}
    if slug in refreshed['source_sha256']:
        b5={'passed':refreshed['passed'],'page_errors':refreshed['page_errors'],'source_sha256':{slug:refreshed['source_sha256'][slug]},'rows':[r for r in refreshed['rows'] if r['slug']==slug]}
    elif (E/'b5-reading-prep-amendment.json').exists():
        from reading_prep_state import verified_article
        original,current,sha=verified_article()
        assert hashlib.sha256(original.encode('utf-8')).hexdigest()==b5['source_sha256'][slug]
        b5=json.loads((E/'b5-reading-prep-render/article-render-results.json').read_text(encoding='utf-8'))
        assert b5['passed'] and not b5['page_errors'] and b5['source_sha256']=={slug:sha}
        assert all(r['prep_text_present'] for r in b5['rows'])
    assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==b5['source_sha256'][slug]
    assert len(b5['rows'])==3 and {r['mode'] for r in b5['rows']}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in b5['rows'])
    reviewed_slugs.add(slug);library_states+=3
    slug='subordinate-clause-wer-wem-practice';assert slug not in reviewed_slugs
    nested_render=refreshed;assert slug in nested_render['source_sha256']
    assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==nested_render['source_sha256'][slug]
    rows=[r for r in nested_render['rows'] if r['slug']==slug];assert len(rows)==3 and {r['mode'] for r in rows}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in rows)
    reviewed_slugs.add(slug);library_states+=3
    b6=json.loads((E/'b6-library-render/article-render-results.json').read_text(encoding='utf-8'))
    slug='integrated-self-check';assert slug not in reviewed_slugs
    if slug in refreshed['source_sha256']:
        b6={'passed':refreshed['passed'],'page_errors':refreshed['page_errors'],'source_sha256':{slug:refreshed['source_sha256'][slug]},'rows':[r for r in refreshed['rows'] if r['slug']==slug]}
    assert b6['passed'] and not b6['page_errors'] and set(b6['source_sha256'])=={slug}
    assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==b6['source_sha256'][slug]
    assert len(b6['rows'])==3 and {r['mode'] for r in b6['rows']}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in b6['rows'])
    reviewed_slugs.add(slug);library_states+=3
    split=json.loads((E/'integrated-self-check-split.json').read_text(encoding='utf-8'))
    for slug in split['new_slugs']:
        assert slug not in reviewed_slugs and slug in refreshed['source_sha256']
        assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==refreshed['source_sha256'][slug]
        rows=[r for r in refreshed['rows'] if r['slug']==slug];assert len(rows)==3 and {r['mode'] for r in rows}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in rows)
        reviewed_slugs.add(slug);library_states+=3
    count=47
    if (E/'b6-vocab-preparation-path.json').exists():
        addition=json.loads((E/'b6-vocab-preparation-path.json').read_text(encoding='utf-8'))
        item=addition['new_library'][0];slug=item['slug'];assert slug=='b6-vocabulary-perspective-and-process' and slug not in reviewed_slugs
        split=json.loads((E/'b6-vocab-split.json').read_text(encoding='utf-8'))
        for current_slug in [slug,*split['new_slugs']]:
            assert current_slug not in reviewed_slugs and current_slug in refreshed['source_sha256']
            assert hashlib.sha256((R/'library'/(current_slug+'.md')).read_bytes()).hexdigest()==refreshed['source_sha256'][current_slug]
            rows=[row for row in refreshed['rows'] if row['slug']==current_slug]
            assert len(rows)==3 and {row['mode'] for row in rows}=={'desktop','mobile','dark'} and all(not row['page_overflow'] for row in rows)
            reviewed_slugs.add(current_slug);library_states+=3
    current_slugs={p.stem for p in (R/'library').glob('*.md')}
    assert reviewed_slugs==current_slugs and len(reviewed_slugs)==count and library_states==count*3,(len(reviewed_slugs),count,library_states,sorted(current_slugs-reviewed_slugs),sorted(reviewed_slugs-current_slugs))
    audio=json.loads((E/'audio-reference-check.json').read_text(encoding='utf-8'));assert audio['passed'] and len(audio['rows'])==4
    assert all(row['playback']['ended'] and row['audio_status']==200 for row in audio['rows'])
    result={'passed':True,'scope':f'All14 learn and{count} current library articles;source hashes matched to original and added-article render evidence','learn':14,'steps':110,'diagram_states':234,'motion_checks':14,'geometry_issues':0,'page_errors':0,'library_articles':len(reviewed_slugs),'library_states':library_states,'source_hashes_current':True,'audio_samples_played_to_end':4,'seeded':False,'deployed':False,'limits':['Rendering does not prove learner competence or complete the deck/question/path review.','Audio playback does not prove learner comprehension or pronunciation.','This render report does not audit question changes;see question-migration-check.json.']}
    (E/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
