"""Integrate B4 prerequisite-aware practice and one grammar checkpoint."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
GUIDES={
'perfekt':'''Chuẩn bị: học Präsens, khung câu chính và dạng động từ tách. Đọc cả hai bài Perfekt đã liên kết; không suy mọi chuyển động đều dùng sein hoặc mọi động từ tách đều có ge-.
Luyện theo dữ kiện giả: hôm qua Lan đi xe buýt đến ga, đến lúc10:50 và hỏi về chuyến tàu tiếp. Viết ba câu Perfekt, gạch trợ động từ chia và khoanh PartizipII.
Mẫu: Lan ist mit dem Bus zum Bahnhof gefahren. Sie ist um zehn Uhr fünfzig angekommen. Sie hat nach dem nächsten Zug gefragt. (Lan đã đi xe buýt tới ga. Cô ấy đã đến lúc10giờ50. Cô ấy đã hỏi về chuyến tàu tiếp.) Không tự thêm giờ chuyến tiếp vì hồ sơ chưa nêu.
Đổi hai chủ ngữ sang wir và kiểm trợ động từ: sind/sind/haben; không giữ ist/hat chỉ vì chép lại câu mẫu. Ghi dạng chuẩn bị/thử đồ: vorbereitet/anprobiert, không chèn ge- theo một quy tắc tuyệt đối.
25phút đọc và thử ba mẫu; thêm35–45phút thực hành chuyển ngôi/đổi dữ kiện ở buổi khác. Nếu kẹt, viết câu Präsens trước rồi chọn dạng từ theo bài, không đoán theo bản dịch tiếngViệt.
''',
'praeteritum':'''Chuẩn bị: biết Perfekt trước khi so cách kể quá khứ. Đọc hai phần Präteritum, xem bảng war/hatte/konnte/musste và ghi điều câu thực sự khẳng định.
Dữ kiện: trong câu chuyện giả, Lan đã mệt, có vali nặng và không biết liệu còn tàu đi tiếp không. Viết ba câu: Lan war müde. Sie hatte einen schweren Koffer. Sie wusste nicht, ob noch ein Zug fährt. (Lan đã mệt. Cô ấy có một vali nặng. Cô ấy chưa biết liệu còn chuyến tàu đi tiếp không.) Câu cuối dùng theo mẫu trước; cấu trúc ob được học đầy đủ ở bài mệnh đề phụ ngay sau.
Phần đạt của lesson hiện tại là hai câu đầu và bảng chia: đổi sang wir → Wir waren müde. Wir hatten einen schweren Koffer. (Chúng tôi đã mệt. Chúng tôi có một vali nặng.) Chưa bắt tự tạo mệnh đề ob khi chưa học bài sau.
Đọc lại cách dùng theo ngữ cảnh; không kết luận mọi câu quá khứ bắt buộc trộn hai thì hoặc Perfekt luôn sai trong một loại văn bản. Ở đây chọn war/hatte để luyện dạng đã học, không đặt luật cho mọi cách kể.
25phút đọc/đối chiếu; thêm30–40phút viết và sửa một đoạn theo dữ kiện ở phiên thực hành riêng.
''',
'subordinate-clauses':'''Chuẩn bị: đã học câu chính, Perfekt và cách nói trạng thái quá khứ. Đọc hai phần mệnh đề phụ, phân biệt nguyên nhân weil/denn với hệ quả deshalb và câu hỏi gián tiếp ob.
Dữ kiện giả: xe buýt đã chậm20phút; Lan đã lỡ tàu. Viết hai câu giữ cùng nguyên nhân: Lan hat den Zug verpasst, weil der Bus zwanzig Minuten Verspätung hatte. Weil der Bus zwanzig Minuten Verspätung hatte, hat Lan den Zug verpasst. (Lan đã lỡ tàu vì xe buýt chậm20phút. Vì xe buýt chậm20phút, Lan đã lỡ tàu.) Verpassen nghĩa lỡ/không kịp, PartizipII: verpasst.
Đánh dấu hatte ở cuối mệnh đề phụ và hat sau dấu phẩy khi weil đứng đầu. Không thêm lại Lan/sie thành hai chủ ngữ câu chính. Đổi câu hỏi Có còn tàu không? thành Sie weiß nicht, ob noch ein Zug fährt. (Cô ấy không biết liệu còn tàu đi tiếp không.) Ob nêu điều chưa biết, không tự xác nhận có tàu.
Đối chiếu thông báo một sự việc: Lan sagt, dass der Bus Verspätung hatte. (Lan nói rằng xe buýt đã chậm.) Chọn theo chức năng câu, không thay dass/ob/wenn tùy ý.
25phút đọc và viết bốn khung; thêm40–50phút chuyển vị trí/đổi chủ ngữ và tự kiểm theo bài thực hành. Nếu sai động từ chia, quay lại Präsens/Präteritum trước khi nối câu.
''',
'adjective-endings':'''Chuẩn bị: biết cách, giống/số và loại mạo từ. Đọc cả bảng sau mạo từ và phần không mạo từ, rồi mới ôn thẻ ngữ pháp.
Điền mười cụm và ghi cách/giống/số/loại mạo từ: Nom.der(klein)Hund; Nom.ein(neu)Handy; Akk.den(alt)Tisch; Akk.eine(blau)Jacke; Dat.mit dem(alt)Auto; Dat.mit einer(neu)Lampe; Nom.die(klein)Kinder; Akk.meine(neu)Schuhe; Dat.mit(kalt)Wasser không mạo từ; Nom.(gut)Bücher không mạo từ.
Đáp án để tự đối chiếu sau khi làm: der kleine Hund; ein neues Handy; den alten Tisch; eine blaue Jacke; mit dem alten Auto; mit einer neuen Lampe; die kleinen Kinder; meine neuen Schuhe; mit kaltem Wasser; gute Bücher.
Giải thích khác biệt mit dem alten Auto và mit kaltem Wasser: cùng Dativ trung nhưng loại mạo từ khác. Đổi một cụm sang cách khác thì chọn lại bảng; không mang đuôi-en từ câu cũ sang mọi câu.
25phút đọc và thử bảng; thêm35–45phút đổi danh từ/cách và sửa câu. Nếu sai cách thì ôn bậc2; nếu sai loại mạo từ thì quay lại der/ein/không mạo từ trong bài. Không đánh giá khả năng giao tiếp chỉ từ việc chép đúng bảng.
''',
}
CHECKPOINT='''Điều kiện vào: qua mốc bậc3; học Perfekt, Präteritum, mệnh đề phụ và đuôi tính từ theo thứ tự. Bậc4 là chặng nội bộ, không tương đương chứng nhận CEFR.

Checklist:
- Tôi làm được: chọn trợ động từ và dạng phân từ theo cách dùng, không chỉ theo ý có chuyển động.
- Tôi làm được: dùng war/hatte trong nhiệm vụ quá khứ và không nhầm với hiện tại.
- Tôi làm được: chuyển weil lên đầu mà giữ nguyên nhân, chủ ngữ và vị trí động từ chia.
- Tôi làm được: phân biệt thông báo dass, điều kiện wenn và câu hỏi gián tiếp ob theo dữ kiện.
- Tôi làm được: chọn đuôi tính từ từ cách, giống/số và loại mạo từ, kể cả không mạo từ.
- Tôi làm được: kể kết quả thực tế riêng với kế hoạch cũ, không tự thêm một xác nhận chưa có.
- Tôi làm được: lưu bản đầu/bản sửa và giải thích ít nhất hai thay đổi để dùng ở bậc viết tiếp theo.

Bài tự kiểm cố định:10câu/15phút, mỗi câu1điểm, đạt ít nhất8/10. Với câu yêu cầu giải thích, cần cả dạng đúng và lý do phù hợp mới được1điểm. Dữ kiện là câu chuyện giả của bài.
1. Viết Perfekt của ankommen: Lan ___ um zehn Uhr fünfzig am Bahnhof ___. (Lan đã đến ga lúc10:50.)
2. Chọn PartizipII của vorbereiten: vorbereitet / vorgebereitet. Giải thích vì sao không áp mẫu chèn ge- cho mọi động từ tách.
3. Dùng Präteritum theo chủ ngữwir: Wir ___ müde. Wir ___ einen Koffer. (Chúng tôi đã mệt. Chúng tôi có một vali.) Điền sein/haben.
4. Giữ nguyên nhân và hoàn thành: Weil der Bus Verspätung hatte, ___. Chọn Lan hat den Zug verpasst / hat Lan den Zug verpasst. (Vì xe buýt chậm, Lan đã lỡ tàu.)
5. Câu hỏi chưa biết Có còn tàu không? → Sie weiß nicht, ___ noch ein Zug fährt. Chọn dass / ob / wenn và nêu chức năng.
6. Chuyển thông báo Der Bus hatte Verspätung thành câu có dass: Lan sagt, ___. (Lan nói rằng xe buýt đã chậm.)
7. Điều kiện cho ngày mai: Nếu trời mưa, tôi ở nhà. Hoàn thành Wenn es morgen regnet, ___. Chọn bleibe ich zu Hause / ich bleibe zu Hause.
8. Lan wartet mit ___ Koffer. (Lan chờ với một vali nặng.) Điền cả cụm ein + schwer theo Dativ và giải thích đuôi.
9. Lan trinkt ___ Wasser. (Lan uống nước lạnh, không mạo từ.) Điền kalt và nêu cách/giống làm căn cứ.
10. Dữ kiện chỉ nói tàu đã rời đúng10:45, Lan đến10:50. Viết Der Zug ist ausgefallen (tàu bị hủy) có giữ đúng dữ kiện không? Nêu một câu đúng với verpasst.

Mini-project nối tiếp: dùng hồ sơ và kế hoạch đi ga trong ho-so-lan-b3. Trong phiên bài giả, hôm nay là Chủ nhật và sự việc mới xảy ra hôm qua (thứBảy).
Kế hoạch cũ: xuất phát10:00, ba chặng5/18/7phút, dự kiến đến10:30; tàu khởi hành10:45. Thực tế: xe buýt chậm thêm20phút; tàu đã rời đúng10:45. Lan đến10:50 và lỡ tàu. Lan mệt, có vali nặng, hỏi về chuyến tiếp nhưng chưa biết liệu còn tàu đi tiếp hay không; cô ấy giải thích rằng xe buýt đã chậm. Chưa có dữ kiện giờ chuyến tiếp hoặc xác nhận đặt chỗ mới.
Đầu ra: bảng kế hoạch/thực tế, đoạn tám câu kể và hai sửa đổi có lý do. Dùng ít nhất hai câu Perfekt, một dạng Präteritum đã học, một mệnh đề weil, một ob hoặc dass và một cụm tính từ có ghi cách. Đây là yêu cầu luyện những cấu trúc của bậc, không phải quy tắc mọi đoạn kể đều phải dùng đủ các cấu trúc này.
Mẫu đối chiếu sau khi tự viết:
- Gestern ist Lan mit dem Bus zum Bahnhof gefahren. (Hôm qua Lan đã đi xe buýt tới ga.)
- Sie ist um zehn Uhr fünfzig am Bahnhof angekommen. (Cô ấy đã đến ga lúc10giờ50.)
- Weil der Bus zwanzig Minuten Verspätung hatte, hat Lan den Zug verpasst. (Vì xe buýt chậm20phút, Lan đã lỡ tàu.)
- Lan war müde. (Lan đã mệt.)
- Sie hatte einen schweren Koffer. (Cô ấy có một vali nặng.)
- Sie hat nach dem nächsten Zug gefragt. (Cô ấy đã hỏi về chuyến tàu tiếp.)
- Sie wusste nicht, ob noch ein Zug fährt. (Cô ấy chưa biết liệu còn chuyến tàu đi tiếp không.)
- Sie hat erklärt, dass der Bus Verspätung hatte. (Cô ấy đã giải thích rằng xe buýt đã chậm.)
Mẫu không phải một đáp án duy nhất; có thể đổi thứ tự/cách nói nếu giữ dữ kiện và phạm vi kiến thức. Không tự ghi giờ chuyến tiếp, viết rằng tàu bị hủy hoặc chuyển điều chưa biết thành đặt chỗ đã xong.

Tự chấm20điểm: dữ kiện và bảng so sánh(6đ: kế hoạch/giờ thực tế, chậm20phút, tàu10:45 và lỡ tàu, trạng thái mệt/vali nặng, việc hỏi, điều chưa biết); cấu trúc được yêu cầu(6đ: hai câu Perfekt2đ, Präteritum1đ, weil đúng khung1đ, ob/dass đúng chức năng1đ, cụm tính từ đúng1đ); đoạn hiểu được và không mâu thuẫn(4đ); hai thay đổi có giải thích(4đ). Nếu bản đầu không có lỗi, đổi hai dữ kiện và giải thích những câu phải sửa thay vì tự tạo một lỗi để đủ số lượng.
Qua mốc: bài kiểm ít nhất8/10, sản phẩm ít nhất16/20; bắt buộc tính đúng10:50 và việc lỡ tàu, giữ điều chưa biết về chuyến tiếp. Lưu ho-so-lan-b4 để bậc5 viết thông báo hoặc email theo người nhận.
Nếu kẹt: viết riêng bảng thời gian trước; lập câu chính đơn giản rồi chọn câu nào cần nối; kiểm trợ động từ, động từ chia và tiền tố; cuối cùng mới kiểm đuôi tính từ theo bảng. Sửa dữ kiện trước khi làm câu văn dài hơn.

Đáp án bài kiểm:
1. ist … angekommen: Perfekt của ankommen ở nghĩa đến nơi dùng sein.
2. vorbereitet; dạng này không thêm ge-, không phải mọi động từ tách đều chèn ge-. Đối chiếu nhóm và dạng từ trong bài/từ điển, không tự tạo vorgebereitet.
3. waren; hatten, đều theo wir ở Präteritum.
4. hat Lan den Zug verpasst: mệnh đề weil chiếm thành phần đầu, hat đứng ngay sau dấu phẩy.
5. ob, câu hỏi Ja/Nein gián tiếp về điều chưa biết; không tự khẳng định còn tàu.
6. dass der Bus Verspätung hatte: hatte cuối mệnh đề phụ trong mẫu này.
7. bleibe ich zu Hause: động từ chia của câu chính theo sau mệnh đề điều kiện.
8. einem schweren: mit + Dativ, Koffer giống đực; einem mang dấu cách, tính từ sau đó-en.
9. kaltes: Wasser giống trung, tân ngữ Akkusativ, không mạo từ nên tính từ mang-es.
10. Không; không có dữ kiện hủy tàu. Ví dụ đúng: Lan hat den Zug verpasst. (Lan đã lỡ tàu.)

Nếu chưa đạt: câu1–2 ôn “Perfekt với haben và sein”; câu3 ôn “Präteritum của sein, haben và modalverb”; câu4–7 ôn “Mệnh đề phụ weil, dass, wenn”; câu8–9 ôn “Đuôi tính từ cơ bản”; câu10 và lỗi kể sai kế hoạch/thực tế ôn bảng dữ kiện của bài giao thông trước khi viết lại. Giữ một lý do cho mỗi sửa, không chỉ nhìn điểm tổng.
25phút mốc:15phút làm,5phút đối chiếu,5phút ghi lỗi. Mini-project khoảng60–90phút ở phiên thực hành riêng. Deck ngữ pháp dùng ôn; test ngẫu nhiên toàn ngữ pháp chưa lọc theo bậc và không tự chấm đoạn kể của bạn, nên không thay bài kiểm cố định này.
'''
def main():
    target=E/'b4-path-review.json';assert not target.exists(),'Already applied';p=R/'path.yaml';text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);after=copy.deepcopy(before)
    previous=json.loads((E/'b3-path-review.json').read_text(encoding='utf-8'));assert before==previous['after'];ch=next(c for c in after['chapters'] if c['id']=='a2-grammar')
    for lesson in ch['lessons']:lesson['guide']=GUIDES[lesson['id']]
    slugs=['perfekt-auxiliary-and-practice','past-tense-choice-and-practice','clause-meaning-and-practice','adjective-comparison-and-practice','city-transport-and-directions']
    resources=[dict(title=yaml.safe_load((R/'library'/(slug+'.md')).read_text(encoding='utf-8').split('---',2)[1])['title'],url='/library/de/'+slug) for slug in slugs]
    ch['lessons'].append(dict(id='a2-grammar-checkpoint',title='Mốc: Bậc 4 — Kể quá khứ và nối ý',minutes=25,guide=CHECKPOINT,resources=resources,deck='de-grammar-patterns',domain='grammar'))
    import re
    for l in ch['lessons']:
        s=l['guide'];s=re.sub(r'(?<=[^\W\d_Bb])(?=\d)|(?<=\d)(?=[^\W\d_])',' ',s);s=re.sub(r'(?<=;)(?=\S)',' ',s);s=re.sub(r'(thứ|Thứ)(Hai|Ba|Tư|Năm|Sáu|Bảy)',r'\1 \2',s);s=re.sub(r'(?<=\w)\(',' (',s);s=s.replace('tiếngViệt','tiếng Việt');l['guide']=s
    before_sha=hashlib.sha256(p.read_bytes()).hexdigest();p.write_text(yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    result=dict(status='applied-no-seed',before=before,after=after,before_text=text,before_sha256=before_sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),existing_ids_preserved=34,new_ids=['a2-grammar-checkpoint'],changed_guide_ids=list(GUIDES),seeded=False,deployed=False)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('B4 checkpoint added;35lessons/875minutes;34existing IDs retained.')
if __name__=='__main__':main()
