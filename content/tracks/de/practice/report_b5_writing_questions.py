"""Publish writing purposes,rubric criteria and the limits of fixture-based validation."""
from pathlib import Path
import json
from bank_batches import applied_batches,current_question_count,added_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))

def main():
    c=read('b5-writing-question-additions-check.json');d=read('b5-writing-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    lines=['# Bậc 5: bảy nhiệm vụ viết tự do','',
        'Báo cáo lịch sử pha258; xem [reading bậc5](b5-reading-question-additions.md) cho lô sau. Số liệu dưới đây thuộc nguồn và bằng chứng pha258.','',
        'Pha251→258: thêm bảy essay,phân bố2 dễ/3 trung bình/2 khó. Giữ nguyên mọi trường và251 ID trước lô,gồm ba đề essay và rubric cũ. Phân bố toàn ngân hàng85/139/34. Không thay essay bằng single-choice,không thêm domain/thẻ/library/learn. Bậc5 và điểm10 là quy ước nội bộ,không phải kết quả thi hoặc rubric Goethe chính thức.','',
        '## Mục tiêu riêng từng đề','',
        '| Câu | ID mới | Khó | Mục tiêu | Khoảng từ | Bài ôn | Khác nhiệm vụ gần nhất |',
        '|---|---|---:|---|---:|---|---|']
    for row in d['rows']:
        q=row['question'];lines.append(f"| W{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {row['word_min']}–{row['word_max']} | `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines+=['','## Rubric và checklist cụ thể','',
        'Mỗi đề giữ bốn chiều chấm: hoàn thành nhiệm vụ3,mạch lạc2,từ vựng/register2,ngữ pháp3,tổng10. Nội dung chia theo các mục dưới đây; các phần còn lại có mô tả mức điểm trong answer của từng câu. Chấp nhận diễn đạt tương đương/câu đơn rõ nghĩa,không bắt chép mảnh gợi ý. Độ dài là mục tiêu luyện; không tự cho0 hoặc phạt lặp chỉ vì lệch nhẹ.','']
    for row in d['rows']:
        lines += [f"### W{row['row']}",'',row['question']['stem'],'','Các mục nội dung,tổng3 điểm:','']
        lines += [f"- {p['points']:g} điểm: {p['label']}" for p in row['required_points']]
        lines += ['','Checklist tự sửa:','']+[f'- {s}' for s in row['self_check']]+['']
    lines+=['## Review ngữ cảnh và kiến thức vào','',
        '- W4 xác nhận việc nhận sách và lịch trả đã có,không bắt biến thành một lời đề nghị mới. W5 giữ nơi học/nhu cầu sách là hai thông tin cần hỏi,không tự cho đáp án.',
        '- W6 hỏi thông tin khóa học chưa có,sử dụng Sie với đơn vị tổ chức. W7 đối chiếu giờ đề nghị với giờ trả lời sai: có thể nhắc11giờ như dữ kiện đang cần sửa;14giờ vẫn cần được xác nhận lại. Không phạt chỉ vì bài xuất hiện một con số cũ trong lời giải thích đúng.',
        '- W8 tách đã chuẩn bị bản văn với chưa gửi cho cô giáo; Jonas được nhờ đọc trước và có hạn phản hồi. Ngôi du đã được đề chốt; không đoán mọi đồng nghiệp đều bắt buộc dùng Sie.',
        '- W9 đã có thông báo cập nhật từ ban tổ chức,phải dùng thứ Sáu/15giờ/phòng3. Khác W7 đang cần sửa phản hồi lệch giờ; không gọi mọi lịch cập nhật là chưa có xác nhận. Có thể nêu lịch cũ nếu đánh dấu rõ đã thay.',
        '- W10 mô tả hai nơi nghi để quên và trạng thái chưa ai báo tìm thấy; giờ lấy là câu hỏi. Khác mẫu thư quên đồ ở một nơi xác định trong library,đề không cho người viết tự chọn một nơi như sự thật đã biết.',
        '- Nguồn chính là bài library viết A2; bài learn viết có lời chào Herr/Frau,lời nhờ,du/Sie và bước tự sửa. Dạng vorbereitet/geschickt và quá khứ đã học ở bậc trước. Mảnh gợi ý có dịch Việt trong explanation,không cung cấp một bài hoàn chỉnh duy nhất để ép người học khớp.',
        '- Các tên,ngày/giờ và tình huống là giả định; không gửi thư/tin thật,không thêm URL ngoài. Difficulty là review độ phức tạp nhiệm vụ,không được hiệu chỉnh bằng dữ liệu người học.','',
        '## Kiểm chứng và phạm vi chưa chứng minh','',
        '- Script so sánh đủ251 câu trước lô ở mọi trường và ID; không đổi stem/rubric ba essay cũ. Bảy ID thêm không giao ID cũ;258 stem duy nhất sau chuẩn hóa. Ba nhóm trùng ý cũ vẫn chờ quyết định,không được gọi là đã xử lý.',
        '- Các câu mới dùng đúng schema essay có answer là chuỗi rubric,không có options hoặc field lạ. Mỗi rubric đủ10 điểm,phần nội dung cộng3; checklist5–8 mục. Mẫu nhập kiểm giao diện có số từ26/26/40/45/41/57/66 theo tách khoảng trắng,kể cả lời chào/kết/tên. Đây là cách đếm cho fixture,không khẳng định quy tắc đếm của một kỳ thi.',
        '- Bộ kiểm chứng trước đây cố định ba essay; đã mở rộng để kiểm riêng schema essay và lấy mẫu nhập rõ theo ID. Trước bổ sung đã kiểm lại ngân hàng251 câu với ba essay. Sau bổ sung,worker-core thực hiện516 lượt chính,trong đó10 bài đủ dài chuyển đúng stem/rubric/response tới gradeEssay và10 bản quá ngắn bị chặn. Năm biến thể text cũ vẫn được kiểm.',
        '- gradeEssay dùng stub cố định8/10 để kiểm việc chuyển dữ liệu và chuẩn hóa điểm0.8. Điểm đó không đánh giá chất lượng các mẫu nhập; không có thử nghiệm AI chấm đúng/sai nội dung,không có lời hứa điểm người học. Các checklist nội dung của mẫu nhập là review thủ công,không phải bộ chấm ngôn ngữ tự động.',
        '- ExamScreen thật với HTTP fixture:258 câu ×3 chế độ=774 lượt,21 lượt cho bảy essay mới,đều nhập textarea và nhận phản hồi. Không tràn ngang/lỗi JavaScript; đã xem mobileW10. Không kiểm tích hợp Worker/D1/provider sống.',
        '- Nguồn pha258 và ảnh được giữ riêng cùng các pha cũ. Các checker lịch sử đọc snapshot đúng pha sau khi kiểm toàn chuỗi nguồn hiện tại. Chỉ sửa helper trong practice; không sửa code app,schema ứng dụng hoặc gọi AI/D1.',
        '- npm run validate và npm run content:check đều exit0. Không seed/deploy.','',
        'Writing bậc5 đạt **mục tiêu số lượng10 đề theo2/6/2**,không có đề writing treo. Nhưng reading bậc5 còn32 (0/18/14),nên **chưa hoàn tất bậc5 hoặc toàn track**. Toàn track còn72 theo kịch bản cộng thêm,cộng10 dự phòng nếu các stem chưa xử lý; các mục còn thiếu chưa được tạo.','',
        'Mười stem và front Grad vẫn chờ duyệt. App chưa tự lọc theo bậc; phiếu checkpoint cố định trong guide vẫn là mốc đang dùng. Đạt số lượng không chứng minh người học đã đạt bậc,đặc biệt không thay đánh giá chất lượng bài viết thật.','',
        'Bằng chứng: [receipt vàID mới](practice/runtime-evidence/b5-writing-question-additions.json), [so sánh/rubric/fixture](practice/runtime-evidence/b5-writing-question-additions-check.json), [worker-core](practice/runtime-evidence/b5-writing-bank-worker-grading-check.json), [render](practice/runtime-evidence/b5-writing-bank-render-check.json), [npm](practice/runtime-evidence/b5-writing-npm-checks.json), [ánh xạ](bank-stage-review.md).','']
    (R/'b5-writing-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    if current_question_count()!=258:
        print('Published historical phase258 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json','question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json','bank_difficulty_review':'bank-difficulty-check.json','bank_chain':'bank-chain-check.json','bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b5-writing-npm-checks.json'}
    for b in applied_batches():bindings[b['slug'].replace('-','_')+'_question_additions']=b['slug']+'-question-additions-check.json'
    for key,name in bindings.items():v[key]=read(name)
    v['inventory']['questions']=258;v['status']='b5-writing-inventory-met-reading-and-later-stages-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=258,original_rows=125,new_rows=added_question_count(),unique_ids=258,difficulty=[85,139,34],not_held_hard=33,reading_contexts=19,essay_tasks=10,essay_model_quality_tested=False,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['B5 reading gaps32(0/18/14);review original38 prompts and prerequisite scope before adding distinct tasks.','B5 writing inventory10(2/6/2);rubrics and UI verified,real AI/human learner scoring not tested.','Await ten old stems and Grad front decisions;remaining track projection72 plus10 reserves;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Published7 writing tasks,weighted criteria and current258-question summary;AI quality not tested.')
if __name__=='__main__':main()
