"""Record the complete render result while keeping curriculum/duplicate decisions open."""
from pathlib import Path
import json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    proof=read('current-render-check.json');assert proof['passed']
    initial=read('initial-all-diagrams/render-results.json');changes=read('diagram-geometry-amendments.json')
    samples=read('final-sample-diagrams/render-results.json');assert samples['passed'] and samples['lessons']==2
    final=read('final-all-diagrams/render-results.json')
    assert all(final['source_sha256'][slug]==sha for slug,sha in samples['source_sha256'].items())
    images=['final-sample-diagrams/sheets/desktop-consistent-hashing.png','final-sample-diagrams/sheets/desktop-design-chat.png']
    assert all((E/path).is_file() for path in images)
    bad_states=sum(bool(s['issues']) or s['pageOverflow'] for s in initial['states'])
    lines=['# System Design — kiểm render và sửa bố trí','',
           'Ngày 2026-12-04. Kiểm mọi bước của 30 learn hiện có; chưa lập blueprint hoặc sinh nội dung mới khi Bước 0 còn chờ duyệt.','',
           '## Lỗi trước sửa','',
           'Lượt đầu có **111 lượt phát hiện hình học** ở '+str(bad_states)+' trạng thái; chúng lặp từ **8 nhãn trong 7 bài**, không phải 111 nguyên nhân độc lập. Không có tràn ngang toàn trang hoặc lỗi JavaScript. Bằng chứng lỗi giữ nguyên tại `practice/runtime-evidence/initial-all-diagrams/render-results.json`.','',
           '## Từng nhãn đã sửa','',
           '| Bài | Nhãn cạnh | Chuyển sang note ở bước |','|---|---|---:|']
    for row in changes['rows']:
        slug=Path(row['path']).stem
        for action in row['actions']:lines.append('| `'+slug+'` | '+action['label_moved_to_note']+' | '+str(action['step'])+' |')
    lines+=['','Giữ nguyên tên/ID node, cạnh, hướng cạnh, show/flow/focus, body, check và ID bài. Nhãn được chuyển thành note ở bước giải thích cạnh đó, kèm tên hai đầu cạnh; không xóa ý để né lỗi. Consistent hashing có hai nhãn được sửa trong cùng một file, receipt lưu cả hai thao tác và so sánh YAML sau cùng.','',
            '## Độ phủ sau sửa','',
            '- **30 learn / 233 step × desktop/mobile/dark = 699 trạng thái**. Đây là một lượt đầy đủ trên nguồn cuối, không cộng 699 cũ và mới để phóng đại độ phủ.',
            '- **30/30 motion check** đạt ở chế độ chuyển động bình thường; mọi node/cạnh theo từng show khớp nguồn, không chồng nhãn/node, cắt viewBox hoặc tràn ngang trang.',
            '- Lượt cuối dùng `--no-screenshots`: vẫn đo DOM/SVG và motion, không tạo thêm một bộ 699 ảnh. Hai bài consistent-hashing/design-chat có lượt chụp mẫu riêng gồm 51 trạng thái; không coi đó là 51 bước mới ngoài tập 699.',
            '- Đã xem contact sheet desktop của cả hai bài mẫu sau sửa. Các ảnh khác được đo bằng DOM/SVG, không tuyên bố đã nhìn bằng mắt từng ảnh.',
            '- Track hiện có **0 library, 0 lesson path**; không có kiểm render library/path được giả lập để gọi các phần này đạt.',
            '- Đối chiếu **211 thẻ và 106 câu** với mốc nguồn đầu: ID và nội dung thẻ/câu giữ nguyên. Chỉ bảy learn trong receipt thay đổi trình bày.','',
            'API nội dung được cấp từ YAML hiện hành bằng browser route interception, chạy React/CSS/SVG thật tại `127.0.0.1:4182`. PUT progress được chặn và trả fixture; không ghi D1. Không gọi AI hay triển khai.','',
            '`npm run validate` và `npm run content:check` toàn repo đều exit 0. Log ở `practice/runtime-evidence/render-validate.log` và `render-content-check.log`.','',
            '## Review độc lập chưa áp dụng','',
            '[Bốn cặp thẻ trùng](duplicate-card-review.md): đã so tám back/tags và đề xuất bản giữ. Chưa archive, suspend, xóa thẻ hoặc đổi front. Bốn nhóm trùng vẫn còn; không đánh dấu duplicate-free. Nếu sau này dùng archive để giữ lịch sử thì phải nói rõ ID rời manifest nguồn, không gọi đó là bộ ID nguồn không đổi.','',
            '[Hai bài nền tảng](foundation-review-findings.md): đã đọc request-lifecycle và latency-throughput, ghi các điều kiện TCP/HTTPS, boundary của Little, độc lập của fan-out và giới hạn số đo minh họa. Script dùng số hữu tỷ/trace giả để kiểm lập luận, không phải benchmark máy chủ thật. Các sửa kiến thức và stem ngân hàng chưa áp dụng.','',
            '## Bằng chứng và giới hạn','',
            '- `practice/runtime-evidence/current-render-check.json`: nguồn hiện hành, độ phủ và kiểm ID.',
            '- `final-all-diagrams/render-results.json`: 699 trạng thái và 30 motion; `final-sample-diagrams/render-results.json`: mẫu chụp có hash khớp nguồn cuối.',
            '- `diagram-geometry-amendments.json`: toàn văn/hash trước–sau và từng thao tác của bảy file.',
            '- `duplicate-card-review.json`: phạm vi bốn cặp, chưa thay thẻ.',
            '- `foundation-assumption-check.json`: phép kiểm giả thiết số học và hash nguồn hai bài/câu nền tảng.','',
            'Render đạt không chứng minh kiến thức đúng, thực hành triển khai/chịu tải đã chạy, mọi câu hết trùng ý hoặc người học đạt bậc. Blueprint, path, checkpoint/mini-project, review theo bậc và xử lý trùng còn chưa hoàn tất. **Chưa nghiệm thu toàn track. Không seed/deploy.**','']
    (R/'render-review.md').write_text('\n'.join(lines),encoding='utf-8')
    progress=R/'review-progress.md';text=progress.read_text(encoding='utf-8')
    marker='## 2026-12-04 — render toàn bộ và review giới hạn'
    if marker not in text:
        heading,rest=text.split('\n',1)
        latest='\n\n'+marker+'\n\nĐã sửa bố trí tám nhãn trong bảy learn và kiểm nguồn cuối: **699 trạng thái / 30 motion** đều đạt; validate/content:check exit 0. Giữ nguyên 211 thẻ, 106 câu và mọi ID. [Phạm vi và bằng chứng](render-review.md).\n\nĐã review bốn cặp thẻ trùng và hai bài nền tảng; phát hiện/đề xuất ghi riêng, chưa áp dụng thay đổi thẻ hoặc kiến thức. Bốn nhóm trùng vẫn còn. Blueprint/path/mốc bậc chờ duyệt; chưa nghiệm thu toàn track, không seed/deploy.\n\n## Mốc kiểm kê ban đầu\n'
        progress.write_text(heading+latest+rest,encoding='utf-8')
    p=R/'lecture-review-validation.json';status=json.loads(p.read_text(encoding='utf-8'))
    status.update(status='all-existing-diagrams-render-verified-blueprint-and-duplicate-decisions-pending',
                  source_files_changed=7,render_tested=True,current_render=proof,
                  duplicate_card_pairs_reviewed=4,duplicate_card_changes_applied=0,
                  foundation_lessons_reviewed_with_pending_findings=2,foundation_technical_corrections_applied=False,
                  manually_viewed=images,runtime_practice_tested=False,full_track_review_complete=False,seeded=False,deployed=False)
    status['checks']={'validate':{'exit_code':0,'log':'practice/runtime-evidence/render-validate.log'},
                      'content_check':{'exit_code':0,'log':'practice/runtime-evidence/render-content-check.log'}}
    p.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Recorded full699-state render;curriculum,ID and duplicate gates remain open.')

if __name__=='__main__':main()
