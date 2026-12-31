"""Publish separate step0 reports without manufacturing a blueprint or review completion."""
from pathlib import Path
import json
from census import census

TRACKS=Path(__file__).resolve().parents[2]
NOTES={
 'dp600':[
  'Ngân hàng có 148 câu nhưng chỉ 6 câu dễ: semantic 0 câu dễ, maintain 2, prepare 4. Chưa có ánh xạ độ khó theo bậc; không đổi nhãn hàng loạt để ép tỷ lệ.',
  'Path có 29 lesson, trong khi description nói 28 buổi. Tuần 4 có tám lesson, hai tuần thi thử vẫn là lesson riêng. Cần chọn lại lịch hoặc cách mô tả sau khi lập blueprint, không xóa một buổi chỉ để khớp con số.',
  'Bốn chapter hiện là bốn tuần, chưa chứng minh đó là bốn bậc tăng dần có điều kiện vào/ra. Cả bốn chưa có checkpoint theo quy ước; cần mốc bậc và mini-project nối tiếp, giờ học/thực hành riêng.',
  'Gắn concept chung mới có data/delta-lake và data/lakehouse. Khi review cần đối chiếu star schema, semantic layer, PII và orchestration với registry có sẵn, tránh viết lại bài data-eng.',
  'Các bảng SKU, Direct Lake on OneLake/on SQL endpoint, quyền và tính năng preview cần đối chiếu tài liệu khi sửa từng bài. Chưa kết luận các khẳng định hiện có sai hoặc đúng chỉ từ tên bài.',
 ],
 'kafka':[
  '12 câu đều mang domain kafka-foundations, trong khi 11 lesson dùng fundamentals/ingestion/contracts/processing/reliability/operations. Các tên này không có câu tương ứng; track chưa có exam blueprint khai báo domain.',
  'Đã gọi thân hàm createExam thật trong VM, dùng pool từ nguồn và DB adapter trong bộ nhớ: sáu filter theo tên domain path đều trả lỗi 400; filter kafka-foundations và không filter đều chọn được 10 câu. Đây là kiểm worker bằng fixture, không phải bằng chứng nút trên UI đang gọi sáu tên này.',
  'Chưa sửa taxonomy/domain. Phương án sau blueprint có thể thêm domain trên từng câu để giữ neo ID file kafka-foundations, hoặc thống nhất domain path; phải chọn theo tác vụ và phủ kiến thức, không retag toàn bộ câu cho có đủ sáu nhóm.',
  'Sáu chapter mới có guide ngắn; hai library và hai learn không đủ để tự khẳng định sáu chặng đều có bài giảng chi tiết. Thiếu lab tự chứa cho CDC, schema compatibility, sink, window và vận hành; chưa có kiểm thực hành thực tế trong đợt kiểm kê.',
  'Các checkpoint, mốc bậc và chuỗi mini-project cần dựng bằng cấu trúc hiện có; tách rõ lab cục bộ với connector/dịch vụ có điều kiện môi trường. Chưa chốt số câu cần thêm trước khi ánh xạ mục tiêu từng bậc.',
 ],
 'sysdesign':[
  'Có 30 learn/233 step nhưng không có path.yaml và không có library. Không gọi 30 learn là 30 lesson path hoặc một lộ trình theo bậc đã hoàn thành.',
  'Bốn cặp front trùng cần review back/tags và quyết định giữ/xử lý từng ID. Chưa xóa hoặc đổi front. Stem không trùng chính xác không chứng minh không trùng ý.',
  'Cả bốn deck đang trong khoảng 25–60 thẻ. Không tách deck chỉ vì có hơn 50 thẻ khi vẫn trong khoảng cho phép.',
  'Cần 4–6 bậc, điều kiện vào/ra, checkpoint và dự án nối tiếp từ hệ thống nhỏ sang đo tải/failure/trade-off. Các bài URL shortener/chat/feed/pipeline hiện có sẽ được giữ tối đa và ánh xạ sau khi duyệt blueprint.',
  'Chưa có concept gắn vào nội dung. Cần đối chiếu các chủ đề storage, idempotency, streaming, Kafka và orchestration với registry trước khi bổ sung bài, tránh lặp nội dung data-eng/Kafka.',
  'Sơ đồ chưa render trong đợt kiểm kê này. Không dùng kết quả Databricks hoặc Đức để nghiệm thu 233 step của System Design.',
 ]}

def report(tid):
    frozen_root=TRACKS/tid
    if (frozen_root/'inventory-review.md').exists() and any((frozen_root/'practice/runtime-evidence'/name).exists()
            for name in ['presentation-amendment.json','diagram-geometry-amendments.json','xmla-inline-wrap-amendment.json']):
        raise RuntimeError('Initial report is frozen after recorded amendments;use census.py and current render/review recorders')
    d=census(tid);root=TRACKS/tid;e=root/'practice/runtime-evidence';t=d['totals']
    link_file=e/'source-links.json';links=json.loads(link_file.read_text(encoding='utf-8')) if link_file.exists() else None
    lines=['# '+d['name']+' — Bước 0: kiểm kê','',
           'Ngày 2026-12-04. Đây là kiểm kê nguồn và khoảng thiếu, chưa phải nghiệm thu nội dung hoặc blueprint mới. Không sửa deck, câu hỏi, library, learn hoặc path trong đợt này; không seed/deploy.','',
           '## Tổng quan và mốc ID','',
           f"**{t['decks']} deck / {t['cards']} thẻ; {t['questions']} câu; {t['library']} library; {t['learn']} learn / {t['learn_steps']} step.** Path có {t['path_chapters']} chapter / {t['path_lessons']} lesson / {t['path_minutes']} phút học khai báo. Chưa có dự toán giờ thực hành riêng đã được review.",'',
           f"Có **{d['unique_card_ids']} ID thẻ** và **{d['unique_question_ids']} ID câu** duy nhất. Lưu văn bản, hash từng file và ID ở `practice/runtime-evidence/initial-inventory.json`. ID câu neo theo domain cấp file như seed; retag domain từng câu không đồng nghĩa đổi neo file.",'',
           f"Trùng front chuẩn hóa: **{len(d['duplicate_front_groups'])} nhóm**; trùng stem chuẩn hóa: **{len(d['duplicate_stem_groups'])} nhóm**. Đây là so khớp chính xác sau bỏ khác biệt hoa/thường và khoảng trắng, chưa phải review trùng ý.",'',
           '## Deck','', '| Deck | Thẻ |','|---|---:|']
    lines+=['| `'+r['id']+'` | '+str(r['cards'])+' |' for r in d['decks']]
    lines+=['','## Domain và difficulty','',
            '| Domain | Dễ/TB/khó | Tổng | Single/multi/text/essay | Trọng số app |','|---|---:|---:|---:|---:|']
    for r in d['domains']:
        lines.append('| `'+r['id']+'` | '+'/'.join(map(str,r['difficulty']))+' | '+str(r['questions'])+' | '+
                     '/'.join(str(r['types'].get(k,0)) for k in ['single','multi','text','essay'])+' | '+str(r['weight'] if r['weight'] is not None else 'Chưa khai báo')+' |')
    lines+=['','Tổng dễ/TB/khó: **'+'/'.join(map(str,t['question_difficulty']))+'**. Difficulty hiện là nhãn biên soạn, chưa đo bằng dữ liệu người học. Chưa chọn tỷ lệ/số câu mục tiêu theo bậc ở Bước 0.','',
            '## Chapter và toàn bộ lesson path','',
            '| Chapter | Lesson | Phút | Checkpoint theo quy ước |','|---|---|---:|---|']
    lines+=['| `'+r['id']+'` | '+', '.join('`'+s+'`' for s in r['lessons'])+' | '+str(r['minutes'])+' | '+(', '.join(r['checkpoints']) or 'Chưa có')+' |' for r in d['chapters']]
    if not d['chapters']:lines+=['| Chưa có path | — | 0 | Chưa có |']
    lines+=['','## Library','', '| Bài | Phút khai báo | Concept đã gắn |','|---|---:|---|']
    lines+=['| `'+r['id']+'` | '+str(r['minutes'])+' | '+(', '.join('`'+(c if isinstance(c,str) else c['id'])+'`' for c in r['concepts']) or 'Chưa gắn')+' |' for r in d['library']]
    if not d['library']:lines+=['| Chưa có | — | — |']
    lines+=['','## Learn','', '| Bài | Phút khai báo | Step | Câu check |','|---|---:|---:|---:|']
    lines+=['| `'+r['id']+'` | '+str(r['minutes'])+' | '+str(r['steps'])+' | '+str(r['checks'])+' |' for r in d['learn']]
    lines+=['','Không cộng cơ học phút learn/library vào phút path: có thể các bài được đọc trong cùng buổi. Cần blueprint xác định thời gian học và thực hành trước khi đưa tổng giờ cho người học.','',
            '## Khoảng thiếu và giới hạn đã xác định','']
    lines+=['- '+note for note in NOTES[tid]]
    if d['duplicate_front_groups']:
        lines+=['','## Từng front trùng và ID hiện có','', '| Front | Thẻ thứ nhất | Thẻ thứ hai |','|---|---|---|']
        for group in d['duplicate_front_groups']:
            assert len(group)==2
            lines.append('| '+group[0]['front']+' | '+ ' | '.join('`'+r['path']+'` #'+str(r['row'])+' · `'+r['id']+'`' for r in group)+' |')
    if tid=='dp600':
        lines+=['','## Đối chiếu chứng chỉ hiện hành','',
                '[Study guide Microsoft](https://learn.microsoft.com/en-gb/credentials/certifications/resources/study-guides/dp-600) ghi phiên bản 19/10/2026 và ba nhóm tỷ trọng 25–30%, 45–50%, 25–30%. Trọng số app 27/47/26 nằm trong các khoảng đó; không gọi chúng là tỷ lệ cố định Microsoft công bố.','',
                '[Trang chứng chỉ](https://learn.microsoft.com/en-us/credentials/certifications/fabric-analytics-engineer-associate/) xác nhận thời gian làm bài 100 phút. 40 câu là cấu hình luyện của app, không phải số câu thi chính thức đã được chứng minh.','',
                '[Quy tắc chấm Microsoft](https://learn.microsoft.com/en-us/credentials/certifications/exam-scoring-reports) nói 700 là điểm quy đổi và không nhất thiết bằng 70% điểm. `pass_pct: 70` trong app phải được diễn đạt là ngưỡng luyện nội bộ, không dùng để hứa đậu thi thật.','']
    if tid=='kafka':lines+=['','Bằng chứng domain: `practice/runtime-evidence/domain-filter-check.json`. Script kiểm thân worker thật, không gọi API ngoài hoặc ghi database thật.','']
    lines+=['## Link và nguồn chưa kiểm','',
            f"Đã đối chiếu tồn tại {len(d['internal_links'])} tham chiếu nội bộ; không có link nội bộ thiếu đích. Registry có {len(d['concepts'])} concept được tham chiếu, thiếu đích: {len(d['missing_concepts'])}.",'']
    if links:
        lines+=['Direct GET: '+str(links['observed_200'])+'/'+str(links['urls_in_source'])+' URL nguồn trả 200; '+str(len(links['needs_check']))+' cần kiểm lại; '+str(len(links['illustrative_hosts']))+' host ví dụ không truy cập. Kết quả có thời điểm và URL đích ở `practice/runtime-evidence/source-links.json`. HTTP 200 không chứng minh tính đúng của tài liệu hoặc ví dụ.','']
        if links['needs_check']:
            lines+=['URL cần kiểm lại:','']+['- '+url for url in links['needs_check']]+['']
    else:lines+=['Chưa kiểm direct GET trong đợt này; toàn bộ URL cần kiểm nằm ở `external_urls` trong initial-inventory.json.','']
    lines+=['## Bước tiếp theo','',
            'Trình duyệt kiểm kê Bước 0, sau đó mới lập blueprint và track point theo 4–6 bậc. Giữ tối đa nội dung, thêm kiến thức thiếu trước chỗ cần dùng, ghi rõ tiêu chí thực hành và từng bài cần ôn. Chưa có bậc nào được đánh dấu review hoàn tất trong đợt kiểm kê này.','']
    (root/'inventory-review.md').write_text('\n'.join(lines),encoding='utf-8')
    progress='# Tiến độ review '+d['name']+'\n\nĐã hoàn tất kiểm kê nguồn Bước 0 ngày 2026-12-04. '+f"Có {t['cards']} thẻ, {t['questions']} câu, {t['library']} library và {t['learn']} learn. "+'Xem [kiểm kê đầy đủ và khoảng thiếu](inventory-review.md).\n\nChưa sửa nội dung/ID, chưa review theo bậc hoặc nghiệm thu toàn track. Chờ duyệt kiểm kê trước khi lập blueprint/track point theo goal-objective.md. Không seed/deploy.\n'
    (root/'review-progress.md').write_text(progress,encoding='utf-8')
    status=dict(track=tid,status='step0-inventory-recorded-blueprint-not-started',inventory=t,
                protected_source_files=len(d['source_files']),source_files_changed=0,card_ids_changed=0,question_ids_changed=0,
                duplicate_front_groups=len(d['duplicate_front_groups']),duplicate_stem_groups=len(d['duplicate_stem_groups']),
                semantic_duplicates_audited=False,render_tested=False,runtime_practice_tested=False,
                full_track_review_complete=False,seeded=False,deployed=False)
    if links:status['source_links']=dict(urls=links['urls_in_source'],observed_200=links['observed_200'],needs_check=len(links['needs_check']))
    (root/'lecture-review-validation.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Published step0 inventory for '+tid)

if __name__=='__main__':
    for tid in ['dp600','kafka','sysdesign']:report(tid)
