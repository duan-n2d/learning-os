"""Replace the overloaded first month with a gated foundation plan; preserve schema."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
PLAN={
'title':'Tiếng Đức — 30 ngày khởi động nền tảng',
'daily_minutes':30,
'targets':dict(words=80,mastered=30,lessons=4,quiz_pct=80,mock_pct=70,active_days=24),
'outcomes':[
'Dành 24 buổi × 30 phút = 720 phút trong 30 ngày; sáu ngày còn lại để nghỉ/bù, không hứa hoàn tất A2. Học sáu phiên path bậc1 × 25 phút = 150 phút; 570 phút còn lại dành ôn, viết, đọc to và sửa. Nếu cần học lại, giảm phần mới thay vì kéo quá 30 phút.',
'Đánh vần tên/email giả và tự thu một lần đọc ngắn để đối chiếu mẫu. Không tự kết luận phát âm đúng chỉ từ điểm quiz chữ; xin người luyện phản hồi nếu có.',
'Viết sáu câu giới thiệu từ hồ sơ Lan rồi đổi sang hồ sơ của mình: tên, tuổi, nơi ở, nghề và gia đình; dùng sein/haben/Präsens. Ít nhất năm câu giữ đúng dữ kiện và khung đã học.',
'Đưa Heute/Morgen lên đầu và tạo hai câu hỏi; ít nhất ba trên bốn câu giữ đúng động từ chia. Nhận diện lời yêu cầu theo mẫu du/Sie, chưa bắt tự tạo mệnh đề phụ.',
'Đọc và ghi đúng ít nhất 8/10 số hoặc mốc giờ trong phiếu mới; phân biệt giờ lớp với giờ khác. Ôn danh từ kèm mạo từ, không chỉ thuộc bản dịch.',
'Làm sound-checkpoint: bài cố định10 câu/12 phút đạt8/10 và mini-project hồ sơ Lan đạt8/10. Nếu chưa đạt, ôn bài được chỉ ra trước khi sang bậc2; không dùng điểm bài ngẫu nhiên toàn domain thay mốc này.',
'Thẻ đã xem, bài từng bước đã hoàn thành và điểm tham khảo là số theo dõi trong app, không tự chứng minh giao tiếp thành thạo. Bài ngắn/thi thử toàn kho có phần chưa học; tháng đầu không bắt đạt điểm đó để tiếp tục. Không dùng nhãn tiến độ tổng hợp thay kết quả mốc nền tảng.',
'Chỉ khi đã qua mốc nền tảng và còn thời gian mới bắt đầu Akkusativ/Dativ trong tuần4. Bốn bài từng bước bắt buộc là phát âm, giống danh từ, sein/haben và khung câu; bài số/giờ cùng checkpoint nằm trong path, không cộng thành bài từng bước mới.',
],
'weeks':[
dict(title='Tuần 1 — Phát âm và danh từ kèm mạo từ',goal='Hai phiên path phát âm/giống danh từ, mỗi phiên25 phút; sáu ngày học30 phút, không học quá khứ hoặc câu phụ.',lessons=['aussprache-alphabet','artikel-genus'],decks=['de-greetings','de-family'],daily=[
'Hai ngày học bài:25 phút đọc và thử mẫu trong path,5 phút ôn thẻ đến hạn; không cộng thêm một bài learn như một phiên thứ hai.',
'Bốn ngày luyện:10 phút ôn thẻ (ưu tiên đến hạn, tối đa4–5 thẻ mới nếu còn sức),10 phút đọc to/đánh vần và đối chiếu mẫu,10 phút ghi danh từ cùng mạo từ rồi sửa.',
'Một ngày nghỉ hoặc bù trong tuần; tổng sáu ngày ×30 phút =180 phút. Gặp bài khó thì dùng buổi luyện để học lại, giảm thẻ mới.'
],checkpoint='Đánh vần tên/email giả; ghi đúng mạo từ ít nhất8/10 danh từ đã học với phiếu che đáp án. Lưu lỗi phát âm cần người luyện nghe lại; điểm chữ không đo phát âm.'),
dict(title='Tuần 2 — Sein/haben và khung câu chính',goal='Hai phiên path Präsens/khung câu, mỗi phiên25 phút; dùng hồ sơ người thật hoặc giả có dữ kiện rõ, chưa học Perfekt/Nebensatz.',lessons=['sein-haben-praesens','satzstellung'],decks=['de-greetings','de-family'],daily=[
'Hai ngày học bài:25 phút đọc/thử mẫu và5 phút ôn thẻ.',
'Bốn ngày luyện:10 phút thẻ,10 phút viết hoặc đổi dữ kiện sáu câu giới thiệu,10 phút đối chiếu động từ chia/chủ ngữ và ghi một lỗi.',
'Dùng câu hỏi ngắn theo mẫu đã dạy; không ép thêm lý do bằng weil. Một ngày nghỉ/bù; tổng180 phút trong sáu buổi.'
],checkpoint='Sáu câu giới thiệu, ít nhất năm câu đúng dữ kiện/khung; bốn câu chuyển vị trí hoặc câu hỏi đạt ít nhất3/4. Lỗi chia quay lại sein/haben, lỗi vị trí quay lại khung câu.'),
dict(title='Tuần 3 — Số, giờ và mốc nền tảng',goal='Học path “Số, ngày và giờ” rồi sound-checkpoint; giữ riêng hai phiên25 phút và phần thực hành.',lessons=[],decks=['de-numbers-time','de-family'],daily=[
'Hai ngày theo path:25 phút bài số/giờ hoặc mốc,5 phút ôn thẻ; bài số/giờ đọc tài liệu trong path, không có learn mới để bấm hoàn thành.',
'Bốn ngày luyện:10 phút thẻ,10 phút số/giờ theo phiếu đổi dữ kiện,10 phút xây/sửa hồ sơ Lan. Mini-project45 phút có thể chia15 phút ở ba buổi, thay phần luyện tương ứng để vẫn30 phút/buổi.',
'Bài mốc:12 phút kiểm,5 phút đối chiếu,8 phút ghi lỗi trong phiên25 phút. Một ngày nghỉ/bù; tổng180 phút trong sáu buổi.'
],checkpoint='sound-checkpoint có7 dòng tự kiểm,10 câu/12 phút đạt8/10; hồ sơ Lan đạt8/10 theo rubric của mốc. Giữ bản đầu/bản sửa. Chưa đạt thì quay lại đúng lesson, không nhảy sang bậc2.'),
dict(title='Tuần 4 — Củng cố hoặc bắt đầu bậc2 có điều kiện',goal='Ưu tiên lỗi bậc1. Chỉ dùng liên kết Akkusativ/Dativ bên dưới nếu đã qua cả bài kiểm và sản phẩm bậc1; đây không phải hai bài bắt buộc cho người mới.',lessons=['akkusativ','dativ-praepositionen'],decks=['de-greetings','de-family','de-numbers-time'],daily=[
'Nhánh nền tảng chưa đạt: sáu buổi ×30 phút, mỗi buổi10 phút thẻ,10 phút ôn đúng lỗi,10 phút viết/đối chiếu dữ kiện mới. Làm lại phiếu thì ghi riêng điểm lần sau.',
'Nhánh đã đạt: hai buổi25 phút bắt đầu cách/giới từ kèm5 phút ôn; bốn buổi10 phút thẻ,10 phút luyện theo bài đã học,10 phút sửa. Chưa yêu cầu qua toàn bậc2.',
'Ngày29–30 là bù/tự nhìn lại, không bắt thêm hai buổi mới. Không học dồn Perfekt, mệnh đề phụ, đuôi tính từ hoặc viếtA2 để đủ một nhãn tiến độ.'
],checkpoint='Giữ bằng chứng qua mốc nền tảng, ba lỗi và bài cần ôn tháng sau. Nếu đã học tiếp, nêu một cặp Akkusativ/Dativ đúng theo mẫu; chưa coi là qua bậc2. Mock toàn kho chỉ là tham khảo nếu đã có nền, không phải điều kiện hoàn thành tháng khởi động.'),
]}
def main():
    from apply_b5_path import clean
    def clean_tree(value):
        if isinstance(value,str):return clean(value)
        if isinstance(value,list):return [clean_tree(x) for x in value]
        if isinstance(value,dict):return {k:clean_tree(v) for k,v in value.items()}
        return value
    PLAN.update(clean_tree(PLAN))
    p=R/'month.yaml';receipt=E/'month-review.json';assert not receipt.exists(),'Already applied'
    before_text=p.read_text(encoding='utf-8');before=yaml.safe_load(before_text)
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest()
    p.write_text(yaml.safe_dump(PLAN,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    report=dict(status='applied-no-seed',before=before,after=PLAN,before_text=before_text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source_keys_preserved=set(before)==set(PLAN),base_active_days=24,daily_minutes=30,base_total_minutes=720,base_study_minutes=150,base_practice_minutes=570,conditional_study_minutes=200,conditional_practice_minutes=520,required_learn=['aussprache-alphabet','artikel-genus','sein-haben-praesens','satzstellung'],conditional_learn=['akkusativ','dativ-praepositionen'],new_fields=[],bank_changed=False,seeded=False,deployed=False,automatic_month_acceptance=False,limits=['Existing app requires positive quiz_pct/mock_pct and includes full-bank/lifetime metrics in overall;these metrics are explicitly diagnostic in the foundation plan.','The generic MonthScreen mock-baseline prompt and verdict still need a separately scoped app change;manual chapter evidence is the pedagogical gate.'])
    assert report['source_keys_preserved']
    receipt.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Revised month:24x30=720;150 study+570 practice;4 required learn;B2 conditional;no bank/card IDs changed.')
if __name__=='__main__':main()
