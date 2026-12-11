"""Publish B4 grammar decisions and distinguish inventory from stage acceptance."""
from pathlib import Path
import json
from bank_batches import applied_batches,current_question_count,added_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))

def main():
    c=read('b4-grammar-question-additions-check.json');d=read('b4-grammar-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    lines=['# Bậc 4: bổ sung mười tác vụ grammar','',
        'Báo cáo lịch sử pha232; xem [vocabulary/reading bậc4](b4-context-question-additions.md) cho lô tiếp theo. Số liệu bên dưới thuộc nguồn và bằng chứng pha232.','',
        'Pha222→232: thêm4 trung bình và6 khó, giữ nguyên mọi trường và222 ID trước lô. Phân bố toàn ngân hàng79/125/28. Không thêm domain,thẻ,library hoặc learn. Bậc4 là chặng nội bộ; độ khó tác vụ không tương đương chứng nhận CEFR.','',
        '## Từng câu và nguồn kiến thức','',
        '| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác câu gần nhất |',
        '|---|---|---:|---|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for row in d['rows']:
        q=row['question'];lines.append(f"| G{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {clean(q['options'][q['answer']])} | [{row['source']}]({row['source']}) / `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines+=['','## Review ngữ pháp và giới hạn đề','',
        '-G71: telefoniert không có ge- ở nhóm-ieren; G72 yêu cầu rõ câu hỏi với trợ động từ đứng đầu. Lựa chọn Du hast...? có thể được hỏi bằng ngữ điệu trong hội thoại, nhưng không thực hiện phép đổi khung đang yêu cầu; lời giải không cấm cách dùng ấy nói chung.',
        '-G73: in einer kleinen Stadt là Dativ giống cái với ein-Wort; G74 phân biệt dass liên từ và das đại từ, không chỉ kiểm phát âm hoặc đổi một từ trong bài ob cũ.',
        '-G75: ich bin nach Bonn gefahren khác ich habe den Bus gefahren. Câu ghi rõ den Bus là tân ngữ, để không dùng mẹo mọi động từ chuyển động đều có sein.',
        '-G76: eingekauft,ausprobiert,bezahlt phối hợp ba cơ chế. Ausprobieren có tiền tố tách nhưng gốc-ieren không nhận ge-; không xem việc tách được tiền tố là đủ để sinh phân từ.',
        '-G77: mệnh đề weil đầu câu làm bleibt đứng ngay sau dấu phẩy; deshalb ở ô1 cũng cần bleibt ở ô2. Phải giữ việc tàu hủy là nguyên nhân, không chỉ tìm một cặp đúng hình thức mà đảo chiều sự việc.',
        '-G78: câu hỏi Wann giữ wann, câu hỏi có/không dùng ob; abfährt nối lại tiền tố trong mệnh đề phụ. Không biến mọi câu hỏi gián tiếp thành ob hoặc giữ khung hỏi trực tiếp.',
        '-G79: gute Bücher ở Nominativ không mạo từ,mit den guten Büchern ở Dativ có mạo từ. Kiến thức thêm-n của danh từ được học trước ở bài cách, không suy từ riêng bảng tính từ.',
        '-G80: đề yêu cầu Präteritum cho müssen/haben và Perfekt cho aufstehen. Musste/bin/hatte giữ cả nghĩa phải và hệ thì. Không lấy từ Gestern làm lý do cấm mọi cách kể quá khứ hợp lệ khác.','',
        'Đã đối chiếu các mẫu trên với bài nguồn và phần luyện cách/động từ tách ở bậc trước. Đây là review biên soạn và danh sách đáp án thủ công; kiểm script không phải một bộ phân tích tiếng Đức độc lập. Difficulty chưa được hiệu chỉnh bằng dữ liệu người học. Không thêm URL ngoài.','',
        '## Kiểm chứng nguồn cuối','',
        '-Script so sánh toàn bộ trường:222 câu trước giữ nguyên và222 ID giữ nguyên;10 ID mới không giao ID cũ.232 stem duy nhất sau chuẩn hóa. Ba nhóm trùng ý cũ còn chờ quyết định, chưa nghiệm thu không trùng ý toàn track.',
        '-Trước khi đóng bằng chứng đã sửa khoảng trắng ở giải thích G74. Receipt ghi trước/sau riêng trường explanation của câu mới; không đổi stem hoặc bất kỳ ID nào. Grader và render được chạy lại sau sửa; không dùng hash của phiên bản trước.',
        '-Actual worker grade/normalize:464 lượt chính và5 biến thể text.3 essay dùng stub ghi nhận rubric,không gọi AI hoặc đánh giá bài viết thật.',
        '-ExamScreen thật với HTTP fixture:232 câu ×3 chế độ=696 lượt,30 lượt cho10 câu mới; không tràn ngang/lỗi JavaScript. Đã xem mobileG74 sau sửa khoảng trắng. Không kiểm tích hợp Worker/D1/provider sống. Ảnh giữ riêng trong b4-grammar-bank-render.',
        '-Bằng chứng pha232 được giữ riêng cùng pha138/155/175/199/219/222. Checker lịch sử kiểm toàn chuỗi nguồn hiện tại rồi đọc snapshot đúng pha.',
        '-npm run validate và npm run content:check cùng exit0 trên nguồn cuối. Không seed/deploy.','',
        'Grammar bậc4 đạt **mục tiêu số lượng30 câu,6/18/6**. G25/G36 vẫn treo, bộ không bị treo chỉ28 theo5/17/6; nếu chưa xử lý cần dự phòng1 dễ+1 trung bình. Đạt số lượng không tự nghiệm thu mốc bậc hoặc chất lượng người học.','',
        '**Bậc4 chưa xong:** vocabulary còn9 (2/5/2),reading còn10 (2/6/2). Toàn track còn98 theo kịch bản cộng thêm,cộng10 dự phòng nếu10 stem chưa xử lý. Những phần thiếu chưa được sinh; không dùng tỷ lệ để biện minh cho filler. Front Grad vẫn chờ duyệt. App chưa tự lọc theo bậc; phiếu checkpoint cố định trong guide vẫn là mốc đang dùng.','',
        'Bằng chứng: [receipt vàID](practice/runtime-evidence/b4-grammar-question-additions.json), [so sánh](practice/runtime-evidence/b4-grammar-question-additions-check.json), [grader](practice/runtime-evidence/b4-grammar-bank-worker-grading-check.json), [render](practice/runtime-evidence/b4-grammar-bank-render-check.json), [npm](practice/runtime-evidence/b4-grammar-npm-checks.json), [ánh xạ](bank-stage-review.md).','']
    lines=[('- '+line[1:] if line.startswith('-') else line) for line in lines]
    (R/'b4-grammar-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    if current_question_count()!=232:
        print('Published historical phase232 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json','question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json','bank_difficulty_review':'bank-difficulty-check.json','bank_chain':'bank-chain-check.json','bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b4-grammar-npm-checks.json'}
    for b in applied_batches():bindings[b['slug'].replace('-','_')+'_question_additions']=b['slug']+'-question-additions-check.json'
    for key,name in bindings.items():v[key]=read(name)
    v['inventory']['questions']=232;v['status']='b4-grammar-inventory-target-met-vocabulary-reading-and-later-stages-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=232,original_rows=125,new_rows=added_question_count(),unique_ids=232,difficulty=[79,125,28],not_held_hard=27,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['B4 vocabulary9(2/5/2) and reading10(2/6/2):review prerequisites and novelty before writing.','B4 grammar inventory30;only28 not held until G25/G36 decisions;no automatic stage filtering.','Await ten old stems and Grad front decisions;remaining track projection98 plus10 reserves;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Published10 task rows and current232-question summary;B4 not complete.')
if __name__=='__main__':main()
