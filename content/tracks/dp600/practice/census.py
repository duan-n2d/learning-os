"""Initial source/identity census for the remaining three tracks;never edits seed content."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,hashlib,json,re,yaml

TRACKS=Path(__file__).resolve().parents[2]
def load(path):return yaml.safe_load(path.read_text(encoding='utf-8-sig'))
def seed_id(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def norm(value):return ' '.join(value.casefold().split())
def duplicates(rows,key):
    groups=defaultdict(list)
    for row in rows:groups[norm(row[key])].append(row)
    return [v for v in groups.values() if len(v)>1]

def census(track_id):
    root=TRACKS/track_id;track=load(root/'track.yaml')
    files=[];decks=[];cards=[];questions=[];learn=[];library=[];chapters=[];concepts=set();urls=set();internal=[]
    def remember(path):
        text=path.read_text(encoding='utf-8-sig')
        files.append(dict(path=path.relative_to(root).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),text=text))
        urls.update(re.findall(r'https://[^\s)\]<>"\x27]+',text))
        for kind,target in re.findall(r'/(library|learn)/([a-z0-9-]+/[a-z0-9-]+)',text):
            tid,slug=target.split('/')
            internal.append(dict(source=path.relative_to(root).as_posix(),kind=kind,target=target,
                                 exists=(TRACKS/tid/kind/(slug+('.md' if kind=='library' else '.yaml'))).is_file()))
        return text
    def refs(doc):
        if isinstance(doc,dict):
            for k,v in doc.items():
                if k=='concepts' and isinstance(v,list):
                    concepts.update(c if isinstance(c,str) else c['id'] for c in v)
                else:refs(v)
        elif isinstance(doc,list):
            for item in doc:refs(item)
    remember(root/'track.yaml')
    for kind in ['decks','questions','learn']:
        for path in sorted((root/kind).glob('*.yaml')):
            doc=load(path);remember(path);refs(doc);name=path.relative_to(root).as_posix()
            if kind=='decks':
                decks.append(dict(id=doc['id'],path=name,cards=len(doc['cards'])))
                cards.extend(dict(path=name,row=n,id=seed_id(doc['id'],c['front'].strip()),front=c['front']) for n,c in enumerate(doc['cards'],1))
            elif kind=='questions':
                anchor=doc.get('domain',path.stem)
                questions.extend(dict(path=name,row=n,id=seed_id(track_id,anchor,q['stem'].strip()),id_anchor=anchor,
                                      domain=q.get('domain',anchor),difficulty=q.get('difficulty',2),type=q['type'],stem=q['stem'])
                                 for n,q in enumerate(doc['questions'],1))
            else:
                learn.append(dict(id=doc['id'],path=name,chapter=doc['chapter'],minutes=doc.get('minutes'),steps=len(doc['steps']),
                                  checks=len(doc.get('check',[])),nodes=len(doc.get('diagram',{}).get('nodes',[])),
                                  edges=len(doc.get('diagram',{}).get('edges',[]))))
    for path in sorted((root/'library').glob('*.md')):
        text=remember(path);front=re.match(r'^---\s*\n(.*?)\n---\s*\n',text,re.S)
        meta=yaml.safe_load(front[1]) if front else {};refs(meta);body=text[front.end():] if front else text
        library.append(dict(id=path.stem,path=path.relative_to(root).as_posix(),minutes=meta.get('minutes'),
                            words=len(body.split()),concepts=meta.get('concepts',[])))
    if (root/'path.yaml').is_file():
        path=load(root/'path.yaml');remember(root/'path.yaml');refs(path)
        for ch in path['chapters']:
            ls=ch['lessons']
            chapters.append(dict(id=ch['id'],title=ch['title'],lessons=[l['id'] for l in ls],
                                 minutes=sum(l.get('minutes',25) for l in ls),
                                 checkpoints=[l['id'] for l in ls if l['id'].endswith('-checkpoint')],
                                 domains=sorted({l['domain'] for l in ls if l.get('domain')})))
    if (root/'month.yaml').is_file():remember(root/'month.yaml')
    declared=track.get('exam',{}).get('domains',[]);domain_meta={d['id']:d for d in declared}
    domains=[]
    for domain in sorted({q['domain'] for q in questions}|set(domain_meta)):
        qs=[q for q in questions if q['domain']==domain]
        domains.append(dict(id=domain,name=domain_meta.get(domain,{}).get('name',domain),
                            weight=domain_meta.get(domain,{}).get('weight'),questions=len(qs),
                            difficulty=[sum(q['difficulty']==i for q in qs) for i in [1,2,3]],types=dict(Counter(q['type'] for q in qs))))
    result=dict(status='initial-inventory-only-not-content-review',track=track_id,name=track['name'],kind=track['kind'],
                source_files=files,decks=decks,cards=cards,questions=questions,domains=domains,chapters=chapters,library=library,learn=learn,
                totals=dict(decks=len(decks),cards=len(cards),questions=len(questions),library=len(library),learn=len(learn),
                            learn_steps=sum(l['steps'] for l in learn),path_chapters=len(chapters),
                            path_lessons=sum(len(c['lessons']) for c in chapters),path_minutes=sum(c['minutes'] for c in chapters),
                            question_difficulty=[sum(q['difficulty']==i for q in questions) for i in [1,2,3]]),
                exam_config=track.get('exam'),unique_card_ids=len({c['id'] for c in cards}),unique_question_ids=len({q['id'] for q in questions}),
                duplicate_front_groups=duplicates(cards,'front'),duplicate_stem_groups=duplicates(questions,'stem'),
                lesson_domains_without_question_rows=sorted({d for c in chapters for d in c['domains']}-{q['domain'] for q in questions}),
                internal_links=internal,concepts=sorted(concepts),
                missing_concepts=[c for c in sorted(concepts) if not (TRACKS.parent/'concepts'/(c+'.yaml')).is_file()],
                external_urls=sorted(urls),semantic_duplicates_audited=False,render_tested=False,runtime_tested=False,
                full_track_complete=False,seeded=False,deployed=False)
    out=root/'practice/runtime-evidence';out.mkdir(parents=True,exist_ok=True);baseline=out/'initial-inventory.json'
    if baseline.exists():
        prior=json.loads(baseline.read_text(encoding='utf-8'))
        expected={f['path']:f['sha256'] for f in prior['source_files']}
        for name in ['presentation-amendment.json','diagram-geometry-amendments.json','xmla-inline-wrap-amendment.json','foundation-technical-amendments.json','scaling-technical-amendments.json','cache-stateless-cdn-amendments.json','path-additions.json']:
            amendment=out/name
            if amendment.exists():
                log=json.loads(amendment.read_text(encoding='utf-8'))
                for change in log.get('rows',[log]):
                    if change.get('action')=='add':
                        assert change['path'] not in expected
                        expected[change['path']]=change['after_sha256']
                        continue
                    assert expected[change['path']]==change['before_sha256']
                    expected[change['path']]=change['after_sha256']
        assert expected=={f['path']:f['sha256'] for f in files},'Unrecorded change since initial baseline'
        assert cards==prior['cards'] and questions==prior['questions'],'Protected card/question identities changed'
    else:baseline.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(track=track_id,**result['totals'],duplicate_front_groups=len(result['duplicate_front_groups']),
                         duplicate_stem_groups=len(result['duplicate_stem_groups']),unique_question_ids=result['unique_question_ids'],
                         empty_path_domains=result['lesson_domains_without_question_rows'],broken_internal_links=sum(not l['exists'] for l in internal))))
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--track',choices=['dp600','kafka','sysdesign'],required=True)
    census(parser.parse_args().track)
