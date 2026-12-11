"""Publish the reviewed translations and source-scoped decisions for the phase320 dossier."""
from pathlib import Path
import json,re
from add_b6_reading_questions import PACKETS,META,GLOSSES,TRANSLATIONS
from question_review_state import bank_at_question_batch

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def table(value):
    return str(value).replace('|','\\|').replace('\n',' ')


def main():
    bank_at_question_batch('b6-reading')
    log=json.loads((E/'b6-reading-question-additions.json').read_text(encoding='utf-8'))
    proof=json.loads((E/'b6-reading-question-additions-check.json').read_text(encoding='utf-8'))
    assert proof['passed']
    lines=['# Bậc 6 — Reading đối chiếu nguồn','',
           'Thêm R91–R100 theo dễ/trung bình/khó **1/4/5**, giữ nguyên mọi trường và ID của310câu trước lô. '
           'Ngân hàng hiện **320câu**, phân bố **88/169/63**; domain reading100câu. '
           'Reading B6 có đủ10câu theo mục tiêu1/4/5, chưa phải nghiệm thu cả B6 hoặc toàn track.','',
           'Bộ mới có **5hồ sơ,10khối nguồn tiếng Đức,10câu hỏi**. Hai câu trong mỗi hồ sơ có mục tiêu riêng, '
           'không được gọi đây là10câu chuyện độc lập. Mọi tình huống/quy định ở đây là tự biên soạn; '
           'không dùng làm thông tin về một dịch vụ hoặc đề thi thật.','',
           '## Hồ sơ và bản dịch đối chiếu','',
           'Số từ dưới đây tính bằng tách khoảng trắng trên phần Đức, không gồm nhãn nguồn, '
           'chú giải, câu hỏi hoặc bản dịch. Không dùng số từ này để suy mức CEFR hoặc thời gian làm thực tế.','']
    for group,texts in PACKETS.items():
        assert len(texts)==len(TRANSLATIONS[group])==2
        lines+=['### Hồ sơ '+group,'',META[group],'']
        for (label,text),translation in zip(texts,TRANSLATIONS[group]):
            lines+=['**'+label+' — '+str(len(text.split()))+' từ**','', '> '+text,'','Dịch: '+translation,'']
        lines+=['Chú giải: '+GLOSSES[group],'']
    lines+=['## Ánh xạ từng câu','',
            '| Câu / ID | Khó | Nguồn được xét | Mục tiêu |',
            '|---|---:|---|---|']
    for row in log['rows']:
        q=row['question']
        lines.append('| R'+str(row['row'])+' · `'+row['id']+'` | '+str(q['difficulty'])+' | '+
                     ', '.join(row['assessed_source_ids'])+' | '+table(row['target'])+' |')
    lines+=['','## Đối chiếu đáp án, distractor và tính mới','']
    for row in log['rows']:
        q=row['question']
        lines+=['### R'+str(row['row']),'',
                '**Đáp án:** '+q['options'][q['answer']],'',
                q['explanation'],'',
                '**So với câu đã có:** '+row['novelty'],'']
    lines+=['## Kiến thức đầu vào và phạm vi nguồn','',
            'Các phương pháp đã có trước B6: đọc dữ kiện/giới hạn/phần chưa nêu ở '
            '`library/reading-evidence-and-short-texts.md`; quy chiếu danh từ/đại từ và nhắc lại danh từ '
            'khi chưa rõ ở `personal-pronouns.md` và `pronoun-order-and-reflexives.md`. '
            'Path đã liên kết các bài đó trước B6. Từ ít gặp và cụm nhận diện có chú giải ngay trong đề. '
            'Bộ P chỉ đọc nhóm người được nói tới, không yêu cầu lý thuyết thống kê hoặc công thức tỷ lệ.','',
            'Hồ sơ Q cố ý có hai số phòng mâu thuẫn mà chưa có nguồn ưu tiên. Câu hỏi có đáp án '
            'xác định về mức chắc chắn và bước hỏi lại, không yêu cầu đoán phòng thật. Hồ sơ S cố ý '
            'có tham chiếu chưa rõ trong tin đầu và lời làm rõ trong tin sau; đó là đối tượng cần đọc.','',
            'R99 xét căn cứ riêng S-1. Cả hai tin vẫn hiển thị trong hồ sơ để đối chiếu; bài kiểm '
            'này đánh giá việc giữ đúng phạm vi nguồn, không giả lập một lượt làm giấu S-2. R100 '
            'dùng lời làm rõ ở S-2. Không lấy thông tin sau làm bằng chứng rằng tin đầu đã tự rõ, '
            'và không biến một lời giải thích cụ thể thành luật đại từ luôn chỉ danh từ gần nhất.','',
            'Không thêm thẻ/deck/library/learn/lesson. Path giữ **38lesson/950phút học**, '
            'B6 giữ100phút học và6giờ thực hành dự kiến; toàn track49giờ thực hành. '
            'Đây là lấp phần reading đã có trong dự toán B6, không giấu một bài giảng mới vào giờ thực hành.','',
            '## Kiểm chứng','',
            '- Chuỗi sửa nguồn so từng trường của310câu trước lô:0thay đổi;320ID duy nhất. '
            'Giữ nguyên những stem/front đang chờ duyệt.','',
            '- Catalog đọc hiện32nhóm tiền tố nguồn:27nhóm trước lô giữ đủ90câu, thêm5hồ sơ/10câu. '
            'Đây là nhóm theo văn bản chính xác, không phải bằng chứng tự động hết trùng ý. '
            'Bảng từng câu nêu điểm mới so với tác vụ có trước.','',
            '- Worker core chạy640lượt chấm chính;10essay qua stub kiểm luồng rubric, '
            'không gọi LLM hoặc ghi database. Không coi điểm fixture là năng lực đọc/viết thật.','',
            '-10câu mới được nhập/chấm trên React qua30lượt desktop/mobile/dark; '
            'không tràn ngang hoặc lỗi JavaScript. Đã xem ảnh mobile R96 vàR99. '
            'Kết hợp930lượt của310câu giữ nguyên thành độ phủ960lượt nguồn hiện hành, '
            'không gọi đây là một lần chạy liên tục toàn bộ320câu. Code UI và dependencies '
            'được đối chiếu với baseline `b74da4c` trước khi tái dùng bằng chứng cũ.','',
            '- Sơ đồ và bài giảng không sửa. Kiểm hash vẫn phủ14learn/234trạng thái và '
            '41library/123trạng thái của nguồn hiện hành. `npm run validate` và '
            '`npm run content:check` đều exit0. Không seed/deploy.','',
            'Bằng chứng: `practice/runtime-evidence/b6-reading-question-additions-check.json`, '
            '`b6-reading-question-additions.json`, `b6-reading-source-catalog.json`, '
            '`b6-reading-bank-target-render-check.json`, `b6-reading-bank-worker-grading-check.json`, '
            '`b6-reading-validate.log`, `b6-reading-content-check.log` và `current-render-check.json`.','',
            '## Còn thiếu và giới hạn','',
            'B6 còn **10essay writing** theo1/4/5; chưa sinh các bài đó trong lô này. '
            'Mười câu dự phòng vẫn tách riêng nếu10stem gốc chưa được xử lý. Front Grad và '
            'ba nhóm trùng ý gốc còn chờ quyết định. App chưa có lọc ngân hàng theo bậc, '
            'nên báo cáo ánh xạ không đồng nghĩa nút domain chỉ chọn đúng B6.','',
            'Difficulty là đánh giá biên soạn, chưa được hiệu chỉnh từ dữ liệu người học. '
            'Kiểm cấu trúc/ID/render không tự chứng minh chất lượng ngôn ngữ hoặc năng lực người học. '
            'Toàn track và goal nhiều track vẫn chưa hoàn tất.','']
    from apply_b5_path import clean
    # Preserve literal IDs/paths and row labels while polishing prose spacing.
    chunks=re.split(r'(`[^`]*`|\bR\d+\b)','\n'.join(lines))
    output=''.join(chunk if chunk.startswith('`') or re.fullmatch(r'R\d+',chunk) else clean(chunk) for chunk in chunks)
    assert all(row['id'] in output for row in log['rows'])
    assert '`b74da4c`' in output
    (R/'b6-reading-question-additions.md').write_text(output,encoding='utf-8')
    print('Published bilingual review for5dossiers/10source blocks/10questions;ID and evidence scope retained.')


if __name__=='__main__':
    main()
