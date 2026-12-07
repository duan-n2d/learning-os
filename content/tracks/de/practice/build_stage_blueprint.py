"""Map current sources to six stages,including the registered vocabulary preparation."""
from pathlib import Path
import hashlib,json,yaml
from stage_path_state import prior_stage_path
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
STAGES=[
dict(id='B1',name='Nền tảng câu và thông tin cá nhân',chapters=['sound'],entry='Bắt đầu từ chữ Latin; chưa yêu cầu tiếng Đức.',practice_hours=5,abilities=['Đọc và chép đúng ít nhất8/10 số hoặc mốc giờ trong phiếu mới.','Viết6câu giới thiệu với sein/haben/Präsens, đúng ít nhất5câu theo mẫu.','Đổi vị trí đầu câu và tạo2câu hỏi, giữ động từ chia đúng ở ít nhất3/4câu.'],decks=['de-greetings','de-family','de-numbers-time'],learn=['aussprache-alphabet','artikel-genus','sein-haben-praesens','satzstellung'],library=['pronunciation-spelling','pronunciation-consonants-practice','gender-plural','plural-meaning-and-practice','present-sein-haben','sein-haben-and-introductions','verb-position','sentence-frames-and-requests','numbers-time-and-schedules']),
dict(id='B2',name='Cách, khung động từ và phủ định',chapters=['cases','verbs'],entry='Qua mốcB1; biết chia Präsens và mạo từ cơ bản.',practice_hours=8,abilities=['Chọn đúng cách ở8/10 cụm theo động từ/giới từ đã dạy.','Đổi danh từ thành đại từ ở4/5câu mà giữ đúng người/vật quy chiếu.','Viết4câu modal/động từ tách và2câu phủ định có nghĩa đúng.'],decks=['de-prepositions'],learn=['akkusativ','dativ-praepositionen','trennbare-verben','modalverben','negation-nicht-kein'],library=['cases-overview','cases-patterns-and-practice','personal-pronouns','pronoun-order-and-reflexives','prepositions','prepositions-context-and-practice','separable-verbs','separable-forms-and-practice','modal-verbs','modal-meaning-and-practice','negation','negation-scope-and-practice']),
dict(id='B3',name='Xử lý tình huống đời sống',chapters=['topics'],entry='Qua mốcB2; biết Akk./Dat., yêu cầu lịch sự và phủ định.',practice_hours=12,abilities=['Hoàn thành4tình huống mua hàng/nhà ở/đi lại/lịch hẹn, giữ đúng ít nhất3/4dữ kiện mỗi tình huống.','Nêu được2sở thích và một so sánh gern/lieber theo hồ sơ.','Đọc bảng giờ hoặc thông báo giả và trả lời đúng8/10câu lấy dữ kiện.'],decks=['de-food','de-home','de-city','de-travel-hotel','de-work-school','de-shopping-clothes','de-health-body','de-weather-seasons','de-hobbies','de-adjectives'],learn=[],library=['food-shopping-dialogues', 'home-and-service-requests', 'city-transport-and-directions', 'hotel-booking-and-confirmation', 'work-health-and-appointments', 'weather-hobbies-and-descriptions']),
dict(id='B4',name='Kể quá khứ và nối ý',chapters=['a2-grammar'],entry='Qua mốcB3; viết câu chính và dùng cụm giới từ theo nghĩa.',practice_hours=10,abilities=['Kể6việc đã qua, chọn đúng dạng quá khứ ở ít nhất5câu.','Nối4cặp câu bằng weil/dass/wenn/ob mà không đổi dữ kiện.','Điền đúng8/10đuôi tính từ, nêu được cách và loại mạo từ.'],decks=['de-verbs-50','de-modal-verbs','de-separable-verbs','de-grammar-patterns','de-connectors'],learn=['perfekt','praeteritum-sein-haben','nebensaetze','adjektivendungen'],library=['perfekt','perfekt-auxiliary-and-practice','praeteritum-sein-haben-modal','past-tense-choice-and-practice','subordinate-clauses','clause-meaning-and-practice','adjective-endings','adjective-comparison-and-practice']),
dict(id='B5',name='Đọc và viết theo người nhận',chapters=['skills'],entry='Qua mốcB4; biết phân biệt người nhận, sự kiện và lý do.',practice_hours=8,abilities=['Lấy đúng8/10thông tin từ văn bản ngắn mới, phân biệt không nêu với sai.','Viết một tin nhắn và một email đáp đủ các ý được giao, giữ đúng ngày/giờ.','Thực hiện hai sửa đổi có lý do hoặc hai biến thể dữ kiện nếu bản đầu đã đúng.'],decks=['de-phrases-a2'],learn=['schreiben-a2-vorlagen'],library=['a2-writing-and-messages','reading-evidence-and-short-texts']),
dict(id='B6',name='Ôn tích hợp và tự kiểm có thời gian',chapters=['goethe'],entry='Qua mốcB5; giữ sản phẩm và nhật ký lỗi các bậc trước.',practice_hours=6,abilities=['Làm bài ôn nội bộ30câu trong45phút và đạt ít nhất70% theo thang ứng dụng.','Phân loại lỗi theo từ/ngữ pháp/đọc nhiệm vụ và chỉ đúng bài cần ôn cho từng nhóm.','Viết lại sản phẩmB5 sau phản hồi, giữ đủ ý và giải thích3thay đổi.'],decks=[],learn=[],library=['goethe-exam-study-plan','goethe-study-routine-and-practice','integrated-self-check']),
]
next(s for s in STAGES if s['id']=='B6')['library'].append('b6-vocabulary-perspective-and-process')
path,baseline_path_sha=prior_stage_path();current_path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));chapters={c['id']:c for c in path['chapters']}
current_ids={l['id'] for c in current_path['chapters'] for l in c['lessons']}
all_lessons=[];all_library=[];all_learn=[];all_decks=[]
for stage in STAGES:
    stage['lessons']=[l['id'] for ch in stage['chapters'] for l in chapters[ch]['lessons']]
    stage['proposed_checkpoint_ids']=[ch+'-checkpoint' for ch in stage['chapters']]
    stage['proposed_other_lessons']={'B3':['vocab-hobbies'],'B6':['goethe-vocabulary-review']}.get(stage['id'],[])
    stage['planned_lesson_count']=len(stage['lessons'])+len(stage['proposed_checkpoint_ids'])+len(stage['proposed_other_lessons'])
    stage['planned_study_minutes']=stage['planned_lesson_count']*25
    stage['applied_checkpoint_ids']=[id for id in stage['proposed_checkpoint_ids'] if id in current_ids]
    stage['applied_other_lesson_ids']=[id for id in stage['proposed_other_lessons'] if id in current_ids]
    stage['current_lesson_count']=len(stage['lessons'])+len(stage['applied_checkpoint_ids'])+len(stage['applied_other_lesson_ids'])
    stage['current_lesson_ids']=[l['id'] for c in current_path['chapters'] if c['id'] in stage['chapters'] for l in c['lessons']]
    assert len(stage['current_lesson_ids'])==stage['current_lesson_count']
    all_lessons+=stage['lessons'];all_library+=stage['library'];all_learn+=stage['learn'];all_decks+=stage['decks']
assert len(all_lessons)==len(set(all_lessons))==29
assert len(all_library)==len(set(all_library))==41 and set(all_library)=={p.stem for p in (R/'library').glob('*.md')}
assert len(all_learn)==len(set(all_learn))==14 and set(all_learn)=={p.stem for p in (R/'learn').glob('*.yaml')}
assert len(all_decks)==len(set(all_decks))==20 and set(all_decks)=={p.stem for p in (R/'decks').glob('*.yaml')}
assert sum(s['planned_lesson_count'] for s in STAGES)==38
bank_map=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))
assert bank_map['current_rows']==current_question_count() and len(bank_map['rows'])==current_question_count()
for name,sha in bank_map['source_sha256'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha
report=dict(status='mapped-all-current-content-checkpoints-and-foundation-month-applied-difficulty-semantic-code-limits-remain',stages=STAGES,current_lessons=len(current_ids),planned_lessons=38,current_path_minutes=sum(l['minutes'] for c in current_path['chapters'] for l in c['lessons']),planned_study_minutes=950,planned_practice_hours=49,source_sha256={'path.yaml':baseline_path_sha},current_path_sha256=hashlib.sha256((R/'path.yaml').read_bytes()).hexdigest(),unmapped_question_rows=0,mapped_question_rows=current_question_count(),question_map='bank-stage-map.json',full_track_complete=False,seeded=False,deployed=False)
(E/'stage-coverage-map.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# Sáu bậc nội bộ và độ phủ nội dung de','',
'Đã gắn bài số–giờ và triển khai các mốc sound/cases/verbs/topics/a2-grammar/skills/goethe; path hiện38lesson. '
f'Đã có mốc ở cả bảy chapter, ánh xạ{current_question_count()} câu và lịch tháng nền tảng. Difficulty/trùng ý và giới hạn code chưa nghiệm thu. Bậc nội bộ không phải chứng nhận CEFR.','',
'| Bậc | Điều kiện vào | Chapter | Lesson hiện có → dự kiến | Giờ học tập trung | Giờ thực hành riêng |',
'|---|---|---|---:|---:|---:|']
for s in STAGES:
    lines.append(f"| {s['id']}: {s['name']} | {s['entry']} | {', '.join(s['chapters'])} | {s['current_lesson_count']} → {s['planned_lesson_count']} | {s['planned_study_minutes']/60:.2f} | {s['practice_hours']} |")
lines+=['','Giờ học dự kiến950phút (15giờ50phút), thực hành49giờ; là ngân sách ôn theo sản phẩm, '
'không phải thời lượng đủ cho mọi người đạt A2. Mỗi lesson25phút là một phiên tập trung, '
'không được tính lại toàn bộ phần thực hành vào cùng số phút. Tổng38lesson gồm29ID cũ, '
'7checkpoint cuối chapter,một lesson sở thích và một phiên25phút chuẩn bị vocabulary tích hợp. B6 tăng75→100phút học;6giờ thực hành của B6 vẫn tách riêng.', '',
'## Ánh xạ đầy đủ các mục hiện có','']
for s in STAGES:
    lines+=['### '+s['id']+' — '+s['name'],'','Bạn có thể:','']+['- '+x for x in s['abilities']]
    for key,label in [('current_lesson_ids','Lesson path hiện có'),('learn','Learn'),('library','Library'),('decks','Deck: bậc sở hữu phần kiến thức đầy đủ')]:
        lines+=['',label+': '+(', '.join('`'+x+'`' for x in s[key]) if s[key] else 'chưa có mục riêng; cần bổ sung hoặc tái dùng theo nhiệm vụ')+'.']
    lines+=['','Mốc: '+', '.join('`'+x+'`' for x in s['proposed_checkpoint_ids'])+'. Đã áp dụng: '+(', '.join(s['applied_checkpoint_ids']) or 'chưa')+'.']
lines+=['','## Điều kiện trước bài và chỗ thiếu','',
'-B1: đã chuyển bài số/giờ sau Präsens và khung câu khi yêu cầu tự đặt câu; nhận diện số có thể học sớm. '
'Bảng cách, Perfekt và mệnh đề phụ ở tài liệu mở rộng chưa phải điều kiện qua mốcB1.',
'-B2: dạy cách trước đại từ/giới từ; dạy Präsens tách và modal trước nhiệm vụ phủ định có các cấu trúc này. '
'Các deck verbs/modal/grammar có cả nội dungB4; ôn sớm chỉ những mẫu đã dạy, không bắt thuộc toàn mặt sau hoặc kiểm ngẫu nhiên toàn deck.',
'-B3: đã thêm lesson sở thích dùng de-hobbies riêng, không gộp nhiệm vụ đó vào bài thời tiết. '
'Mười lesson chủ đề dùng sáu bài tình huống có mẫu, bài đổi dữ kiện và lời giải; '
'topics-checkpoint kết thúc bậc bằng bài kiểm và bốn phiếu nối tiếp hồ sơ Lan.',
'-B4: Perfekt trước Präteritum/tin kể quá khứ; câu chính trước Nebensatz; cách và loại mạo từ trước đuôi tính từ.',
'-B5: bài đọc phải có đoạn nguồn tự viết và lời giải dựa dữ kiện; bài viết kiểm đúng người nhận/ý/ngày giờ, '
'không ép dùng mọi thì hoặc số câu ngoài đề.',
'-B6: chương goethe đã chuyển sau các chặng học, giữ29ID cũ. Có thể đọc hướng dẫn kỳ thi ở đầu như định hướng, '
'không dùng bài đọcA2 chưa dạy làm điều kiện vào.',
'-Month đã sửa thành24 buổi ×30 phút:150 phút học nền và570 phút thực hành. '
'Tuần4 chỉ bắt đầuB2 nếu qua mốcB1; không hứa đạtA2 sau30ngày. UI vẫn có chỉ số/mock chung, xem month-review.md.', '',
'## Mốc, ngân hàng và code cần tách rõ','',
'Mỗi checkpoint dùng checklist5–8dòng, bài kiểm có số câu/thời gian/ngưỡng và bài ôn khi chưa đạt. '
'Bậc sau tái dùng hồ sơ/sản phẩm bậc trước: hồ sơ cá nhân → lịch và nhu cầu → giao dịch đời sống → '
'kể sự cố → tin nhắn/email xử lý sự cố → tự kiểm và sửa. Hai lô câu mới được ghi trong receipt bổ sung riêng; bản ánh xạ không tự sửa ngân hàng.', '',
f"{current_question_count()} dòng ngân hàng đã ánh xạ từng câu trong bank-stage-review.md; difficulty1/2/3 không tự tương đươngB1/B2/B3. "
f"Phân bố hiện tại{'/'.join(map(str,bank_map['current_difficulty']))}; còn{bank_map['planned_additions']} câu theo kịch bản và10 dự phòng nếu stem chưa được xử lý. Toàn track chưa đạt tỷ lệ đích.", '',
'Giao diện hiện gắn domain vào lesson nhưng chưa có phạm vi câu hỏi theo bậc. Không được ghi rằng nút domain '
'tự lọc đúng mốcB1 nếu chưa triển khai/kiểm chứng. Đề xuất code riêng: phạm vi kiểm theo các ID đã ánh xạ, '
'kiểm đủ số câu và báo thiếu; không thêm field lạ vào YAML. Trong lúc chưa có phạm vi này, '
'cần phiếu tự kiểm cố định trong guide để nghiệm thu sư phạm, không lấy bài ngẫu nhiên toàn domain làm bằng chứng qua bậc.', '',
'Bản máy đọc: [stage-coverage-map.json](practice/runtime-evidence/stage-coverage-map.json). '
'Grad và10stem vẫn chưa áp dụng; không seed/deploy.','']
(R/'stage-blueprint.md').write_text('\n'.join(lines),encoding='utf-8');print('Mapped29 original path lessons,14 learn,41 library,20 decks to6 stages;current path count='+str(len(current_ids)))
