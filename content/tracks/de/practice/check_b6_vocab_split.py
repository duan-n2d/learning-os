"""Check the B6 vocabulary article split preserves all reviewed examples."""
from pathlib import Path
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    receipt=json.loads((E/'b6-vocab-split.json').read_text(encoding='utf-8'))
    slugs=[receipt['slug'],*receipt['new_slugs']]
    texts={s:(R/'library'/(s+'.md')).read_text(encoding='utf-8') for s in slugs}
    groups=[(0,4),(4,8),(8,11)]
    for slug,(start,end) in zip(slugs,groups):
        for section in receipt['sections'][start:end]:assert texts[slug].count(section)==1
        assert hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest()==receipt['current_sha256'][slug]
        assert 400<=len(texts[slug].split())<=900
    assert '/library/de/'+receipt['new_slugs'][0] in texts[receipt['slug']]
    assert '/library/de/'+receipt['new_slugs'][1] in texts[receipt['new_slugs'][0]]
    assert '/library/de/'+receipt['slug'] in texts[receipt['new_slugs'][0]]
    assert '/library/de/'+receipt['new_slugs'][0] in texts[receipt['new_slugs'][1]]
    result={'passed':True,'original_sha256':receipt['original_sha256'],'original_words':len(receipt['original_text'].split()),'pages':len(slugs),'words':{s:len(t.split()) for s,t in texts.items()},'all_eleven_source_sections_preserved':True,'links_complete':True,'seeded':False,'deployed':False}
    (E/'b6-vocab-split-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
