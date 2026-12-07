"""Append seven free-writing tasks with tailored rubrics and explicit UI fixtures."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';T=[]

def build_task(level,low,high,scenario,points,register,hints,response,target,novelty,lesson='writing-email',stage='B5',source='library/a2-writing-and-messages.md'):
    required=[dict(label=label,points=score) for label,score in points]
    assert sum(p['points'] for p in required)==3 and all(p['points']>0 for p in required)
    checks=[p['label'] for p in required]+[register,'Đọc lại để sửa một lỗi nội dung hoặc câu; giữ độ dài gọn theo mục tiêu, không thêm dữ kiện chưa được cho.']
    assert 5<=len(checks)<=8
    rubric='\n'.join([
        f'Rubric luyện viết nội bộ 10 điểm; không phải thang điểm hoặc quy đổi Goethe chính thức. Mục tiêu khoảng {low}–{high} từ của riêng nhiệm vụ này. Chấm bài thực sự được viết, không ép khớp mảnh gợi ý hoặc bài mẫu.',
        'Hoàn thành nhiệm vụ (3 điểm), theo bằng chứng cụ thể trong bài:',
        *[f"- {p['points']:g} điểm: {p['label']}" for p in required],
        'Chấp nhận cách diễn đạt tương đương giữ đúng ý. Có thể cho điểm từng phần theo dữ kiện đúng trong một mục; không tự thêm điều kiện ngoài đề. Nếu nhắc dữ kiện cũ/sai để sửa, phải đọc cách tác giả đánh dấu chúng, không phạt chỉ vì một con số cũ xuất hiện.',
        'Mạch lạc (2): 2 khi các ý theo được và lời nhờ rõ; 1 khi còn hiểu nhưng phải đọc lại để nối ý; 0 khi các ý rời rạc khiến không hiểu mục đích. Không bắt có weil hoặc một số liên từ cố định.',
        f'Từ vựng/register (2): 1 cho từ phù hợp nghĩa; 1 cho cách xưng hô và mức lịch sự phù hợp. {register} Chấp nhận lời chào/lời kết tương đương; SMS không cần nghi thức email trang trọng.',
        'Ngữ pháp (3): xét chia động từ, ngôi, thì, câu hỏi và phủ định theo thông tin bài. 3 khi phần lớn khung câu giữ ý rõ; 2 khi có lỗi nhưng vẫn hiểu đầy đủ; 1 khi lỗi nhiều và chỉ còn hiểu được một phần; 0 khi không thể xác định các ý chính qua câu. Câu đơn đúng được chấp nhận; không đòi câu phức để lấy điểm. Lỗi nhỏ không làm mất nghĩa chỉ trừ nhẹ.',
        'Độ dài là mục tiêu luyện, không tự cho 0 toàn bài khi lệch nhẹ. Nếu thiếu ý hoặc lan man, xét đúng phần nội dung liên quan; không phạt lặp độ dài ở mọi tiêu chí. Không trừ một thiếu ý hai lần như hai lỗi khác nhau. Phản hồi nêu bằng chứng ngắn từ bài, điều đã làm được và một ưu tiên sửa bằng tiếng Việt.',
    ])
    explanation=' '.join([
        'Đọc người nhận và dữ kiện trước khi viết. '+hints,
        'Mảnh câu chỉ là gợi ý, không phải đáp án duy nhất; không cần viết lại một thư mẫu đầy đủ.',
        'Tự kiểm: '+' '.join(f'({i}) {label}' for i,label in enumerate(checks,1)),
    ])
    q=dict(type='essay',difficulty=level,stem=f'Bài luyện viết nội bộ, không phải đề thi chính thức. Viết bằng tiếng Đức khoảng {low}–{high} từ. '+scenario,answer=rubric,explanation=explanation)
    return dict(question=q,primary_stage=stage,remediation_lesson=lesson,target=target,source=source,novelty=novelty,required_points=required,word_min=low,word_max=high,practice_response=response,self_check=checks)


def task(*args,**kwargs):
    T.append(build_task(*args,**kwargs))

task(1,20,30,
     'Gửi SMS cho bạn Felix, dùng du: báo hôm nay đã nhận được sách của Felix, cảm ơn và nhắc lịch trả sách đã thống nhất là thứ Ba lúc 18 giờ trước cửa phòng học. Đây là lịch đã có, không cần xin đổi lịch.',
     [('Báo đã nhận sách của Felix hôm nay.',1),('Nhắc ngày trả là thứ Ba.',.5),('Nhắc giờ trả là 18 giờ.',.5),('Nhắc chỗ trả trước cửa phòng học.',.5),('Cảm ơn Felix.',.5)],
     'Giữ du/dir/dein theo quan hệ bạn bè; tin nhắn ngắn dễ hiểu.',
     'Chọn ba cụm: nhận sách → cảm ơn → lịch trả đã thống nhất. Mảnh: Ich habe dein Buch heute bekommen (Hôm nay tôi đã nhận sách của bạn); am Dienstag um achtzehn Uhr vor dem Kursraum (thứ Ba lúc 18 giờ trước phòng học). Kursraum là phòng học.',
     'Hallo Felix, danke für dein Buch! Ich habe es heute bekommen. Ich gebe es dir am Dienstag um 18 Uhr vor dem Kursraum. Viele Grüße An',
     'Viết xác nhận nhận đồ và nhắc đúng lịch trả đã thống nhất trong SMS ngắn',
     'W1 cũ từ chối lời mời và xin ngày gặp khác. Đây là xác nhận nhận đồ với lịch đã thống nhất, không lặp chức năng từ chối/đổi lịch.',lesson='useful-phrases')
task(1,20,30,
     'Gửi SMS cho bạn Nora, dùng du. Hai bạn định học tiếng Đức chung thứ Sáu nhưng chưa biết nơi gặp và có cần mang sách tiếng Đức của bạn hay không. Hỏi hai điều đó, rồi nhờ Nora trả lời. Không tự điền một nơi gặp đã chốt.',
     [('Hỏi địa điểm hai người gặp để học thứ Sáu.',1),('Hỏi có cần mang sách tiếng Đức của mình không.',1),('Nhờ Nora trả lời.',1)],
     'Giữ du/dein theo quan hệ bạn bè, không trộn với Sie trong cùng tin.',
     'Đánh dấu hai mục chưa biết để viết hai câu hỏi. Mảnh: Wo treffen wir uns? (Chúng ta gặp ở đâu?); Brauche ich mein Deutschbuch? (Tôi có cần sách tiếng Đức của mình không?); Bitte schreib mir (Bạn nhắn lại giúp tôi). Không tự biến câu hỏi thành lịch đã xác nhận.',
     'Hallo Nora, ich lerne am Freitag gern mit dir. Wo treffen wir uns? Brauche ich mein Deutschbuch? Bitte schreib mir kurz. Danke und viele Grüße An',
     'Viết hai câu hỏi thông tin còn thiếu và lời nhờ trả lời trong SMS',
     'Bài SMS trong library nêu giờ/nơi đề nghị để lấy vé; nhiệm vụ này không cho sẵn nơi học hoặc việc cần sách, cần hỏi đúng hai trường còn thiếu.',lesson='useful-phrases')
task(2,40,60,
     'Bạn muốn học một khóa tiếng Đức vào tháng tới. Viết email lần đầu tới Frau Klein của trung tâm, dùng Sie. Hỏi khi nào khóa học bắt đầu, giá khóa học và cần những sách nào. Chưa có thông tin về ba mục này; không tự ghi lịch hoặc giá như đã được trung tâm trả lời.',
     [('Hỏi thời điểm bắt đầu khóa học.',1),('Hỏi giá khóa học.',1),('Hỏi sách cần dùng.',1)],
     'Lịch sự với Frau Klein, dùng Sie/Ihnen/Ihr nhất quán và lời mở/kết phù hợp email đầu tiên.',
     'Lập ba câu hỏi trước, rồi thêm mục đích và lời chào/kết. Mảnh: Wann beginnt der Kurs? (Khóa học bắt đầu khi nào?); Wie viel kostet er? (Khóa học giá bao nhiêu?); Welche Bücher brauche ich? (Tôi cần những sách nào?). Không cần suy giá từ một bài đọc khác.',
     'Sehr geehrte Frau Klein, ich möchte gern im nächsten Monat einen Deutschkurs besuchen. Wann beginnt der Kurs? Wie viel kostet er? Welche Bücher brauche ich? Bitte schicken Sie mir die Informationen. Vielen Dank für Ihre Hilfe. Mit freundlichen Grüßen An',
     'Viết email hỏi ba thông tin chưa có, giữ register với đơn vị tổ chức',
     'W3 cũ mô tả phòng khách sạn có vấn đề và xin đổi phòng. Đây là hỏi thông tin trước khi chọn khóa học, không phải khiếu nại hoặc từ chối lời mời.')
task(2,40,60,
     'Bạn đã đề nghị gặp Frau Becker vào thứ Ba lúc 14 giờ, nhưng phản hồi của bà ghi thứ Ba lúc 11 giờ. Bạn chỉ đến được lúc 14 giờ. Viết email dùng Sie: cảm ơn phản hồi, chỉ rõ hai giờ đang lệch nhau, nhắc giờ bạn có thể đến và nhờ kiểm tra/xác nhận lại. Chưa coi 14 giờ là đã được bà chấp nhận.',
     [('Cảm ơn phản hồi.',.5),('Chỉ rõ phản hồi ghi 11 giờ còn đề nghị của mình là 14 giờ thứ Ba.',1),('Nêu mình chỉ đến được lúc 14 giờ.',.75),('Nhờ kiểm tra và xác nhận lại, không tự tuyên bố 14 giờ đã được chấp nhận.',.75)],
     'Dùng Sie với Frau Becker, lời hỏi/yêu cầu lịch sự và nhất quán.',
     'Ghi hai cột đề nghị của tôi/phản hồi trước khi viết. Mảnh: In Ihrer Antwort steht elf Uhr (Trong phản hồi của bà ghi 11 giờ); ich kann nur um vierzehn Uhr kommen (tôi chỉ đến được lúc 14 giờ); Können Sie den Termin bitte prüfen? (Bà kiểm tra lịch giúp được không?). Có thể nhắc 11 giờ để giải thích chỗ sai, không xem mọi lần xuất hiện 11 là lỗi.',
     'Sehr geehrte Frau Becker, vielen Dank für Ihre Nachricht. Ich kann am Dienstag nur um 14 Uhr kommen. In Ihrer Antwort steht 11 Uhr. Können Sie das bitte prüfen und mir den Termin am Dienstag um 14 Uhr bestätigen? Vielen Dank. Mit freundlichen Grüßen An',
     'Viết yêu cầu sửa sai lệch giữa đề nghị và phản hồi, giữ trạng thái cần xác nhận lại',
     'W1 cũ không thể dự tiệc và đề xuất dịp khác; ở đây không đổi ngày theo ý thích mà đối chiếu lỗi trong phản hồi. V97 là đọc xác nhận lệch thông tin, còn nhiệm vụ này yêu cầu tự tạo email sửa và lời nhờ.')
task(2,40,60,
     'Gửi tin nhắn cho đồng nghiệp Jonas, hai người đã thống nhất dùng du. Bạn đã chuẩn bị bản văn cho buổi học nhưng chưa gửi nó cho cô giáo Frau Klein. Báo hai trạng thái đó, hỏi Jonas có thể đọc giúp trước khi bạn gửi cho cô giáo không, và nhờ phản hồi chậm nhất thứ Tư lúc 12 giờ.',
     [('Báo đã chuẩn bị bản văn cho buổi học.',.75),('Báo chưa gửi bản văn cho Frau Klein.',.75),('Nhờ Jonas đọc giúp trước khi gửi cho cô giáo.',.75),('Nhờ phản hồi chậm nhất thứ Tư lúc 12 giờ.',.75)],
     'Giữ du theo thỏa thuận với Jonas; không bắt email trang trọng chỉ vì người nhận là đồng nghiệp.',
     'Tách việc đã làm, việc chưa làm và lời nhờ. Mảnh: Ich habe den Text vorbereitet (Tôi đã chuẩn bị bản văn); noch nicht an Frau Klein geschickt (chưa gửi cho bà Klein); Kannst du ihn bitte zuerst lesen? (Bạn đọc giúp trước được không?). Hạn phản hồi không phải giờ đã gửi bản văn hoặc giờ cô giáo chấp nhận.',
     'Hallo Jonas, ich habe den Text für den Kurs vorbereitet. Ich habe ihn noch nicht an Frau Klein geschickt. Kannst du ihn bitte zuerst lesen? Bitte antworte mir bis Mittwoch um 12 Uhr. Vielen Dank für deine Hilfe! Viele Grüße An',
     'Viết bàn giao trạng thái đã/chưa làm và lời nhờ đọc trước hạn cho người cộng tác',
     'W2 cũ kể chuyến cuối tuần, thời tiết và cảm nhận. Tin này phục vụ bước công việc tiếp theo, phải giữ người nhận bản văn và hạn phản hồi; không thêm một đoạn kể hoạt động/thời tiết đổi tên.')
task(3,50,70,
     'Bạn muốn tham gia khóa học do Frau Sommer tổ chức, giao tiếp bằng Sie. Tin cũ ghi thứ Năm 16 giờ, phòng 2. Tin mới của ban tổ chức xác nhận đổi sang thứ Sáu 15 giờ, phòng 3. Viết email: cảm ơn tin mới, nhắc đúng lịch mới đủ ba chi tiết, nói bạn tham gia theo lịch mới và hỏi có cần mang sách tiếng Đức không. Nếu nhắc tin cũ, phải làm rõ đó là lịch đã thay.',
     [('Cảm ơn hoặc xác nhận đã nhận tin cập nhật.',.5),('Giữ ngày mới là thứ Sáu.',.5),('Giữ giờ mới là 15 giờ.',.5),('Giữ địa điểm mới là phòng 3.',.5),('Nói tham gia theo lịch mới, không dùng lịch cũ làm lịch đang áp dụng.',.5),('Hỏi có cần mang sách tiếng Đức không.',.5)],
     'Dùng Sie với Frau Sommer và lời mở/kết email phù hợp.',
     'Gạch bộ dữ kiện cũ, khoanh thứ Sáu/15 giờ/phòng 3 rồi viết theo bộ mới. Mảnh: Der Kurs ist jetzt am Freitag um fünfzehn Uhr in Raum drei (Khóa học nay vào thứ Sáu lúc 15 giờ tại phòng 3); Brauche ich mein Deutschbuch? (Tôi có cần sách tiếng Đức của mình không?). Không phải chép lại cả hai tin; điểm nằm ở lịch đang áp dụng và câu hỏi còn thiếu.',
     'Sehr geehrte Frau Sommer, vielen Dank für Ihre neue Nachricht. Ich möchte den Kurs besuchen. Ich habe verstanden: Der Kurs ist jetzt am Freitag um 15 Uhr in Raum 3. Das passt für mich. Ich komme zu diesem Termin. Brauche ich mein Deutschbuch? Bitte schreiben Sie mir kurz. Vielen Dank für Ihre Hilfe. Mit freundlichen Grüßen An',
     'Tổng hợp cập nhật ba trường từ hai tin và tạo phản hồi tham gia cùng câu hỏi còn thiếu',
     'W7 sửa một giờ lệch nhau và còn chờ phản hồi. Nhiệm vụ này đã có thông báo cập nhật được xác nhận, phải thay ba trường cũ và tạo phản hồi theo lịch mới; không gọi mọi thông tin mới là đang chờ xác nhận.')
task(3,60,80,
     'Viết email dùng Sie tới Herr Wolf ở trung tâm học. Thứ Hai bạn ở phòng 2; nay không tìm thấy áo khoác xanh của mình. Bạn không chắc để áo trong phòng 2 hay trước cửa phòng đó. Chưa ai báo đã tìm thấy. Bạn có thể ghé trung tâm thứ Sáu lúc 16 giờ. Mô tả đồ vật, nói rõ hai nơi có thể để quên, hỏi có ai tìm thấy và hỏi có thể lấy vào giờ bạn đề nghị không. Không tự khẳng định áo đã được cất giữ hoặc lịch lấy đã được nhận.',
     [('Mô tả áo khoác xanh của mình.',.75),('Giữ hai nơi nghi để quên: trong phòng 2 hoặc trước cửa phòng đó, chưa biết chính xác.',.75),('Hỏi có ai tìm thấy áo không, chưa tự ghi đã được tìm thấy.',.75),('Đề nghị lấy thứ Sáu lúc 16 giờ dưới dạng câu hỏi, chưa coi giờ lấy đã được chấp nhận.',.75)],
     'Dùng Sie với Herr Wolf; lời chào Sehr geehrter Herr Wolf hoặc cách mở tương đương phù hợp.',
     'Tách điều chắc và điều cần hỏi. Mảnh: Ich suche meine blaue Jacke (Tôi tìm áo khoác xanh của mình); vielleicht in Raum zwei oder vor der Tür (có thể trong phòng 2 hoặc trước cửa); Hat jemand die Jacke gefunden? (Có ai tìm thấy áo không?); Kann ich sie am Freitag abholen? (Tôi lấy áo thứ Sáu được không?). Vielleicht nghĩa là có thể, không phải đã chắc chắn.',
     'Sehr geehrter Herr Wolf, ich suche meine blaue Jacke. Am Montag war ich in Raum 2. Vielleicht ist die Jacke noch im Raum oder vor der Tür von Raum 2. Ich weiß es nicht genau. Hat jemand die Jacke gefunden? Kann ich sie am Freitag um 16 Uhr abholen? Bitte schreiben Sie mir, ob das möglich ist. Vielen Dank für Ihre Hilfe. Mit freundlichen Grüßen An',
     'Viết yêu cầu tìm đồ khi vị trí chưa chắc và giờ nhận mới là đề nghị',
     'Library có mẫu túi quên ở một phòng xác định và bài đổi áo/phòng. Đề này thêm hai vị trí chưa chắc, trạng thái tìm thấy chưa biết và giờ nhận chưa được chấp nhận; không chỉ đổi màu/số phòng của cùng bài. Không trùng W3 khiếu nại khách sạn.')

def main():
    from apply_b5_path import clean
    receipt=E/'b5-writing-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==251
    after=copy.deepcopy(before);qs=after['questions/writing.yaml']['questions'];rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in T:
        q={k:clean(v) if isinstance(v,str) else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert entry['word_min']<=len(entry['practice_response'].split())<=entry['word_max']
        sid='s_'+hashlib.sha1(('de\0writing\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        rows.append(dict(domain='writing',index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'}));qs.append(q)
    assert len(rows)==7 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[2,3,2]
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=251,questions_after=258,questions_added=7,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_writing=7,added_difficulty=[2,3,2],fixture_scope='Practice responses only test word ranges,rubric routing and React textareas;not AI writing quality',full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added7 essay tasks;251 prior rows/IDs retained;258 questions,10 essays.')
if __name__=='__main__':main()
