"""Publish each new task and bilingual passage once, with evidence limits."""
from pathlib import Path
import json
from bank_batches import applied_batches,current_question_count,added_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
TRANSLATIONS={
'D':'Thứ Bảy, Emil và Nora đã đi Bonn. Emil đã mua vé. Nora đã mang theo hai chai nước. Trong bảo tàng, họ không chụp ảnh vì ở đó việc này không được phép. Sau đó Nora đã chụp một bức ảnh ở phía trước bảo tàng. Emil nói: “Tôi đã thích chuyến đi chơi.”',
'E':'Tôi tìm một phòng yên tĩnh để học. Hôm qua tôi đã xem ba phòng. A lớn nhưng nhạc từ quán cà phê to quá. B nhỏ hơn A và yên tĩnh, giá450 euro mỗi tháng. C có kích thước bằng B và giá420 euro nhưng không yên tĩnh. Tôi có tối đa460 euro mỗi tháng và cần sự yên tĩnh. Nếu B còn trống, tôi muốn lấy phòng đó. Nhưng tôi chưa biết nó còn trống không. Tôi vẫn chưa nói đồng ý.',
'F':'Chào Ben, hôm qua tôi đã viết email cho bạn nhưng chưa nhận được câu trả lời. Tôi muốn biết bạn có thể đến thứ Sáu không. Nếu có thời gian, bạn mang theo sách tiếng Đức của mình nhé. Tôi chưa biết Lea đến khi nào. Cô ấy chỉ nói rằng thứ Sáu phải làm việc đến17giờ. Bạn trả lời tôi chậm nhất18giờ thứ Năm nhé. Thân mến, Tom.',
}

def main():
    c=read('b4-context-question-additions-check.json');d=read('b4-context-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    lines=['# Bậc 4: chín vocabulary và mười reading theo ngữ cảnh','',
        'Báo cáo lịch sử pha251; xem [writing bậc5](b5-writing-question-additions.md) cho lô sau. Số liệu dưới đây thuộc nguồn và bằng chứng pha251.','',
        'Pha232→251: thêm4 dễ,11 trung bình,4 khó; giữ nguyên mọi trường và232 ID trước lô. Vocabulary thêm2/5/2,reading thêm2/6/2. Phân bố toàn ngân hàng83/136/32. Không thêm domain,thẻ,library hoặc learn. Bậc4 là chặng nội bộ,không phải kết quả thi CEFR.','',
        '## Ba văn bản nguyên gốc và bản dịch đối chiếu','',
        'Ba hồ sơ dưới đây độc lập,không chuyển dữ kiện giữa chúng hoặc dùng giá/lịch giả để đặt dịch vụ thật. Một đoạn được dùng cho nhiều câu với mục tiêu khác nhau; chỉ tính ba văn bản mới,không gọi mười câu hỏi là mười văn bản. Bản dịch đặt ở báo cáo để review; đề đọc trong app vẫn dùng tiếng Đức kèm chú giải từ đã nêu.','']
    for group,body in d['new_passages'].items():
        lines += [f'### Đoạn {group}','',f'> {body}','',TRANSLATIONS[group],'']
    lines+=['## Từng câu,ID mới và điều kiện học trước','',
        '| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác tác vụ gần nhất |',
        '|---|---|---:|---|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for row in d['rows']:
        q=row['question'];label=('V' if row['domain']=='vocabulary' else 'R')+str(row['row'])
        lines.append(f"| {label} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {clean(q['options'][q['answer']])} | [{row['source']}]({row['source']}) / `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines+=['','## Review ngôn ngữ và tác vụ','',
        '- V102–V108 luyện nghĩa khi gặp phân từ hoặc mốc kể quá khứ: angerufen,vorgestern,anprobiert/ausprobiert,vorbereitet,noch nicht verstanden,geblieben,verloren/gefunden. Khác bài tạo dạng: người học phải giữ đúng hành động/người/đối tượng và không thêm kết quả chưa nêu.',
        '- V109 ghi rõ trường khả năng/cơ hội chưa báo việc đã thực hiện; không lấy bài này làm quy tắc mọi konnte đều không thực hiện được hành động. Wissen/wusste có mẫu ở guide Präteritum và deck động từ,ngoài bảng modal. V110 giữ bốn trường thử/mua của hai áo thay vì mở rộng một phủ định cho mọi hành động.',
        '- Đoạn D dùng Perfekt và một nguyên nhân với weil; vor dem Museum là vị trí,später là trình tự. Lời đánh giá được trích trực tiếp với Mir để xác định người nói Emil,không gán ý kiến đó cho Nora. Câu hỏi lần lượt kiểm chủ thể,lý do,loại mốc và giới hạn người có lời đánh giá.',
        '- Đoạn E dùng so bằng/so hơn và điều kiện wenn: C bằng B,B nhỏ hơn A. B giá450≤460 và yên tĩnh; việc còn trống vẫn chưa biết,người viết chưa đồng ý. Không biến so sánh phù hợp thành xác nhận nhận thuê. Chú giải cung cấp Ruhe,höchstens,zum Lernen ngay trong đề.',
        '- Đoạn F dùng ob/wann/dass và các vai trong thư. Du/dein thuộc người nhận Ben. Mốc17giờ thứ Sáu kết thúc công việc của Lea;18giờ thứ Năm là hạn Ben trả lời. Chưa có giờ Lea đến. Dùng siebzehn rõ24giờ,tránh để fünf tạo hai cách đọc5/17giờ.','',
        'Nguồn ngữ pháp bậc4 và từ/cách/đại từ bậc trước được đối chiếu trực tiếp. Không cần bài chiến lược đọc ở bậc5 để làm điều kiện ẩn. Các từ mới cần nhận diện trong đoạn có chú giải. Script chỉ kiểm dữ kiện/trường và phép tính theo mô hình giới hạn,không phải bộ phân tích tiếng Đức độc lập hoặc đo difficulty bằng người học.','',
        '## Kiểm chứng nguồn cuối','',
        '- So sánh script:232 câu trước giữ nguyên mọi trường/ID;19 ID mới không giao ID cũ.251 stem duy nhất sau chuẩn hóa. Ba nhóm trùng ý cũ vẫn chờ quyết định; chưa nghiệm thu không trùng ý toàn track.',
        '- Chín câu vocabulary và mười câu reading có đủ nguồn,bài ôn,mục tiêu,lý do khác câu gần nhất. D/E/F phân bổ4/3/3 câu. Catalog kiểm các văn bản thêm không lặp nguyên văn; tổng ngữ cảnh đọc19 gồm13 cũ và6 ở hai lô B3/B4. Đây không phải bằng chứng tự động về mọi trùng ý.',
        '- Mô hình kiểm mốc giả ngày10→vorgestern ngày8; Emil mua vé và có lời đánh giá; B450,C420,ngân sách460; các trường giờ làm/hạn trả lời/giờ đến chưa biết. Các mô hình không tự thẩm định mọi sắc thái hoặc tự chấm năng lực đọc của người học.',
        '- Actual worker grade/normalize:502 lượt chính và5 biến thể text;3 essay dùng stub ghi nhận rubric,không gọi AI hoặc đánh giá bài viết thật.',
        '- ExamScreen thật với HTTP fixture:251 câu ×3 chế độ=753 lượt,57 lượt cho19 câu mới; không tràn ngang/lỗi JavaScript. Đã xem mobileR55 chứa đoạn dài nhất. Không kiểm tích hợp Worker/D1/provider sống.',
        '- Bằng chứng và ảnh pha251 giữ riêng với các pha cũ. Checker lịch sử xác minh toàn chuỗi nguồn hiện tại rồi đọc đúng snapshot. Mapper chỉ đổi báo cáo phân bổ,không đổi nhãn câu để cân tỷ lệ.',
        '- npm run validate và npm run content:check cùng exit0. Không seed/deploy.','',
        'Bậc4 đạt **mục tiêu số lượng50 câu**: grammar30 theo6/18/6,vocabulary10 theo2/6/2,reading10 theo2/6/2. Nhưng G25/G36 vẫn treo: chỉ48 câu không bị treo,grammar còn5/17/6. Nếu chưa xử lý cần dự phòng1 dễ+1 trung bình. Đạt số lượng không tự nghiệm thu bậc hoặc chứng minh khả năng người học.','',
        '**Chưa nghiệm thu toàn track hoặc toàn bậc4.** Mười stem và front Grad vẫn chờ duyệt. App chưa tự lọc theo bậc; phiếu checkpoint cố định trong guide vẫn là mốc đang dùng. Toàn track còn79 câu theo kịch bản cộng thêm,cộng10 dự phòng nếu stem chưa xử lý; các câu còn thiếu chưa được tạo. Bậc5 còn32 reading (0/18/14) và7 writing (2/3/2); các bài writing cần nhiệm vụ viết/rubric phù hợp,không đổi thành câu chọn đáp án chỉ để dễ kiểm.','',
        'Bằng chứng: [receipt vàID](practice/runtime-evidence/b4-context-question-additions.json), [so sánh/mô hình](practice/runtime-evidence/b4-context-question-additions-check.json), [grader](practice/runtime-evidence/b4-context-bank-worker-grading-check.json), [render](practice/runtime-evidence/b4-context-bank-render-check.json), [npm](practice/runtime-evidence/b4-context-npm-checks.json), [catalog toàn ngân hàng](practice/runtime-evidence/bank-review-check.json), [ánh xạ](bank-stage-review.md).','']
    (R/'b4-context-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    if current_question_count()!=251:
        print('Published historical phase251 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json','question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json','bank_difficulty_review':'bank-difficulty-check.json','bank_chain':'bank-chain-check.json','bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b4-context-npm-checks.json'}
    for b in applied_batches():bindings[b['slug'].replace('-','_')+'_question_additions']=b['slug']+'-question-additions-check.json'
    for key,name in bindings.items():v[key]=read(name)
    v['inventory']['questions']=251;v['status']='b4-inventory-targets-met-pending-stems-and-later-stages-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=251,original_rows=125,new_rows=added_question_count(),unique_ids=251,difficulty=[83,136,32],not_held_hard=31,reading_contexts=19,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['B5 gaps:32 reading(0/18/14),7 writing(2/3/2);writing needs suitable writing prompts/rubrics rather than single-choice substitutes.','B4 inventory50;only48 not held until G25/G36 decisions;no automatic stage filtering.','Await ten old stems and Grad front decisions;remaining track projection79 plus10 reserves;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Published19 task rows,3 bilingual passages and current251-question summary;track incomplete.')
if __name__=='__main__':main()
