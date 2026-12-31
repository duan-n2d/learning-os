"""Publish verified presentation work without accepting the unreviewed curricula."""
from pathlib import Path
import json

TRACKS=Path(__file__).resolve().parents[2]

def main():
    for tid in ['dp600','kafka']:
        root=TRACKS/tid;e=root/'practice/runtime-evidence'
        proof=json.loads((e/'current-render-check.json').read_text(encoding='utf-8'));assert proof['passed']
        details=(
            'Bốn nhãn cạnh bị chồng node hoặc bị cắt ở viewBox trong lakehouse-vs-warehouse, dataflow-pipeline-notebook, direct-lake-fallback và deployment-pipelines-git. Đã chuyển nguyên ý nhãn vào note ở bước đang giải thích cạnh đó, kèm tên hai đầu cạnh. Giữ nguyên node, hướng cạnh, body và ID.\n\n'
            'Bài pyspark-essentials và xmla-external-tools bị tràn ngang trang trên mobile do code/URI nội tuyến dài. Đã chuyển chúng sang khối code. Biểu thức notebookutils trước/sau có cùng Python AST; URI XMLA được giữ nguyên từng ký tự, kiểm cả DOM hiển thị. Code block có thể cuộn ngang bên trong, không đẩy cả trang ra ngoài viewport.'
            if tid=='dp600' else
            'kafka-event-flow có hai lỗi: nhãn other keys đè Partition 0 và Consumer chồng Data sink. Đã chuyển nhãn thành note ở bước phân partition và đưa Consumer từ x=80 sang x=76. Không đổi key, tên node, hướng cạnh, flow, nội dung body, check hoặc ID. Hai bài library không sửa.'
        )
        library_dir='final-library-render-xmla' if tid=='dp600' else 'initial-library-render'
        lines=['# '+tid+' — kiểm render nội dung hiện có','',
               'Ngày 2026-12-04. Lượt này sửa lỗi trình bày được đo trên app, không thay blueprint đang chờ duyệt và không sinh bài/câu mới.','',
               '## Lỗi trước sửa và thay đổi','',details,'',
               'Lần chạy đầu có **'+str(proof['initial_geometry_issues'])+' lượt phát hiện hình học**, lặp theo bước/chế độ. Đây không phải '+str(proof['initial_geometry_issues'])+' lỗi nguyên nhân độc lập. Bằng chứng lỗi giữ ở `practice/runtime-evidence/initial-all-diagrams/render-results.json`.','',
               '## Độ phủ đạt sau sửa','',
               '| Hạng mục | Độ phủ |','|---|---:|',
               '| Learn | '+str(proof['learn'])+' bài / '+str(proof['steps'])+' step |',
               '| Toàn bộ step × desktop/mobile/dark | '+str(proof['diagram_states'])+' trạng thái duy nhất |',
               '| Motion bình thường | '+str(proof['motion_checks'])+' bài |',
               '| Library × desktop/mobile/dark | '+str(proof['library'])+' bài / '+str(proof['library_states'])+' lượt |',
               '| ID thẻ đã đối chiếu | '+str(proof['cards_compared'])+'; thay đổi 0 |',
               '| ID câu đã đối chiếu | '+str(proof['questions_compared'])+'; thay đổi 0 |','',
               'Đã kiểm đúng tập mọi lesson/bước/chế độ, hash nguồn, số node/cạnh theo show, chữ trong hộp, node/nhãn chồng nhau, viewBox, tràn ngang trang, lỗi JavaScript và chấm chuyển động. Bằng chứng cuối đều khớp source hiện hành.','',
               'Nội dung API lấy từ YAML/Markdown qua browser route interception; dùng React/CSS/SVG thật tại `127.0.0.1:4182`. Các PUT progress chỉ được trả bằng fixture, không ghi D1. Library chỉ có GET. Không gọi API AI hoặc nền tảng dữ liệu thật.','',
               'Các file nguồn sửa trong lô:','']
        lines+=['- `'+name+'`.' for name in proof['changed_source_files']]
        lines+=['','## Bằng chứng','',
                '- `practice/runtime-evidence/current-render-check.json`: kiểm đối chiếu nguồn và độ phủ.',
                '- `practice/runtime-evidence/final-all-diagrams/render-results.json`: mọi bước ở cả ba chế độ.',
                '- `practice/runtime-evidence/'+library_dir+'/article-render-results.json`: toàn bộ library.',
                '- `practice/runtime-evidence/presentation-amendment.json`: bản nguồn/hash trước và sau sửa.',
                '- `practice/runtime-evidence/render-validate.log` và `render-content-check.log` trong track dp600: validate/content:check toàn repo exit 0.','']
        if tid=='dp600':
            lines+=['DP-600 còn có `diagram-geometry-amendments.json`, `xmla-inline-wrap-amendment.json` và `reflowed-article-mobile/check.json`. Đã xem contact sheet desktop deployment-pipelines-git cùng ảnh mobile hai đoạn code được sửa.','',
                    'Hai lượt render library chưa đạt được giữ riêng: initial-library-render dừng tại PySpark mobile; final-library-render dừng tại XMLA mobile. Cả hai đã ghi terminal/failed, không coi trạng thái running cũ là một tiến trình còn chạy. Lượt đầy đủ cuối dùng final-library-render-xmla.','']
        else:
            lines+=['Đã xem contact sheet desktop kafka-event-flow sau sửa, thấy Consumer và Data sink tách nhau, nhãn other keys nằm ở note. Các ảnh còn lại được kiểm bằng DOM/SVG; không tuyên bố đã nhìn từng ảnh.','']
        lines+=['## Giới hạn và phần còn thiếu','',
                'Render đạt không chứng minh kiến thức đúng, lab chạy được trên Fabric/Kafka thật, câu hỏi hết trùng ý hoặc người học qua bậc. Chưa nghiệm thu toàn track. Kế hoạch theo bậc, câu hỏi cần bổ sung và các mốc học vẫn chờ bước blueprint/track point; các số kiểm kê ban đầu giữ để đối chiếu, không bị ghi đè.','',
                'Không seed/deploy. Code ứng dụng không đổi. Chỉ helper kiểm render dùng chung có thêm tùy chọn `--all-dark-steps`, để kiểm mọi bước dark thay vì chỉ bước cuối; mặc định cũ giữ nguyên.','']
        (root/'render-review.md').write_text('\n'.join(lines),encoding='utf-8')
        progress=root/'review-progress.md';text=progress.read_text(encoding='utf-8')
        marker='## 2026-12-04 — render và sửa trình bày'
        if marker not in text:
            head,rest=text.split('\n',1)
            text=head+'\n\n'+marker+'\n\nĐã kiểm toàn bộ learn/library hiện có và sửa các lỗi trình bày đo được. '+f"Đạt {proof['diagram_states']} trạng thái sơ đồ, {proof['motion_checks']} kiểm motion và {proof['library_states']} lượt library. "+'Giữ nguyên ID; validate/content:check đạt. [Phạm vi và bằng chứng](render-review.md).\n\nChưa review hoàn tất kiến thức/thực hành hoặc nghiệm thu bậc. Blueprint vẫn chờ duyệt; không seed/deploy.\n\n## Mốc kiểm kê ban đầu\n'+rest
            progress.write_text(text,encoding='utf-8')
        p=root/'lecture-review-validation.json';d=json.loads(p.read_text(encoding='utf-8'))
        d.update(status='inventory-and-current-content-render-verified-blueprint-pending',source_files_changed=len(proof['changed_source_files']),
                 render_tested=True,current_render=proof,runtime_practice_tested=False,full_track_review_complete=False)
        d['checks']={'validate':{'exit_code':0,'log_track':'dp600','log':'practice/runtime-evidence/render-validate.log'},
                     'content_check':{'exit_code':0,'log_track':'dp600','log':'practice/runtime-evidence/render-content-check.log'}}
        p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('Recorded '+tid+' current render proof;curriculum acceptance remains false.')

if __name__=='__main__':main()
