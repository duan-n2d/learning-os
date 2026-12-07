"""Integrate six practical articles,one hobbies lesson and the stage3 checkpoint."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
ARTICLES=['food-shopping-dialogues','home-and-service-requests','city-transport-and-directions','hotel-booking-and-confirmation','work-health-and-appointments','weather-hobbies-and-descriptions']
GUIDES={
'vocab-food-home':('food-shopping-dialogues','Đọc phần gọi món, hỏi thành phần và thanh toán. Làm nhiệm vụ A trước khi xem lời giải; viết hai lượt xác nhận có đúng món/số lượng, tính tổng và tiền thừa. Nếu sai một mạo từ, ôn Akkusativ; nếu sai dữ kiện, gạch món và số lượng trước khi viết lại.'),
'vocab-home':('home-and-service-requests','Đọc quảng cáo và ghi hai cột: đã biết/cần hỏi. Làm bài căn hộ B rồi đổi sự cố sang cửa sổ phòng khách. Đầu ra: phép cộng các khoản đã nêu, hai câu hỏi và ba câu báo sự cố/xin lịch; không tự xác nhận mục chưa có trong tin.'),
'vocab-city-travel':('city-transport-and-directions','Đọc ba chặng và bảng tàu, tách giờ đến ga với giờ tàu chạy, Gleis với Bahnsteig. Làm bài đổi dữ kiện ở cuối: ghi tổng phút/giờ đến, bốn câu hành trình và hai câu hỏi. Giải thích vì sao xuống xe khác đổi xe.'),
'vocab-travel-hotel':('hotel-booking-and-confirmation','Đọc số người/số đêm, phạm vi giá và phản hồi xác nhận. Làm hồ sơ đến ngày12/rời ngày15 theo bảng giả. Đầu ra: số đêm, tổng hai lựa chọn, ba câu hỏi và trạng thái dựa đúng lời lễ tân; không biến đang kiểm tra thành đã đặt xong.'),
'vocab-work-school':('work-health-and-appointments','Đọc phần giới thiệu nghề, nơi làm việc và lịch bận/rảnh. Viết bốn câu về hồ sơ công việc giả, rồi từ chối giờ11:00 thứSáu theo bài đổi lịch và đề xuất14:00. Dùng hai câu chính để giải thích, chưa bắt dùng weil.'),
'vocab-shopping-health':('food-shopping-dialogues','Đọc phần cỡ/màu, thử đồ và hỏi giá; không làm lại nhiệm vụ gọi món của lesson ăn uống. Làm nhiệm vụ B: hỏi áo trắng cỡL, xin thử và hỏi giá. Đối chiếu lựa chọn20€ với áo xanh18€, không suy có hàng chỉ vì mình đã hỏi.'),
'vocab-health-body':('work-health-and-appointments','Đọc phần đặt lịch tại phòng khám và mô tả điều muốn nói. Đối chiếu giờ11:00 với khung rảnh10:00–11:30, viết hai câu xác nhận và đổi câu Bein sang Beine có seit gestern. Đầu ra giữ đúng ngày/giờ và tut/tun; không yêu cầu đoán bệnh hoặc liều dùng.'),
'vocab-weather-hobbies':('weather-hobbies-and-descriptions','Đọc phần danh từ/câu thời tiết và bảng dự báo giả. Viết ba câu phân biệt Regen/regnet, Schnee/schneit và Sonne scheint, rồi ghi thời tiết/nhiệt độ của hai ngày. Không dùng tháng hoặc tên mùa để tự thêm dữ kiện; phần sở thích có lesson riêng ngay sau bài này.'),
'vocab-adjectives':('weather-hobbies-and-descriptions','Đọc bảng cặp từ và phần sehr/zu. Viết năm câu vị ngữ với ist/sind, chọn tính từ theo vật/ngữ cảnh; giải thích vì sao schwer ở nhiệm vụ khác ở vali. Làm câu3 của bài đổi dữ kiện. Chưa yêu cầu tự chia đủ đuôi tính từ trước bài dạy ở bậc sau.'),
}
CHECKPOINT='''Điều kiện vào: qua mốc bậc 2 và hoàn thành mười bài chủ đề của chương. Chỉ dùng câu chính và các mẫu đã giải thích; chưa yêu cầu Perfekt/Nebensatz hoặc tự lập bảng đuôi tính từ.

Checklist:
- Tôi làm được: đổi nhu cầu thành câu hỏi và xác nhận đúng món, lượng, cỡ hoặc màu.
- Tôi làm được: tính đúng các khoản được nêu mà không tự thêm/bỏ khoản chưa biết.
- Tôi làm được: phân biệt giờ đến/khởi hành và đường tàu/sân đón khách theo bảng.
- Tôi làm được: hỏi mục chưa ghi, không biến không có thông tin thành một câu trả lời chắc chắn.
- Tôi làm được: giữ lịch bận/rảnh khi đề xuất cuộc hẹn và không tự nhận đã xác nhận.
- Tôi làm được: nói một sở thích và mô tả điều phù hợp bằng tính từ/trạng từ đã học.
- Tôi làm được: dùng lại hồ sơ Lan và lưu sản phẩm/lỗi sửa để bậc sau kể lại tình huống.

Bài tự kiểm cố định: 10 câu/12 phút, mỗi câu 1 điểm, đạt ít nhất 8/10. Các giá/lịch đều giả, chỉ tính theo dữ kiện câu hỏi.
1. Một súp5€ và một nước2€; trả10€. Tổng và tiền thừa bao nhiêu?
2. Tin căn hộ không nói thang máy. Có thể kết luận có/không có thang máy không, hay phải hỏi lại?
3. Bạn xuống xe buýt ở trạmB rồi đi bộ tới ga, không lên xe khác. Chọn từ nêu đúng thao tác xuống: umsteigen / aussteigen.
4. Bảng ghi Gleis4, BahnsteigC. Câu hỏi Von welchem Gleis? cần trả lời4 hayC?
5. Một khách ở hai đêm, giá75€/đêm, ăn sáng6€/bữa và cần hai bữa. Tổng các khoản đã nêu bao nhiêu?
6. Bạn yêu cầu đặt phòng; lễ tân chỉ nói Ich prüfe das. Trạng thái đã xác nhận hay đang chờ?
7. Lan không muốn đi dạo dưới mưa; thứBảy mưa và Lan rảnh ở nhà. Chọn lịch phù hợp: đi dạo dưới mưa / nghe nhạc ở nhà.
8. Lan cần yên tĩnh học nhưng nhạc cản trở. Điền ý quá mức: Die Musik ist ___ laut. Chọn sehr / zu.
9. ThứSáu Lan rảnh13:30–15:00. Giờ bắt đầu14:00 có nằm trong khung này không? Chưa có dữ kiện thời lượng cuộc hẹn.
10. Ich kann schwimmen nêu năng lực hay sở thích? Câu nêu thích bơi dùng Ich schwimme gern.

Mini-project nối tiếp: dùng ho-so-lan-b2, giữ Lan24tuổi/sinh viên/Hanoi, Mai và lịch thứHai; thêm bốn phiếu tình huống sau, không đổi hồ sơ gốc.
A. Quán ăn: một salad6,50€, hai bánh mì nhỏ1,50€/cái và một nước2€; trả20€. Viết yêu cầu, lượt xác nhận, tổng và tiền thừa.
B. Nhà ở: căn hộC, thuê560€, nước35€, sưởi55€, chưa gồm điện; không ghi thang máy. Lan rảnh thứSáu14:00 và muốn đề nghị xem nhà lúc đó. Viết khoản đã nêu, hỏi mục chưa rõ và xin lịch; chưa coi lời xin là đã được nhận.
C. Giao thông thứBảy: ba chặng5/18/7phút, xuất phát10:00, tàu10:45, Gleis4/BahnsteigC. Ghi giờ đến ga, khoảng chênh và hai câu hỏi về đường/trạm/đường tàu.
D. Cuộc hẹn: Lan rảnh thứNăm10:00–11:30, đề nghị gặp lúc11:00. Người nhận chỉ nói Ich frage nach. Viết lời đề nghị/nhắc lại ngày giờ và ghi đúng trạng thái.
Đầu ra: bốn phiếu có câu tiếngĐức kèm ghi chú số liệu; lưu ho-so-lan-b3 cùng hai lỗi đã sửa. Không phải bài viết dài hoặc đề thi chính thức.

Thang tự chấm20điểm: mỗi phiếu5điểm gồm ba dữ kiện chính đúng(3đ), một câu hỏi/yêu cầu phù hợp(1đ), câu hiểu được và có khung đã học đúng(1đ). Qua mốc cần sản phẩm ít nhất16/20 và bài kiểm ít nhất8/10. Bắt buộc không đảo người/ngày giờ, không gọi chờ trả lời là đã xác nhận và không tự thêm thang máy/điện vào thông tin có sẵn.
Tham chiếu: A tổng11,50€, tiền thừa8,50€; B các khoản đã nêu650€, chưa gồm điện, thang máy chưa biết và giờ xem nhà mới là đề nghị; C đến10:30, chênh15phút, Gleis4; D giờ11:00 phù hợp khung bắt đầu nhưng trạng thái vẫn chờ phản hồi.
Gợi ý nếu kẹt: gạch mỗi dữ kiện, viết câu hỏi theo mẫu trong đúng bài chủ đề, kiểm số riêng rồi mới nối các lượt hội thoại. Làm lại một phiếu với dữ kiện đổi; không chỉ chép mẫu. Giữ sản phẩm để bậc4 kể tình huống và lý do thay đổi bằng kiến thức mới.

Đáp án bài kiểm:
1. Tổng7€, tiền thừa3€.
2. Phải hỏi lại; tin chưa cho kết luận có/không.
3. aussteigen, xuống phương tiện; umsteigen là đổi phương tiện/chuyến.
4. Gleis4; C là Bahnsteig theo cột.
5. 162€: hai lần75 và hai lần6.
6. Đang chờ, mới có lời kiểm tra.
7. Nghe nhạc ở nhà, giữ điều kiện không đi dưới mưa.
8. zu, quá mức phù hợp để học.
9. Có,14:00 nằm trong13:30–15:00; chưa kết luận về thời điểm kết thúc.
10. Năng lực, không tự kết luận người đó thích bơi.

Nếu chưa đạt: câu1 ôn “Ăn uống và nhà hàng”; câu2 ôn “Nhà ở, phòng và đồ đạc”; câu3–4 ôn “Thành phố và giao thông”; câu5–6 ôn “Du lịch và khách sạn”; câu7/10 ôn “Thời tiết và bốn mùa”/“Sở thích và hoạt động lúc rảnh”; câu8 ôn “Tính từ và trạng từ thiết yếu”; câu9 ôn “Công việc và học tập”. Với sản phẩm, quay lại đúng bài có mẫu của phiếu sai.
25phút mốc gồm12phút kiểm,5phút đối chiếu và8phút ghi lỗi. Mini-project làm ở phiên thực hành riêng khoảng60–90phút, không cộng lẫn vào25phút học. Deck giao tiếp dùng ôn những mẫu hiện tại đã học; các phần quá khứ để sau. Bài ngẫu nhiên toàn từ vựng chưa lọc theo bậc, không thay bài tự kiểm cố định và không tự động chấm sản phẩm.
'''
def main():
    target=E/'b3-path-review.json';assert not target.exists(),'Already applied';p=R/'path.yaml';text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);after=copy.deepcopy(before)
    previous=json.loads((E/'b2-path-review.json').read_text(encoding='utf-8'));assert before==previous['after'];ch=next(c for c in after['chapters'] if c['id']=='topics')
    titles={slug:yaml.safe_load((R/'library'/(slug+'.md')).read_text(encoding='utf-8').split('---',2)[1])['title'] for slug in ARTICLES}
    for lesson in ch['lessons']:
        slug,guide=GUIDES[lesson['id']];lesson['guide']='Chuẩn bị: đã học các mốc nền tảng và cách/khung động từ của bậc2. '+guide+'\n25phút dành đọc phần liên quan và thử mẫu; dành thêm25–40phút thực hành đổi dữ kiện ở buổi khác.\n';lesson['resources'].insert(0,dict(title=titles[slug],url='/library/de/'+slug))
        if lesson['id']=='vocab-weather-hobbies':lesson['title']='Thời tiết và bốn mùa'
    weather_index=next(i for i,l in enumerate(ch['lessons']) if l['id']=='vocab-weather-hobbies');slug='weather-hobbies-and-descriptions'
    ch['lessons'].insert(weather_index+1,dict(id='vocab-hobbies',title='Sở thích và hoạt động lúc rảnh',minutes=25,guide='Chuẩn bị: biết bảng thời tiết ở bài trước. Đọc phần gern/lieber/am liebsten và chọn hoạt động; ôn deck sở thích. Viết hai sở thích theo hồ sơ và làm câu1–2 của bài đổi dữ kiện. Chỉ kết luận nhận lời mời khi có phản hồi; không bắt dùng Perfekt hoặc mệnh đề phụ.\n25phút đọc/thử mẫu; thêm30phút đổi lịch và luyện lượt hỏi/đáp ở phiên thực hành riêng.\n',resources=[dict(title=titles[slug],url='/library/de/'+slug)],deck='de-hobbies',domain='vocabulary'))
    ch['lessons'].append(dict(id='topics-checkpoint',title='Mốc: Bậc 3 — Tình huống đời sống',minutes=25,guide=CHECKPOINT,resources=[dict(title=titles[s],url='/library/de/'+s) for s in ARTICLES],deck='de-phrases-a2',domain='vocabulary'))
    # Give Markdown natural break points without altering times or stage identifiers.
    import re
    for l in ch['lessons']:
        s=l['guide'];s=re.sub(r'(?<=[^\W\d_Bb])(?=\d)|(?<=\d)(?=[^\W\d_])',' ',s);s=re.sub(r'(?<=;)(?=\S)',' ',s);l['guide']=s
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest();p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    result=dict(status='applied-no-seed',before=before,after=after,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),existing_ids_preserved=32,new_ids=['vocab-hobbies','topics-checkpoint'],changed_guide_ids=list(GUIDES),changed_title_ids=['vocab-weather-hobbies'],new_library=[dict(slug=s,sha256=hashlib.sha256((R/'library'/(s+'.md')).read_bytes()).hexdigest()) for s in ARTICLES],seeded=False,deployed=False)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('B3:6articles integrated;34lessons/850minutes;32prior IDs retained.')
if __name__=='__main__':main()
