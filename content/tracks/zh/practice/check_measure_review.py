"""Verify reviewed classifier material survives the card cleanup and article split."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
cards=json.loads((E/'card-review-numbers-measures.json').read_text(encoding='utf-8'))
assert len(cards['rows'])==71
count=0
for row in cards['rows']:
    if row['deck']!='zh-measure-words':continue
    old=row['before']['example'];c=row['after'];tail=old[old.rfind(' (')+2:-2]
    if ': ' in tail:
        for word in tail.split(': ',1)[1].split('、'):
            assert word in c['back'],(c['front'],word)
    else:assert '元' in c['back'] and '块' in c['back']
    assert c['example'].count('(')==1 and c['example'].count(')')==1
    count+=1
assert count==31
review=json.loads((E/'measure-library-review.json').read_text(encoding='utf-8'))
left=(R/'library/measure-words.md').read_text(encoding='utf-8')
right=(R/'library/measure-words-practice.md').read_text(encoding='utf-8')
full=review['reviewed_before_split'];head,tail=full.split('## 3. Một vài điểm chú ý',1)
assert left.startswith(head.replace('minutes: 8','minutes: 6'))
assert right.endswith('## 3. Một vài điểm chú ý'+tail)
for row in review['outputs']:
    p=R/'library'/(row['slug']+'.md')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    assert 400<=row['words']==len(p.read_text(encoding='utf-8').split())<=900
path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
assert any({'/library/zh/measure-words','/library/zh/measure-words-practice'}<={r['url'] for r in lesson.get('resources',[])} for ch in path['chapters'] for lesson in ch['lessons'])
result={'passed':True,'reviewed_cards':71,'classifier_collocation_lists_preserved':31,'classifier_examples_single_translation_group':31,'reviewed_article_teaching_text_preserved_after_split':True,'article_words':{r['slug']:r['words'] for r in review['outputs']},'both_resources_linked_from_existing_lesson':True,'scope':'Record and preservation checks;linguistic correctness reviewed manually,not graded by these assertions','seeded':False}
(E/'measure-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
