"""Apply only the explicitly approved EN writing replacement; never seed."""
from pathlib import Path
import hashlib,json,re,yaml
from audit_track import inventory

R=Path(__file__).resolve().parents[1]
O=R/'practice/runtime-evidence/2026-12-05-approved-writing-table'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(stem):return 's_'+hashlib.sha1(('en\0writing\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not O.exists(),'Preserve previous receipt'
    path=R/'questions/writing.yaml';text=path.read_text(encoding='utf-8');doc=yaml.safe_load(text)
    index=next(i for i,q in enumerate(doc['questions']) if sid(q['stem'])=='s_f842602ff68d6580')
    old=doc['questions'][index];assert old['type']=='essay' and old['difficulty']==2
    new=dict(old)
    new['stem']='IELTS Writing Task 1 (20 minutes, at least 150 words). The table gives the percentage of household waste recycled in three towns in 2010, 2015 and 2020. The complete data are: Town A: 20%, 35%, 50%; Town B: 60%, 40%, 20%; Town C: 30%, 30%, 30%, respectively. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.'
    assert sid(new['stem'])=='s_b83d033683a3e736'
    start=old['answer'].index('1. Task Achievement:');end=old['answer'].index('2. Coherence and Cohesion:')
    task='1. Task Achievement: Chọn đặc điểm chính: A tăng 20→35→50%, B giảm 60→40→20%, C giữ 30% ở cả ba mốc. A tăng 30 điểm phần trăm; B giảm 40 điểm phần trăm; C không đổi. Năm 2010 B cao nhất và A thấp nhất; năm 2020 A cao nhất và B thấp nhất. Năm 2015 thứ tự B (40), A (35), C (30). Có overview tăng/giảm/đi ngang và so sánh phù hợp, không bắt nêu mọi phép tính. Không suy năm giao cắt chính xác hoặc dữ liệu ngoài ba năm; không nhầm điểm phần trăm với phần trăm tương đối. 0 = bỏ nhiệm vụ chính hoặc thông tin cốt lõi sai; 1 = đã đáp ứng nhưng thiếu phát triển/chọn lọc; 2 = đáp ứng đủ, chính xác và phù hợp.\n\n'
    new['answer']=old['answer'][:start]+task+old['answer'][end:]
    new['explanation']='Dàn ý gợi ý: Mở bài mô tả bảng về tỷ lệ tái chế rác hộ gia đình ở ba thị trấn qua ba mốc năm. Overview: A tăng, B giảm, C ổn định; vị trí cao nhất đổi từ B sang A. Thân bài: so A (20→35→50%) với B (60→40→20%), rồi nêu C giữ 30% và thứ hạng ở mốc giữa. Phân biệt tăng 30 điểm phần trăm của A với tăng tương đối 150%; không đoán năm hai chuỗi giao nhau. Không cần kết luận nguyên nhân vì đề không cung cấp.'
    question_starts=[m.start() for m in re.finditer(r'^- type:',text,re.M)]
    a=question_starts[index];b=question_starts[index+1] if index+1<len(question_starts) else len(text)
    replacement=yaml.safe_dump([new],allow_unicode=True,sort_keys=False,width=100)
    updated=text[:a]+replacement+text[b:]
    assert yaml.safe_load(updated)['questions']==doc['questions'][:index]+[new]+doc['questions'][index+1:]
    ids,difficulty=inventory(R)
    source=[R/'track.yaml',R/'path.yaml',*R.glob('decks/*.yaml'),*R.glob('questions/*.yaml'),*R.glob('library/*.md'),*R.glob('learn/*.yaml')]
    O.mkdir();(O/'writing.before.yaml').write_bytes(path.read_bytes())
    (O/'before.json').write_text(json.dumps(dict(ids={k:sorted(v) for k,v in ids.items()},source_sha256={p.relative_to(R).as_posix():sha(p) for p in source},old_question=old,old_id=sid(old['stem']),new_id=sid(new['stem']),approval='User explicitly approved the table replacement on 2026-12-05; record old-to-new; no seed/deploy.'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    path.write_text(updated,encoding='utf-8')
    manifest=R/'practice/runtime-evidence/approved-question-migrations.json';m=json.loads(manifest.read_text(encoding='utf-8'));assert len(m['migrations'])==1
    (O/'approved-question-migrations.before.json').write_bytes(manifest.read_bytes())
    m['approval']='User approved the Reading replacement previously and the incomplete Writing-to-table replacement on 2026-12-05; record old-to-new; no seed/deploy.'
    m['migrations'].append(dict(domain='writing',file='questions/writing.yaml',old_id=sid(old['stem']),new_id=sid(new['stem']),old_stem=old['stem'],new_stem=new['stem'],type_preserved='essay',difficulty_preserved=2,reason='Replace incomplete graph/crossover task with the explicitly approved complete original recycling table.',approval_date='2026-12-05',kept_partner_id=None))
    manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(passed=True,index=index,questions=len(doc['questions']),old_id=sid(old['stem']),new_id=sid(new['stem']),changed_fields=['stem','answer','explanation'],before_sha256=sha(O/'writing.before.yaml'),after_sha256=sha(path),seeded=False,deployed=False)
    (O/'applied.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
