"""Publish the closed B3 vocabulary inventory and its remaining approval limits."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))

def main():
    c=read('b3-vocab-c-question-additions-check.json');d=read('b3-vocab-c-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    lines=['# Bậc 3 vocabulary, lô C: ba tác vụ theo phạm vi thông tin','',
        'Báo cáo lịch sử pha222; xem [bậc4 grammar](b4-grammar-question-additions.md) cho lô sau. Số liệu bên dưới thuộc nguồn và bằng chứng pha222.','',
        'Pha219→222: thêm ba tác vụ khó, giữ nguyên mọi trường và219 ID trước lô. Hiện toàn ngân hàng79/121/22; không thêm domain, thẻ, library hoặc learn. Bậc3 là chặng nội bộ, không phải nhãn CEFR.','',
        '## Từng câu và căn cứ bổ sung','',
        '| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác tác vụ gần nhất |',
        '|---|---|---:|---|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for row in d['rows']:
        q=row['question'];lines.append(f"| V{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {clean(q['options'][q['answer']])} | [{row['source']}]({row['source']}) / `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines+=['','## Đối chiếu tác vụ','',
        '-V99: ba mục trên phiếu được tách rõ. Chỉ mục đau đầu có seit gestern; mục lưng không ghi mốc bắt đầu. Möchte einen Termin vereinbaren là mong muốn sắp lịch, chưa có lời xác nhận. Đây là đọc lời khai giả bằng ngôn ngữ, không đưa chẩn đoán, điều trị hoặc khuyến cáo y tế.',
        '-V100: hai câu gern không xác định thứ tự giữa đọc và nghe nhạc. Có ít nhất hai thứ tự vẫn phù hợp: đọc trước nghe nhạc hoặc nghe nhạc trước đọc, cùng đặt đạp xe ở mức thích nhất. Hai mô hình này chứng minh chưa được tự chọn một thứ tự; không khẳng định mọi sở thích đều có thứ tự nghiêm ngặt hoặc không thể ngang nhau. Kann schwimmen giữ trường năng lực, không tạo một lời nhận tham gia.',
        '-V101: các ngày được tính gồm hai đầu. Lịch mẹ={1,…,7}, bố={8,…,14}; hợp của hai tập là14 ngày, nhưng giao rỗng. Lịch nghỉ học của con phủ cả hai khoảng không làm bố mẹ cùng nghỉ. Kết luận giới hạn ở những lịch nghỉ đã ghi, không suy rằng gia đình không thể đi cùng vào lúc khác.','',
        'Các mô hình kiểm đọc cấu trúc trường/dữ kiện từ stem, không tự đánh giá toàn bộ ngữ nghĩa tiếng Đức. Nguồn đã đối chiếu trực tiếp gồm phần mô tả cơ thể/lịch hẹn, gern–lieber–am liebsten và können, cùng thẻ Ferien/Urlaub ở các deck đã học trước mốc. Schulferien có chú giải ngay tại câu. Không thêm URL ngoài hoặc yêu cầu Perfekt/Nebensatz bậc4. Difficulty là nhận định biên soạn, chưa hiệu chỉnh bằng dữ liệu người học.','',
        '## Kết quả và điều kiện chưa đạt','',
        '-219/219 câu trước giữ nguyên nội dung và ID; ba ID mới không giao ID cũ.222 stem duy nhất sau chuẩn hóa; ba nhóm trùng ý cũ vẫn chờ thay stem, chưa nghiệm thu không trùng ý toàn track.',
        '-Actual worker grade/normalize:444 lượt chính và5 biến thể text;3 essay dùng stub ghi nhận rubric, không gọi AI hoặc chấm chất lượng bài viết thật.',
        '-ExamScreen thật với HTTP fixture:222 câu ×3 chế độ=666 lượt,9 lượt cho ba câu mới; không tràn ngang/lỗi JavaScript. Đã xem mobileV101. Không kiểm tích hợp Worker/D1/provider sống.',
        '-Giữ riêng bằng chứng và ảnh pha222 cùng các pha138/155/175/199/219; checker pha cũ xác minh toàn chuỗi nguồn trước khi đối chiếu snapshot.',
        '-npm run validate và npm run content:check đều exit0. Không seed/deploy.','',
        'Vocabulary bậc3 đạt **mục tiêu số lượng 70 câu,14/42/14**. Ba stem V13/V20/V38 vẫn treo, nên bộ không bị treo chỉ67 câu,12/41/14; nếu chưa được xử lý cần dự phòng2 dễ+1 trung bình. V28 treo thuộc bậc1, không đếm lại vào bậc3. Grammar/reading bậc3 mỗi domain10 theo2/6/2. Đạt số lượng không chứng minh người học đã đạt bậc, không loại bỏ các câu trùng đang chờ và không tạo bộ lọc tự động cho app.','',
        '**Chưa nghiệm thu toàn bậc3 hoặc toàn track.** Mười stem toàn track và front Grad vẫn chờ duyệt. Phiếu checkpoint cố định trong guide vẫn là mốc đang dùng; domain toàn kho chưa tự lọc theo bậc.','',
        'Bước tiếp: bậc4 còn29 câu theo kịch bản: grammar10 (0/4/6), vocabulary9 (2/5/2), reading10 (2/6/2). Toàn track còn108 theo kịch bản cộng thêm, cùng10 dự phòng nếu stem chưa được xử lý; chưa sinh các câu này. Các con số là dự toán độ phủ, không thay điều kiện nội dung khác biệt và kiến thức đã học.','',
        'Bằng chứng: [receipt](practice/runtime-evidence/b3-vocab-c-question-additions.json), [so sánh/mô hình](practice/runtime-evidence/b3-vocab-c-question-additions-check.json), [grader](practice/runtime-evidence/b3-vocab-c-bank-worker-grading-check.json), [render](practice/runtime-evidence/b3-vocab-c-bank-render-check.json), [npm](practice/runtime-evidence/b3-vocab-c-npm-checks.json), [ánh xạ hiện tại](bank-stage-review.md).','']
    lines=[('- '+line[1:] if line.startswith('-') else line) for line in lines]
    (R/'b3-vocab-c-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    from bank_batches import current_question_count
    if current_question_count()!=222:
        print('Published historical phase222 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={
        'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json',
        'question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json',
        'bank_difficulty_review':'bank-difficulty-check.json','b1_question_additions':'b1-question-additions-check.json',
        'b2_question_additions':'b2-question-additions-check.json','b3_core_question_additions':'b3-core-question-additions-check.json',
        'b3_vocab_a_question_additions':'b3-vocab-a-question-additions-check.json','b3_vocab_b_question_additions':'b3-vocab-b-question-additions-check.json',
        'b3_vocab_c_question_additions':'b3-vocab-c-question-additions-check.json','bank_chain':'bank-chain-check.json',
        'bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b3-vocab-c-npm-checks.json'}
    for key,name in bindings.items():v[key]=read(name)
    v['inventory']['questions']=222
    v['status']='b3-inventory-target-met-pending-stems-and-later-stages-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=222,original_rows=125,new_rows=97,unique_ids=222,difficulty=[79,121,22],not_held_hard=21,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['B4 projected gaps:grammar10(0/4/6),vocabulary9(2/5/2),reading10(2/6/2);review prerequisites and novelty before writing.','B3 vocabulary inventory70;only67 not held until V13/V20/V38 decisions;V28 belongs to B1;no automatic stage filtering.','Await ten old stems and Grad front decisions;remaining track projection108 plus10 reserves;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Published3 task rows and current222-question summary;B3 inventory reached,stage not accepted.')
if __name__=='__main__':main()
