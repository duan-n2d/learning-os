"""Verify the reviewed character article survives its split and links from the path."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
review=json.loads((E/'character-library-review.json').read_text(encoding='utf-8'))
head,tail=review['reviewed_before_split'].split('## 4. Lối tắt Hán Việt',1)
left=(R/'library/how-characters-work.md').read_text(encoding='utf-8')
right=(R/'library/han-viet-and-word-meaning.md').read_text(encoding='utf-8')
assert left.startswith(head.replace('minutes: 9','minutes: 8'))
assert '## 4. Lối tắt Hán Việt'+tail in right
for row in review['outputs']:
 p=R/'library'/(row['slug']+'.md')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 assert 400<=row['words']==len(p.read_text(encoding='utf-8').split())<=900
path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
assert any({'/library/zh/how-characters-work','/library/zh/han-viet-and-word-meaning'}<={r['url'] for r in l.get('resources',[])} for ch in path['chapters'] for l in ch['lessons'])
cards=yaml.safe_load((R/'decks/zh-radicals.yaml').read_text(encoding='utf-8'))
assert len(cards['cards'])==36 and cards['description'].startswith('36 ')
result={'passed':True,'reviewed_article_teaching_text_preserved_after_split':True,'article_words':{r['slug']:r['words'] for r in review['outputs']},'both_resources_linked_from_existing_lesson':True,'radical_description_matches_card_count':True,'scope':'Preservation and source checks;not an etymology or pronunciation grader','seeded':False}
(E/'character-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
