"""Publish the bounded question review after its actual worker/browser checks pass."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/foundation-question-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    review=read(OUT/'review.json');check=read(OUT/'check.json');before=read(OUT/'before.json')
    assert check['passed'] and check['source_sha256']==sha(ROOT/'questions/foundations.yaml')
    assert check['review_sha256']==sha(OUT/'review.json')
    assert all(sha(ROOT/p)==h for p,h in before['protected_sources'].items())
    assert all(x['exit_code']==0 and sha(ROOT/x['log'])==x['sha256'] for x in check['commands'])
    candidates=[]
    for keeper,replace,reason in [
        (4,40,'Cùng kiểm status200 không đủ xác nhận hợp đồng JSON; HTML là một ví dụ cụ thể nhưng quyết định đáp án vẫn tương tự.'),
        (12,41,'Cùng chọn jitter để phá retry đồng bộ; số client/lịch retry chưa tạo kỹ năng quyết định khác.'),
        (16,39,'Cùng kiểm giữ leading zero bằng ID dạng chuỗi; hai thực thể trong Q39 làm rõ hậu quả nhưng vẫn cùng quyết định.')]:
        a=review['rows'][keeper-1];b=review['rows'][replace-1]
        candidates.append(dict(keep=dict(number=keeper,id=a['id'],stem=a['after']['stem']),
            candidate_replace=dict(number=replace,id=b['id'],stem=b['after']['stem']),reason=reason,
            replacement_stem_proposed=False,approval_received=False,applied=False))
    (OUT/'semantic-candidates.json').write_text(json.dumps(dict(rows=candidates,fully_duplicate_free=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Review ngân hàng nền tảng AI — 50 câu B1', '',
        'Đã đọc riêng stem, bốn lựa chọn, đáp án và lời giải của đủ 50 câu trong foundations. '
        'Đây là lô đầu của phần rà toàn ngân hàng 350 câu, không thay kết quả review bài giảng thành nghiệm thu câu hỏi/thẻ.', '',
        '## Sửa đã áp dụng', '',
        '- Đổi thứ tự lựa chọn và cập nhật chỉ mục đáp án tương ứng; giữ nguyên mọi lựa chọn và nội dung đáp án đúng. '
        'Giữ type, difficulty, stem, thứ tự câu và ID. Nguồn cũ có chu kỳ đáp án 0–1–2–3 đúng cả 50 câu; '
        'sau sửa, đoán theo chu kỳ cũ chỉ đúng 7/50. Phân bổ vị trí vẫn 13/13/12/12. '
        'Đây là bỏ một mẫu đoán, không phải hiệu chỉnh độ khó hay làm ngân hàng không thể đoán.',
        '- Làm rõ 17 lời giải: POST không luôn tạo mới; DictReader không tự validate; biến môi trường không tự bảo vệ secret; '
        'read timeout khác deadline tổng; idempotency có hợp đồng/phạm vi; fixture và dependency pin có giới hạn; '
        'ID normalization cần hợp đồng; metric có mẫu số0; grouping không chặn mọi leakage; scaler cần fit trong train fold; '
        'success toàn tác vụ và chất lượng có điều kiện phải có mẫu số riêng.',
        '- Không đụng 23 trường hợp thẻ cũ; các deck, bảy bank còn lại, learn, library và path giữ hash đầu lô. '
        'Không thay hoặc xóa câu, không tự duyệt stem mới.', '',
        '## Nhận xét từng câu', '', '| Câu | Nhận xét | Trường thay đổi |', '|---|---|---|']
    for row in review['rows']:
        lines.append(f"| Q{row['number']} | {row['review_note']} | {', '.join(row['changed_fields']) or 'Giữ'} |")
    lines += ['', '## Trùng ý còn mở', '',
        'Ít nhất ba cặp ứng viên vẫn cần đề thay khác kỹ năng và duyệt trước khi đổi stem/ID: '
        '**Q4/Q40, Q12/Q41, Q16/Q39**. Giữ câu đầu làm mốc trong đề xuất; chưa áp dụng thay thế. '
        'Bảng ID/stem và lý do ở [semantic-candidates.json](practice/runtime-evidence/foundation-question-review/semantic-candidates.json). '
        'Việc đổi vị trí lựa chọn không xử lý trùng ý.', '',
        'Các nhóm precision/recall→tính số và grouping→cross-validation được đọc theo thao tác cần làm, '
        'không chỉ so từ giống nhau; vẫn cần đối chiếu với bảy bank còn lại trước kết luận toàn track. '
        'Chưa kiểm ngữ nghĩa toàn bộ 324 thẻ; không gọi track đã hết trùng.', '',
        '## Kiểm chứng', '',
        'Worker grade thực được trích từ source và chạy trong Node24: 50 câu ×7 response gồm cả bốn lựa chọn, '
        'null, ngoài miền và string thay số =350 lượt; mỗi câu chỉ nhận đúng một lựa chọn số. '
        'Đây là kiểm hàm thật trong VM, chưa chạy endpoint/D1.', '',
        'React Exam thực kiểm đủ 50 câu ở desktop/mobile/dark, tổng150 lượt chọn và xem feedback. '
        'API check được chặn và trả từ kết quả worker-core riêng, không viết DB hoặc gọi model. '
        'Đối chiếu stem/lời giải với nguồn, không tràn ngang hoặc lỗi JavaScript. '
        'Không dùng kiểm render làm bằng chứng kiến thức hoặc độ khó đã được hiệu chỉnh.', '',
        'validate/content:check đều exit0. So đủ350 ID câu hiện hành với baseline đầu lô:0 đổi; '
        'mọi file nguồn ngoài foundations giữ hash. Snapshot cũ, before/after từng trường và logs nằm ở '
        '[review](practice/runtime-evidence/foundation-question-review/review.json), '
        '[worker](practice/runtime-evidence/foundation-question-review/worker-grading.json), '
        '[check](practice/runtime-evidence/foundation-question-review/check.json).', '',
        '## Nguồn đối chiếu', '',
        '- HTTP safe/POST/401/content semantics: [RFC9110](https://www.rfc-editor.org/rfc/rfc9110.html). '
        'Rate limit429: [RFC6585 §4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4).',
        '- Python mappings và môi trường: [csv](https://docs.python.org/3/library/csv.html), '
        '[venv](https://docs.python.org/3/library/venv.html).',
        '- Phân loại timeout theo hợp đồng client: [HTTPX timeouts](https://www.python-httpx.org/advanced/timeouts/). '
        'Không từ đó suy mọi SDK có cùng timeout defaults.',
        '- Rò rỉ và preprocessing: [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html). '
        'Nhóm thực thể/folds: [cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html). '
        'Precision/recall/F1 và mẫu số0: [model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).', '',
        'Các URL được đọc bằng công cụ web; không gọi đây là một lượt GET trực tiếp hoặc chép bài tập của nguồn vào ngân hàng. '
        'Không dùng câu đã được nhìn/điều chỉnh để cam kết chất lượng trên test giữ riêng.', '',
        'Tiếp theo: rà llm-basics rồi RAG/SQL/safety/agents/ops/graph và thẻ tương ứng; '
        'đề thay trùng phải có nhiệm vụ khác, không chỉ đổi số hoặc bối cảnh. Không seed/deploy lô này.', '']
    report=ROOT/'foundation-question-review.md';report.write_text('\n'.join(lines),encoding='utf-8')
    status_path=ROOT/'lecture-review-validation.json';status=read(status_path)
    status.update(latest_foundation_question_review=dict(reviewed_questions=50,total_bank=350,
        semantic_candidates=3,explanations_changed=17,id_changes=0,worker_checks=350,browser_presentations=150,
        evidence='practice/runtime-evidence/foundation-question-review/check.json',
        report='foundation-question-review.md',source_sha256=check['source_sha256'],
        protected_sources_unchanged=check['protected_sources_unchanged'],seeded=False,deployed=False),
        full_track_review_complete=False)
    status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(reviewed=50,total_bank=350,semantic_candidates=3,ids_changed=0,report_sha256=sha(report))))


if __name__=='__main__':main()
