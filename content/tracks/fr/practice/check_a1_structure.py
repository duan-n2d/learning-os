"""Read-only A1 curriculum, bank, card-review and current-render evidence audit."""
from pathlib import Path
from collections import Counter
from datetime import date
import hashlib,json,re,yaml

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence/a1'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def sid(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def read(path):return yaml.safe_load(path.read_text(encoding='utf-8-sig'))

def main():
    questions={}
    for p in (ROOT/'questions').glob('*.yaml'):
        for q in read(p)['questions']:
            key=sid('fr',p.stem,q['stem'].strip())
            assert key not in questions,key
            questions[key]=dict(q,domain=p.stem)
    plan=json.loads((E/'assessment-plan.json').read_text(encoding='utf-8'))
    used=set();forms={};total=Counter()
    for name,form in plan['forms'].items():
        ids=form['ids'];assert len(ids)==len(set(ids))==form['questions']
        assert not used.intersection(ids),name
        counts=Counter(questions[k]['difficulty'] for k in ids)
        levels=[counts[i] for i in [1,2,3]];assert levels==form['difficulty'],name
        assert all(questions[k]['type']!='essay' for k in ids)
        if name=='FR-A1-GATE':assert Counter(questions[k]['domain'] for k in ids)=={'grammar':10,'vocabulary':10,'comprehension':10}
        used.update(ids);total.update(counts);forms[name]={'questions':len(ids),'difficulty':levels}
    assert len(used)==66 and [total[i] for i in [1,2,3]]==[33,26,7]
    assert questions[plan['writing_project_question_id']]['type']=='essay'
    chapters=read(ROOT/'path.yaml')['chapters'];a1=chapters[:3]
    assert [c['id'] for c in a1]==['foundations','vocab-topics','delf']
    lessons=[l for c in a1 for l in c['lessons']];minutes=sum(l.get('minutes',25) for l in lessons)
    assert len(lessons)==21 and minutes==525
    checkpoints=[]
    for c in a1:
        last=c['lessons'][-1];assert last['id']==c['id']+'-checkpoint'
        n=last['guide'].count('Tôi làm được:');assert 5<=n<=8,(last['id'],n)
        assert last.get('deck') and last.get('domain')
        checkpoints.append({'id':last['id'],'checklist_lines':n})
    assert a1[-1]['lessons'][-2]['id']=='a1-project'
    decks={d['id']:d for d in [read(p) for p in (ROOT/'decks').glob('*.yaml')]}
    for l in lessons:
        if l.get('deck'):assert l['deck'] in decks,l['id']
        if l.get('domain'):assert (ROOT/'questions'/(l['domain']+'.yaml')).is_file(),l['id']
    cards=[c for d in decks.values() for c in d['cards']]
    assert len(cards)>=673 and all(c.get('reading') for c in cards)
    reviewed=set()
    for f in ['card-review-base.json','card-review-family-adjectives.json','card-review-topics.json']:
        report=json.loads((E/f).read_text(encoding='utf-8'))
        for row in report['rows']:
            key=(row['deck'],row['index']);assert key not in reviewed;reviewed.add(key)
            card=decks[row['deck']]['cards'][row['index']]
            assert card['front']==row['front'] and sid(row['deck'],card['front'].strip())==row['id']
            assert all(card.get(k)==v for k,v in row['after'].items()),key
    assert len(reviewed)==340
    new=[c for n in ['fr-a1-structures','fr-a1-prononciation'] for c in decks[n]['cards']]
    assert len(new)==50 and all(c.get('reading') and '(' in c.get('example','') for c in new)
    links=0
    for p in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md')]:
        for track,slug in re.findall(r'/library/([a-z0-9-]+)/([a-z0-9-]+)',p.read_text(encoding='utf-8-sig')):
            assert (ROOT.parent/track/'library'/(slug+'.md')).is_file(),(p.name,slug)
            links+=1
    diagrams=json.loads((E/'diagrams/render-results.json').read_text(encoding='utf-8'))
    assert diagrams['passed'] and not diagrams['page_errors']
    for slug,sha in diagrams['source_sha256'].items():assert digest(ROOT/'learn'/(slug+'.yaml'))==sha,slug
    assert len(diagrams['states'])==124 and len(diagrams['source_sha256'])==8
    assert all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in diagrams['states'])
    assert len(diagrams['animations'])==8 and all(r['moving_dot'] for r in diagrams['animations'])
    original_library=set()
    for folder in ['library','preparation-library','method-library']:
        report=json.loads((E/folder/'article-render-results.json').read_text(encoding='utf-8'))
        assert report['passed'],folder
        for slug in report['source_sha256']:
            assert slug not in original_library;original_library.add(slug)
    assert len(original_library)==13
    library=set(original_library)
    split_path=E.parent/'library-split-map.json'
    if split_path.exists():
        splits=json.loads(split_path.read_text(encoding='utf-8'))['items']
        library|={x['continuation'] for x in splits if x['original'] in original_library}
    current=json.loads((E.parent/'current-render-check.json').read_text(encoding='utf-8'))
    assert current['passed'];library_states=0
    for slug in library:
        name=current['evidence_sources']['library'][slug]
        report=json.loads((E.parent/name).read_text(encoding='utf-8'))
        assert report['passed'] and digest(ROOT/'library'/(slug+'.md'))==report['source_sha256'][slug]
        rows=[r for r in report['rows'] if r['slug']==slug]
        assert len(rows)==3 and {r['mode'] for r in rows}=={'desktop','mobile','dark'}
        assert all(not r['page_overflow'] for r in rows)
        library_states+=len(rows)
    assert library_states==3*len(library)
    lab=(ROOT/'library/a1-inscription-et-message-lab.md').read_text(encoding='utf-8')
    model=lab.split('> Bonjour Nora,',1)[1].split('\n\nDịch:',1)[0]
    model='Bonjour Nora, '+re.sub(r'(?m)^>\s?','',model)
    words=[w for w in model.split() if any(c.isalpha() or c.isdigit() for c in w)]
    assert len(words)==56,len(words)
    assert date(2027,2,20).weekday()==5 and (12-10)*60==120
    normalize=json.loads((E/'answer-normalization.json').read_text(encoding='utf-8'));assert normalize['passed']
    result=dict(track='fr',stage='A1',forms=forms,form_question_ids=66,checkpoints=checkpoints,path_lessons=21,learning_minutes=minutes,reviewed_original_cards=340,new_cards=50,total_track_cards=len(cards),all_cards_with_reading=True,internal_library_links_checked=links,project_model_words=len(words),fictional_workshop={'date':'2027-02-20','weekday':'Saturday','duration_minutes':120},current_render_scope={'learn':8,'diagram_states':124,'motion':8,'library':len(library),'library_states':library_states,'source_hashes_checked':True},limits=['Written exercises and rendering verified; no learner audio/pronunciation assessment.','A2/B1/B2 reviews are checked in their separate reports;this only proves the A1 scope.','Manual stage forms; app does not filter questions by stage.','Exact duplicate checks do not prove absence of semantic overlap.'],passed=True)
    out=E/'structure-check.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
