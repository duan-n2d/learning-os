"""Publish bilingual capstone review from the exact applied receipt."""
from pathlib import Path
import json
from question_review_state import bank_at_question_batch

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
TRANSLATIONS=[
    'Chào Tom, cảm ơn tin nhắn của bạn. Bạn muốn nói bìa hồ sơ hay đèn cho khóa học thứ Hai? Hãy nhắn ngắn cho tôi biết. Thân mến, Ben.',
    'Chào mọi người, hòa nhạc thứ Bảy diễn ra lúc 19 giờ. Trên Internet không còn vé. Ở quầy vé buổi tối vẫn còn năm vé. Quầy mở lúc 18 giờ. Chỉ mua những vé đó tại quầy. Tôi không biết liệu chúng ta có mua được vé không. Thân mến, An.',
    'Chào mọi người, sáu trong mười người đã trả lời. Bốn người muốn học buổi sáng, hai người muốn buổi tối. Bốn người vẫn chưa trả lời. Lịch khóa học tiếp theo chưa chốt. Thứ Sáu chúng ta bàn kế hoạch. Nếu các bạn chưa trả lời, hãy cho chúng tôi biết mong muốn của các bạn. Thân mến, An.',
    'Chào Mara, tôi học tiếng Đức và dạy tiếng Việt. Bạn dạy tiếng Đức và học tiếng Việt. Bạn có muốn học cùng tôi không? Chúng ta có thể luân phiên luyện tiếng Đức và tiếng Việt. Tôi chưa biết liệu bạn có thời gian không. Hãy cho tôi biết liệu bạn có muốn tham gia. Thân mến, An.',
    'Chào cô Klein, em đã đọc bài kể về mười từ mỗi ngày. Đó không phải quy định của lớp mình. Cho nhiệm vụ của lớp, em chọn ba từ và viết một câu mới cho mỗi từ. Em mang ba câu đến vào thứ Sáu. Trước đó em đọc lại tất cả và kiểm tra các động từ. Thân mến, An.',
    'A: Kính gửi quý văn phòng, thông báo niêm yết ghi phòng 3, email của quý vị ghi phòng 5. Cả hai tin đều nêu thứ Sáu từ 16 đến 17 giờ. Phòng nào đúng? Xin xác nhận phòng. Xin cảm ơn. Trân trọng, An.\n\nB: Chào mọi người, chúng ta gặp nhau thứ Sáu từ 16 đến 17 giờ. Hãy mang sách khóa học. Phòng còn chưa rõ. Tôi hỏi lại văn phòng và nhắn mọi người khi có câu trả lời. Thân mến, An.',
    'A: Chào Ben, hãy đặt bìa hồ sơ cạnh đèn. Bạn cần bìa hồ sơ vào thứ Hai cho khóa học. Chỉ mang bìa hồ sơ theo. Đèn ở lại đây. Cảm ơn!\n\nB: Tôi đã nhắc lại tên các đồ vật vì từ “sie” trong tin đầu chưa rõ. Bây giờ tin của tôi nói rõ bạn cần mang gì vào thứ Hai. Tôi viết lại bìa hồ sơ và đèn, như vậy lời nhờ của tôi rõ ràng.',
    'A: Chào bà Mertens, tôi cho thuê phòng A. Bà có thể xem phòng thứ Sáu trong khoảng 14 đến 16 giờ. Bà có thời gian lúc nào? Xin viết cho tôi biết. Trân trọng, Haas.\n\nB: Chào bà Lang, tôi muốn thuê phòng B cho con gái. Phòng còn trống không? Khi nào chúng tôi có thể xem phòng? Xin viết cho tôi biết. Xin cảm ơn. Trân trọng, Haas.',
    'Chào Ida và Paul, Ida cần nơi học yên tĩnh. Paul cần nói thành tiếng khi học. Chúng ta chưa biết phòng học thứ Ba còn trống không. Tôi hỏi lại văn phòng. Đề xuất của tôi: trước tiên chúng ta đọc yên lặng, sau đó nói tiếng Đức. Như vậy có phù hợp với hai bạn không? Trong thư viện không được gọi điện. Chúng ta chưa biết liệu có được học thành tiếng ở đó không. Hãy cho tôi biết ý kiến của hai bạn. Thân mến, Lan.',
    'A: Chào Jonas, tôi đã chuẩn bị văn bản nhưng chưa gửi cô Klein. Bạn có thể đọc trước giúp tôi không? Hãy trả lời chậm nhất thứ Tư lúc 12 giờ. Cảm ơn sự giúp đỡ của bạn! Thân mến, Lan.\n\nB: 1. Tôi đã sửa thông tin gửi: văn bản đã xong nhưng chưa gửi. Jonas cần đọc trước, sau đó tôi gửi cô Klein. 2. Jonas và tôi dùng du. Vì thế bây giờ tôi viết du thay vì Sie. 3. Tôi cần câu trả lời chậm nhất thứ Tư lúc 12 giờ, chứ không phải đến thứ Năm.',
]
REVIEW=[
    'Câu hỏi Meinst du ... oder ... không tự chọn một vật. Hai danh từ đều giống cái nên chỉ tin đầu chưa xác định được sie. Đây là vấn đề quy chiếu, không kết luận mọi đại từ đều sai ngữ pháp.',
    'Sie trong câu Sie öffnet chỉ quầy Abendkasse; câu sau Die Karten ... chuyển rõ về vé. Lời chưa biết khả năng mua vé giữ đúng mức chắc chắn; giờ mở quầy không bị đổi thành giờ hòa nhạc.',
    'Bốn người chọn sáng/hai chọn tối nằm trong sáu người đã trả lời. Câu bốn người chưa trả lời không bị đổi thành “chọn tối”. Lời nhờ dùng ihr/eure, và thứ Sáu là ngày bàn kế hoạch.',
    'lernen/unterrichten phân biệt vai học/dạy; bốn cặp người–ngôn ngữ đều đúng. können trình bày khả năng/đề nghị, không thông báo đã chốt. abwechselnd nghĩa là luân phiên; đây là cách diễn đạt đề nghị, không là dữ kiện cũ bị thêm vào.',
    'Câu Das ist keine Regel tách bài kể cá nhân khỏi nhiệm vụ lớp. zu jedem Wort ... einen ... Satz giữ quan hệ một câu cho mỗi từ. Không bắt buộc dùng đại từ Sie khi không trực tiếp xưng hô; Hallo Frau Klein là lời chào lịch sự có thể dùng trong trao đổi với cô giáo.',
    'A dùng Ihrer/Sie với văn phòng; B dùng Bringt/euer/euch với nhóm. Chuyển đại từ theo người nhận là đúng. Hỏi duy nhất trường phòng chưa rõ, giữ thông tin giờ và sách đã thống nhất. Không ưu tiên email chỉ vì đó là email.',
    'Đã sửa bài mẫu trước khi áp dụng để không gán vị trí đèn là “ở nhà” khi chỉ biết “ở đây”. Phần B có ba câu, giải thích việc nhắc danh từ; không thêm luật cấm đại từ hoặc gán chắc sai ngữ pháp. Không bắt buộc người học dùng một liên từ cụ thể để được điểm.',
    'A dùng vermiete cho người cho thuê; B dùng möchte ... mieten cho mong muốn thuê. Khoảng thứ Sáu 14–16 giờ chỉ nằm ở phòng A. Hai lời hỏi giữ việc xem phòng và tình trạng B còn mở; không suy rằng người cho thuê một phòng không thể đồng thời đi thuê phòng khác.',
    'Trình tự zuerst/danach là phương án được đề xuất, không phải lịch hai bạn đã đồng ý. Câu Passt das für euch? xin ý kiến cả hai. Quy định điện thoại không được tự mở rộng sang mọi học thành tiếng. Phòng và phạm vi thư viện đều còn chờ kiểm tra.',
    'A giữ trạng thái đã chuẩn bị/chưa gửi, đọc trước rồi gửi, du và hạn thứ Tư 12 giờ. B có đúng ba ghi chú, mỗi ghi chú chỉ ra thay đổi thực tế. Sie/Donnerstag được nhắc để giải thích lỗi bản cũ, không phải lỗi của tin mới. Không bắt người học nhớ một bài B5 ngoài màn hình vì đề đã cung cấp đủ dữ kiện.',
]

def main():
    bank_at_question_batch('b6-writing')
    log=json.loads((E/'b6-writing-question-additions.json').read_text(encoding='utf-8'))
    proof=json.loads((E/'b6-writing-question-additions-check.json').read_text(encoding='utf-8'))
    assert proof['passed'] and len(TRANSLATIONS)==len(REVIEW)==len(log['rows'])==10
    lines=['# Bậc 6 — Viết, đối chiếu và tự sửa','',
           'Thêm W11–W20 theo difficulty **1/4/5**. Giữ nguyên mọi trường và ID của **320 câu trước lô**; ngân hàng hiện **330 câu**, gồm **20 essay**, difficulty **89/173/68**. Số lượng mục tiêu đã đủ; toàn track chưa nghiệm thu.','',
           'Đây là bài tự biên soạn để luyện viết ứng dụng, không phải đề Goethe chính thức hoặc bài chứng nhận CEFR. B6 là bậc nội bộ của path. Hai sản phẩm A/B tính chung giới hạn từ. Số từ dưới đây dùng tách khoảng trắng, gồm chào/kết, nhãn và số; không tuyên bố đây là quy tắc đếm chính thức.','',
           '## Rubric chung và cách tự kiểm','',
           'Rubric trên 10: hoàn thành nhiệm vụ 3 điểm, liên kết 2, từ vựng/xưng hô 2, ngữ pháp 3. Mỗi đề phân bổ 3 điểm nhiệm vụ thành ba ý × 1 hoặc sáu ý × 0,5. Chấp nhận diễn đạt tương đương và nhiều bài đúng; không so khớp với bài mẫu duy nhất.','',
           'Không tự cho 0 chỉ vì hơi lệch độ dài; không bắt buộc một cấu trúc ngữ pháp để tạo độ khó. Mỗi lỗi xử lý ở tiêu chí liên quan. Khi trích rõ lỗi bản nháp trong phần tự giải thích, không coi đó là khẳng định sai trong sản phẩm mới. Checklist mỗi đề có 5–8 dòng.','',
           'Mạch thực hành tái dùng hồ sơ Reading B6 để chuyển từ đọc căn cứ sang hành động viết, rồi tái dùng dữ kiện tin nhờ đọc ở B5 trong W20 để biên tập và ghi nhật ký sửa. Các bài có mục tiêu khác nhau; việc tái dùng có chủ đích được ghi riêng dưới từng bài.','']
    for r,translation,review in zip(log['rows'],TRANSLATIONS,REVIEW):
        q=r['question'];words=len(r['practice_response'].split())
        lines+=['## W'+str(r['row'])+' · `'+r['id']+'`','',
                '**Difficulty:** '+str(q['difficulty'])+'; **bài mẫu:** '+str(words)+' từ / khoảng '+str(r['word_min'])+'–'+str(r['word_max'])+'.','',
                '**Đề bài hiện hành**','',q['stem'],'','**Bài mẫu để đối chiếu sau khi tự viết**','','```text',r['practice_response'],'```','',
                '**Dịch nghĩa**','',translation,'','**Điểm nhiệm vụ (tối đa 3)**','']
        lines+=['- '+p['label']+' — '+str(p['points']).replace('.',',')+' điểm.' for p in r['required_points']]
        lines+=['','**Tự kiểm**','']+['- [ ] '+p for p in r['self_check']]
        lines+=['','**Gợi ý nếu kẹt / giải thích sau bài**','',q['explanation'],'',
                '**Review dữ kiện và tiếng Đức:** '+review,'',
                '**Khác với bài đã có:** '+r['novelty'],'']
    lines+=['## Sửa bản nháp mới trước khi áp dụng','',
            'W14 thêm abwechselnd để làm rõ cách luyện hai ngôn ngữ; W18 thêm lời nhờ phản hồi; W20 đánh số ba ghi chú và làm rõ thứ tự đọc–gửi. Bài mẫu W14/W18/W20 ban đầu ngắn hơn khoảng từ đã đặt, đã sửa trước khi ghi lô. W17 giữ vị trí đèn đúng dữ kiện và lời tự giải thích đúng ba câu. Những chỉnh sửa này thuộc bản soạn mới, không thay ID hoặc nội dung câu gốc.','',
            '## Kiểm chứng và giới hạn','',
            '- Chuỗi receipt so từng trường của 320 câu trước lô: 0 thay đổi; 330 ID duy nhất. Factory B5 sau khi tách hàm dùng chung vẫn tạo đúng cả bảy câu B5 đã ghi trước đó.','',
            '- Worker core hiện hành chạy 660 lượt chấm chính và 5 biến thể text bổ sung. 20 essay gọi stub nhận rubric và trả điểm fixture; 0 API ngoài/ghi DB. Không dùng điểm 8/10 fixture để khẳng định chất lượng bài mẫu hoặc chất lượng chấm AI.','',
            '- 10 bài mới được nhập/chấm bằng React qua 30 lượt desktop/mobile/dark; không lỗi JavaScript/tràn ngang. Đã xem ảnh mobile W16 và W20. Bằng chứng của 320 câu không đổi có 960 lượt; ghép nguồn khớp thành 990 lượt cho 330 câu. Đây không phải một lần chạy liên tục 330 câu. UI/dependencies giữ baseline `b74da4c`.','',
            '- Không sửa bài giảng hoặc sơ đồ trong lô: kiểm hash hiện hành đạt 14 learn/234 trạng thái và 41 library/123 trạng thái. Path giữ 38 lesson/950 phút học; B6 100 phút học + 6 giờ thực hành dự kiến, toàn track 49 giờ thực hành. Không cộng thêm giờ vì đang lấp bài thực hành đã dự toán.','',
            '- `npm run validate` và `npm run content:check`: exit 0. Không seed/deploy trong lô review này.','',
            'Bằng chứng: `practice/runtime-evidence/b6-writing-question-additions.json`, `b6-writing-question-additions-check.json`, `b6-writing-bank-worker-grading-check.json`, `b6-writing-bank-target-render-check.json`, `b6-writing-bank-stage-map.json`, `b6-writing-validate.log`, `b6-writing-content-check.log`.','',
            '## Chưa nghiệm thu','',
            'Các chỉ tiêu số lượng ngân hàng đã đủ; 10 stem gốc và front Grad còn chờ duyệt, trong đó ba nhóm trùng ý gốc chưa xử lý. 10 câu dự phòng là phương án nếu các stem đó chưa được giải quyết, không được cộng vào số câu hiện có. Chưa có lọc domain theo bậc trong app. Difficulty chưa hiệu chỉnh bằng dữ liệu người học; chưa đo năng lực thực tế hoặc chất lượng chấm AI thật. Toàn track và goal nhiều track vẫn chưa hoàn tất.','']
    output='\n'.join(lines)
    assert all(r['id'] in output for r in log['rows'])
    (R/'b6-writing-question-additions.md').write_text(output,encoding='utf-8')
    print('Published ten bilingual task/rubric/self-check reviews;literal IDs retained.')

if __name__=='__main__':main()
