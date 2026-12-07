"""Verify the long integrated review article is complete across its four pages."""
from pathlib import Path
import hashlib,json

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'

def main():
    receipt=json.loads((E/'integrated-self-check-split.json').read_text(encoding='utf-8'))
    slugs=['integrated-self-check',*receipt['new_slugs']]
    texts={s:(R/'library'/(s+'.md')).read_text(encoding='utf-8') for s in slugs}
    assert hashlib.sha256(texts['integrated-self-check'].encode()).hexdigest()==receipt['current_sha256']['integrated-self-check']
    primary=texts['integrated-self-check'].split('---',2)[2]
    assert receipt['header_before_sections'] in primary
    destinations=[texts['integrated-self-check'],texts['integrated-self-check'],texts['integrated-self-check-cases'],texts['integrated-self-check-cases'],texts['integrated-self-check-answer-key'],texts['integrated-self-check-revision-project']]
    for section,destination in zip(receipt['sections'],destinations):
        assert destination.count(section)==1
    for slug,text in texts.items():
        assert hashlib.sha256(text.encode()).hexdigest()==receipt['current_sha256'][slug]
        assert 400<=len(text.split())<=900,slug
    assert '/library/de/integrated-self-check-cases' in texts['integrated-self-check']
    assert '/library/de/integrated-self-check-answer-key' in texts['integrated-self-check-cases']
    assert '/library/de/integrated-self-check-revision-project' in texts['integrated-self-check-answer-key']
    assert '/library/de/integrated-self-check-answer-key' in texts['integrated-self-check-revision-project']
    result={'passed':True,'original_sha256':receipt['original_sha256'],'original_words':receipt['original_words'],'pages':len(slugs),'words':{s:len(t.split()) for s,t in texts.items()},'all_six_source_sections_preserved':True,'links_complete':True,'seeded':False,'deployed':False}
    (E/'integrated-self-check-split-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
