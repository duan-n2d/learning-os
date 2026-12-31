"""Apply authored back/example revisions; preserve deck/card identity and other sources."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import yaml

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def card_id(deck,card):return 's_'+hashlib.sha1((deck+'\0'+card['front'].strip()).encode()).hexdigest()[:16]


def inventories():
    cards=[];questions=[]
    for p in sorted((ROOT/'decks').glob('*.yaml')):
        doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        cards += [dict(id=card_id(doc['id'],c),deck=doc['id'],front=c['front']) for c in doc['cards']]
    for p in sorted((ROOT/'questions').glob('*.yaml')):
        doc=yaml.safe_load(p.read_text(encoding='utf-8'))
        questions += ['s_'+hashlib.sha1(('ai-eng\0'+doc['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16] for q in doc['questions']]
    return cards,questions


def main():
    parser=argparse.ArgumentParser();parser.add_argument('config');args=parser.parse_args()
    config_path=ROOT/args.config;cfg=read(config_path);stage=cfg['stage']
    assert stage in ['b1','b2','b3','b4','b5','b6','optional']
    out=E/(stage+'-card-review');out.mkdir(exist_ok=True)
    assert not (out/'before.json').exists(),'Preserve the original snapshot'
    chain_path=E/'content-review-chain.json'
    chain=read(chain_path) if chain_path.exists() else read(E/'question-review-chain.json')
    hashes=chain['source_sha256']
    assert len(hashes)==88 and all(sha(ROOT/n)==h for n,h in hashes.items())
    selected={'decks/'+name+'.yaml' for name in cfg['decks']}
    assert selected <= set(hashes)
    cards,questions=inventories()
    assert len(cards)==len({c['id'] for c in cards})==324
    assert len(questions)==len(set(questions))==350
    docs={name:yaml.safe_load((ROOT/'decks'/(name+'.yaml')).read_text(encoding='utf-8')) for name in cfg['decks']}
    snapshot=dict(source_sha256=hashes,prior_chain=chain,prior_chain_kind='content' if chain_path.exists() else 'question',
        before=docs,card_inventory=cards,question_ids=questions,protected_sources={n:h for n,h in hashes.items() if n not in selected})
    (out/'before.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    rows=[]
    for name,notes in cfg['decks'].items():
        old=docs[name];new=copy.deepcopy(old)
        assert [n['front'] for n in notes]==[c['front'] for c in old['cards']]
        for number,(prior,card,note) in enumerate(zip(old['cards'],new['cards'],notes),1):
            for field in ['back','example']:
                assert isinstance(note[field],str) and note[field].strip()
                card[field]=note[field]
            assert card_id(name,prior)==card_id(name,card)
            assert {k:v for k,v in prior.items() if k not in ['back','example']}=={k:v for k,v in card.items() if k not in ['back','example']}
            rows.append(dict(deck=name,number=number,id=card_id(name,card),front=card['front'],old=prior,after=card,
                changed_fields=[k for k in dict.fromkeys([*prior,*card]) if prior.get(k)!=card.get(k)],review_note=note['review']))
        (ROOT/'decks'/(name+'.yaml')).write_text(yaml.safe_dump(new,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    assert all(sha(ROOT/n)==h for n,h in snapshot['protected_sources'].items())
    current_cards,current_questions=inventories()
    assert current_cards==cards and current_questions==questions
    result=dict(stage=stage,reviewed_cards=len(rows),rows=rows,card_id_changes=0,question_id_changes=0,front_changes=0,
        deck_moves=0,source_sha256={n:sha(ROOT/n) for n in selected},before_sha256=sha(out/'before.json'),
        helper_sha256=sha(Path(__file__)),config_sha256=sha(config_path),seeded=False,deployed=False)
    (out/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(stage=stage,cards=len(rows),card_ids_preserved=324,question_ids_preserved=350,protected_sources=len(snapshot['protected_sources']))))


if __name__=='__main__':main()
