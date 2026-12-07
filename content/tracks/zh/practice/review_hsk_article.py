"""Review exam information without choosing the track's pending HSK framework."""
from pathlib import Path
import json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'library/hsk-exam-and-study-plan.md';before=p.read_text(encoding='utf-8')
_,front,body=before.split('---',2);meta=yaml.safe_load(front)
meta['title']='HSK: kiểm tra phiên bản đề và lập kế hoạch học'
meta['summary']='Đối chiếu thông tin kỳ thi tại điểm đăng ký, phân biệt bài luyện trong ứng dụng với đề chính thức và lập lịch học có thể điều chỉnh.'
prefix='''# HSK: kiểm tra phiên bản và mục tiêu

HSK (汉语水平考试, Hànyǔ Shuǐpíng Kǎoshì) đánh giá khả năng dùng tiếng Trung.
Trước khi chọn đề luyện, ghi đúng phiên bản, cấp và hình thức mà điểm thi
của bạn tổ chức. Tên “HSK 1” hoặc “HSK 2” riêng lẻ không đủ để suy toàn bộ
số từ, cấu trúc hay cách chấm từ một tài liệu cũ.

## 1. Đọc thông tin chính thức theo phiên bản

Lần đối chiếu ngày 03/12/2026, các trang giới thiệu cấp của Chinese Test
công bố như sau. Đây là thông tin trên hai trang được dẫn, không phải tự
chọn khung HSK cho toàn bộ bài học hoặc thay giấy báo thi của một đợt cụ thể.

| Trang giới thiệu | Phần thi | Số câu / thời gian | Điểm tối đa / đạt |
|---|---|---|---|
| [HSK cấp 1](https://www.chinesetest.cn/HSK/1) | Nghe, Đọc | 40 / 35 phút | 200 / 120 |
| [HSK cấp 2](https://www.chinesetest.cn/HSK/2) | Nghe, Đọc, Viết | 60 / 55 phút | 300 / 180 |

Không tiếp tục dùng kết luận cũ “cả hai cấp luôn chỉ có Nghe–Đọc, tối đa
200 điểm”. Với lịch đăng ký khác, mở lại mô tả, đề cương và thông báo của
điểm thi. Trang chủ [Chinese Test](https://www.chinesetest.cn/hsk?lang=cn)
có mục HSK3.0 và tài nguyên; chỉ nhìn một nhãn trên trang chủ chưa đủ biết
chính xác đợt thi bạn chọn áp dụng tài liệu nào.

## 2. Phiếu đối chiếu trước khi luyện đề

Ghi năm mục: tên phiên bản/cấp; ngày và điểm thi; hình thức giấy/máy; các
phần và thời lượng; liên kết đề cương/đề mẫu mà điểm thi chỉ định. Nếu thiếu
mục nào, tìm ở thông báo hoặc hỏi điểm thi trước khi lấy một bộ đề làm mốc.
Không suy số từ yêu cầu từ số thẻ đã ôn trong ứng dụng.

Chẳng hạn một tờ ghi chú nói “cấp 2 tối đa 200 điểm”, còn trang được dẫn
nói 300: chưa cộng điểm thử theo hai bảng khác nhau. Xác định tờ ghi chú
thuộc phiên bản nào, rồi dùng một hệ thống nhất quán cho đợt thi thực tế.

## 3. Đề luyện và kỹ năng

Nghe có thể yêu cầu đối chiếu âm thanh với ảnh hoặc lựa chọn; đọc có thể
yêu cầu ghép, điền từ hoặc hiểu câu. Phần viết phải xem đúng yêu cầu của
đề mẫu, không tự coi là bài luận giống những bài tập viết mở trong track.
Đọc hướng dẫn của từng dạng, kể cả khi tên kỹ năng giống một bộ đề cũ.

Điểm luyện trong ứng dụng cho biết bạn làm bộ câu hỏi đó thế nào. Nó không
tự quy đổi thành điểm thi HSK, chứng minh nghe hiểu đoạn ghi âm thật hoặc
đánh giá phát âm/đường bút. Dùng một mẫu chính thức đúng phiên bản để làm
quen cấu trúc; dùng các bài tự viết để tìm và sửa lỗi học tập.

'''
tail='## 4. Các nhóm từ cần ưu tiên'+body.split('## 4. Các nhóm từ cần ưu tiên',1)[1]
changes=[
 ('## 5. Lộ trình 8 tuần (25 phút/ngày)','## 5. Lịch học gợi ý 8 tuần, có thể kéo dài'),
 ('| 1 | Phát âm | Pinyin, bốn thanh, biến điệu. Đọc to 20 từ đầu của HSK 1. |','| 1 | Phát âm | Pinyin, thanh điệu, biến điệu; chọn nhóm nhỏ từ có câu mẫu để đọc và ghi âm đối chiếu. |'),
 ('| 2 | HSK 1 từ vựng | Hoàn thành bộ thẻ HSK 1. Học số, thời gian, gia đình. |','| 2 | Từ quen thuộc | Học số, thời gian, gia đình; ôn thẻ đến hạn, điều chỉnh lượng từ mới theo khả năng nhớ. |'),
 ('| 4 | Ôn HSK 1 | Làm bài thi thử Nghe + Đọc HSK 1, ghi lỗi sai. |','| 4 | Ôn và sửa lỗi | Làm bài tự kiểm đã học, ghi ba loại lỗi; dành lại một buổi sửa trước khi tăng nội dung. |'),
 ('| 5 | HSK 2 từ vựng | Động từ, tính từ, danh từ đời sống. Học 8–10 từ mới mỗi ngày. |','| 5 | Từ đời sống | Động từ, tính từ, danh từ; đặt câu mới và kiểm xem hôm sau còn dùng được không. |'),
 ('| 6 | Ngữ pháp HSK 2 | 了, 过, 在/正在, 比, 离, 因为…所以…. |','| 6 | Mở rộng câu | 了, 过, 在/正在, 比, 离, 因为…所以…; học theo bài chuẩn bị và sửa lỗi thực tế. |'),
 ('| 8 | Thi thử | Làm hai đề thi thử, ôn lại thẻ sai, nghỉ ngơi trước ngày thi. |','| 8 | Đối chiếu mục tiêu | Thử một mẫu chính thức đúng phiên bản nếu đã chuẩn bị đủ; dùng kết quả để lên lịch tiếp, không mặc định đã đủ điều kiện thi. |'),
 ('Lộ trình này dựa trên khoảng 25 phút mỗi ngày: 10 phút ôn thẻ, 10 phút học nội dung mới (bài trong lộ trình hoặc bài đọc), 5 phút nói hoặc viết.','Nếu học đủ 56 ngày × 25 phút, tổng là 1.400 phút = 23 giờ 20 phút, chưa gồm buổi luyện thêm. Có thể chia 10 phút ôn, 10 phút đọc bài mới, 5 phút nói/viết. Đây là ví dụ phân bổ thời gian, không bảo đảm đạt một cấp HSK sau tám tuần; kéo dài hoặc lặp tuần khi còn lỗi.'),
 ('- Nghe lại câu mẫu trong thẻ (nút đọc), nhắc lại ngay sau khi nghe.','- Nếu trình duyệt có giọng tiếng Trung cho nút đọc thẻ, nghe rồi nhắc lại. Giọng tổng hợp là trợ giúp luyện âm, không thay toàn bộ ghi âm của đề mẫu đúng phiên bản.'),
 ('- Kiểm tra: có 很 trước tính từ? thời gian/địa điểm có đứng trước động từ?','- Kiểm tra theo mẫu đang dùng: rất/trung tính có cần 很 không; thời điểm khác thời lượng ra sao; nơi diễn ra hành động khác mẫu 住在 thế nào. Không tự thêm 很 hoặc đổi mọi nơi chốn lên trước động từ.'),
 ('2. Không để trống câu nào: không trừ điểm khi trả lời sai.','2. Kiểm cách chấm và hướng dẫn của đúng bộ đề; không lấy một quy tắc đoán đáp án của tài liệu cũ làm chính sách cho mọi phiên bản.'),
 ('- **Thi thử**: mỗi hai tuần làm một lần để đo tiến bộ.','- **Thi thử trong ứng dụng**: đo kết quả của bộ câu đang dùng; bài này không xác nhận nó khớp trọng số, âm thanh hoặc cách chấm của kỳ thi thật.'),
]
for old,new in changes:
 assert tail.count(old)==1,old
 tail=tail.replace(old,new,1)
tail+='''
## Tự kiểm kế hoạch

Bạn có bốn buổi 25 phút mỗi tuần thay vì bảy: tổng tám tuần là bao nhiêu?
Đáp: 32 buổi, 800 phút = 13 giờ 20 phút. Không chép mốc 23 giờ 20 của lịch
56 buổi sang lịch này. Cuối tuần ghi một câu đã sửa được và một lỗi còn
lặp; giữ lịch học hoặc giảm nội dung mới theo bằng chứng đó.
'''
reviewed='---\n'+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n'+prefix+tail
assert not (E/'hsk-article-review.json').exists()
doc={'status':'reviewed-draft-not-applied','slug':p.stem,'before':before,'reviewed':reviewed,'words':len(reviewed.split()),'official_snapshot_date':'2026-12-03','official_sources':['https://www.chinesetest.cn/HSK/1','https://www.chinesetest.cn/HSK/2','https://www.chinesetest.cn/hsk?lang=cn'],'framework_choice_pending':True,'limits':['The announcement route returned an empty article;no rollout date inferred.','Current public level pages are quoted as dated page descriptions;not proof of the format at every test center.','Track HSK tags,stages and mock blueprint remain unselected.']}
(E/'hsk-article-review.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(E/'final-library-drafts/hsk-exam-and-study-plan.md').write_text(reviewed,encoding='utf-8')
print(json.dumps({'words':len(reviewed.split()),'parts':[len(t.split()) for t in reviewed.split('## 4.',1)]}))
