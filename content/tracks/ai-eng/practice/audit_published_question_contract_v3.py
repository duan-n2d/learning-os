"""Read-only source audit. Save new evidence; never edit questions or a database."""
from pathlib import Path
import hashlib,json,subprocess,yaml

R=Path(__file__).resolve().parents[1]
ROOT=R.parents[2]
OUT=R/'practice/runtime-evidence/published-question-contract-03'
BASE='9210e56ea87b27aabe0c95bd25f8fbc77a0e751d'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(bank,stem):return 's_'+hashlib.sha1(('ai-eng\0'+bank+'\0'+stem.strip()).encode()).hexdigest()[:16]
def load_questions():
    published={};local={};hashes={}
    for p in sorted((R/'questions').glob('*.yaml')):
        hashes[p.name]=sha(p)
        doc=yaml.safe_load(p.read_text(encoding='utf-8'));anchor=doc.get('domain',p.stem)
        for n,q in enumerate(doc['questions'],1):
            key=sid(anchor,q['stem']);assert key not in local
            local[key]=dict(bank=p.stem,number=n,id_anchor=anchor,question=q)
        name=p.relative_to(ROOT).as_posix()
        old=subprocess.run(['git','show',BASE+':'+name],cwd=ROOT,capture_output=True)
        if old.returncode:continue
        doc=yaml.safe_load(old.stdout.decode('utf-8'));anchor=doc.get('domain',p.stem)
        for n,q in enumerate(doc['questions'],1):
            key=sid(anchor,q['stem']);assert key not in published
            published[key]=dict(bank=p.stem,number=n,id_anchor=anchor,question=q)
    return published,local,hashes

def main():
    assert not OUT.exists(),'Use a new evidence version instead of overwriting a receipt.'
    old,new,hashes=load_questions();assert len(old)==86 and len(new)==350
    prior=json.loads((R/'practice/runtime-evidence/published-question-source-id-audit-01.json').read_text(encoding='utf-8'))
    assert prior['local_question_file_sha256']==hashes
    rows=[];missing=[]
    for key,before in old.items():
        if key not in new:
            missing.append(dict(id=key,**before));continue
        after=new[key];a=before['question'];b=after['question']
        fields=[k for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
        contract=[k for k in ['type','options','answer'] if a.get(k)!=b.get(k)]
        old_opts=a.get('options',[]);new_opts=b.get('options',[])
        # Exact text mapping is evidence about stored indices, not semantic equivalence.
        mapping=[dict(old_index=i,old_text=t,new_exact_indices=[j for j,u in enumerate(new_opts) if t==u],same_index_text_unchanged=i<len(new_opts) and t==new_opts[i]) for i,t in enumerate(old_opts)]
        rows.append(dict(id=key,id_anchor=before['id_anchor'],bank=before['bank'],published_number=before['number'],local_number=after['number'],fields=fields,contract_fields=contract,
            before=a,after=b,exact_option_mapping=mapping,
            proposed_action='Keep the published payload intact pending approval; retain the local revision only as an unapplied proposal.' if contract else 'No option/answer/type contract change; explanation changes still need teaching review.'))
    assert {r['id'] for r in rows if r['fields']}=={r['published_id'] for r in prior['matching_id_field_changes']}
    assert len(missing)==3 and sum(bool(r['contract_fields']) for r in rows)==46
    result=dict(scope='Source payload comparison, not a factual review or an approved migration.',published_commit=BASE,current_checkout=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        published_questions=len(old),local_questions=len(new),matching_ids=len(rows),contract_changes=46,missing_local_ids=missing,rows=rows,
        local_question_file_sha256=hashes,worker_sha256=sha(ROOT/'worker/exam.ts'),UI_sha256=sha(ROOT/'src/screens/Exam.tsx'),
        helper_sha256=sha(Path(__file__)),question_source_changes=0,seeded=False,deployed=False)
    OUT.mkdir()
    (OUT/'source-contracts.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Đối chiếu hợp đồng câu hỏi đã phát hành', '', 'Được sinh từ commit nguồn đã phát hành và YAML local; không phải kết luận đúng/sai về kiến thức hoặc migration đã duyệt. Chỉ số lựa chọn bắt đầu từ 0. Bản đầy đủ có mọi option, đáp án và explanation trước/sau trong `source-contracts.json`.', '', '| Bank / câu cũ→local | ID | Stem | Field đổi | Đáp án cũ→local | Vị trí giữ nguyên văn |', '|---|---|---|---|---|---|']
    def cell(v):return str(v).replace('|','\\|').replace('\n',' ')
    for row in rows:
        if not row['contract_fields']:continue
        a,b=row['before'],row['after'];m=row['exact_option_mapping']
        lines.append('| '+' | '.join(map(cell,[f"{row['bank']} {row['published_number']}→{row['local_number']}",row['id'],a['stem'],', '.join(row['fields']),f"{a['answer']} → {b['answer']}",f"{sum(x['same_index_text_unchanged'] for x in m)}/{len(m)}"]))+' |')
    lines+=['','Mặc định đề nghị giữ nguyên payload đã phát hành của cả 46 câu trong lần phát hành tiếp theo cho đến khi chốt phương án; bản local không bị sửa bởi script này. Không chỉ hoàn nguyên answer index vì option mới có thể đã đổi nghĩa. Không thêm đồng thời bản cũ và mới vào pool active vì sẽ tạo trùng mục tiêu.','','## Ba ID chưa có trong local','','| Bank / câu đã phát hành | ID | Stem |','|---|---|---|']
    for q in missing:lines.append('| '+' | '.join(map(cell,[f"{q['bank']} {q['number']}",q['id'],q['question']['stem']]))+' |')
    lines+=['','Cùng vị trí trong file không chứng minh đó là câu thay thế đã được duyệt. Cần giữ bản cũ để đọc lịch sử; có thể retire khỏi pool mới sau khi duyệt thay vì xóa. Không gọi hai ID là cùng một câu chỉ vì đứng cùng dòng.']
    (OUT/'source-contracts.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,matching_ids=len(rows),contract_changes=46,missing_ids=3,source_changes=0)))

if __name__=='__main__':main()
