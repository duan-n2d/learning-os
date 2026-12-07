"""Append missing B4 grammar constructs while retaining the existing bank."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
from add_b1_questions import item
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';V=[]

def task(level,stem,correct,wrong,answer,why,lesson,target,source,novelty):
    options=list(wrong);options.insert(answer,correct)
    V.append(item(level,stem,options,answer,why,lesson,target,source,novelty))

task(2,'Viết Perfekt của telefonieren trong mẫu: Ich habe gestern mit Lea ___. Chọn Partizip II theo nhóm động từ đuôi -ieren.',
     'telefoniert',['getelefoniert','telefonieren','getelefonieren'],2,
     'Telefonieren có Partizip II telefoniert, không thêm ge-. Câu nghĩa là Hôm qua tôi đã gọi điện với Lea. Haben đã chia ở ô2; ô trống cần phân từ, không phải nguyên mẫu. Nhóm -ieren khác mẫu machen→gemacht, nên không áp ge- cho mọi động từ.',
     'perfekt','Tạo Partizip II không ge- cho động từ -ieren','library/perfekt.md','G12/G13 kiểm gemacht/geschrieben, G15 tiền tố không tách bezahlt. Chưa có câu bank kiểm nhóm -ieren; đây là quy tắc tạo dạng khác, không chỉ thay một danh từ trong mẫu cũ.')
task(2,'Chuyển Du hast die Rechnung bezahlt. thành câu hỏi Ja/Nein ở Perfekt theo mẫu trợ động từ đứng đầu câu, giữ nguyên du và hành động đã trả hóa đơn. Chọn câu hỏi đúng.',
     'Hast du die Rechnung bezahlt?',
     ['Du hast die Rechnung bezahlt?','Hast du die Rechnung bezahlen?','Bist du die Rechnung bezahlt?'],0,
     'Trong dạng câu hỏi Ja/Nein được yêu cầu, trợ động từ hast mở đầu, du theo sau và bezahlt ở khung phải: Bạn đã thanh toán hóa đơn chưa? Du hast... với ngữ điệu lên có thể là câu hỏi xác nhận trong hội thoại, nhưng không phải thao tác đổi sang mẫu động từ đầu đang hỏi. Bezahlen là nguyên mẫu; mẫu có tân ngữ dùng haben, không dùng sein.',
     'perfekt','Chuyển câu Perfekt V2 sang câu hỏi động từ đầu, giữ trợ động từ và phân từ','library/perfekt.md','G50 đổi Präsens sang Ja/Nein; câu này bổ sung khung hai phần của Perfekt và giữ Partizip II. Không kiểm lại hình thức bezahlt đơn lẻ của G15.')
task(2,'Trong cụm Dativ có mạo từ einer: Wir wohnen in einer ___ Stadt. Dùng klein và giữ nghĩa nơi đang sống. Chọn dạng phù hợp.',
     'kleinen',['kleine','kleiner','kleines'],3,
     'Stadt giống cái; in đang nêu nơi sống và einer đánh dấu Dativ. Sau einer trong bảng ein-Wort, tính từ klein có đuôi -en: in einer kleinen Stadt (ở một thành phố nhỏ). Không chọn -er chỉ vì cuối mạo từ cũng có -er; không áp quy tắc không mạo từ vào cụm đã có einer.',
     'adjective-endings','Đuôi tính từ Dativ sau ein-Wort giống cái','library/adjective-endings.md','G19–G21/G41 chỉ kiểm Nominativ hoặc Akkusativ. Câu này bổ sung Dativ có ein-Wort, không đổi tính từ trong cùng ô bảng đã kiểm.')
task(2,'Điền liên từ rằng và đại từ chỉ định cái đó theo đúng thứ tự: Ich weiß, ___ ___ ein Buch ist. (Tôi biết rằng đó là một quyển sách.)',
     'dass / das',['das / dass','dass / dass','das / das'],1,
     'Dass với hai chữ s là liên từ rằng mở mệnh đề phụ; das với một chữ s ở vị trí sau là đại từ đó/cái đó. Câu đầy đủ: Ich weiß, dass das ein Buch ist. Ist ở cuối mệnh đề phụ. Hai từ có chức năng khác nhau, không đổi cho nhau chỉ vì phát âm gần nhau.',
     'subordinate-clauses','Phân biệt dass liên từ với das đại từ trong cùng câu','library/clause-meaning-and-practice.md','G6/G36 kiểm ob cho câu hỏi gián tiếp; câu này là mệnh đề nội dung dass và vai riêng của das, không lặp câu hỏi có/không.')

task(3,'Hai câu kể bằng Perfekt có nghĩa khác nhau: 1) Ich ___ nach Bonn gefahren. 2) Ich ___ den Bus gefahren. Ở câu 2 người nói trực tiếp lái chiếc xe buýt, den Bus là tân ngữ Akkusativ. Chọn hai trợ động từ theo ich, không suy từ riêng chữ fahren.',
     'bin / habe',['habe / bin','bin / bin','habe / habe'],1,
     'Câu1 đi tới Bonn theo mẫu chuyển nơi không có tân ngữ Akkusativ nên dùng bin. Câu2 lái chiếc xe buýt có den Bus làm tân ngữ nên dùng habe. Cùng fahren nhưng nghĩa/cấu trúc khác, không phải mọi việc có chuyển động đều dùng sein. Phân từ gefahren giữ nguyên trong hai mẫu.',
     'perfekt','Chọn trợ động từ theo nghĩa và cấu trúc của cùng fahren','library/perfekt.md','G25 chờ làm rõ thì và chỉ có hành trình tới München. Câu mới chốt Perfekt, đối chiếu dùng nội động/tân ngữ của cùng động từ; không sửa hoặc nhân bản stem đang treo.')
task(3,'Ba động từ cần ghi ở Partizip II sau haben: einkaufen (mua sắm), ausprobieren (thử), bezahlen (thanh toán). Chọn bộ đúng theo thứ tự; chú ý không phải động từ có tiền tố nào cũng thêm ge- giống nhau.',
     'eingekauft / ausprobiert / bezahlt',
     ['eingekauft / ausgeprobiert / gebezahlt','einkauft / ausprobiert / bezahlt','eingekauft / ausgeprobiert / bezahlt'],3,
     'Einkaufen là động từ tách có gốc nhận ge- nên eingekauft. Ausprobieren có tiền tố tách nhưng gốc -ieren nên ausprobiert, không phải ausgeprobiert. Bezahlen có tiền tố không tách nên bezahlt, không thêm ge-. Cần xét loại gốc cùng tiền tố, không chỉ thấy aus-/ein- rồi tự chèn ge-.',
     'perfekt','Phối hợp ba cơ chế ge-: tách, gốc -ieren và tiền tố không tách','library/perfekt.md','G14 kiểm một động từ tách, G15 một tiền tố không tách; câu này bổ sung ngoại lệ của gốc -ieren dưới tiền tố tách để phá mẹo sai mọi động từ tách đều chèn ge-.')
task(3,'Dữ kiện: Der Zug fällt aus. Lan bleibt zu Hause. (Tàu bị hủy; Lan ở nhà.) Chọn cặp nối câu giữ việc tàu hủy là lý do, đồng thời đúng cả khung khi weil đứng đầu và khi deshalb ở câu sau. Dùng mẫu viết trung tính đã học.',
     'Weil der Zug ausfällt, bleibt Lan zu Hause. / Der Zug fällt aus, deshalb bleibt Lan zu Hause.',
     ['Weil der Zug fällt aus, bleibt Lan zu Hause. / Der Zug fällt aus, deshalb bleibt Lan zu Hause.','Weil der Zug ausfällt, Lan bleibt zu Hause. / Der Zug fällt aus, deshalb Lan bleibt zu Hause.','Weil Lan zu Hause bleibt, fällt der Zug aus. / Lan bleibt zu Hause, deshalb fällt der Zug aus.'],0,
     'Sau weil, động từ tách chia thành ausfällt ở cuối mệnh đề. Cả mệnh đề weil đầu câu chiếm ô1 nên bleibt theo ngay sau dấu phẩy rồi Lan. Với deshalb ở ô1 của câu chính sau, bleibt ở ô2. Cặp cuối đúng hình thức có thể diễn đạt ý khác nhưng đảo lý do/kết quả của dữ kiện, nên không hoàn thành thao tác nối câu được yêu cầu.',
     'subordinate-clauses','Nối cùng quan hệ nhân quả qua hai khung, gồm V2 sau mệnh đề phụ đầu câu','library/clause-meaning-and-practice.md','G7/G8 điền một liên từ; G37 chọn weil với modal. Câu này kiểm đồng thời vị trí của câu chính sau mệnh đề phụ đầu câu và việc giữ chiều nhân quả, không hỏi lại cùng ô trống liên từ.')
task(3,'Bạn chuyển hai câu hỏi thành lời chưa biết: 1) Wann fährt der Zug ab? 2) Fährt der Zug ab? Chọn hai lời gián tiếp giữ khác biệt hỏi thời điểm với hỏi có/không và giữ động từ tách ở cuối.',
     'Ich weiß nicht, wann der Zug abfährt. / Ich weiß nicht, ob der Zug abfährt.',
     ['Ich weiß nicht, ob der Zug abfährt. / Ich weiß nicht, wann der Zug abfährt.','Ich weiß nicht, wann fährt der Zug ab. / Ich weiß nicht, ob fährt der Zug ab.','Ich weiß nicht, dass der Zug abfährt. / Ich weiß nicht, wann der Zug abfährt.'],2,
     'Câu có Wann hỏi khi nào nên giữ wann trong lời gián tiếp. Câu không có từ hỏi là có/không nên dùng ob. Trong cả hai mệnh đề phụ, tiền tố ab nối lại với fährt thành abfährt ở cuối. Không giữ nguyên khung câu hỏi trực tiếp, cũng không thay mọi từ hỏi bằng ob.',
     'subordinate-clauses','Phân biệt chuyển câu hỏi W và Ja/Nein, kết hợp động từ tách trong mệnh đề phụ','library/clause-meaning-and-practice.md','G6 chỉ chọn ob trong một câu gián tiếp; G11 học tách tiền tố ở câu chính. Câu này đối chiếu hai loại thông tin chưa biết và việc nối tiền tố trong khung phụ; không lặp đề xuất als cho G36 đang treo.')
task(3,'Điền gut và dạng số nhiều của Buch theo hai khung: ___ Bücher sind teuer. Ich lerne mit den ___ ___. Câu đầu không có mạo từ, Nominativ số nhiều; câu sau có mit den, Dativ số nhiều. Chọn cả ba dạng theo thứ tự.',
     'Gute / guten / Büchern',
     ['Guten / guten / Büchern','Gute / gute / Bücher','Gute / guten / Bücher'],0,
     'Không mạo từ ở Nominativ số nhiều: gute Bücher. Sau den ở Dativ số nhiều: guten; danh từ Bücher thêm-n thành Büchern. Không áp -en cho mọi số nhiều, cũng không chỉ sửa tính từ rồi bỏ dấu hiệu Dativ của danh từ. Nghĩa: Sách hay thì đắt. Tôi học với những quyển sách hay ấy.',
     'adjective-endings','Đối chiếu đuôi mạnh không mạo từ và đuôi sau den, kèm Dativ số nhiều của danh từ','library/adjective-comparison-and-practice.md','G56 chỉ thêm-n vào Kindern sau mit den; G19–G21/G41 dùng tính từ số ít. Câu này phối hợp sự đổi hệ mạo từ và đuôi danh từ số nhiều, không hỏi lại cùng dạng Dativ một từ.')
task(3,'Viết theo yêu cầu ôn thì: dùng Präteritum của müssen và haben cho nghĩa phải/không có thời gian, dùng Perfekt cho việc thức dậy. Gestern ___ ich früh zur Arbeit gehen. Deshalb ___ ich um sechs Uhr aufgestanden. Für das Frühstück ___ ich keine Zeit. Chọn bộ theo ich.',
     'musste / bin / hatte',
     ['muss / bin / habe','musste / habe / hatte','konnte / bin / war'],2,
     'Präteritum của müssen theo ich là musste; của haben là hatte. Aufstehen ở mẫu Perfekt dùng bin + aufgestanden. Câu kể: Hôm qua tôi phải đi làm sớm, vì vậy thức dậy lúc6giờ; tôi không có thời gian ăn sáng. Konnte đổi nghĩa phải thành có thể, war không điền cho mẫu keine Zeit haben. Yêu cầu thì đã nêu rõ; không tuyên bố mọi cách kể khác đều bị cấm ngoài bài.',
     'praeteritum','Phối hợp Präteritum của modal/haben và Perfekt trong cùng báo cáo, giữ nghĩa phải','library/past-tense-choice-and-practice.md','G40 chỉ kiểm konnte; G31 chỉ war. Câu này bổ sung musste/hatte và chuyển hệ trợ động từ trong đoạn, không tạo một câu war đổi tên hoặc dùng dấu hôm qua để chấm mơ hồ thì.')

def main():
    from apply_b5_path import clean
    receipt=E/'b4-grammar-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==222
    after=copy.deepcopy(before);qs=after['questions/grammar.yaml']['questions'];rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in V:
        q={k:clean(v) if isinstance(v,str) else [clean(x) for x in v] if k=='options' else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert len(q['options'])==len(set(q['options']))==4
        sid='s_'+hashlib.sha1(('de\0grammar\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        row=dict(domain='grammar',index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'});row['primary_stage']='B4';rows.append(row);qs.append(q)
    assert len(rows)==10 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[0,4,6]
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=222,questions_after=232,questions_added=10,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_grammar=10,added_difficulty=[0,4,6],full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added10 B4 grammar tasks;222 prior rows/IDs unchanged;232 current questions.')
if __name__=='__main__':main()
