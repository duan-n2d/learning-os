"""Review all labels; apply four clear classification corrections, never stem/ID edits."""
from pathlib import Path
from collections import Counter
import copy,hashlib,json,yaml
from question_review_state import verified_bank
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EDITS={
('grammar',20):(2,'Chọn warmen sau einen trong câu cho sẵn: kết hợp cách/giống/loại mạo từ đã học. Là vận dụng có ràng buộc, không có dữ kiện xung đột hoặc nhiệm vụ chuyển giao đủ để gắn mức3.'),
('grammar',28):(2,'Chọn siehst theo du và aussehen trong câu có sẵn. Cần dạng bất quy tắc/động từ tách nên giữ mức2, nhưng không phải bài suy luận tích hợp mức3.'),
('vocabulary',23):(1,'Herd là đồ vật, ba lựa chọn còn lại là mùa. Chỉ cần phân nhóm từ đã học; không có dữ kiện hoặc suy luận nhiều bước để gắn mức3.'),
('vocabulary',25):(2,'Nhận diện câu Ich habe mich verspätet trong bốn câu cho sẵn. Kết hợp nghĩa, phản thân và Perfekt, nhưng không yêu cầu tự tạo đoạn hoặc xử lý mâu thuẫn nên mức2 phù hợp hơn mức3.'),
}
def main():
    receipt=E/'bank-difficulty-review.json';assert not receipt.exists(),'Already applied'
    bank,stable=verified_bank();manual=json.loads((E/'bank-manual-review.json').read_text(encoding='utf-8'))
    annotations={(r['domain'],r['row']):r for r in manual['rows']}
    held={(r['domain'],r['row']) for r in json.loads((E/'pending-bank-stem-replacements.json').read_text(encoding='utf-8'))['rows']}
    rows=[];files=[];before_counts=Counter();after_counts=Counter()
    for name,doc in bank.items():
        p=R/name;before_text=p.read_text(encoding='utf-8');before_sha=hashlib.sha256(p.read_bytes()).hexdigest();after=copy.deepcopy(doc);changed=False
        for i,(old,new) in enumerate(zip(doc['questions'],after['questions']),1):
            key=(doc['domain'],i);annotation=annotations[key];assert annotation['stem']==old['stem']
            before_counts[old['difficulty']]+=1;decision='held-pending-stem' if key in held else 'keep'
            if key in EDITS:
                assert key not in held and old['difficulty']==3
                new['difficulty'],reason=EDITS[key];decision='change';changed=True
            elif key in held:reason='Chưa xác nhận nhãn của một câu có vấn đề stem/trùng ý. Giữ nguyên tạm thời, loại khỏi đề xuất bộ qua mốc; chấm lại sau khi quyết định stem được duyệt.'
            elif old['difficulty']==1:reason='Giữ mức1: nhận diện một thông tin/dạng quen thuộc trong dữ kiện đã cho; xét cùng mục tiêu cụ thể bên dưới, không suy từ bậc học.'
            else:reason='Giữ mức2 theo tác vụ đã review: vận dụng dạng/nghĩa hoặc phân biệt dữ kiện với nhiễu; với essay là sản phẩm có nhiều ý và rubric riêng. Không tự đổi sang3 chỉ vì có nhiều chữ.'
            after_counts[new['difficulty']]+=1
            sid=lambda q:'s_'+hashlib.sha1(('de\0'+doc['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
            assert sid(old)==sid(new) and {k:v for k,v in old.items() if k!='difficulty'}=={k:v for k,v in new.items() if k!='difficulty'}
            rows.append(dict(domain=doc['domain'],row=i,index=i-1,id=sid(old),before=old,after=new,old_difficulty=old['difficulty'],new_difficulty=new['difficulty'],decision=decision,rationale=reason,reviewed_target=annotation['target'],semantic_evidence=annotation['evidence']))
        if changed:p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,domain=doc['domain'],before_text=before_text,after_text=p.read_text(encoding='utf-8'),before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),written=changed))
    assert len(rows)==125 and sum(r['decision']=='change' for r in rows)==4 and sum(r['decision']=='held-pending-stem' for r in rows)==10
    report=dict(status='applied-difficulty-only',rows=rows,files=files,rows_reviewed=125,labels_changed=4,labels_kept=111,labels_held=10,before_difficulty=[before_counts[i] for i in [1,2,3]],after_difficulty=[after_counts[i] for i in [1,2,3]],manual_review_sha256=hashlib.sha256((E/'bank-manual-review.json').read_bytes()).hexdigest(),stems_changed=0,ids_changed=0,types_changed=0,answers_changed=0,seeded=False,deployed=False,empirical_item_difficulty_measured=False,full_track_complete=False,limits=['Editorial task-demand review,not item-response calibration from learner performance.','The only remaining original level3 is grammar Q24,held for its unresolved stem;do not count it as an accepted hard gate item.','Target ratios still require new differentiated tasks;changing labels alone does not fill the coverage gaps.'])
    assert report['before_difficulty']==[53,67,5] and report['after_difficulty']==[54,70,1]
    receipt.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ['rows','files','limits']}))
if __name__=='__main__':main()
