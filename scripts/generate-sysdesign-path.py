"""Generate a path from the authored System Design step lessons, keeping stable lesson IDs."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1] / 'content' / 'tracks' / 'sysdesign'
docs = [yaml.safe_load(path.read_text(encoding='utf-8-sig')) for path in (ROOT / 'learn').glob('*.yaml')]
docs.sort(key=lambda doc: (doc['chapter'], doc.get('order', 999), doc['id']))

GROUPS = [
    ('01', 'foundations', 'Nền tảng: yêu cầu và ước lượng', 'foundations'),
    ('02', 'scaling', 'Mở rộng hệ thống', 'scaling'),
    ('03', 'data', 'Dữ liệu và lưu trữ', 'data'),
    ('04', 'communication', 'Giao tiếp giữa thành phần', 'communication'),
    ('05', 'reliability', 'Độ tin cậy và vận hành', 'reliability'),
    ('06', 'architecture', 'Lựa chọn kiến trúc', 'architecture'),
    ('07', 'security', 'Bảo mật hệ thống', 'reliability'),
    ('08', 'delivery', 'Triển khai an toàn', 'reliability'),
    ('09', 'case-studies', 'Thiết kế hệ thống hoàn chỉnh', 'architecture'),
]

chapters = []
previous = None
for prefix, chapter_id, title, domain in GROUPS:
    lessons = []
    for doc in (item for item in docs if item['chapter'].startswith(prefix)):
        slug = doc['id']
        objective = doc.get('learn', ['Giải thích lựa chọn thiết kế'])[0].rstrip('.')
        question = doc.get('check', [{}])[0].get('q', 'Nêu một trường hợp áp dụng và một giới hạn của thiết kế này').rstrip(' ?')
        guide = (f'Mở [bài tương tác](/learn/sysdesign/{slug}). Mục tiêu: {objective}. '
                 f'Tự trả lời: {question}? Vẽ hoặc mô tả một quyết định thiết kế, '
                 'lưu bằng chứng và điểm cần sửa trong mục Thực hành.')
        if previous:
            guide = f'Ôn lại [bài tiên quyết](/learn/sysdesign/{previous}) trước khi bắt đầu. ' + guide
        lessons.append({'id': slug, 'title': doc['title'], 'minutes': max(20, doc.get('minutes', 12)),
                        'guide': guide, 'domain': domain})
        previous = slug
    if chapter_id == 'case-studies':
        lessons.append({
            'id': 'portfolio-review', 'title': 'Mốc cuối: hồ sơ thiết kế và phản biện', 'minutes': 45,
            'guide': ('Ôn [bài data pipeline](/learn/sysdesign/design-data-pipeline) rồi chọn một hệ thống mới và nộp bản thiết kế gồm yêu cầu/SLO, ước lượng tải, API và dữ liệu, '
                      'sơ đồ thành phần, rủi ro vận hành. Phản biện hai lựa chọn thay thế bằng số liệu hoặc giả định rõ ràng. '
                      'Làm bài kiểm tra domain architecture, ghi lỗi và sửa lại bản thiết kế trong mục Thực hành. '
                      'Không coi điểm trắc nghiệm là bằng chứng đã thiết kế được hệ thống thực tế.'),
            'domain': 'architecture',
        })
    chapters.append({'id': chapter_id, 'title': title, 'lessons': lessons})

(ROOT / 'path.yaml').write_text(yaml.safe_dump({'chapters': chapters}, allow_unicode=True, sort_keys=False, width=110), encoding='utf-8')
print(f'Wrote {len(chapters)} chapters and {sum(len(chapter["lessons"]) for chapter in chapters)} lessons')
