"""Publish eight bilingual contexts,each task and the remaining acceptance limits."""
from pathlib import Path
import json
from bank_batches import applied_batches,current_question_count,added_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
TRANSLATIONS={
'G':'Ở trung tâm khu dân cư,bạn có thể mượn dụng cụ thứ Ba16–18giờ. Chỉ trả được thứ Tư8–10giờ tại cửa bên; cửa chính không nhận dụng cụ. Thứ Tư không cho mượn. Nếu không trả được thứ Tư,hãy gọi Frau Lehmann chậm nhất18giờ thứ Ba để thỏa thuận lịch trả khác. Chỉ đặt dụng cụ trước cửa không được tính là trả.',
'H':'Hanna chuẩn bị bài trình bày cho buổi gặp thứ Bảy. Milo mang máy chiếu vào phòng nhưng không trình bày. Hanna gửi công thức qua email thứ Sáu. Lea chịu trách nhiệm mua đồ; Milo có thể giúp mang nếu rảnh sau16giờ thứ Sáu,nhưng Lea chưa có lời nhận lời từ Milo. Bữa ăn thứ Bảy bắt đầu12giờ; người hỗ trợ đến11giờ. Khách không phải mang gì.',
'I':'Trong lớp xe đạp đơn giản vào Chủ nhật,người từ12tuổi có thể tham gia một mình; trẻ8–11tuổi đi cùng người lớn; trẻ dưới8tuổi không có chỗ ở lớp này. Tất cả mang mũ bảo hiểm. Có thể xin xe ở nơi học,nhưng phải đăng ký trước,chậm nhất12giờ thứ Sáu. Người có xe riêng không cần thủ tục bổ sung xin xe. Người hướng dẫn chưa biết sẽ có bao nhiêu xe cho mượn còn trống.',
'J':'Bạn điền biểu mẫu trực tuyến cho hội khu dân cư. Lưu chỉ giữ bản nháp,chưa ở văn phòng. Gửi mới chuyển biểu mẫu tới văn phòng. Email tự động đầu tiên chỉ xác nhận đã nhận. Nhóm tổ chức kiểm tra bàn còn trống; email thứ hai mới cho biết bạn có được cấp bàn không. Muốn sửa sau gửi,hãy trả lời email đầu tiên. Bản nháp mới không thay thông tin đang ở văn phòng.',
'K':'Buổi đọc sách chiều dự kiến thứ Bảy tại công viên. Nếu mưa hoặc gió mạnh thì gặp ở thư viện; nếu không mưa và không gió mạnh thì vẫn ở công viên. Thứ Sáu18giờ,ban tổ chức công bố nơi cho thứ Bảy trên website. Email thứ Hai ghi công viên chỉ là kế hoạch cũ. Không hỏi quán cà phê vào thứ Bảy vì quán không tổ chức sự kiện. Phòng thư viện cho vào tối đa20người.',
'L':'Tin Rita thứ Hai: Chủ nhật dựng bàn9giờ ở sân; Samir lấy đồ uống trước đó. Tin Rita thứ Năm: Samir không đến Chủ nhật được; Sophia nhận lấy đồ uống. Dựng bàn lùi một giờ thành10giờ,địa điểm vẫn là sân; tin cũ9giờ không còn áp dụng. Người chỉ mang đồ uống không bắt buộc giúp dựng bàn. Khách đến12giờ.',
'M':'Ida tập trung tốt ở nhà khi trẻ đi học; tối ở nhà ồn nên Ida học ở thư viện,nơi không được gọi điện. Paul thấy thư viện có sách tốt; vì cần nói thành tiếng khi học,Paul thích học tối ở phòng học hơn nếu phòng trống. Paul chưa biết thứ Ba có dùng được phòng không. Cả hai muốn học thứ Ba nhưng chưa thỏa thuận một nơi học chung.',
'N':'Bài tập cần một văn bản ngắn và một hình. Phần chữ tự viết. Hình dùng ảnh tự chụp hoặc ảnh từ thư mục khóa học; không dùng ảnh từ nguồn Internet khác trong nhiệm vụ này. Ghi xuất xứ dưới hình. Cả hai phần phải tới Frau Wagner qua email chậm nhất18giờ thứ Tư. Chỉ gửi chữ là chưa nộp đủ. Có thể viết chữ trong thân email; hình phải đính kèm. Không mang bản in giấy đến lớp.',
}

def main():
    c=read('b5-reading-question-additions-check.json');d=read('b5-reading-question-additions.json')
    assert c['passed'] and c['old_rows_changed']==c['old_ids_changed']==0
    clean=lambda s:str(s).replace('|','/').replace('\n',' ')
    lines=['# Bậc 5: 32 câu đọc từ tám văn bản nguyên gốc','',
        'Pha258→290: thêm18 trung bình và14 khó,giữ nguyên mọi trường và258 ID trước lô. Reading có90 câu toàn domain; riêng sở hữu chính bậc5 có70 theo14/42/14. Toàn ngân hàng85/157/48. Không thêm domain,thẻ,library hoặc learn. Difficulty là nhận định nhiệm vụ nội bộ,chưa hiệu chỉnh bằng dữ liệu người học.','',
        '## Tám văn bản và bản dịch đối chiếu','',
        'Các hồ sơ G–N độc lập; quy định,giờ,tuổi và điều kiện chỉ áp trong tình huống giả. Không chuyển chúng thành hướng dẫn dịch vụ/nội quy thật. Mỗi văn bản có bốn mục tiêu,không gọi32 câu là32 văn bản. Bản dịch để review ở báo cáo; đề đọc trong app giữ tiếng Đức và chú giải.','']
    for group,body in d['new_passages'].items():
        lines += [f'### {group} — {len(body.split())} từ theo khoảng trắng','',f'> {body}','',TRANSLATIONS[group],'']
    lines+=['## Từng câu và lý do khác tác vụ gần nhất','',
        'Nguồn chuẩn bị: [Đọc bằng bằng chứng](library/reading-evidence-and-short-texts.md),cùng giờ/phủ định/modal/mệnh đề phụ đã học trước. Chú giải từ và cụm cần nhận diện nằm trong đề; không yêu cầu biết một tổ chức thật hoạt động thế nào. Bài ôn của mọi câu là reading-practice.','',
        '| Câu | ID mới | Khó | Câu hỏi,không lặp đoạn nguồn | Đáp án | Mục tiêu / khác tác vụ gần nhất |',
        '|---|---|---:|---|---|---|']
    for row in d['rows']:
        q=row['question'];prompt=q['stem'].rsplit('\n\n',1)[-1]
        lines.append(f"| R{row['row']} | `{row['id']}` | {q['difficulty']} | {clean(prompt)} | {clean(q['options'][q['answer']])} | {clean(row['target'])}. {clean(row['novelty'])} |")
    lines+=['','## Review theo văn bản','',
        '- G tách mượn/trả và cửa nhận,đọc hạn liên hệ trước ngày trả,áp dụng kế hoạch hai công đoạn rồi giữ ngoại lệ chỉ ở việc trả. Không coi có giờ mở là mọi dịch vụ đều được làm hoặc cứ gọi điện là tự thay mọi lịch.',
        '- H tách thiết bị với vai nói,nhiệm vụ mua với hỗ trợ có điều kiện,và giờ theo từng nhóm. Hanna được nêu là người chuẩn bị bài,không lấy riêng việc chuẩn bị để gán mọi vai khác; Milo được nói rõ không trình bày.',
        '- I đọc khoảng tuổi và phạm vi thủ tục xin xe. Có xe riêng chỉ bỏ đăng ký xin xe mượn,không xóa mũ/tuổi. Đúng điều kiện xin không tự bảo đảm xe còn trống. Không áp tuổi của lớp giả như quy định pháp luật chung.',
        '- J theo dõi lưu nháp/gửi,đối tượng xác nhận của từng email,kênh sửa sau gửi và việc nháp mới không tự thay thông tin văn phòng. Không giả định hành vi của một website thật ngoài câu nguồn.',
        '- K phân biệt oder với und,nguồn công bố với kế hoạch cũ,quán không tổ chức,và tối đa20 chỉ cho phòng thư viện. Không suy điều kiện của công viên từ giới hạn phòng.',
        '- L cập nhật người và giờ nhưng giữ địa điểm; không mở rộng một giờ lùi của dựng bàn sang giờ khách. Müssen...nicht là không bắt buộc giúp,không phải bị cấm giúp hoặc được bỏ nhiệm vụ mang đồ uống.',
        '- M giữ lý do/ưu tiên theo từng người và từng hoàn cảnh. Có thể cùng muốn học nhưng chưa thỏa thuận nơi chung. Cấm gọi điện không tự quyết định quy tắc của mọi kiểu học thành tiếng; cũng không đủ để bảo đảm tất cả đều được phép.',
        '- N đối chiếu hai thành phần của bài nộp,nguồn hình/ghi nguồn,thân thư/tệp đính kèm và hạn nộp. Cho dùng ảnh thư mục không mở rộng sang chép phần chữ. Đây là hướng dẫn bài tập giả,không là tư vấn luật bản quyền.','',
        'Khung wenn/ob/câu chính/modal/Perfekt đã học được tái dùng. Rà đoạn J phát hiện mẫu câu quan hệ eine E-Mail,die... chưa được giải thích trước,do đó đã thêm phần nhận diện die làm chủ ngữ vào bài chuẩn bị,đặt trước các văn bản thực hành. Có ví dụ tách hai câu,bản dịch,bảng từ/cụm và bài tự kiểm; không bắt viết toàn bộ bảng đại từ quan hệ. Guide hiện có yêu cầu đọc bài này trước ngân hàng.','',
        'Bài đọc chuẩn bị tăng ước lượng12→16phút,giữ slug/ID,tiêu đề,toàn bộ ví dụ và mười đáp án cũ. Lesson vẫn25phút; phần thực hành ngân hàng làm ở phiên riêng theo guide,không coi25phút là gồm mọi câu. Receipt thêm nội dung nối hash bản cũ với bản mới; render lại bài trên ba chế độ. Mô hình tham chiếu kiểm các trường/quan hệ của tình huống sau review thủ công,không phải bộ phân tích tiếng Đức độc lập.','',
        '## Kiểm chứng và phạm vi','',
        '- Script so sánh:258 câu/ID trước lô giữ nguyên ở mọi trường;32 ID mới không giao ID cũ.290 stem duy nhất sau chuẩn hóa. Tám đoạn không lặp nguyên văn các đoạn đã thêm trước; catalog có27 ngữ cảnh đọc (13 cũ+14 thêm). Không dùng kiểm nguyên văn để tuyên bố hết mọi trùng ý; ba nhóm cũ vẫn treo.',
        '- Các mô hình kiểm17giờ thứ Ba trong16–18,9giờ thứ Tư trong8–10; các trường hợp tuổi7/10/12; lưu nháp không thay hồ sơ văn phòng; nhánh không mưa nhưng gió mạnh vẫn chuyển thư viện; dựng bàn9→10 nhưng khách12; hai quy tắc giả khác nhau về học thành tiếng đều tương thích với chỉ cấm điện thoại; nộp thiếu ảnh/sai kênh hoặc chữ không tự viết đều chưa hoàn thành.',
        '- Đối chiếu27 ngữ cảnh và4 câu mỗi nhóm G–N; đáp án cân tám câu ở mỗi vị trí0–3. Phân bố vị trí không tự chứng minh chất lượng câu hỏi hoặc độ khó thực nghiệm.',
        '- Actual worker grade/normalize:580 lượt chính và5 biến thể text;10 essay dùng stub ghi nhận rubric,không gọi AI hoặc đánh giá chất lượng viết thật.',
        '- ExamScreen thật với HTTP fixture:290 câu ×3 chế độ=870 lượt,96 lượt cho32 câu mới; không tràn ngang/lỗi JavaScript. Không kiểm tích hợp Worker/D1/provider sống; ảnh pha290 giữ riêng trong b5-reading-bank-render.',
        '- Bằng chứng cũ giữ đúng pha; checker lịch sử kiểm toàn chuỗi nguồn hiện tại trước khi đọc snapshot. Không đổi nhãn cũ để cân tỷ lệ,không sửa code app hoặc thêm field lạ trong YAML.',
        '- Bài chuẩn bị được thêm nhận diện die và cụm từ trước các văn bản; giữ nguyên bài cũ bằng receipt thêm nội dung,không ghi đè bằng chứng pha cũ. Bản sửa có render desktop/mobile/dark,đã xem mobile phần chuẩn bị. Kiểm toàn bộ nguồn render hiện tại chọn đúng bản sửa cho bài này,các sơ đồ learn giữ nguồn đã kiểm trước.','',
        '- npm run validate và npm run content:check cùng exit0 sau bản bổ sung chuẩn bị. Không seed/deploy.','',
        'Bậc5 đạt **mục tiêu số lượng80 câu**: reading70 theo14/42/14 và writing10 theo2/6/2. R33 vẫn treo,nên reading chỉ69 theo14/41/14,bậc5 chỉ79 không bị treo. Đạt số lượng không tự nghiệm thu mốc hoặc năng lực người học.','',
        '**Chưa nghiệm thu toàn bậc5 hoặc toàn track.** Mười stem và front Grad vẫn chờ duyệt; ba nhóm trùng ý cũ chưa giải quyết. App chưa tự lọc theo bậc,phiếu checkpoint cố định trong guide vẫn là mốc đang dùng. Bậc6 còn40 câu,10 mỗi domain theo1/4/5; nếu các stem chưa xử lý,cần10 câu dự phòng đúng nhóm ngoài dự toán đó. Các câu còn thiếu chưa được tạo và không được sinh filler để đủ tỷ lệ.','',
        'Bằng chứng: [receipt/32 ID](practice/runtime-evidence/b5-reading-question-additions.json), [so sánh/mô hình](practice/runtime-evidence/b5-reading-question-additions-check.json), [grader](practice/runtime-evidence/b5-reading-bank-worker-grading-check.json), [render](practice/runtime-evidence/b5-reading-bank-render-check.json), [bổ sung chuẩn bị](practice/runtime-evidence/b5-reading-prep-amendment.json), [render bài chuẩn bị](practice/runtime-evidence/b5-reading-prep-render/article-render-results.json), [npm](practice/runtime-evidence/b5-reading-npm-checks.json), [catalog](practice/runtime-evidence/bank-review-check.json), [ánh xạ](bank-stage-review.md).','']
    (R/'b5-reading-question-additions.md').write_text('\n'.join(lines),encoding='utf-8')
    if current_question_count()!=290:
        print('Published historical phase290 report only.');return
    v=json.loads((R/'lecture-review-validation.json').read_text(encoding='utf-8'))
    bindings={'foundation_review':'foundation-review-check.json','protected_id_audit':'protected-id-check.json','question_migration_check':'question-migration-check.json','bank_review':'bank-review-check.json','bank_difficulty_review':'bank-difficulty-check.json','bank_chain':'bank-chain-check.json','bank_stage_mapping':'bank-stage-map-check.json','latest_npm':'b5-reading-npm-checks.json','current_render':'current-render-check.json','lecture_exact_duplicates':'lecture-exact-duplicate-check.json','b5_path_review':'b5-path-check.json'}
    for b in applied_batches():bindings[b['slug'].replace('-','_')+'_question_additions']=b['slug']+'-question-additions-check.json'
    for key,name in bindings.items():v[key]=read(name)
    from reading_prep_state import verified_article
    original_article,current_article,prep_sha=verified_article()
    prep=read('b5-reading-prep-amendment.json');prep_render=read('b5-reading-prep-render/article-render-results.json')
    assert prep_render['passed'] and prep_render['source_sha256']=={prep['slug']:prep_sha}
    v['b5_reading_preparation']=dict(verified=True,slug=prep['slug'],before_sha256=prep['before_sha256'],after_sha256=prep_sha,old_minutes=12,new_minutes=16,original_examples_and_key_preserved=True,article_id_changed=False,question_ids_changed=0,render_states=3)
    v['inventory']['questions']=290;v['status']='b5-inventory-targets-met-pending-stems-and-b6-incomplete'
    v['question_bank_review_progress']=dict(manual_rows_reviewed=290,original_rows=125,new_rows=added_question_count(),unique_ids=290,difficulty=[85,157,48],not_held_hard=47,reading_contexts=27,essay_tasks=10,essay_model_quality_tested=False,empirical_difficulty_measured=False,semantic_duplicate_groups_pending=3)
    v['next_work']=['B6 gaps40:10 each domain with1/4/5;must add integrated tasks rather than renamed earlier items.','B5 inventory80;R33 still held,so79 not held;no automatic stage filtering.','Await ten old stems and Grad front decisions;extra reserve10 if unresolved;no seed/deploy.']
    v['full_track_review_complete']=False
    (R/'lecture-review-validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Published32 task rows,eight bilingual contexts,current290-question summary;track incomplete.')
if __name__=='__main__':main()
