"""Bind manual grammar review to current source and preserve earlier retrieval evidence."""
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import json
import subprocess

from record_web_source_review import ROOT, current_source, sha, write

OUT = ROOT / 'practice/runtime-evidence/2026-12-04-supplemental-grammar'


def main():
    before = current_source()
    baseline_path = ROOT / 'practice/runtime-evidence/2026-12-04-web-source-review/source-id-audit.json'
    baseline = json.loads(baseline_path.read_text(encoding='utf-8'))
    assert before['source_sha256'] == baseline['source_sha256']
    assert before == baseline['rows']
    assert len(before['source_sha256']) == 63 and len(before['cards']) == 562 and len(before['questions']) == 295
    frozen_paths = [
        'practice/runtime-evidence/2026-12-04-source-recheck/source-links.json',
        'practice/runtime-evidence/2026-12-04-source-recheck/browser-source-links.json',
        'practice/runtime-evidence/2026-12-04-source-recheck/browser-http1-source-links.json',
        'practice/runtime-evidence/2026-12-04-web-source-review/content-review.json',
        'source-content-observations.json',
    ]
    frozen = {p: sha(ROOT / p) for p in frozen_paths}
    review_path = ROOT / 'supplemental-grammar-review.json'
    review = json.loads(review_path.read_text(encoding='utf-8'))
    assert not review['original_cambridge_urls_confirmed'] and len(review['groups']) == 5
    original_unread = {r['url'] for r in json.loads((ROOT / 'source-content-observations.json').read_text(encoding='utf-8'))['rows'] if not r['readable']}
    assert {g['blocked_original'] for g in review['groups']} == original_unread
    sources = sorted({s for g in review['groups'] for s in g['sources_read']})
    files = sorted({p for g in review['groups'] for p in g['files']})
    assert len(sources) == 9 and len(files) == 5
    assert all(urlparse(s).netloc == 'learnenglish.britishcouncil.org' for s in sources)
    for group in review['groups']:
        text = '\n'.join((ROOT / p).read_text(encoding='utf-8') for p in group['files'])
        for check in group['checks']:
            assert check['anchor'] in text, check['anchor']
    checks_count = sum(len(g['checks']) for g in review['groups'])
    assert checks_count == 16
    # Check the concrete dates already used by the reported-speech lesson.
    weekdays = {d.isoformat(): d.strftime('%A') for d in [date(2027, 1, 11), date(2027, 1, 12), date(2027, 1, 14)]}
    assert list(weekdays.values()) == ['Monday', 'Tuesday', 'Thursday']
    direct_path = OUT / 'direct-links.json'
    direct = json.loads(direct_path.read_text(encoding='utf-8'))
    assert direct['total'] == 8 and len(direct['rows']) == 8
    direct_ok = sum(r['status'] == 200 for r in direct['rows'])
    lines = ['# Đối chiếu bổ sung năm nhóm ngữ pháp EN', '',
        'Đọc lại năm bài library hiện có và kiểm 16 điểm cụ thể với chín trang British Council. '
        'Không thay nội dung hoặc URL bài học; chưa nghiệm thu toàn EN.', '',
        '## Kết quả theo nhóm', '', '| Nhóm | Bài local | Số điểm kiểm | Giới hạn |', '|---|---|---|---|']
    for g in review['groups']:
        links = ', '.join(f'[{Path(p).stem}]({p})' for p in g['files'])
        lines.append(f"| {g['topic']} | {links} | {len(g['checks'])} | {g['limits']} |")
    lines += ['', 'Nhận xét từng điểm và nguồn tương ứng ở [review JSON](supplemental-grammar-review.json). '
        'Các điểm đã kiểm không phát hiện nhu cầu sửa kiến thức trong phạm vi này. Không dùng kết quả đó '
        'để xác nhận mọi ví dụ, IPA, rubric, câu hỏi hoặc toàn bộ ngữ pháp của track.', '',
        '## Nguồn đã đọc qua dịch vụ web', '']
    lines += [f'- [British Council: {s.split("/")[-1]}]({s}).' for s in sources]
    lines += ['', 'Dùng phần giải thích của đơn vị xuất bản, không lấy bình luận người dùng làm bộ đáp án. '
        'Hai URL có page= là trang phân trang bình luận vẫn hiển thị phần giải thích; không thay URL local bằng chúng.', '',
        '## Truy cập và bằng chứng', '',
        f'- Lượt GET mới chỉ kiểm tám URL canonical bổ sung: {direct_ok}/8 trả HTTP 200; '
        f'{sum(r.get("error", "").startswith("TimeoutError") for r in direct["rows"])} timeout. '
        'Đây không phải lượt kiểm lại 30 URL trong bài học. Web retrieval và direct GET là hai cách truy cập riêng.',
        '- Năm Cambridge URL vẫn chưa đọc được. Bằng chứng direct GET cũ 15/30 và các kết quả Chrome giữ nguyên; '
        'không cộng chín trang bổ sung vào mẫu 30 hoặc gọi Cambridge đã xác minh.',
        '- Calendar xác nhận 11/01/2027 là thứ Hai, 12/01 là thứ Ba, 14/01 là thứ Năm. '
        'Đây là kiểm mốc của ví dụ, không chứng minh nhân vật đã gửi bản nháp.',
        '- 63 hash nguồn, 562 ID thẻ và 295 ID câu được so với baseline source review trước rồi kiểm lại cuối lô. '
        'Không sinh câu hỏi mới, không đổi ID, không seed/deploy.', '',
        '[Receipt](practice/runtime-evidence/2026-12-04-supplemental-grammar/review.json), '
        '[GET mới](practice/runtime-evidence/2026-12-04-supplemental-grammar/direct-links.json). '
        'Writing gốc `s_f842602ff68d6580` vẫn chờ duyệt đề thay; lượt đối chiếu này không đóng ngoại lệ đó.', '']
    report_path = ROOT / 'supplemental-grammar-review.md'
    report_path.write_text('\n'.join(lines), encoding='utf-8')
    commands = []
    for script in ['validate', 'content:check']:
        result = subprocess.run(['npm.cmd', 'run', script], cwd=ROOT.parents[2], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', check=False)
        log = OUT / (script.replace(':', '-') + '.log')
        log.write_text(result.stdout, encoding='utf-8')
        commands.append(dict(command='npm run ' + script, exit_code=result.returncode,
                             log=str(log.relative_to(ROOT)).replace('\\', '/'), sha256=sha(log)))
        assert result.returncode == 0, result.stdout[-3000:]
    assert current_source() == before
    assert all(sha(ROOT / p) == h for p, h in frozen.items())
    assert any(q['id'] == 's_f842602ff68d6580' for q in before['questions'])
    receipt = dict(passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(),
        scope=review['scope'], manual_claim_checks=checks_count, source_articles_compared=5,
        web_sources_read=9, supplemental_direct_urls=8, supplemental_direct_http_200=direct_ok,
        original_30_url_direct_status_updated=False, original_cambridge_urls_confirmed=False,
        source_sha256=before['source_sha256'], source_files_compared=63, source_edits=0,
        cards_compared=562, questions_compared=295, card_id_changes=0, question_id_changes=0,
        ids_before=before, ids_after=current_source(), frozen_prior_evidence_sha256=frozen,
        date_check=weekdays, commands=commands, observations_sha256=sha(review_path),
        report_sha256=sha(report_path), direct_links_sha256=sha(direct_path),
        helper_sha256=sha(Path(__file__)), writing_replacement_still_pending=True,
        full_track_review_complete=False, seeded=False, deployed=False)
    write(OUT / 'review.json', receipt)
    status_path = ROOT / 'lecture-review-validation.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    status['latest_supplemental_grammar_review'] = dict(evidence=str((OUT / 'review.json').relative_to(ROOT)).replace('\\', '/'),
        manual_claim_checks=16, local_articles=5, web_sources_read=9, supplemental_direct_http_200=direct_ok,
        original_30_url_direct_status_updated=False, original_cambridge_urls_confirmed=False,
        source_edits=0, ids_changed=0, passed=True)
    status['full_track_review_complete'] = False
    write(status_path, status)
    marker = '<!-- supplemental-grammar-review -->'
    prefix = (marker + '\n\nĐã đối chiếu thêm **16 điểm ngữ pháp trong năm bài library** với chín trang '
              'British Council đọc được qua web. [Phạm vi và giới hạn](supplemental-grammar-review.md). '
              f'GET trực tiếp tám URL bổ sung: {direct_ok}/8 trả200; không thay kết quả 15/30 cũ hoặc '
              'xác nhận năm URL Cambridge. Không sửa nguồn/ID; Writing vẫn chờ duyệt.\n\n')
    for name in ['review-progress.md', 'source-audit.md']:
        path = ROOT / name
        previous = path.read_text(encoding='utf-8')
        if marker not in previous:
            path.write_text(prefix + previous, encoding='utf-8')
    print(json.dumps(dict(passed=True, grammar_checks=16, source_articles=5,
        web_sources=9, direct_http_200=direct_ok, unchanged_source_files=63, ids_changed=0)))


if __name__ == '__main__':
    main()
