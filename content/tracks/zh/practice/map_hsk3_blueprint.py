"""Build a reviewable proposal and map every existing asset without editing source."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
from itertools import combinations
import hashlib,json,os,re,unicodedata

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/hsk3-blueprint-2026-12-05'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def norm(s):return unicodedata.normalize('NFKC',s).strip()
def apportion(n,weights):
    base=[n*w//100 for w in weights];order=sorted(range(3),key=lambda i:(-(n*weights[i]%100),i))
    for i in order[:n-sum(base)]:base[i]+=1
    return base
def apportion_matrix(row_totals,weights):
    """Round domain × difficulty quotas while preserving both margins."""
    base=[[n*w//100 for w in weights] for n in row_totals]
    row_need=[n-sum(row) for n,row in zip(row_totals,base)]
    col_target=apportion(sum(row_totals),weights)
    col_need=[col_target[j]-sum(row[j] for row in base) for j in range(len(weights))]
    fractions=[[Fraction(n*w%100,100) for w in weights] for n in row_totals]
    best=None
    def search(i,remaining,choices,score):
        nonlocal best
        if i==len(row_totals):
            if any(remaining):return
            candidate=(score,tuple(choices))
            if best is None or candidate[0]>best[0] or (candidate[0]==best[0] and candidate[1]<best[1]):best=candidate
            return
        eligible=[j for j,f in enumerate(fractions[i]) if f]
        for selected in combinations(eligible,row_need[i]):
            if any(remaining[j]<=0 for j in selected):continue
            next_remaining=remaining.copy()
            for j in selected:next_remaining[j]-=1
            search(i+1,next_remaining,choices+[selected],score+sum(fractions[i][j] for j in selected))
    search(0,col_need,[],Fraction(0))
    assert best is not None,(row_totals,weights,row_need,col_need)
    result=[row.copy() for row in base]
    for i,selected in enumerate(best[1]):
        for j in selected:result[i][j]+=1
    assert [sum(row) for row in result]==row_totals
    assert [sum(row[j] for row in result)==col_target[j] for j in range(len(weights))]==[True]*len(weights)
    return result
def main():
    inv=read(O/'inventory-and-overlap.json');assert all(sha(R/n)==h for n,h in inv['source_sha256'].items())
    private=Path(os.environ['TEMP'])/'learning-os-hsk3-blueprint-20261205';assert sha(private/'syllabus.pdf')==inv['official_syllabus']['sha256']
    pages=read(private/'pages.json');lexicon={};numbers=set();totals=Counter()
    for page,text in enumerate(pages[79:354],80):
        for line in text.splitlines():
            cells=line.split()
            if len(cells)<4 or not cells[0].isdigit():continue
            match=re.fullmatch(r'([1-6]|7-9)(?:（[^）]+）)*',cells[1])
            if not match:continue
            n=int(cells[0]);assert n not in numbers;numbers.add(n);totals[match[1]]+=1
            word=norm(re.sub(r'\d+$','',cells[2]))
            lexicon.setdefault(word,[]).append(dict(level=match[1],level_tag=cells[1],PDF_page=page,homonym_label=cells[2]!=word))
    assert numbers==set(range(1,11001)) and dict(totals)=={'1':300,'2':200,'3':500,'4':1000,'5':1600,'6':1800,'7-9':5600}
    to_stage={'1':'B1','2':'B2','3':'B3','4':'B4','5':'B5','6':'B5','7-9':'B6'}
    lexical=[]
    for c in inv['cards']:
        matches=lexicon.get(norm(c['front']),[])
        lexical.append(dict(id=c['id'],deck=c['deck'],number=c['number'],front=c['front'],official_lexical_matches=matches,earliest_lexical_stage=to_stage[matches[0]['level']] if matches else None,sense_and_context_placement_verified=False))
    write(O/'full-lexical-overlap.json',dict(scope='All 11000 official rows parsed; only mappings of existing 446 card fronts retained. Exact headword overlap is not a semantic placement or mastery audit.',PDF_sha256=sha(private/'syllabus.pdf'),official_entry_counts=dict(totals),cards=lexical,stage_match_counts=dict(Counter(c['earliest_lexical_stage'] or 'no_exact_lexical_match' for c in lexical)),source_changes=0))
    B2path={'hsk2-vocab','grammar-review','short-writing','gram-measure-words','gram-de-particles','gram-guo-deep','gram-bi-deep','vocab-function-words','vocab-daily-life','vocab-phrases','exam-format-plan'}
    B3path={'guo-bi-li','gram-ba'}
    B2learn={'zh-aspect-le-guo-zai','zh-comparisons-de','zh-write-message'}
    B2library={'bi-comparisons','comparisons-equality-and-practice','de-adverbials-and-practice','de-structural-particles','guo-experience','measure-words-practice','money-shopping-and-practice'}
    B3library={'ba-negation-and-practice','ba-sentences'}
    B2deck={'zh-function-words','zh-hsk2-1','zh-hsk2-daily-life','zh-measure-words','zh-phrases','zh-sentence-patterns'}
    asset_map=[]
    for a in inv['assets']:
        key=a['id'];stage='B1'
        if a['kind']=='path':stage='B3' if key in B3path else 'B2' if key in B2path else 'B1'
        elif a['kind']=='learn':stage='B2' if key in B2learn else 'B1'
        else:stage='B3' if key in B3library else 'B2' if key in B2library else 'B1'
        asset_map.append(dict(**a,proposed_primary_stage=stage,placement_is_proposal=True))
    for a in inv['inventory']:
        if a['kind']=='deck':stage='B2' if a['id'] in B2deck else 'B1'
        else:stage='B2' if '-2.' in a['file'] or a['domain']=='writing' else 'B1'
        asset_map.append(dict(**a,proposed_primary_stage=stage,placement_is_proposal=True,mixed_level_content_needs_item_review=True))
    assert len(asset_map)==97
    stage_specs=[
        ('B1',['1'],6,36,85,[30,25,25,15,5],[70,30,0],12,8,4),
        ('B2',['2'],6,42,110,[20,30,30,30,10],[40,55,5],8,12,6),
        ('B3',['3'],7,54,185,[10,35,40,60,15],[20,60,20],14,24,8),
        ('B4',['4'],8,60,280,[10,35,40,75,20],[15,55,30],16,30,10),
        ('B5',['5','6'],10,84,565,[10,40,45,95,30],[10,45,45],22,44,14),
        ('B6',['7','8','9'],12,108,1155,[10,40,45,100,45],[10,40,50],30,60,18)]
    domains=['characters-pinyin','vocabulary','grammar','reading','writing'];stages=[];target={d:[0,0,0] for d in domains}
    for sid,levels,chapters,lessons,practice,pool,ratios,decks,library,learn in stage_specs:
        matrix=apportion_matrix(pool,ratios)
        allocations={d:matrix[i] for i,d in enumerate(domains)}
        assert [sum(allocations[d][k] for d in domains) for k in range(3)]==apportion(sum(pool),ratios)
        for d,counts in allocations.items():target[d]=[a+b for a,b in zip(target[d],counts)]
        stages.append(dict(id=sid,HSK_levels=levels,chapters=chapters,lessons=lessons,study_hours=lessons*25/60,practice_hours=practice,question_pool=dict(zip(domains,pool)),difficulty_percent=ratios,difficulty_target_by_domain=allocations,target_decks=decks,new_library_estimate=library,new_learn_estimate=learn,existing_assets={k:sum(a['kind']==k and a['proposed_primary_stage']==sid for a in asset_map) for k in ['path','learn','library','deck','bank']}))
    current={d:[0,0,0] for d in domains}
    for q in inv['questions']:current[q['domain']][q['difficulty']-1]+=1
    missing={d:[max(0,a-b) for a,b in zip(target[d],current[d])] for d in domains}
    result=dict(status='proposal-not-approved-not-applied',framework='HSK 3.0: nine levels; six proposed teaching stages',scope_note='Full-range planning proposal only. Current source mainly covers elementary material; higher-level authoring requires blueprint approval and batches.',source_sha256=inv['source_sha256'],stages=stages,asset_map=asset_map,question_difficulty_current=current,question_difficulty_target=target,question_difficulty_addition_floor=missing,totals=dict(chapters=sum(s['chapters'] for s in stages),lessons=sum(s['lessons'] for s in stages),study_hours=sum(s['study_hours'] for s in stages),practice_hours=sum(s['practice_hours'] for s in stages),question_pool=sum(sum(s['question_pool'].values()) for s in stages),question_addition_floor=sum(sum(x) for x in missing.values()),new_lessons=sum(s['lessons'] for s in stages)-33,new_library_estimate=sum(s['new_library_estimate'] for s in stages),new_learn_estimate=sum(s['new_learn_estimate'] for s in stages),target_decks=sum(s['target_decks'] for s in stages)),source_changes=0,seeded=False,deployed=False)
    assert result['totals']['question_pool']==1020 and result['totals']['question_addition_floor']==919
    write(O/'proposal.json',result)
    lines=['# Ánh xạ đề nghị nội dung zh hiện có','','Một hàng có một bậc sở hữu chính để tránh viết lặp. Đây chưa phải nhãn cấp HSK đã kiểm cho mọi từ/ví dụ/câu trong tài liệu. Deck và bank có thể trộn cấp; xem JSON và lexical-overlap trước khi áp dụng.','','| Loại | ID / file | Tên | Bậc đề nghị |','|---|---|---|---|']
    for a in asset_map:
        label=a.get('id',a.get('file'));title=a.get('title',a.get('name',a.get('domain','')))
        lines.append('| '+' | '.join(str(v).replace('|','\\|') for v in [a['kind'],label,title,a['proposed_primary_stage']])+' |')
    (R/'hsk3-existing-content-map.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,assets=len(asset_map),cards_lexically_compared=446,parsed_official_rows=11000,stage_match_counts=dict(Counter(c['earliest_lexical_stage'] or 'no_exact_lexical_match' for c in lexical)),totals=result['totals'],question_current=current,question_target=target,question_addition_floor=missing)))
if __name__=='__main__':main()
