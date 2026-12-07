"""Refresh Databricks validation/progress from current B3 source and render receipts."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'practice/runtime-evidence'


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def main() -> None:
    path_doc = yaml.safe_load((ROOT / 'path.yaml').read_text(encoding='utf-8'))
    lessons = [lesson for chapter in path_doc['chapters'] for lesson in chapter['lessons']]
    cards = [card for path in (ROOT / 'decks').glob('*.yaml')
             for card in yaml.safe_load(path.read_text(encoding='utf-8'))['cards']]
    questions = [question for path in (ROOT / 'questions').glob('*.yaml')
                 for question in yaml.safe_load(path.read_text(encoding='utf-8'))['questions']]
    learn = [yaml.safe_load(path.read_text(encoding='utf-8')) for path in (ROOT / 'learn').glob('*.yaml')]
    libraries = list((ROOT / 'library').glob('*.md'))
    difficulty = Counter(question['difficulty'] for question in questions)

    validation_path = ROOT / 'lecture-review-validation.json'
    validation = load_json(validation_path)
    validation['status'] = 'Professional-WIP-through-B4-path-and-library-foundation-full-track-incomplete'
    validation['inventory'] = {
        'decks': len(list((ROOT / 'decks').glob('*.yaml'))),
        'cards': len(cards),
        'questions': len(questions),
        'library': len(libraries),
        'learn': len(learn),
        'path_chapters': len(path_doc['chapters']),
        'path_lessons': len(lessons),
        'path_study_minutes': sum(lesson['minutes'] for lesson in lessons),
        'learn_steps': sum(len(item['steps']) for item in learn),
        'question_difficulty': [difficulty[level] for level in (1, 2, 3)],
    }
    diagrams = load_json(EVIDENCE / '2026-12-07-all-diagrams/render-results.json')
    articles = load_json(EVIDENCE / '2026-12-07-post-b4-library/article-render-results.json')
    validation['current_render'] = {
        'passed': diagrams['passed'] and articles['passed'],
        'scope': 'Actual React UI current-source geometry/presentation and article markdown rendering; no technical content or managed Databricks runtime acceptance.',
        'learn': diagrams['lessons'],
        'steps': sum(len(item['steps']) for item in learn),
        'unique_diagram_presentations': len(diagrams['states']),
        'geometry_issues': diagrams['geometry_issue_count'],
        'page_errors': diagrams['page_errors'],
        'library': len(articles['source_sha256']),
        'library_presentations': len(articles['rows']),
        'source_sha256': {
            **diagrams['source_sha256'],
            **{f"library/{name}.md": digest for name, digest in articles['source_sha256'].items()},
        },
        'diagram_receipt': 'practice/runtime-evidence/2026-12-07-all-diagrams/render-results.json',
        'library_receipt': 'practice/runtime-evidence/2026-12-07-post-b4-library/article-render-results.json',
    }
    validation['checks']['validate'] = {
        'exit_code': 0, 'log': 'practice/runtime-evidence/2026-12-07-post-b4-decks-validate.log'}
    validation['checks']['content_check'] = {
        'exit_code': 0, 'log': 'practice/runtime-evidence/2026-12-07-post-b4-decks-content-check.log'}
    validation['evidence'] = list(dict.fromkeys(validation.get('evidence', []) + [
        'b3-question-semantic-review.md',
        'practice/runtime-evidence/b3-question-review.json',
        'practice/runtime-evidence/b3-stateful-processing-local.json',
        'practice/runtime-evidence/2026-12-07-all-diagrams/render-results.json',
        'practice/runtime-evidence/2026-12-07-post-b4-library/article-render-results.json',
        'practice/runtime-evidence/path-link-audit.json',
        'practice/runtime-evidence/2026-12-07-post-b4-validate.log',
        'practice/runtime-evidence/2026-12-07-post-b4-content-check.log',
        'b4-deck-semantic-review.md',
        'practice/runtime-evidence/b4-deck-review.json',
        'practice/check_b4_decks.py',
        'professional-blueprint-and-track-points.md',
    ]))
    validation['full_track_review_complete'] = False
    validation['seeded'] = False
    validation['deployed'] = False
    validation_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    progress_path = ROOT / 'review-progress.md'
    progress = progress_path.read_text(encoding='utf-8')
    marker = '## 2026-12-07 — B3 Professional hoàn tất source và render hiện hành'
    if marker in progress:
        progress = progress[:progress.index(marker)]
    progress += (
        '\n## 2026-12-07 — B3 Professional hoàn tất source và render hiện hành\n\n'
        '- B3 đã bổ sung bốn learn diagram, sáu bài library chi tiết, năm deck × 25 thẻ và 109 câu mới. Nội dung đang nằm trong hai chapter source cũ (`processing` 15 lesson, `productionizing` 17 lesson); chưa tái cấu trúc chúng thành chapter/domain theo blueprint. Toàn path hiện có 77 lesson/2.150 phút, bảy chapter source, đủ chín domain.\n'
        '- Câu hỏi B3 đạt quota chính xác: code-processing 58 (14/33/11, 12 multi), manipulation 51 (11/28/12, 9 multi). Single-answer positions đã cân bằng. So với 211 câu Databricks còn lại: exact/normalized duplicate 0, ID collision 0, 295 lexical candidates; đã ghi các quyết định semantic đại diện và giới hạn trong `b3-question-semantic-review.md`. Không khẳng định mọi tín hiệu lexical đã được duyệt ngữ nghĩa.\n'
        '- SQLite latest-state fixture đạt: 6 event, replay thêm 0, stale version bị bỏ qua, tombstone giữ nguyên, không hồi sinh key đã xóa. Đây không phải kiểm thử Delta/AUTO CDC/Structured Streaming hoặc Databricks runtime.\n'
        '- App thật: 10 learn diagram × desktop/mobile/dark, 192 trạng thái, geometry/page error 0; 21 library × desktop/mobile/dark, 63 trạng thái, passed. Path/link audit: 77 lesson, 2.150 phút, 66 external URLs, 55 internal resources, đủ domain. Root `npm run validate` và `npm run content:check` đạt sau B4.\n'
        '- B4 đã mở với 16 lesson theo hai chapter governance/security, mini-project/checkpoint cho mỗi chapter, hai bài library chi tiết, 50 thẻ mới ở hai deck, và render bài đọc đạt. Exact front duplicate 0; ba lexical candidates đã được triage theo mục tiêu. Còn bank 81 câu và learn/runtime review; chưa nghiệm thu B4. Part 6 còn B4–B6, tổ chức lại chapter theo 9 domain, review legacy, 18 migration câu đổi ID chưa duyệt, một nhóm card trùng `Repair run` chờ quyết định riêng, và managed Databricks runtime chưa có bằng chứng. Không seed/deploy.\n'
    )
    progress_path.write_text(progress, encoding='utf-8')
    print(json.dumps({'inventory': validation['inventory'], 'current_render': validation['current_render'],
                      'full_track_review_complete': validation['full_track_review_complete']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
