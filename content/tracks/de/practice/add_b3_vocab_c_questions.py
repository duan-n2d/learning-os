"""Append three cross-context tasks without rewriting existing questions."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
from add_b1_questions import item
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
V=[]

def task(stem,correct,wrong,answer,why,lesson,target,source,novelty):
    options=list(wrong);options.insert(answer,correct)
    V.append(item(3,stem,options,answer,why,lesson,target,source,novelty))

task('Phiếu luyện ngôn ngữ có ba mục riêng: 1) Ich habe seit gestern Kopfschmerzen. 2) Mein Rücken tut weh. 3) Ich möchte einen Termin vereinbaren. Chọn bản ghi giữ đúng bộ phận, phạm vi thời gian đã nêu và hành động đang yêu cầu; không tự điền ngày bắt đầu cho mục chưa ghi.',
     'Đầu đau từ hôm qua đến nay; lưng đang đau nhưng mục 2 chưa ghi từ lúc nào; người nói muốn sắp lịch, chưa nêu lịch đã xác nhận.',
     ['Chỉ đau lưng từ hôm qua; không có đau đầu; cuộc hẹn đã xác nhận.','Đầu và lưng đều chắc chắn bắt đầu đau hôm qua vì seit gestern tự áp dụng cho cả hai mục.','Đầu đã hết đau hôm qua; lưng không đau; người nói yêu cầu thanh toán.'],2,
     'Kopfschmerzen là đau đầu; seit gestern ở mục1 nêu từ hôm qua đến nay. Rücken là lưng; mục2 nêu hiện tại đau nhưng không nêu mốc bắt đầu. Einen Termin vereinbaren là sắp lịch; möchte nêu mong muốn, chưa có lời xác nhận. Không chuyển mốc của một trường sang trường khác. Bài chỉ đọc nghĩa lời khai giả, không xác định bệnh, điều trị hay mức độ khẩn cấp.',
     'vocab-health-body','Giữ bộ phận và phạm vi mốc thời gian riêng từng mục khi chuyển lời khai sang bản ghi','library/work-health-and-appointments.md','G66 kiểm tạo câu số nhiều với tut/tun và seit gestern; V81 kiểm nghĩa vereinbaren. Câu này đọc ba mục riêng và giữ trường chưa biết, không hỏi lại dạng chia hoặc chỉ nghĩa một động từ.')
task('Lan nói Ich lese gern. Ich höre auch gern Musik. Am liebsten fahre ich Rad. Ich kann schwimmen. Phiếu chỉ yêu cầu ghi sở thích và năng lực, không có lịch hẹn. Chọn bản ghi đầy đủ mà không tự xếp hạng hai sở thích đầu hoặc nhận lời thay Lan.',
     'Lan thích đọc và nghe nhạc, thích đạp xe nhất, biết bơi; chưa nêu đọc hay nghe nhạc được thích hơn, cũng chưa nhận lời đi bơi.',
     ['Lan thích đọc hơn nghe nhạc vì đọc được kể trước; thích đạp xe nhất và đã nhận lời đi bơi.','Lan không thích đọc hoặc nghe nhạc vì chỉ hoạt động thích nhất mới được xem là thích.','Lan thích bơi nhất; biết đạp xe nhưng không thích đạp xe; đã có lịch hẹn.'],0,
     'Gern áp dụng cho đọc và nghe nhạc; hai câu không xếp hạng hai hoạt động ấy. Am liebsten xác định đạp xe ở mức thích nhất trong lời kể. Kann schwimmen nêu năng lực bơi, không thay lời nhận một lời mời. Thứ tự kể không tạo thứ tự ưa thích. Đây là bản ghi sở thích/năng lực, không phải kế hoạch thực hiện tất cả hoạt động.',
     'vocab-hobbies','Tách quan hệ thích nhất, hai sở thích chưa so hạng và năng lực khỏi cam kết tham gia','library/weather-hobbies-and-descriptions.md','V84 nhận nghĩa am liebsten, V86 giới hạn suy luận từ đi bơi. Câu này phải bảo toàn một thứ tự sở thích chưa đầy đủ: hai dòng gern không cho biết dòng nào hơn; không phải chọn một buổi có sẵn như R47.')
task('Lịch giả tháng Tám: con có Schulferien ngày 1–14 (Schulferien = kỳ nghỉ học); mẹ có Urlaub ngày 1–7; bố có Urlaub ngày 8–14. Mọi mốc gồm cả hai đầu. Gia đình cần 7 ngày liên tiếp mà cả ba đều có lịch nghỉ đã ghi. Không suy lịch ngoài bảng. Chọn kết luận đúng về phần giao lịch nghỉ và nghĩa hai nhãn.',
     'Con nghỉ học 14 ngày; lịch nghỉ phép mẹ và bố không giao nhau, nên bảng chưa cung cấp 7 ngày cả ba cùng có lịch nghỉ.',
     ['Cả ba có 14 ngày nghỉ cùng nhau vì Ferien của con tự áp dụng cho bố mẹ.','Cả ba cùng nghỉ ngày 1–7 vì mẹ có Urlaub, không cần xét bố.','Cả ba cùng nghỉ ngày 8–14 vì bố có Urlaub, không cần xét mẹ.'],3,
     'Schulferien gắn với kỳ nghỉ học của con trong bảng, Urlaub gắn với lịch nghỉ phép từng người lớn. Mẹ1–7 và bố8–14 không có ngày chung; việc con nghỉ phủ cả hai khoảng không gộp hai lịch người lớn thành cùng một khoảng. Kết luận chỉ về lịch nghỉ đã ghi, không khẳng định gia đình không thể đi cùng vào bất kỳ lúc nào khác hoặc đã đặt một chuyến đi.',
     'vocab-travel-hotel','Đọc nhãn nghỉ học/nghỉ phép theo đúng người và kiểm phần giao ba lịch, khác gộp các khoảng','decks/de-travel-hotel.yaml','V37 hỏi nghĩa Urlaub; V77 tính thời gian đi–hẹn–về một người. Câu này phân biệt lịch của ba người với hai nhãn khác nhau; kỳ nghỉ của con bao phủ hai khoảng không chứng minh bố mẹ cùng nghỉ. Không đổi giờ trong tác vụ một người.')

def main():
    from apply_b5_path import clean
    receipt=E/'b3-vocab-c-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==219
    after=copy.deepcopy(before);qs=after['questions/vocabulary.yaml']['questions'];rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in V:
        q={k:clean(v) if isinstance(v,str) else [clean(x) for x in v] if k=='options' else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert len(q['options'])==len(set(q['options']))==4
        sid='s_'+hashlib.sha1(('de\0vocabulary\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        row=dict(domain='vocabulary',index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'});row['primary_stage']='B3';rows.append(row);qs.append(q)
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=219,questions_after=222,questions_added=3,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_vocabulary=3,added_difficulty=[0,0,3],full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added3 tasks;219 prior rows/IDs unchanged;222 current questions.')
if __name__=='__main__':main()
