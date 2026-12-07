"""Publish the verified vocabulary batch without modifying learning sources."""
from pathlib import Path
import json

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'

def read(name):
    return json.loads((E / name).read_text(encoding='utf-8-sig'))

def main():
    d = read('b3-vocab-a-question-additions.json')
    c = read('b3-vocab-a-question-additions-check.json')
    assert c['passed'] and c['old_rows_changed'] == c['old_ids_changed'] == 0
    clean = lambda s: str(s).replace('|', '/').replace('\n', ' ')
    lines = [
        '# Bậc 3 vocabulary, lô A: 24 tác vụ', '',
        'Báo cáo lịch sử pha199; lô tiếp theo xem [vocabulary lô B](b3-vocab-b-question-additions.md). Các số liệu bên dưới thuộc nguồn và bằng chứng pha này.', '',
        'Pha 175→199 câu: thêm 17 trung bình và 7 khó, giữ nguyên mọi trường và ID của 175 câu trước lô. Tổng phân bố hiện tại 79/105/15. Không thêm domain, thẻ, library hoặc learn; đây là chặng nội bộ, không phải chứng nhận CEFR.', '',
        '## Từng câu và căn cứ bổ sung', '',
        '| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác tác vụ gần nhất |',
        '|---|---|---:|---|---|---|---|',
    ]
    for row in d['rows']:
        q = row['question']
        lines.append(f"| V{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(row['target'])} | {clean(q['options'][q['answer']])} | [{row['source']}]({row['source']}) / `{row['remediation_lesson']}` | {clean(row['novelty'])} |")
    lines += [
        '', '## Đối chiếu thực hành', '',
        'Mô hình kiểm đọc trực tiếp dữ kiện của stem: tiền nhà+nước+sưởi = 575 euro, chưa biết tiền điện nên chưa suy được tổng có nằm trong 600; khách sạn A=170, B=176 cho hai đêm và hai bữa sáng; hẹn 14:00 cho phép về 14:45, còn 14:30 về 15:15 vượt giờ; chỉ khung D đáp ứng đủ thời tiết và thời gian rảnh. Ngày 8/9→11/9 đọc theo ngày/tháng, có ba đêm. Tất cả giá, lịch, quy tắc là giả định của bài.', '',
        'Các nguồn tiên quyết được đối chiếu nội dung, gồm số nhiều Flaschen/Gläser, cách yêu cầu, nhãn giá phòng và các động từ di chuyển. Tác vụ khó phối hợp các kiến thức đã học; không yêu cầu tự học toàn bộ ngữ pháp bậc 4. Difficulty là nhận định biên soạn, chưa hiệu chỉnh bằng dữ liệu người học.', '',
        '## Kết quả và giới hạn', '',
        '- Script so sánh: 175 câu cũ giữ nguyên mọi trường và ID; 24 ID mới không giao với ID cũ; 199 stem duy nhất sau chuẩn hóa. Ba nhóm trùng ý cũ còn chờ thay stem, chưa nghiệm thu không trùng ý toàn track.',
        '- Actual worker grade/normalize: 398 lượt chính, 5 biến thể text; 3 essay dùng stub ghi nhận rubric, không gọi AI hoặc đánh giá chất lượng viết thật.',
        '- ExamScreen thật với phản hồi fixture: 199 câu × 3 chế độ = 597 lượt, trong đó 72 lượt cho lô mới; không tràn ngang/lỗi JavaScript. Đã xem ảnh mobile V74. Không kiểm tích hợp D1/provider sống.',
        '- Registry các lô và kiểm chuỗi nguồn bảo vệ snapshot từng pha 138/155/175/199. Bằng chứng lịch sử được giữ riêng; helper chỉ thuộc practice, không thay schema hoặc tính năng app.',
        '- npm run validate và npm run content:check đều exit 0. Không seed/deploy.', '',
        'Vocabulary bậc 3: trước lô 14/9/0, sau lô 14/26/7; loại ba stem treo còn 12/25/7. Kịch bản mục tiêu 14/42/14 còn thiếu 23 câu (0 dễ, 16 trung bình, 7 khó). Toàn track còn 131 câu theo kịch bản cộng thêm, cùng 10 dự phòng nếu stem chưa xử lý; chưa tạo các câu ấy và không coi tỷ lệ là lý do sinh filler.', '',
        '**Chưa hoàn tất bậc 3 hoặc toàn track.** Mười stem và front Grad đang chờ duyệt; app chưa tự lọc theo bậc, phiếu checkpoint cố định trong guide vẫn là mốc đang dùng.', '',
        'Bằng chứng: [receipt](practice/runtime-evidence/b3-vocab-a-question-additions.json), [so sánh và mô hình tham chiếu](practice/runtime-evidence/b3-vocab-a-question-additions-check.json), [grader](practice/runtime-evidence/b3-vocab-a-bank-worker-grading-check.json), [render](practice/runtime-evidence/b3-vocab-a-bank-render-check.json), [npm](practice/runtime-evidence/b3-vocab-a-npm-checks.json), [chuỗi ngân hàng](practice/runtime-evidence/bank-chain-check.json).', '',
    ]
    (R / 'b3-vocab-a-question-additions.md').write_text('\n'.join(lines), encoding='utf-8')
    from bank_batches import current_question_count
    if current_question_count() != 199:
        print('Published historical phase199 report; retained current validation summary.')
        return
    p = R / 'lecture-review-validation.json'
    v = json.loads(p.read_text(encoding='utf-8'))
    for key, name in {
        'foundation_review':'foundation-review-check.json',
        'protected_id_audit':'protected-id-check.json',
        'question_migration_check':'question-migration-check.json',
        'bank_review':'bank-review-check.json',
        'bank_difficulty_review':'bank-difficulty-check.json',
        'b1_question_additions':'b1-question-additions-check.json',
        'b2_question_additions':'b2-question-additions-check.json',
        'b3_core_question_additions':'b3-core-question-additions-check.json',
        'b3_vocab_a_question_additions':'b3-vocab-a-question-additions-check.json',
        'bank_chain':'bank-chain-check.json',
        'bank_stage_mapping':'bank-stage-map-check.json',
        'latest_npm':'b3-vocab-a-npm-checks.json',
    }.items():
        v[key] = read(name)
    v['inventory']['questions'] = 199
    v['status'] = 'b3-vocabulary-partially-added-23-projected-questions-and-later-stages-incomplete'
    v['question_bank_review_progress'] = {
        'manual_rows_reviewed':199, 'original_rows':125, 'new_rows':74,
        'unique_ids':199, 'difficulty':[79,105,15], 'not_held_hard':14,
        'empirical_difficulty_measured':False,
        'semantic_duplicate_groups_pending':3,
    }
    v['next_work'] = [
        'Review and add remaining B3 vocabulary tasks where justified: projection 16 medium/7 hard.',
        'Continue later-stage coverage and retain explicit limits of the inventory projection.',
        'Await explicit decisions for ten old stems and Grad front; do not seed/deploy.',
    ]
    v['full_track_review_complete'] = False
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('Published 24 task rows and current 199-question validation summary.')

if __name__ == '__main__':
    main()
