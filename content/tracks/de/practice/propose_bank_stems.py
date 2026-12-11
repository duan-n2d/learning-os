"""Prepare ten reviewable stem replacements without changing bank files."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,_=verified_bank();rows=[]
    def add(domain,number,stem,reason,options=None,explanation=None):
        old=bank['questions/'+domain+'.yaml']['questions'][number-1];new=copy.deepcopy(old);new['stem']=stem
        if options is not None:new['options']=options
        if explanation is not None:new['explanation']=explanation
        sid=lambda s:'s_'+hashlib.sha1(('de\0'+domain+'\0'+s.strip()).encode()).hexdigest()[:16]
        rows.append({'domain':domain,'index':number-1,'row':number,'old_id':sid(old['stem']),'new_id':sid(stem),'old':old,'proposed':new,'reason':reason,'status':'pending-explicit-approval-not-applied'})
    add('grammar',22,'Ergänze das Ziel (Wohin?): Wir gehen heute Abend ___ Kino.','Nêu rõ đích đến;im/in dem vẫn có thể nói nơi đi lại diễn ra,không chỉ đứng yên.')
    add('grammar',24,'Ergänze das Ziel des Stellens (Wohin?): Ich stelle die Lampe ___ Tisch.','Giữ đối chiếu Dativ/Akkusativ nhưng yêu cầu rõ đích đặt đèn,không suy chỉ từ chữ stellen.')
    add('grammar',25,'Ergänze im Perfekt: Wir ___ nach München gefahren.','Waren gefahren là Plusquamperfekt hợp ngữ pháp;chốt thì Perfekt thay vì làm distractor thành lỗi ngôi quá dễ.',explanation='Yêu cầu Perfekt nên dùng sind gefahren theo wir. Waren gefahren thuộc Plusquamperfekt,không sai ngữ pháp nhưng không đúng thì được hỏi;haben không phải trợ động từ của mẫu đi tới München này,werden còn cần cấu trúc Futur đầy đủ.')
    add('grammar',36,'Zeitangabe in der Vergangenheit (eine abgeschlossene Phase): ___ ich ein Kind war, lebte ich in Hanoi.','Thay câu trùng mục tiêu ob với grammar Q6 bằng nhận diện als cho một giai đoạn quá khứ xác định.',options=['weil','dass','als','wenn'],explanation='Als mở mệnh đề thời gian của giai đoạn thời thơ ấu đã kết thúc: Als ich ein Kind war,lebte ich in Hanoi (Khi còn nhỏ,tôi sống ở Hà Nội). Wenn dùng điều kiện/việc lặp lại trong những mẫu khác;weil nêu lý do,dass nêu nội dung. Bài clause-meaning-and-practice đã giới thiệu als cho cả một giai đoạn.')
    add('grammar',45,'Ergänze das Ziel (Wohin?): Ich lege das Handy ___ Tasche.','Yêu cầu rõ đích đưa điện thoại vào túi;giữ distractor theo cách thay vì áp quy tắc mọi legen đều Akkusativ.')
    add('vocabulary',13,'Das Thermometer zeigt −5 °C. Welches Wort beschreibt die niedrige Temperatur? Draußen ist es ___.','Dùng dữ kiện nhiệt độ thấp để chọn kalt,không bắt suy mọi mùa đông ở mọi nơi đều giống nhau.',explanation='−5 °C được mô tả là nhiệt độ thấp trong đề;chọn kalt (lạnh). Warm/heiß mô tả nhiệt độ cao hơn,schwül là nóng ẩm oi bức. Không cần giả định thời tiết theo quốc gia hoặc mùa.')
    add('vocabulary',20,'Ich möchte mit dem Zug fahren. Für die Fahrt kaufe ich eine ___.','Nêu mục đích đi tàu;chỉ nói ở nhà ga chưa loại được bưu thiếp bán tại kiosk.',explanation='Mua vé cho chuyến đi tàu dùng Fahrkarte. Postkarte là bưu thiếp,Speisekarte là thực đơn,Kreditkarte là thẻ tín dụng;đề hỏi vật mua để đi chuyến tàu này,không hỏi mọi hàng hóa ở nhà ga.')
    add('vocabulary',28,'Heute ist Freitag. Der Kurs beginnt in drei Tagen. An welchem Wochentag beginnt er?','Thay câu gần tương đương Q11 cùng đáp án Dienstag;bổ sung tính ngày từ một lịch giả.',options=['Sonntag','Samstag','Dienstag','Montag'],explanation='Đếm ba ngày sau thứ Sáu: thứ Bảy là một,chủ nhật hai,thứ Hai ba. Vì thế chọn Montag;không tính ngày hôm nay là ngày thứ nhất.')
    add('vocabulary',38,'Welches Wort bezeichnet eine hohe Temperatur? Bei 35 °C ist es ___.','Chọn nghĩa nhiệt độ cao từ dữ kiện,không gắn mọi ngày hè với một loại thời tiết duy nhất.',explanation='Đề hỏi từ chỉ nhiệt độ cao ở 35 °C: heiß (nóng). Kalt là lạnh;schneeig/nebelig mô tả tuyết/sương mù,chứ không phải tên của mức nhiệt độ cao.')
    old=bank['questions/reading.yaml']['questions'][32];assert old['stem'].endswith('Was ist nicht erlaubt?')
    passage=old['stem'].split('\n\n')[0]
    add('reading',33,passage+'\n\nWelche Räume werden gemeinsam genutzt?','Thay câu chỉ đọc Haustiere nicht erlaubt,trùng mục tiêu reading Q8;đo việc đọc đúng các không gian dùng chung trong WG.',options=['Küche und Bad','Zimmer und Garage','Küche und Balkon','Keller und Garage'],explanation='Küche und Bad gemeinsam nêu bếp và phòng tắm dùng chung. Văn bản không liệt kê Zimmer/Garage/Balkon/Keller trong các không gian chung này;không suy thêm tiện nghi ngoài tin đăng.')
    # The new reading answer moves from index1 to0;other proposals keep the current correct index.
    rows[-1]['proposed']['answer']=0
    assert len(rows)==10 and len({r['old_id'] for r in rows})==len({r['new_id'] for r in rows})==10
    simulated={k:copy.deepcopy(v) for k,v in bank.items()}
    for row in rows:
        assert row['old']['stem']!=row['proposed']['stem']
        assert row['old']['type']==row['proposed']['type'] and row['old']['difficulty']==row['proposed']['difficulty']
        simulated['questions/'+row['domain']+'.yaml']['questions'][row['index']]=row['proposed']
    ids=['s_'+hashlib.sha1(('de\0'+d['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16] for d in simulated.values() for q in d['questions']];assert len(ids)==len(set(ids))==125
    result={'status':'pending-explicit-approval-not-applied','source_sha256':{name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in bank},'rows':rows,'simulated_rows':125,'simulated_unique_ids':125,'current_ids_preserved_if_approved':115,'current_ids_replaced_if_approved':10,'new_ids_if_approved':10,'approved_Q9_Q10_and_shared_Q11_untouched':True,'bank_files_changed_by_this_script':False,'seeded':False,'deployed':False}
    (E/'pending-bank-stem-replacements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    text='# Đề xuất 10 thay đổi stem tiếp theo — chưa áp dụng\n\nID câu hỏi được tính từ track/domain/stem. Các sửa dưới đây cần duyệt riêng\nvì sẽ đổi ID;40 sửa field không tham gia ID đã được ghi riêng và áp dụng.\nQ9/Q10 đã duyệt và ID chung của Q11 không bị thay trong đề xuất mới. Không seed/deploy.\n\n| Câu | ID hiện tại → ID đề xuất | Lý do |\n|---|---|---|\n'
    for row in rows:text+=f'| {row["domain"]} Q{row["row"]} | {row["old_id"]} → {row["new_id"]} | {row["reason"]} |\n'
    for row in rows:
        new=row['proposed'];answer=new['options'][new['answer']]
        text+=f'\n## {row["domain"]} Q{row["row"]}\n\nCũ:\n\n> '+row['old']['stem'].replace('\n','\n> ')+'\n\nĐề thay:\n\n> '+new['stem'].replace('\n','\n> ')+'\n\nPhương án:\n\n'+'\n'.join(f'{i+1}. {o}' for i,o in enumerate(new['options']))+f'\n\nĐáp án: {answer}. {new["explanation"]}\n'
    text+='\nSau khi duyệt và áp dụng toàn bộ: vẫn125 câu/125ID duy nhất,115ID hiện tại giữ nguyên,10ID được thay với bảng old→new. Đây mới là mô phỏng trên dữ liệu trong bộ nhớ;ngân hàng hiện hành chưa đổi10stem hoặcID này. Không có migration lịch sử D1 hoặc seed.\n'
    (R/'question-bank-stem-proposals.md').write_text(text,encoding='utf-8');print(json.dumps({'pending':10,'current_bank_unmodified':True,'simulated_unique_ids':125,'rows':[(r['domain'],r['row']) for r in rows]}))
if __name__=='__main__':main()
