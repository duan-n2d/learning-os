"""Read-only content census with seed-compatible IDs and an immutable review baseline."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
def load(p):return yaml.safe_load(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def seed_id(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def norm(s):return ' '.join(s.casefold().split())
def duplicates(rows,key):
    groups=defaultdict(list)
    for row in rows:groups[norm(row[key])].append(row)
    return [v for v in groups.values() if len(v)>1]

def main():
    track=load(R/'track.yaml');decks=[];cards=[];questions=[];files=[];learn=[];library=[];links=set()
    for folder in ['decks','questions','learn']:
        for p in sorted((R/folder).glob('*.yaml')):
            doc=load(p);relative=p.relative_to(R).as_posix();files.append(dict(path=relative,sha256=sha(p)))
            if folder=='decks':
                decks.append(dict(id=doc['id'],cards=len(doc['cards']),path=relative))
                for n,c in enumerate(doc['cards'],1):
                    cards.append(dict(path=relative,row=n,id=seed_id(doc['id'],c['front'].strip()),front=c['front']))
            elif folder=='questions':
                for n,q in enumerate(doc['questions'],1):
                    questions.append(dict(path=relative,row=n,id=seed_id(track['id'],doc['domain'],q['stem'].strip()),
                        id_anchor=doc['domain'],domain=q.get('domain',doc['domain']),type=q['type'],
                        difficulty=q.get('difficulty',2),stem=q['stem']))
            else:
                learn.append(dict(id=doc['id'],path=relative,minutes=doc.get('minutes'),steps=len(doc['steps']),checks=len(doc.get('check',[])),
                                  nodes=len(doc['diagram']['nodes']),edges=len(doc['diagram'].get('edges',[]))))
    for p in sorted((R/'library').glob('*.md')):
        raw=p.read_text(encoding='utf-8-sig');front=re.match(r'^---\s*\n(.*?)\n---\s*\n',raw,re.S)
        meta=yaml.safe_load(front[1]) if front else {};body=raw[front.end():] if front else raw
        library.append(dict(id=p.stem,path=p.relative_to(R).as_posix(),minutes=meta.get('minutes'),
                            concepts=meta.get('concepts',[]),words=len(body.split()),fenced_blocks=len(re.findall(r'^```',body,re.M))//2))
        files.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p)))
    path=load(R/'path.yaml');chapters=[];lesson_ids=[]
    for ch in path['chapters']:
        lessons=ch['lessons'];lesson_ids += [l['id'] for l in lessons]
        chapters.append(dict(id=ch['id'],lessons=[l['id'] for l in lessons],minutes=sum(l.get('minutes',25) for l in lessons),
                             checkpoints=[l['id'] for l in lessons if l['id'].endswith('-checkpoint')],
                             domains=sorted({l['domain'] for l in lessons if l.get('domain')})))
    for name in ['track.yaml','path.yaml']:files.append(dict(path=name,sha256=sha(R/name)))
    for f in files:
        text=(R/f['path']).read_text(encoding='utf-8-sig')
        links.update(re.findall(r'https://[^\s)\]<>"\x27]+',text))
    domains=[]
    for domain in track['exam']['domains']:
        rows=[q for q in questions if q['domain']==domain['id']]
        domains.append(dict(**domain,questions=len(rows),difficulty=[sum(q['difficulty']==d for q in rows) for d in (1,2,3)],
                            types=dict(Counter(q['type'] for q in rows)),minimum_additions_to_40=max(0,40-len(rows))))
    result=dict(status='inventory-only-no-content-edits',scope='Exact source census;not a semantic review or render/runtime acceptance',
        files=files,decks=decks,cards=cards,questions=questions,domains=domains,chapters=chapters,library=library,learn=learn,
        totals=dict(decks=len(decks),cards=len(cards),questions=len(questions),library=len(library),learn=len(learn),
                    path_chapters=len(chapters),path_lessons=len(lesson_ids),path_study_minutes=sum(c['minutes'] for c in chapters),
                    learn_steps=sum(l['steps'] for l in learn),question_difficulty=[sum(q['difficulty']==d for q in questions) for d in (1,2,3)]),
        duplicate_front_groups=duplicates(cards,'front'),duplicate_stem_groups=duplicates(questions,'stem'),
        unique_card_ids=len({c['id'] for c in cards}),unique_question_ids=len({q['id'] for q in questions}),
        minimum_additions_to_40_per_domain=sum(d['minimum_additions_to_40'] for d in domains),
        external_urls=sorted(links),exam_target_confirmation_pending=True,seeded=False,deployed=False,full_track_complete=False)
    E.mkdir(parents=True,exist_ok=True)
    baseline=E/'initial-inventory.json'
    if baseline.exists():
        prior=json.loads(baseline.read_text(encoding='utf-8'))
        old_files={f['path']:f['sha256'] for f in prior['files']}
        now_files={f['path']:f['sha256'] for f in files}
        amendment=E/'auto-loader-inline-wrap-amendment.json'
        if amendment.exists():
            change=json.loads(amendment.read_text(encoding='utf-8'))
            assert old_files[change['path']]==change['before_sha256']
            assert now_files[change['path']]==change['after_sha256']
            old_files[change['path']]=change['after_sha256']
        assert old_files==now_files,'Unrecorded source change:preserve baseline and create an explicit review ledger'
        assert prior['cards']==cards and prior['questions']==questions,'Existing card/question identity changed'
    else:baseline.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(**result['totals'],minimum_additions=result['minimum_additions_to_40_per_domain'],
                         domains=domains,duplicate_front_groups=len(result['duplicate_front_groups']),
                         duplicate_stem_groups=len(result['duplicate_stem_groups']),external_urls=len(links))))

if __name__=='__main__':main()
