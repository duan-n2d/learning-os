"""Publish batch B from verified receipts and current evidence."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))

def main():
    c=read('b3-vocab-b-question-additions-check.json');d=read('b3-vocab-b-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    lines=['# Bậc 3 vocabulary, lô B: 20 tác vụ','',
        'Báo cáo lịch sử pha219; lô tiếp theo xem [vocabulary lô C](b3-vocab-c-question-additions.md). Các số liệu dưới đây thuộc nguồn và bằng chứng pha này.','',
        'Pha199→219: thêm16 trung bình và4 khó, giữ nguyên mọi trường và199 ID trước lô. Hiện phân bố79/121/19; không thêm domain, thẻ, library hoặc learn. Bậc3 là chặng nội bộ, không phải nhãn CEFR.','',
        '## Từng câu và căn cứ bổ sung','',
        '| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác tác vụ gần nhất |',
        '|---|---|---:|---|---|---|---|']
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    for row in d['rows']:
        q=row['question']
        lines.append(f"| V{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {clean(q['options'][q['answer']])} | [{row['source']}]({row['source']}) / `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines+=['','## Đối chiếu thực hành','',
        '-V95: hóa đơn12,40 đúng phép tính cho hai súp và một nước nhưng sai lượng so với yêu cầu một súp/một nước. Sửa lượng cho tổng7,20; trả15 thì thừa7,80. Không xóa nước hoặc coi hóa đơn đã in là đúng nhu cầu.',
        '-V96: A không gồm điện, B chưa rõ thang máy, chỉC nêu đủ thang máy và điện đã trong giá. Đúng bước là xin lịch xem nhà; không tự tuyên bố đã ký thuê.',
        '-V97: lời xác nhận có thật trong phản hồi giả nhưng xác nhận phòng đôi/hai người, lệch yêu cầu phòng đơn/một người; hai ngày vẫn đúng. Cần sửa hai trường rồi xác nhận lại, không xóa cả trạng thái xác nhận hoặc sửa ngày đang đúng.',
        '-V98: cập nhật gắn với Ankunft của A,11:00+12 phút=11:12. Abfahrt của B vẫn11:05, chênh7 phút; không tự chuyển cập nhật sang tàu khác hoặc cột khởi hành.','',
        'Mô hình kiểm đọc dữ kiện trực tiếp từ stem. Chúng kiểm phép tính/trường và sự nhất quán của lời giải, không thay review nghĩa tiếng Đức. Mọi giá, lịch và quy tắc là dữ kiện giả. Không thêm URL ngoài; không cần Perfekt hoặc mệnh đề phụ bậc4. Các từ đi kèm được đối chiếu với bài nguồn; vorhanden có chú giải ngay trong câu.','',
        '16 tác vụ trung bình bổ sung các mục tiêu riêng: phân loại nghề/đơn vị/nơi làm; vai Kollegin; sắp lịch; nhắc lại; trình đặt chỗ; mức thích nhất; cụm hoạt động; đi bơi khác năng lực; regnet; bewölkt; đa nghĩa schwer; sạch/bẩn; đông/vắng; quá mức; xem nhà; hỏi tiện ích. Difficulty là nhận định biên soạn, chưa đo bằng dữ liệu người học.','',
        '## Kiểm chứng và phần chưa xong','',
        '-199/199 câu cũ giữ nguyên mọi trường và ID;20 ID mới không giao ID cũ.219 stem duy nhất sau chuẩn hóa. Review khác biệt từng tác vụ ở bảng trên không chứng minh không trùng ý toàn track; ba nhóm cũ vẫn chờ thay stem.',
        '-Actual worker grade/normalize:438 lượt chính và5 biến thể text;3 essay dùng stub ghi nhận rubric, không gọi AI hoặc đánh giá chất lượng viết thật.',
        '-ExamScreen thật với HTTP fixture:219 câu ×3 chế độ=657 lượt,60 lượt cho20 câu mới; không tràn ngang/lỗi JavaScript. Đã xem ảnh mobileV97; ảnh mới giữ riêng trong b3-vocab-b-bank-render. Không kiểm tích hợp Worker/D1/provider sống.',
        '-Giữ bằng chứng lịch sử pha138/155/175/199; checker của pha cũ xác minh toàn chuỗi nguồn mới trước khi đọc snapshot. Không thay code app/schema; helper registry và mô hình nằm trong practice.',
        '-npm run validate và npm run content:check đều exit0. Không seed/deploy.','',
        'Vocabulary bậc3 tăng14/26/7→14/42/11; bỏ ba stem treo còn12/41/11. Kịch bản đích14/42/14 còn3 câu khó; chưa tạo nếu chưa có tác vụ đủ khác biệt và phù hợp kiến thức đã học. Toàn track còn111 theo kịch bản cộng thêm, cùng10 dự phòng nếu các stem chưa được xử lý. Đây là dự toán bao phủ, không phải giấy phép thêm filler.','',
        '**Chưa hoàn tất bậc3 hoặc toàn track.** Mười stem và front Grad đang chờ duyệt. App chưa tự lọc theo bậc; phiếu checkpoint cố định trong guide vẫn là mốc đang dùng.','',
        'Bằng chứng: [receipt](practice/runtime-evidence/b3-vocab-b-question-additions.json), [so sánh/mô hình tham chiếu](practice/runtime-evidence/b3-vocab-b-question-additions-check.json), [grader](practice/runtime-evidence/b3-vocab-b-bank-worker-grading-check.json), [render](practice/runtime-evidence/b3-vocab-b-bank-render-check.json), [npm](practice/runtime-evidence/b3-vocab-b-npm-checks.json), [ánh xạ](bank-stage-review.md).','']
    (R/'b3-vocab-b-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    from bank_batches import current_question_count
    if current_question_count()!=219:
        print('Published historical phase219 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={
        'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json',
        'question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json',
        'bank_difficulty_review':'bank-difficulty-check.json','b1_question_additions':'b1-question-additions-check.json',
        'b2_question_additions':'b2-question-additions-check.json','b3_core_question_additions':'b3-core-question-additions-check.json',
        'b3_vocab_a_question_additions':'b3-vocab-a-question-additions-check.json','b3_vocab_b_question_additions':'b3-vocab-b-question-additions-check.json',
        'bank_chain':'bank-chain-check.json','bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b3-vocab-b-npm-checks.json'}
    for key,name in bindings.items():v[key]=read(name)
    v['inventory']['questions']=219
    v['status']='b3-vocabulary-three-hard-tasks-and-later-stages-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=219,original_rows=125,new_rows=94,unique_ids=219,difficulty=[79,121,19],not_held_hard=18,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['Review remaining B3 vocabulary hard tasks: projection3;do not add filler.','Continue later-stage coverage;projection111 plus10 pending-item reserves.','Await ten old stems and Grad front decisions;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Published20 task rows and current219-question summary.')
if __name__=='__main__':main()
