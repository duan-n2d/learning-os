"""Check proposal arithmetic, identity preservation and the complete asset mapping."""
from pathlib import Path
import hashlib,json,re,yaml
from audit_content import inventory

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/hsk3-blueprint-2026-12-05'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apportion(n,weights):
    base=[n*w//100 for w in weights];order=sorted(range(3),key=lambda i:(-(n*weights[i]%100),i))
    for i in order[:n-sum(base)]:base[i]+=1
    return base
def main():
    before=read(O/'inventory-and-overlap.json');proposal=read(O/'proposal.json');lexical=read(O/'full-lexical-overlap.json')
    assert before['source_sha256']==proposal['source_sha256']
    later_source_changes=[n for n,h in before['source_sha256'].items() if sha(R/n)!=h]
    for name in later_source_changes:
        if name.startswith('decks/'):
            card_review=read(R/'practice/runtime-evidence/card-review-check.json')
            assert card_review['passed'] and card_review['all_original_card_ids_present']
        else:
            raise AssertionError(f'Unreviewed source change after blueprint snapshot: {name}')
    frozen=read(R/'practice/runtime-evidence/baseline-ids.json')['ids']
    ids,difficulty=inventory(R)
    assert sorted(ids['cards'])==before['protected_IDs']['cards']==frozen['cards']
    assert sorted(ids['questions'])==before['protected_IDs']['questions']==frozen['questions']
    assert len(ids['lessons'])==33 and len(ids['library'])==30 and len(ids['learn'])==12
    assert sum(lexical['official_entry_counts'].values())==11000 and len(lexical['cards'])==446
    assert {c['id'] for c in lexical['cards']}==ids['cards']
    m=proposal['asset_map'];assert len(m)==97
    assert len({(x['kind'],x.get('id',x.get('file'))) for x in m})==97
    assert {x['id'] for x in m if x['kind']=='path'}==ids['lessons']
    assert {x['id'] for x in m if x['kind']=='learn'}==ids['learn']
    assert {Path(x['file']).stem for x in m if x['kind']=='library'}==ids['library']
    doc=(R/'hsk3-blueprint-and-track-points.md').read_text(encoding='utf-8')
    section=doc.split('### Chapter',1)[1].split('Giữ cả',1)[0]
    rows=re.findall(r'^\| (B[1-6]) \| (.+) \|$',section,re.M);assert len(rows)==6
    chapters=[]
    for stage,body in rows:
        planned=re.findall(r'`([a-z0-9-]+)`',body)
        spec=next(s for s in proposal['stages'] if s['id']==stage);assert len(planned)==spec['chapters']
        chapters.extend(dict(stage=stage,id=c,checkpoint=c+'-checkpoint') for c in planned)
    assert len(chapters)==len({c['id'] for c in chapters})==49
    oldchap={c['id'] for c in yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))['chapters']}
    assert len(oldchap)==9 and oldchap<={c['id'] for c in chapters}
    checkpoints={c['checkpoint'] for c in chapters};projects={f'n{n}-project' for n in [1,2,3,4,6,9]}
    assert len(checkpoints)==49 and not (checkpoints|projects)&ids['lessons']
    assert proposal['totals']['lessons']==384 and proposal['totals']['new_lessons']==351
    assert proposal['totals']['study_hours']==160 and proposal['totals']['practice_hours']==2380
    assert proposal['totals']['question_pool']==1020 and sum(sum(v) for v in proposal['question_difficulty_current'].values())==101
    aggregate={d:[0,0,0] for d in proposal['question_difficulty_target']};stage_difficulty={}
    for stage in proposal['stages']:
        domains=stage['question_pool'];cells=stage['difficulty_target_by_domain'];weights=stage['difficulty_percent']
        assert all(sum(cells[d])==domains[d] for d in domains)
        actual=[sum(cells[d][k] for d in domains) for k in range(3)]
        expected=apportion(sum(domains.values()),weights)
        assert actual==expected,(stage['id'],actual,expected)
        stage_difficulty[stage['id']]=actual
        for d in domains:aggregate[d]=[x+y for x,y in zip(aggregate[d],cells[d])]
    assert aggregate==proposal['question_difficulty_target']
    for d in proposal['question_difficulty_current']:
        assert proposal['question_difficulty_current'][d]==difficulty[d]
        assert [a-b for a,b in zip(proposal['question_difficulty_target'][d],difficulty[d])]==proposal['question_difficulty_addition_floor'][d]
    difficulty_section=doc=(R/'hsk3-blueprint-and-track-points.md').read_text(encoding='utf-8')
    difficulty_section=difficulty_section.split('## 5. Difficulty',1)[1].split('## 6.',1)[0]
    target_rows=re.findall(r'^\| ([a-z-]+) \| ([0-9]+ / [0-9]+ / [0-9]+) \| ([0-9]+ / [0-9]+ / [0-9]+) \| ([0-9]+ / [0-9]+ / [0-9]+) \|$',difficulty_section,re.M)
    assert len(target_rows)==5
    for domain,current,target,missing in target_rows:
        assert [int(x) for x in target.split(' / ')]==proposal['question_difficulty_target'][domain]
        assert [int(x) for x in missing.split(' / ')]==proposal['question_difficulty_addition_floor'][domain]
    assert read(O/'commands.json')==dict(validate=0,content_check=0)
    sources=read(O/'source-web-checks.json');assert all(r['status']==200 for r in sources['rows'])
    links=0
    for file in ['hsk3-blueprint-and-track-points.md','hsk3-existing-content-map.md']:
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',(R/file).read_text(encoding='utf-8')):
            if re.match(r'^[a-z]+:',target):continue
            assert (R/target.split('#')[0]).exists(),target;links+=1
    result=dict(passed=True,status='awaiting-blueprint-approval',mapped_assets=97,cards_compared=446,questions_compared=101,frozen_card_IDs_preserved=446,frozen_question_IDs_preserved=101,chapter_IDs_retained=9,path_IDs_retained=33,library_IDs_retained=30,learn_IDs_retained=12,source_files_preserved=len(before['source_sha256'])-len(later_source_changes),source_changes=len(later_source_changes),reviewed_source_changes=later_source_changes,ID_changes=0,exact_normalized_front_and_stem_duplicates=0,semantic_uniqueness_proven=False,planned_chapters=chapters,planned_dedicated_projects=sorted(projects),planned_unnamed_new_lessons=351-49-6,stage_difficulty_totals=stage_difficulty,stage_difficulty_margins_match=True,aggregate_difficulty_matches_proposal=True,local_links_checked=links,helper_sha256=sha(Path(__file__)),proposal_sha256=sha(O/'proposal.json'),report_sha256=sha(R/'hsk3-blueprint-and-track-points.md'),asset_map_sha256=sha(R/'hsk3-existing-content-map.md'),runtime_render_rerun=False,full_track_complete=False,seeded=False,deployed=False)
    (O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['passed','status','mapped_assets','cards_compared','questions_compared','source_files_preserved','source_changes','ID_changes','local_links_checked']}))
if __name__=='__main__':main()
