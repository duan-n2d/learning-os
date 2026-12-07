"""Freeze source inventory and check exact headword overlap with official levels 1/2."""
from pathlib import Path
import hashlib,json,os,re,unicodedata,yaml
from collections import Counter
from pypdf import PdfReader

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/hsk3-blueprint-2026-12-05'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def norm(s):return unicodedata.normalize('NFKC',s).strip()
def main():
    pdf=Path(os.environ['TEMP'])/'learning-os-hsk3-blueprint-20261205/syllabus.pdf';reader=PdfReader(pdf)
    entries={};page_counts={}
    for i in range(79,92):
        count=0
        for line in reader.pages[i].extract_text().splitlines():
            cells=line.split()
            if len(cells)<4 or not cells[0].isdigit():continue
            n=int(cells[0]);level=re.fullmatch(r'([12])(?:（[^）]+）)*',cells[1])
            if not 1<=n<=500 or not level:continue
            assert n not in entries
            raw=cells[2];word=re.sub(r'\d+$','',raw)
            entries[n]=dict(level=int(level[1]),word=word,homonym_label=raw!=word,pdf_page=i+1);count+=1
        page_counts[i+1]=count
    assert set(entries)==set(range(1,501)) and Counter(x['level'] for x in entries.values())=={1:300,2:200}
    lexicon={}
    for e in entries.values():lexicon.setdefault(norm(e['word']),[]).append(e)
    files=[R/'track.yaml',R/'path.yaml',R/'month.yaml',*R.glob('decks/*.yaml'),*R.glob('questions/*.yaml'),*R.glob('library/*.md'),*R.glob('learn/*.yaml')]
    inventory=[];cards=[];questions=[];assets=[]
    for p in sorted(R.glob('decks/*.yaml')):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));counts=Counter()
        for i,c in enumerate(d['cards'],1):
            matches=lexicon.get(norm(c['front']),[]);levels=sorted({x['level'] for x in matches});counts[str(min(levels)) if levels else 'not_exact_list_match']+=1
            cards.append(dict(deck=d['id'],number=i,id=sid(d['id'],c['front'].strip()),front=c['front'],matching_levels=levels,official_PDF_pages=sorted({x['pdf_page'] for x in matches}),homonym_label_review_needed=any(x['homonym_label'] for x in matches)))
        inventory.append(dict(kind='deck',file=p.relative_to(R).as_posix(),id=d['id'],name=d['name'],count=len(d['cards']),exact_headword_matches=dict(counts)))
    for p in sorted(R.glob('questions/*.yaml')):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));difficulty=Counter()
        for i,q in enumerate(d['questions'],1):
            difficulty[q.get('difficulty',2)]+=1;questions.append(dict(file=p.name,number=i,id=sid('zh',d['domain'],q['stem'].strip()),domain=q.get('domain',d['domain']),type=q['type'],difficulty=q.get('difficulty',2),stem=q['stem']))
        inventory.append(dict(kind='bank',file=p.relative_to(R).as_posix(),domain=d['domain'],count=len(d['questions']),difficulty={str(k):difficulty[k] for k in [1,2,3]}))
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    for c in path['chapters']:
        for l in c['lessons']:assets.append(dict(kind='path',id=l['id'],chapter=c['id'],title=l['title'],minutes=l.get('minutes',25)))
    for kind,suffix in [('learn','yaml'),('library','md')]:
        for p in sorted(R.glob(kind+'/*.'+suffix)):
            raw=p.read_text(encoding='utf-8');d=yaml.safe_load(raw) if suffix=='yaml' else yaml.safe_load(raw.split('---',2)[1])
            assets.append(dict(kind=kind,id=d.get('id',p.stem),file=p.relative_to(R).as_posix(),title=d['title'],minutes=d.get('minutes')))
    assert len(cards)==len({c['id'] for c in cards})==446 and len(questions)==len({q['id'] for q in questions})==101
    assert Counter(x['kind'] for x in assets)=={'path':33,'learn':12,'library':30}
    exact_words={norm(c['front']) for c in cards if c['matching_levels']}
    covered=Counter(e['level'] for e in entries.values() if norm(e['word']) in exact_words)
    result=dict(passed=True,scope='Inventory and literal card-headword overlap only; not mastery, sense/pronunciation agreement, or proof that unmatched words are absent from lessons/examples.',official_syllabus=dict(url='https://hsk.cn-bj.ufileos.com/3.0/%E6%96%B0%E7%89%88HSK%E8%80%83%E8%AF%95%E5%A4%A7%E7%BA%B21219.pdf',sha256=sha(pdf),pages=len(reader.pages),printed_vocabulary_pages=[77,89],physical_pages=list(range(80,93)),parsed_entry_count=500,level1_entries=300,additional_level2_entries=200,coverage_by_page=page_counts),source_sha256={p.relative_to(R).as_posix():sha(p) for p in files},inventory=inventory,assets=assets,cards=cards,questions=questions,exact_official_entries_covered_by_card_front={str(k):covered[k] for k in [1,2]},official_entries_without_exact_front_match={str(k):(300 if k==1 else 200)-covered[k] for k in [1,2]},card_match_categories=dict(Counter(str(min(c['matching_levels'])) if c['matching_levels'] else 'not_exact_list_match' for c in cards)),protected_IDs=dict(cards=sorted(c['id'] for c in cards),questions=sorted(q['id'] for q in questions)),helper_sha256=sha(Path(__file__)),source_changes=0,seeded=False,deployed=False)
    O.mkdir(exist_ok=True);(O/'inventory-and-overlap.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['passed','card_match_categories','exact_official_entries_covered_by_card_front','official_entries_without_exact_front_match','source_changes']}))
if __name__=='__main__':main()
