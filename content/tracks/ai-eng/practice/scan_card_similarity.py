"""Deterministic lexical candidate screening, never a semantic acceptance oracle."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import math
import re
import unicodedata
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/card-semantic-review'
STOP=set('và hoặc là của cho với trong một các những có không được cần phải theo từ khi để vào ra trên dưới riêng cùng mọi chưa chỉ thêm như cũng này đó thì sẽ vẫn hơn qua về nhưng nếu ở tới bằng lần còn đúng tự thể nên đã khác giữa dùng kiểm thông tin dữ liệu quy định ví dụ điều kiện'.split())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tokens(text):return [t for t in re.findall(r'[^\W_]+',unicodedata.normalize('NFC',text).casefold()) if t not in STOP and len(t)>1]

def main():
    chain=json.loads((ROOT/'practice/runtime-evidence/content-review-chain.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n)==h for n,h in chain['source_sha256'].items())
    cards=[]
    for p in sorted((ROOT/'decks').glob('*.yaml')):
        doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        for number,c in enumerate(doc['cards'],1):
            key='s_'+hashlib.sha1((doc['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16]
            cards.append(dict(id=key,deck=doc['id'],number=number,front=c['front'],back=c['back'],example=c.get('example','')))
    assert len(cards)==len({c['id'] for c in cards})==324
    counts=[Counter(tokens(c['front']+' '+c['front']+' '+c['back']+' '+c['example'])) for c in cards]
    document_frequency=Counter(t for count in counts for t in count)
    vectors=[]
    for count in counts:
        vector={t:(1+math.log(n))*(1+math.log((len(cards)+1)/(document_frequency[t]+1))) for t,n in count.items()}
        norm=math.sqrt(sum(v*v for v in vector.values()))
        vectors.append({t:v/norm for t,v in vector.items()})
    ranked=[]
    for i,a in enumerate(cards):
        for j in range(i+1,len(cards)):
            b=cards[j];score=sum(value*vectors[j].get(token,0) for token,value in vectors[i].items())
            ranked.append(dict(key='|'.join(sorted([a['id'],b['id']])),left=a['id'],right=b['id'],score=round(score,8)))
    ranked.sort(key=lambda p:(-p['score'],p['key']))
    assert len(ranked)==52326
    # Broad enough to surface short/generic definitions; lexical recall remains unknown.
    threshold=.15
    selected={p['key']:p for p in ranked if p['score']>=threshold}
    percard=defaultdict(list)
    for p in ranked:
        if len(percard[p['left']])<2:percard[p['left']].append(p)
        if len(percard[p['right']])<2:percard[p['right']].append(p)
    for group in percard.values():
        for p in group:selected[p['key']]=p
    candidates=sorted(selected.values(),key=lambda p:(-p['score'],p['key']))
    result=dict(scope='Lexical TF-IDF screening only. Every pair scored, no claim that all semantic duplicates are found or reviewed.',
        source_sha256=chain['source_sha256'],helper_sha256=sha(Path(__file__)),cards=cards,
        card_count=324,scored_pairs=52326,threshold=threshold,top_neighbors_per_card=2,
        candidates=candidates,candidate_count=len(candidates),semantic_acceptance=False,
        study_file_changes=0,seeded=False)
    OUT.mkdir(exist_ok=True)
    target=OUT/'lexical-screen.json'
    if target.exists():assert json.loads(target.read_text(encoding='utf-8'))==result,'Do not overwrite a different corpus snapshot'
    else:target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    byid={c['id']:c for c in cards}
    print(json.dumps(dict(cards=324,scored_pairs=52326,candidates=len(candidates),semantic_acceptance=False)))
    for rank,p in enumerate(candidates[:70],1):
        a,b=byid[p['left']],byid[p['right']]
        print(f"{rank:02d} {p['score']:.3f} | {a['deck']} #{a['number']} {a['front']} | {b['deck']} #{b['number']} {b['front']}")

if __name__=='__main__':main()
