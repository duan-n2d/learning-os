"""Human-authored row mapping; count additive difficulty gaps without editing the bank."""
from pathlib import Path
from collections import Counter
import hashlib,json,math,yaml
from bank_batches import applied_batches,current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
# One primary stage per question; subsequent stages can reuse it after prerequisites.
# (stage, remediation path lesson, measured construct / prerequisite rationale)
G=[
('B2','cases-overview','Tân ngữ giống đực Akkusativ với sehen; cần học cách trước.'),
('B2','cases-overview','Người nhận Dativ với geben, khác vật được đưa.'),
('B2','prepositions','Chọn mit theo phương tiện; cần nhóm giới từ Dativ.'),
('B4','perfekt','Chọn trợ động từ Perfekt với aufstehen, không chỉ chia Präsens.'),
('B4','praeteritum','Dạng waren theo wir trong ngữ cảnh quá khứ.'),
('B4','subordinate-clauses','Ob cho câu hỏi gián tiếp, động từ ở cuối.'),
('B4','subordinate-clauses','Weil theo nghĩa nguyên nhân và khung động từ cuối.'),
('B4','subordinate-clauses','Deshalb theo hệ quả và V2; đối chiếu với weil.'),
('B1','verb-position','Đưa Morgen lên đầu câu và giữ V2; đây là Q9 đã duyệt.'),
('B1','verb-position','Lời yêu cầu cho du được dạy trong bài khung câu/lời yêu cầu; đây là Q10 đã duyệt.'),
('B2','separable-verbs','Anrufen tách tiền tố trong câu chính.'),
('B4','perfekt','Tạo Partizip II gemacht; không dùng làm kiểm nền Präsens.'),
('B4','perfekt','Nhớ dạng bất quy tắc geschrieben trong khung Perfekt.'),
('B4','perfekt','Partizip II động từ tách aufgestanden.'),
('B4','perfekt','Bezahlt không thêm ge-; phân biệt tiền tố không tách.'),
('B2','modal-verbs','Dürfen trong lời cấm, phân biệt với nghĩa muốn/phải.'),
('B2','negation','Keine Zeit: phủ định danh từ và dạng giống cái.'),
('B2','negation','Nicht trước tính từ vị ngữ müde.'),
('B4','adjective-endings','Đuôi tính từ sau ein với Auto giống trung.'),
('B4','adjective-endings','Đuôi tính từ ở Akkusativ giống đực sau einen.'),
('B4','adjective-endings','Đuôi sau der ở Nominativ giống đực.'),
('B2','prepositions','Đối chiếu đích đến với nơi diễn ra; stem còn chờ làm rõ nên không dùng qua mốc.'),
('B2','prepositions','Vị trí của sách với auf + Dativ.'),
('B2','prepositions','Hướng đặt đèn cần phân biệt cách; stem còn chờ làm rõ.'),
('B4','perfekt','Cần chốt Perfekt thay vì Plusquamperfekt; stem còn chờ duyệt.'),
('B2','personal-pronouns','Đại từ người nhận ihm ở Dativ.'),
('B2','personal-pronouns','Đại từ sie quy chiếu Lena ở Akkusativ.'),
('B2','separable-verbs','Aussehen tách tiền tố và đổi nguyên âm du siehst.'),
('B2','cases-overview','Chọn nhiều cụm danh từ đúng sau haben; kiểm Akkusativ.'),
('B2','prepositions','Nhận diện mit/bei luôn dùng Dativ trong nhóm đã học.'),
('B4','praeteritum','Tạo war theo ich ở Präteritum.'),
('B1','present-sein-haben','Hat theo er trong Präsens haben.'),
('B2','cases-overview','Một chị/em gái: eine ở Akkusativ giống cái sau haben.'),
('B1','present-sein-haben','Mẫu tự giới thiệu aus Vietnam đã dạy; chưa kiểm toàn bộ giới từ Dativ.'),
('B2','modal-verbs','Sau kann dùng nguyên mẫu anrufen, không tách như câu Präsens đơn.'),
('B4','subordinate-clauses','Hiện vẫn kiểm ob như Q6; chờ duyệt thay bằng als, không tính là mục tiêu độc lập đã xử lý.'),
('B4','subordinate-clauses','Mệnh đề weil có modal: nguyên mẫu trước động từ chia cuối.'),
('B4','perfekt','Besuchen dùng haben trong mẫu kể việc đã làm.'),
('B4','perfekt','Partizip II bất quy tắc gelesen.'),
('B4','praeteritum','Konnte quá khứ khác könnte Konjunktiv II và kann hiện tại.'),
('B4','adjective-endings','Đuôi blaue sau eine ở Akkusativ giống cái.'),
('B2','negation','Nicht phủ định cụm có từ sở hữu meine Tasche.'),
('B2','negation','Kein Auto, phân biệt đuôi theo giống/cách.'),
('B2','personal-pronouns','Gehören với mir; học động từ Dativ trước.'),
('B2','prepositions','Đích đưa điện thoại vào túi; stem chờ làm rõ.'),
('B2','negation','Doch bác bỏ phủ định trong câu hỏi, không chỉ điền kein/nicht.'),
]
V=[
('B1','gender-plural','Mädchen và giống danh từ đã có trong deck gia đình.'),
('B1','gender-plural','Số nhiều Kinder theo danh từ gia đình.'),
('B3','vocab-food-home','Äpfel theo từ vựng đồ ăn; không mặc định người học đã biết danh từ này ở mốc nền.'),
('B1','gender-plural','Frauen: dạng số nhiều trong chủ đề gia đình.'),
('B3','vocab-home','Giống của Küche so với đồ vật trong nhà; cần các từ thuộc chủ đề nhà.'),
('B3','vocab-adjectives','Teuer/billig trong đối chiếu giá.'),
('B3','vocab-adjectives','Leise/laut, nghĩa đối lập theo thuộc tính âm thanh.'),
('B3','vocab-home','Kühlschrank thuộc đồ dùng trong nhà.'),
('B1','numbers-time','Viertel vor tám là 07:45 theo bài số/giờ.'),
('B1','numbers-time','Halb vier là 03:30; không suy từ cách nói tiếng Việt.'),
('B1','numbers-time','Thứ tự ngày: sau Montag là Dienstag.'),
('B3','vocab-food-home','Käse là đồ ăn đi với Brot trong tình huống.'),
('B3','vocab-weather-hobbies','Nghĩa kalt nhưng stem gán mùa chưa đủ chắc; chờ duyệt dùng nhiệt độ cụ thể.'),
('B1','gender-plural','Onkel trong quan hệ gia đình; không cần câu phức tự tạo.'),
('B3','vocab-food-home','Rechnung theo nghĩa hóa đơn; khác nhiệm vụ dùng lời xin hóa đơn ở Q30.'),
('B2','separable-verbs','Nghĩa động từ tách aufstehen trước khi chuyển sang Perfekt.'),
('B3','vocab-health-body','Từ Apotheke trong tình huống ngôn ngữ; không đánh giá lựa chọn thuốc.'),
('B3','vocab-travel-hotel','Einzelzimmer theo số người đặt phòng.'),
('B3','vocab-health-body','Từ Arzt theo tình huống giả; không phải phân loại bệnh hay tư vấn khám.'),
('B3','vocab-city-travel','Fahrkarte theo mục đích đi tàu; stem hiện còn cho phép đồ bán khác ở ga nên chờ duyệt.'),
('B3','vocab-city-travel','Nhận diện lời chỉ đường phù hợp câu hỏi.'),
('B3','vocab-shopping-health','Phân nhóm Mantel là quần áo, cần chủ đề mua sắm.'),
('B3','vocab-weather-hobbies','Phân nhóm mùa với Herd; nhãn đã sửa từ3 sang1 vì chỉ nhận diện nhóm từ quen thuộc.'),
('B1','gender-plural','Ledig là tình trạng chưa kết hôn trong deck gia đình.'),
('B4','perfekt','Sich verspätet trong câu quá khứ; sau khi học Perfekt mới kiểm đủ mẫu.'),
('B3','vocab-home','Wohnung theo chủ đề nhà ở.'),
('B3','vocab-adjectives','Groß/klein là cặp nghĩa đối lập; không tự nâng thành bài so sánh hơn.'),
('B1','numbers-time','Hiện vẫn là thứ tự ngày cho đáp án Dienstag như Q11; chờ duyệt thay nhiệm vụ tính ngày.'),
('B1','gender-plural','Großmutter trong sơ đồ quan hệ gia đình.'),
('B3','vocab-food-home','Chọn lời xin Rechnung cuối bữa; tác vụ sử dụng, không chỉ dịch từ như Q15.'),
('B3','vocab-shopping-health','Einkaufen theo hoạt động mua sắm.'),
('B3','vocab-health-body','Nhận diện danh từ Tablette theo từ vựng; không xem câu là chỉ định điều trị.'),
('B3','vocab-city-travel','Gleis theo vị trí tàu khởi hành, phân biệt với Bahnsteig.'),
('B1','gender-plural','Lehrer giống đực trong bài giống danh từ/giới thiệu nghề.'),
('B1','gender-plural','Số nhiều Autos theo nhóm-s đã học.'),
('B1','numbers-time','Viertel nach sieben là07:15 theo bài số/giờ.'),
('B3','vocab-work-school','Urlaub theo lịch nghỉ/công việc.'),
('B3','vocab-weather-hobbies','Heiß và thời tiết; stem chưa có nhiệt độ/địa điểm nên chờ duyệt.'),
]
READ=[
('vocab-weather-hobbies','Thời tiết trong thư có Perfekt/Präteritum; ôn đầy đủ văn bản sau bậc4.'),
('perfekt','Phân biệt việc đã làm hôm qua với dự định trong thư.'),
('reading-practice','Lời đề nghị bữa sáng khác việc đã diễn ra; đọc chức năng câu.'),
('numbers-time','Đọc khung giờ thư viện, nhưng toàn thông báo còn có câu Wer... và từ vựng mượn sách.'),
('reading-practice','Thời lượng mượn khác phí theo tuần; cần đọc chủ thể/con số đúng.'),
('reading-practice','Phí đăng ký theo năm, không phải phí trễ hạn.'),
('vocab-home','Quảng cáo nhà: số phòng khác tầng; toàn tin có quy ước nhà ở.'),
('negation','Phạm vi không thú nuôi; hiện có câu trùng mục tiêu Q33 chờ thay.'),
('reading-practice','Giờ được gọi điện khác ngày nhà trống; không suy là giờ xem nhà.'),
('vocab-home','Chọn nhiều tiện nghi: ban công căn hộ, thang máy trong tòa nhà; không thêm vườn/garage.'),
('subordinate-clauses','Lý do hủy cuộc họp trong mệnh đề weil; sau khi học cấu trúc.'),
('reading-practice','Lịch thay thế khác lịch cũ bị hủy.'),
('reading-practice','Yêu cầu mang báo cáo theo người nhận số nhiều.'),
('vocab-weather-hobbies','Gắn vùng địa lý với nắng, không lấy dự báo cuối tuần thay ngày mai.'),
('reading-practice','Mốc nhiệt độ miền Nam khác dải nhiệt cuối tuần.'),
('reading-practice','So sánh kühler và dự báo tương lai trong cả đoạn.'),
('vocab-travel-hotel','Giờ kết thúc ăn sáng khác giờ trả phòng.'),
('vocab-travel-hotel','WLAN miễn phí khác chỗ đỗ xe có phí.'),
('reading-practice','Khung giờ bể bơi khác các khung trong cùng thông báo khách sạn.'),
('reading-practice','Đếm hai ngày học mỗi tuần, không nhầm tổng mười tuần.'),
('reading-practice','Sách nằm trong giá, không tự suy bữa ăn hoặc kỳ thi.'),
('reading-practice','Giờ đăng ký trực tiếp khác giờ học buổi tối.'),
('subordinate-clauses','Nếu mưa thì đổi địa điểm: cần wenn trước khi dùng văn bản qua mốc.'),
('reading-practice','Nur etwas zu trinken là giới hạn vật mang theo.'),
('reading-practice','Hạn trả lời khác ngày sinh nhật hoặc giờ tiệc.'),
('reading-practice','Chiều thứTư đóng trong thông báo giờ của phòng khám giả; không phải thông tin cơ sở thật.'),
('reading-practice','Cách đặt lịch theo thông báo: điện thoại, không suy cuối tuần.'),
('reading-practice','Đọc yêu cầu trong thông báo giả, không đánh giá xử trí y tế thực tế.'),
('subordinate-clauses','Lý do từ chối có weil; không đổi sang lý do công việc chưa nêu.'),
('reading-practice','Nhận diện đề nghị gặp ở café, không biến thành lịch đã xác nhận.'),
('reading-practice','Ngày rảnh được nêu riêng với ngày không thể dự tiệc.'),
('vocab-home','Giá thuê phòng khác diện tích và ngày trống; warm chưa đủ để suy mọi khoản phí.'),
('negation','Hiện kiểm không thú nuôi như Q8; chờ duyệt thay câu hỏi về không gian chung.'),
('reading-practice','Ngày phòng trống khác diện tích/số tiền.'),
('reading-practice','Giá theo kg táo khác các hàng khác và ngưỡng giao miễn phí.'),
('reading-practice','Ab20 euro bao gồm đúng20; không tự hiểu phải lớn hơn20.'),
('reading-practice','Lý do đến muộn là tàu chậm; không tự thêm bệnh hoặc ngủ quên.'),
('subordinate-clauses','Yêu cầu chuyển thông tin cho sếp có dass; không đồng nghĩa hủy cuộc họp.'),
]
# Minimum independent inventory by primary stage/domain. B6 adds integration tasks,
# not copies of earlier items. Percentages are local difficulty, not CEFR levels.
RATIOS={'B1':(70,30,0),'B2':(50,40,10),'B3':(20,60,20),'B4':(20,60,20),'B5':(20,60,20),'B6':(10,40,50)}
FLOORS={('B1','grammar'):10,('B1','vocabulary'):20,('B2','grammar'):30,('B2','vocabulary'):10,
('B3','grammar'):10,('B3','vocabulary'):30,('B3','reading'):10,
('B4','grammar'):30,('B4','vocabulary'):10,('B4','reading'):10,
('B5','reading'):30,('B5','writing'):10,
('B6','grammar'):10,('B6','vocabulary'):10,('B6','reading'):10,('B6','writing'):10}
def main():
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));lesson_ids={l['id'] for c in path['chapters'] for l in c['lessons']}
    pending=json.loads((E/'pending-bank-stem-replacements.json').read_text(encoding='utf-8'));held={(x['domain'],x['row']) for x in pending['rows']}
    rows=[];hashes={};counts={};eligible={}
    for p in sorted((R/'questions').glob('*.yaml')):
        doc=yaml.safe_load(p.read_text(encoding='utf-8'));domain=doc['domain'];hashes[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
        annotations=G if domain=='grammar' else V if domain=='vocabulary' else [('B5',lesson,reason) for lesson,reason in READ] if domain=='reading' else [('B5','writing-email','Nhiệm vụ viết tự do: cần tổ chức ý, register và rubric bậc5; không chấm như câu chọn đáp án.')]*3
        logs=[b['log'] for b in applied_batches()];additions={'rows':[r for log in logs for r in log['rows']]}
        annotations=annotations+[(r['primary_stage'],r['remediation_lesson'],r['target']+'; '+r['novelty']) for r in additions['rows'] if r['domain']==domain]
        assert len(annotations)==len(doc['questions'])
        for i,(q,(stage,lesson,reason)) in enumerate(zip(doc['questions'],annotations),1):
            assert lesson in lesson_ids and stage in RATIOS
            id='s_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
            hold=(domain,i) in held;difficulty=q.get('difficulty',2);key=(stage,domain)
            counts.setdefault(key,Counter())[difficulty]+=1
            if not hold:eligible.setdefault(key,Counter())[difficulty]+=1
            rows.append(dict(domain=domain,row=i,id=id,stem=q['stem'],difficulty=difficulty,type=q['type'],primary_stage=stage,remediation_lesson=lesson,rationale=reason,pending_stem=hold,eligible_for_new_automatic_gate=not hold,reuse_from_stage=stage,automatic_filter_implemented=False))
    assert len(rows)==len({r['id'] for r in rows})==current_question_count()
    assert sum(r['pending_stem'] for r in rows)==10
    matrix=[]
    for stage in RATIOS:
        for domain in ['grammar','vocabulary','reading','writing']:
            current=[counts.get((stage,domain),Counter())[d] for d in [1,2,3]]
            usable=[eligible.get((stage,domain),Counter())[d] for d in [1,2,3]]
            ratio=RATIOS[stage];floor=FLOORS.get((stage,domain),0)
            if not floor:assert not sum(current),(stage,domain,current)
            n=floor
            # Smallest multiple of 10 that accommodates EVERY current label exactly
            # at the desired ratio; never claim max(target-current,0) fixes a surplus.
            while any(n*ratio[i]%100 or n*ratio[i]//100<current[i] for i in range(3)):n+=10;assert n<=2000
            target=[n*p//100 for p in ratio];add=[t-c for t,c in zip(target,current)]
            # Pending rows are retained but excluded from a new machine gate; reserve
            # extra items of their existing difficulty if proposals remain unresolved.
            contingency=[c-u for c,u in zip(current,usable)]
            matrix.append(dict(stage=stage,domain=domain,ratio=list(ratio),current=current,current_gate_eligible=usable,minimum_inventory=floor,target=target,target_total=n,additions_if_pending_resolved=add,additional_reserve_if_pending_unresolved=contingency,additions_without_using_pending=[a+b for a,b in zip(add,contingency)],new_domain=False))
    difficulty=[sum(r['difficulty']==i for r in rows) for i in [1,2,3]];assert difficulty==expected_difficulty()
    report=dict(status='mapped-current-bank-no-bank-edits-by-mapper',scope=f'One primary ownership per{current_question_count()} rows;later stages may reuse after prerequisites;remaining targets are projections,not active pools',source_sha256=hashes,path_sha256=hashlib.sha256((R/'path.yaml').read_bytes()).hexdigest(),rows=rows,matrix=matrix,current_difficulty=difficulty,current_rows=current_question_count(),pending_rows=10,eligible_rows=current_question_count()-10,planned_additions=sum(sum(x['additions_if_pending_resolved']) for x in matrix),unresolved_reserve=sum(sum(x['additional_reserve_if_pending_unresolved']) for x in matrix),planned_final_rows=sum(x['target_total'] for x in matrix),new_domains=[],automatic_filter_implemented=False,questions_added=added_question_count(),questions_added_by_mapping_script=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'bank-stage-map.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Ngân hàng de: ánh xạ từng câu và phần thiếu theo độ khó','',
    'Đã đọc và gán một bậc sở hữu chính cho mỗi câu; các bậc sau được ôn lại sau khi đủ điều kiện. B1–B6 là chặng nội bộ, không phải cấp CEFR. Difficulty1/2/3 là độ khó tác vụ trong bậc, không phải bậc học. Bản này không sửa ngân hàng, không tạo ID hoặc bộ lọc tự động.','',
    '## Hiện trạng và điều kiện dùng','',
    f"{current_question_count()} câu:125 câu cũ review nhãn thành54/70/1, sau{len(applied_batches())} lô thêm{added_question_count()} câu thành{'/'.join(map(str,difficulty))}. Chỉ hai stem Q9/Q10 đã đổi theo duyệt trước, ID chung cũ vẫn ở Q11.10 stem chờ duyệt giữ nguyên, không dùng qua mốc mới. Đây là review tác vụ, chưa phải hiệu chỉnh bằng dữ liệu người học.",'',
    f"38 câu reading cũ sở hữu ở bậc5 vì toàn đoạn nguồn có kiến thức chưa dạy sớm. Có{sum(r['domain']=='reading' and r['primary_stage']=='B3' for r in rows)} câu reading bậc3 và{sum(r['domain']=='reading' and r['primary_stage']=='B4' for r in rows)} câu bậc4 bổ sung theo kiến thức đã học trước mốc. Các phiếu cố định trong checkpoint vẫn dùng được; đừng bấm domain toàn kho rồi gọi là test đã lọc đúng bậc.",'',
    '## Mục tiêu và số cần thêm','',
    'Tỷ lệ mục tiêu: bậc1 70/30/0; bậc2 chuyển tiếp50/40/10; bậc3–5 20/60/20; bậc6 10/40/50. Mỗi bộ theo bậc/domain được tính độc lập, không đếm một câu hiện có nhiều lần. Chọn số nhỏ nhất là bội10 vừa đạt tỷ lệ vừa giữ đủ số câu từng nhãn hiện có và mức sàn bao phủ. Không xóa câu dễ hoặc đổi nhãn chỉ để làm đẹp tỷ lệ.','',
    '| Bậc/domain | Hiện có dễ/TB/khó | Mục tiêu dễ/TB/khó | Cần thêm nếu10 đề xuất được xử lý | Dự phòng thêm nếu chưa xử lý |',
    '|---|---:|---:|---:|---:|']
    fmt=lambda xs:'/'.join(map(str,xs))
    for x in matrix:
        if x['target_total']:lines.append(f"| {x['stage']}/{x['domain']} | {fmt(x['current'])} | {fmt(x['target'])} | {fmt(x['additions_if_pending_resolved'])} | {fmt(x['additional_reserve_if_pending_unresolved'])} |")
    lines+=['',f"Kịch bản cộng thêm thuần túy cần **{report['planned_additions']} câu**, đưa tổng lên **{report['planned_final_rows']}**, nếu10 stem được xử lý trước khi dùng qua mốc. Nếu chưa xử lý cần thêm10 câu dự phòng đúng nhóm độ khó ngoài con số đó;10 câu cũ vẫn giữ nhưng loại khỏi bộ qua mốc. Đây là ước lượng bao phủ, **chưa sinh các câu này và chưa đạt tỷ lệ mục tiêu**.", '',
    f"Hiện còn{report['planned_additions']} câu theo kịch bản cộng thêm; chưa tạo các câu còn thiếu đó. Bậc1 có30 câu sở hữu chính nhưng chỉ29 không bị treo; bậc2 có40 nhưng chỉ37 không bị treo. Bậc3 đủ mục tiêu grammar10/reading10, vocabulary còn{sum(next(m for m in matrix if m['stage']=='B3' and m['domain']=='vocabulary')['additions_if_pending_resolved'])}. Chưa coi toàn bậc3 đủ độ phủ hoặc app đã lọc đúng bậc. Không tạo bản đổi tên người chỉ để cân tỷ lệ.",'',
    'Chưa cần domain mới: bốn domain hiện tại đủ cho các năng lực app đo được. Nghe/nói cần nguồn và đánh giá bên ngoài; không tạo một domain chữ rồi gọi là đo kỹ năng nghe/nói. B6 cần câu tích hợp nguyên gốc mới, không sao chép câu B1–B5 với đổi tên người.','',
    f'## Ánh xạ đủ{current_question_count()} câu','',
    '| Câu | ID | Bậc chính | Khó | Bài ôn | Mục tiêu/điều kiện |',
    '|---|---|---|---:|---|---|']
    for r in rows:
        hold=' **CHỜ DUYỆT stem**.' if r['pending_stem'] else ''
        lines.append(f"| {r['domain']} Q{r['row']} | `{r['id']}` | {r['primary_stage']} | {r['difficulty']} | `{r['remediation_lesson']}` | {r['rationale']}{hold} |")
    lines+=['','## Phần code chỉ đề xuất','',
    'Cần bộ chọn theo ID câu đã ánh xạ và điều kiện học trước, loại các câu đang chờ quyết định, báo thiếu số lượng thay vì âm thầm lấy câu vượt bậc. Metadata ở báo cáo review không được seed vào field lạ trong YAML. Chưa sửa code app. Câu essay cần rubric và người/bộ chấm phù hợp; kết quả render hoặc grader stub không chứng minh bài viết thực đã được chấm.','',
    'Nguồn máy đọc: [bank-stage-map.json](practice/runtime-evidence/bank-stage-map.json). Không seed/deploy.','']
    (R/'bank-stage-review.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['current_rows','current_difficulty','pending_rows','planned_additions','planned_final_rows','questions_added','ids_changed']}))
if __name__=='__main__':main()
