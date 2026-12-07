"""Integrate final internal self-check without changing official exam claims or bank IDs."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GUIDES={
'goethe-format':'''Chuẩn bị: qua các bậc học trước nếu dùng bài này để ôn tổng hợp; có thể đọc phần giới thiệu sớm để định hướng, không coi đó là đã qua mốc cuối.
Đọc hai bài chiến lược hiện có. Lập bảng bốn kỹ năng nghe/đọc/viết/nói, cột “app đã đo gì” và “còn cần bằng chứng gì”. Quiz nội bộ không đo tương tác nói hoặc nghe chỉ vì có câu chữ về nghe/nói.
Phân biệt đồng hồ và điểm nội bộ với quy định kỳ thi: không lấy 30 câu/45 phút/70% làm cấu trúc Goethe. Khi chuẩn bị thi thật, mở nguồn chính thức đã liên kết và xác định đúng tên bài thi/đối tượng/ngày quy định; nếu không truy cập được, ghi cần kiểm thay vì đoán.
Lập một tuần ôn theo ba lỗi thực sự trong hồ sơ Lan: nêu bài cần quay lại, sản phẩm mới và ngày tự kiểm. Đừng tự thêm mười thẻ chứa cùng front với deck hiện có; ưu tiên ghi lỗi hoặc ôn thẻ đã có. Không hứa một lịch tám tuần bảo đảm A2 cho mọi người.
25 phút đọc và lập bảng; thêm30–45 phút lập kế hoạch theo kết quả của mình ở phiên thực hành riêng. Nghe/nói cần nguồn có audio hoặc người luyện bên ngoài; ghi rõ phần nào chưa đo.
''',
'goethe-practice-material':'''Chuẩn bị: phân biệt phiếu nội bộ với kỳ thi thật. Mở “Phiếu tự kiểm tích hợp và sửa hồ sơ Lan”, chưa xem đáp án; chuẩn bị bản bậc5 để làm dự án sau bài kiểm.
Trong phiên thực hành riêng, làm đủ30 câu/45 phút, giữ điểm lần đầu và số câu chưa làm. Đối chiếu sau khi hết giờ, ghi loại lỗi và lesson cần ôn. Mục tiêu là ít nhất21/30; phần viết và nhật ký sửa vẫn phải đạt riêng.
Nguồn luyện chính thức ở liên kết cũ dùng cho đúng bài A1/A2 mà bạn chọn. Nếu trang bị403 hoặc không có audio, ghi chưa kiểm được; không báo đã làm đủ bốn kỹ năng và không tự tái tạo đề chính thức. Bài đọc/tin nhắn trong app là nội dung nguyên gốc để luyện.
25 phút chuẩn bị phiếu, đọc cách chấm và ghi kế hoạch thực hành; không tính thêm45 phút làm bài vào cùng phiên25 phút. Nếu điểm cao do nhớ đáp án, ghi lần làm lại và dùng tình huống mới hoặc mẫu chính thức, không coi là bằng chứng lần đầu.
''',
}
CHECKPOINT='''Điều kiện vào: qua mốc bậc5, có ho-so-lan-b5 gồm hai văn bản và nhật ký sửa. Bậc6 là chặng nội bộ, không tương đương chứng nhận CEFR.

Checklist:
- Tôi làm được: ghi điểm và thời gian lần đầu riêng với lần làm lại.
- Tôi làm được: phân loại lỗi và tìm đúng lesson để ôn thay vì chỉ bấm lại đáp án.
- Tôi làm được: tách kết quả quiz nội bộ khỏi điểm hoặc bốn kỹ năng kỳ thi thật.
- Tôi làm được: đọc phản hồi mới và cập nhật ngày/giờ/trạng thái theo bằng chứng.
- Tôi làm được: giữ đúng người nhận và mục đích khi sửa hai văn bản của bậc trước.
- Tôi làm được: giải thích ba thay đổi khác nhau bằng phản hồi, không chỉ sửa chữ cho đủ số lượng.
- Tôi làm được: ghi phần nghe/nói/viết chưa có đánh giá độc lập, không tự tuyên bố đã đạt chứng chỉ.

Bài kiểm chapter:10 câu/12 phút, mỗi câu1 điểm, đạt ít nhất8/10. Đây là kiểm cách tự đánh giá, không thay bài ngôn ngữ30 câu của mốc bậc.
1. Phiếu30 câu đạt20 câu đúng có qua ngưỡng21/30 không?
2.21/30 tương đương bao nhiêu phần trăm? Đạt riêng phần kiểm có tự qua toàn mốc bậc không?
3.30 câu/45 phút của phiếu này có phải toàn cấu trúc Goethe không? Nêu một phần chưa đo.
4. Bản viết ghi “lịch đã xác nhận” khi chỉ có email đề nghị. Lỗi cần sửa trước là dữ kiện/trạng thái hay chỉ dấu câu?
5. Mai trả lời đồng ý thứHai18giờ trước thư viện. Có căn cứ đổi lời hỏi sang nhắc lịch đã đồng ý không?
6. Văn phòng đổi đề nghị thứTư10giờ sang11giờ; Lan rảnh11giờ. Chỉ thay lời chào mà giữ đề nghị10giờ đã hoàn thành nhiệm vụ mới chưa?
7. Điểm quiz tốt có tự chứng minh phát âm hoặc tương tác nói tốt không?
8. Sai một cụm sau mit vì chọn Akkusativ thì nên ôn bài nào: giới từ/cách hay chỉ bài email?
9. Đếm từ mẫu bậc5 theo khoảng trắng có tính lời chào/kết/tên không, có tính tiêu đề email không?
10. Nếu bản cũ đúng với dữ kiện cũ, có phải tạo lỗi giả mới được sửa? Nêu cách làm sau hai phản hồi mới.

Mini-project nối tiếp: thực hiện phần cuối của “Phiếu tự kiểm tích hợp và sửa hồ sơ Lan”. Dùng hai văn bản bậc5 và hai phản hồi mới trong bài, không đổi câu chuyện hoặc tự gửi tin ra ngoài.
Đầu vào: ho-so-lan-b5; Mai đã đồng ý thứHai18giờ trước thư viện; bà Becker đề nghị thứTư11giờ thay10giờ; Lan rảnh11giờ và cần viết thư chấp nhận. Đầu ra: bài kiểm30 câu/45 phút, hai văn bản sửa, bảng ba thay đổi có lý do và nhật ký lỗi theo lesson. Giữ bản cũ/lần đầu, không ghi đè lịch sử để che lỗi.
Mốc bậc: ít nhất21/30 câu ngôn ngữ (70%) và sản phẩm ít nhất16/20 theo rubric trong bài. Rubric20 điểm: dữ kiện8, trạng thái/hành động4, người nhận/câu hiểu được4, bảng sửa có lý do4. Bắt buộc đúng ngày/giờ/người nhận và hành động xác nhận. Bài chapter8/10 cũng là điều kiện riêng, không cộng ba điểm số rồi quy đổi sang Goethe.
Nếu kẹt: so từng dòng phản hồi với bảng dữ kiện cũ; gạch các câu không còn đúng; đổi giờ10→11, đổi email từ đề nghị sang chấp nhận, đổi tin nhắn từ hỏi sang nhắc lịch đã đồng ý. Không đòi câu chuyện cũ phải sai; thông tin mới có thể làm nhiệm vụ mới khác đi.
Lưu ho-so-lan-b6: bản cũ, bản mới, điểm/thời gian lần đầu, lần sửa và một tuần ôn theo lỗi. Bài ngẫu nhiên toàn domain là ôn thêm, chưa có bộ lọc riêng cho bậc hoặc chấm tự động toàn sản phẩm. Chưa đạt thì ôn theo bảng cuối phiếu, thử dữ kiện mới và ghi rõ lần làm lại.

Đáp án bài kiểm chapter:
1. Chưa;20 nhỏ hơn21.
2.70%; chưa qua toàn mốc nếu phần viết/chapter chưa đạt.
3. Không; đây là phiếu nội bộ, chưa đo nghe hoặc tương tác nói chẳng hạn.
4. Dữ kiện/trạng thái trước; lời đề nghị chưa là bằng chứng đã xác nhận.
5. Có; phản hồi Mai là căn cứ cho lịch đã đồng ý trong tình huống.
6. Chưa; cần trả lời đề nghị11giờ và cập nhật trạng thái, không giữ10giờ như đã được chấp nhận.
7. Không; quiz chữ không đo phát âm hoặc tương tác nói.
8. Bài “Giới từ Akkusativ, Dativ và hai chiều” cùng “Nominativ, Akkusativ và Dativ”; mit dùng Dativ trong mẫu đã học, không sửa bằng cách chỉ đổi lời chào email.
9. Có tính lời chào/kết/tên; không tính tiêu đề theo quy ước phiếu nội bộ này.
10. Không; dùng phản hồi mới tạo ba thay đổi có căn cứ (giờ nhận, hành động email, trạng thái tin nhắn), giữ bản cũ và lý do.

Nếu chưa đạt bài chapter: câu1–3/7 ôn “Cấu trúc kỳ thi và kế hoạch ôn”; câu4–6/9–10 ôn bài đọc bằng bằng chứng và “Viết email và tin nhắn A2”; câu8 ôn giới từ/cách. Nếu chưa đạt30 câu, dùng bảng remediation của phiếu thay vì chỉ học lại mười câu chapter này. Nếu viết chưa đạt, sửa dữ kiện và hành động trước, rồi lời chào/xưng hô và câu.
25phút mốc:12phút kiểm,5phút đối chiếu,8phút chốt kế hoạch ôn. Bài30 câu45phút và dự án sửa khoảng60–90phút ở các phiên thực hành riêng trong ngân sách bậc6. Deck cụm A2 và domain reading dùng ôn, không phải bằng chứng tự động qua toàn mốc.
'''
def main():
    from apply_b5_path import clean
    p=R/'path.yaml';receipt=E/'b6-path-review.json';assert not receipt.exists()
    text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);prev=json.loads((E/'b5-path-review.json').read_text(encoding='utf-8'))
    assert before==prev['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==prev['after_sha256']
    after=copy.deepcopy(before);ch=next(c for c in after['chapters'] if c['id']=='goethe')
    slug='integrated-self-check';article=R/'library'/(slug+'.md');resource=dict(title=yaml.safe_load(article.read_text(encoding='utf-8').split('---',2)[1])['title'],url='/library/de/'+slug)
    for l in ch['lessons']:l['guide']=clean(GUIDES[l['id']])
    ch['lessons'][1]['resources'].insert(0,resource)
    # Markdown ordered-list markers need a space even where the answer begins with a number.
    import re
    guide=clean(re.sub(r'^(\d+)\.(?=\S)',r'\1. ',CHECKPOINT,flags=re.M))
    ch['lessons'].append(dict(id='goethe-checkpoint',title='Mốc: Bậc 6 — Tự kiểm tích hợp và sửa hồ sơ',minutes=25,guide=guide,resources=[resource],deck='de-phrases-a2',domain='reading'))
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest();p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    log=dict(status='applied-no-seed',before=before,after=after,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),existing_ids_preserved=36,new_ids=['goethe-checkpoint'],changed_guide_ids=list(GUIDES),new_library=[dict(slug=slug,sha256=hashlib.sha256(article.read_bytes()).hexdigest())],seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('37 lessons/925 minutes;7 chapter checkpoints;bank/card sources untouched.')
if __name__=='__main__':main()
