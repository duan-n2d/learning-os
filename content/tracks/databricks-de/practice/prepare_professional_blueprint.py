"""Map every old asset/question into a Professional proposal, without source edits."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,math,re,yaml

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/professional-blueprint-2026-12-05'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(*parts):return 's_'+hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# One primary outline section per original question; these are alignment judgements,
# not claims that the original answers, distractors, or difficulty have been accepted.
SECTIONS={
 'governance':[7,6,6,7,6,7,6,6,6,2,4,3,6,7,6,6,6,6,6,7,3,6,4,6],
 'ingestion':[2,2,2,2,2,2,1,1,5,2,2,2,2,1,1,2,2,1,1,3,1,8,2,2,2,5],
 'platform':[9,1,5,5,5,1,9,8,9,6,9,5,7,8,1,6,9,4,1,5,1,5,2],
 'processing':[3,3,9,9,8,5,5,3,3,3,3,4,5,9,1,3,3,3,3,1,1,5,5,9,1,3,3],
 'productionizing':[1,3,3,3,1,5,1,1,8,1,1,8,1,1,1,1,8,8,6,1,8,1,1,5,8,8,8,8,1,8,8]}
FOUNDATION={
 'governance':{1,3,6,7,8,9,12,13,15,18,20,21,24},
 'ingestion':{2,6,8,10,12,17,24},
 'platform':{1,2,4,5,7,8,9,11,13,15,16,17,19,20},
 'processing':{1,3,4,6,8,9,12,13,14,18,24,26,27},
 'productionizing':{2,17,22,27}}
DOMAINS=[
 (1,'code-processing','B3',80,[20,60,20]),(2,'ingestion','B2',50,[40,50,10]),
 (3,'manipulation','B3',60,[20,60,20]),(4,'monitoring','B5',50,[10,50,40]),
 (5,'optimization','B5',60,[10,50,40]),(6,'security-compliance','B4',50,[15,55,30]),
 (7,'governance','B4',40,[15,55,30]),(8,'debug-deploy','B6',60,[10,40,50]),
 (9,'data-modeling','B1',40,[60,35,5])]
def split(n,weights):
    result=[n*w//100 for w in weights];order=sorted(range(3),key=lambda i:(-(n*weights[i]%100),i))
    for i in order[:n-sum(result)]:result[i]+=1
    return result
def main():
    assert not O.exists()
    frozen=read(R/'practice/runtime-evidence/professional-outline-2026-12-05.json')
    assert all(sha(R/n)==h for n,h in frozen['source_sha256'].items())
    domain_by_section={x[0]:dict(id=x[1],stage=x[2],pool=x[3],ratio=x[4]) for x in DOMAINS}
    duplicates={(x['file'],x['number']) for x in read(R/'duplicate-replacement-cases.json')['rows']};assert len(duplicates)==16
    rows=[]
    for p in sorted(R.glob('questions/*.yaml')):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));assert len(d['questions'])==len(SECTIONS[p.stem])
        for n,(q,section) in enumerate(zip(d['questions'],SECTIONS[p.stem]),1):
            domain=domain_by_section[section];foundation=n in FOUNDATION[p.stem];duplicate=(p.stem,n) in duplicates
            rows.append(dict(bank=p.stem,number=n,id=sid('databricks-de',d['domain'],q['stem'].strip()),ID_anchor=d['domain'],old_effective_domain=q.get('domain',d['domain']),type=q['type'],difficulty=q.get('difficulty',2),stem=q['stem'],proposed_section=section,proposed_domain=domain['id'],proposed_stage=domain['stage'],alignment='foundation-only' if foundation else 'outline-alignment-candidate',duplicate_replacement_pending=duplicate,counted_in_conditional_reuse=not foundation and not duplicate,Professional_acceptance_complete=False,answer_and_scope_review_reference='Existing per-bank review/proposal reports; alignment is not answer verification.',applied=False))
    assert len(rows)==131 and sorted(x['id'] for x in rows)==frozen['protected_IDs']['questions']
    assert sum(x['alignment']=='outline-alignment-candidate' for x in rows)==80
    assert sum(x['counted_in_conditional_reuse'] for x in rows)==72
    pools=[]
    for section,name,stage,n,weights in DOMAINS:
        current=[r for r in rows if r['counted_in_conditional_reuse'] and r['proposed_domain']==name]
        levels=[sum(r['difficulty']==i for r in current) for i in [1,2,3]];target=split(n,weights)
        pools.append(dict(section=section,domain=name,stage=stage,target=n,target_difficulty=target,conditional_current_candidates=len(current),conditional_current_difficulty=levels,new_question_floor_by_difficulty=[max(0,a-b) for a,b in zip(target,levels)],new_question_floor_total=n-len(current),multi_target=max(4,math.ceil(n*.15)),conditional_current_multi=sum(r['type']=='multi' for r in current)))
    paths={'exam-and-lakehouse':9,'compute':1,'medallion-git':9,'auto-loader':2,'auto-loader-schema':2,'copy-into-read-files':2,'triggers-checkpoints':1,'delta-basics':9,'merge-cdf':1,'table-maintenance':5,'complex-types':3,'declarative-pipelines':1,'expectations-cdc':1,'jobs':1,'bundles-triggers':8,'unity-catalog':7,'storage-volumes':6,'masks-lineage-audit':6,'delta-sharing':2}
    learn={'delta-transaction-log':9,'auto-loader-ingestion':2,'lakeflow-pipelines-expectations':3,'unity-catalog-governance':7,'asset-bundles-cicd':8}
    articles={'asset-bundles-and-cicd':8,'auto-loader-and-copy-into':2,'cost-and-cluster-choices':5,'delta-lake-essentials':9,'exam-overview-and-prep':9,'jobs-and-workflows':1,'lakeflow-declarative-pipelines':1,'medallion-architecture':9,'pyspark-dataframe-essentials':3,'spark-sql-cheat-sheet':3,'structured-streaming-basics':1,'unity-catalog-essentials':7}
    decks={'dbx-delta-lake':9,'dbx-ingestion-pipelines':2,'dbx-jobs-production':8,'dbx-key-facts':9,'dbx-platform-workspace':1,'dbx-spark-processing':3,'dbx-unity-catalog':7}
    assets=[];path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    for c in path['chapters']:
        for item in c['lessons']:
            sec=paths[item['id']];assets.append(dict(kind='path',id=item['id'],title=item['title'],old_chapter=c['id'],proposed_section=sec,proposed_domain=domain_by_section[sec]['id'],proposed_stage=domain_by_section[sec]['stage']))
    cards=[];fronts=defaultdict(list)
    for kind,ext,lookup in [('learn','yaml',learn),('library','md',articles),('deck','yaml',decks)]:
        folder='decks' if kind=='deck' else kind
        for p in sorted(R.glob(folder+'/*.'+ext)):
            raw=p.read_text(encoding='utf-8');d=yaml.safe_load(raw) if ext=='yaml' else yaml.safe_load(raw.split('---',2)[1]);sec=lookup[p.stem]
            assets.append(dict(kind=kind,id=d.get('id',p.stem),file=p.relative_to(R).as_posix(),title=d.get('title',d.get('name')),proposed_section=sec,proposed_domain=domain_by_section[sec]['id'],proposed_stage=domain_by_section[sec]['stage'],mixed_topic_review_required=True))
            if kind=='deck':
                for n,c in enumerate(d['cards'],1):
                    item=dict(deck=d['id'],number=n,front=c['front'],id=sid(d['id'],c['front'].strip()));cards.append(item);fronts[' '.join(c['front'].casefold().split())].append(item)
    for bank in SECTIONS:
        candidates=[q for q in rows if q['bank']==bank];assets.append(dict(kind='bank',id=bank,file='questions/'+bank+'.yaml',title=bank,proposed_domains=sorted({q['proposed_domain'] for q in candidates}),proposed_stages=sorted({q['proposed_stage'] for q in candidates}),each_question_mapped_separately=True))
    assert len(assets)==48 and sorted(c['id'] for c in cards)==frozen['protected_IDs']['cards']
    dupfront=[v for v in fronts.values() if len(v)>1];assert len(dupfront)==1 and {c['front'] for c in dupfront[0]}=={'Repair run'}
    chapter_map=[('B1','platform','data-modeling'),('B2','ingestion','ingestion'),('B3','processing','manipulation'),('B3','productionizing','code-processing'),('B4','governance','governance'),('B4','security-compliance','security-compliance'),('B5','monitoring','monitoring'),('B5','optimization','optimization'),('B6','debug-deploy','debug-deploy')]
    stages=[dict(id=s,lessons=n,study_hours=n*25/60,practice_hours=h,chapters=[c for ss,c,domain in chapter_map if ss==s],project_lesson='pro-'+s.lower()+'-project') for s,n,h in [('B1',12,12),('B2',12,16),('B3',28,40),('B4',16,24),('B5',20,32),('B6',14,32)]]
    card_retirements=read(R/'card-retirement-proposals.json')['rows'];assert len(card_retirements)==24
    result=dict(status='proposal-not-approved-not-applied',source_sha256=frozen['source_sha256'],questions=rows,assets=assets,question_pools=pools,stages=stages,chapter_map=[dict(stage=s,id=c,domain=d,checkpoint=c+'-checkpoint') for s,c,d in chapter_map],cards=cards,exact_front_duplicate_groups=dupfront,card_retirement_proposals_pending=24,pending_question_duplicate_targets=16,total_current_questions=131,foundation_only_questions=51,alignment_candidates_before_duplicate_exclusion=80,conditional_reuse_candidates_after_duplicate_exclusion=72,Professional_accepted_questions=0,target_questions=490,new_question_floor_if_72_candidates_adopted=418,additional_questions_needed_without_candidate_acceptance=490,target_multi=sum(p['multi_target'] for p in pools),new_multi_floor=sum(max(0,p['multi_target']-p['conditional_current_multi']) for p in pools),lessons_target=102,new_lessons_target=83,study_hours=42.5,practice_hours=156,overall_hours=198.5,new_library_estimate=20,new_learn_estimate=12,target_decks=23,new_decks_estimate=16,new_cards_estimate=[400,960],source_changes=0,ID_changes=0,seeded=False,deployed=False)
    O.mkdir();write(O/'proposal.json',result)
    text=['# Ánh xạ nguồn hiện có → Professional (đề nghị)','','48 mục nguồn, mỗi bank có bảng từng câu bên dưới. Bậc/domain là đề xuất, chưa ghi vào YAML; chưa xác nhận câu đạt chuẩn Professional. Không đổi file-level domain dùng làm neo ID.','','| Loại | ID/file | Tên | Bậc | Domain đề nghị |','|---|---|---|---|---|']
    for a in assets:text.append('| '+' | '.join(str(v).replace('|','\\|') for v in [a['kind'],a['id'],a['title'],a.get('proposed_stage',', '.join(a.get('proposed_stages',[]))),a.get('proposed_domain',', '.join(a.get('proposed_domains',[])))])+' |')
    text+=['','## 131 câu: mục tiêu phù hợp chưa đồng nghĩa được nghiệm thu','','Các dòng foundation-only giữ làm tiên quyết; không tính vào pool Professional. Candidate còn cần sửa nội dung/kiểm đáp án và scope; dòng trùng chờ quyết định không tính vào sàn tái dùng có điều kiện.','','| Bank/câu | ID | Stem | Domain / bậc | Vai trò | Trùng chờ thay |','|---|---|---|---|---|---|']
    for q in rows:text.append('| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in [f"{q['bank']} #{q['number']}",q['id'],q['stem'],q['proposed_domain']+' / '+q['proposed_stage'],q['alignment'],q['duplicate_replacement_pending']])+' |')
    (R/'professional-existing-content-map.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['status','foundation_only_questions','alignment_candidates_before_duplicate_exclusion','conditional_reuse_candidates_after_duplicate_exclusion','target_questions','new_question_floor_if_72_candidates_adopted','target_multi','new_multi_floor','source_changes','ID_changes']}))
    print(json.dumps(pools))
if __name__=='__main__':main()
