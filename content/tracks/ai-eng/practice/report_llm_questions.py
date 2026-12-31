"""Record LLM-bank review and current cumulative bindings without rewriting earlier receipts."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/llm-question-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    review=read(OUT/'review.json');check=read(OUT/'check.json');before=read(OUT/'before.json')
    foundation=read(ROOT/'practice/runtime-evidence/foundation-question-review/check.json')
    assert check['passed'] and check['source_sha256']==sha(ROOT/'questions/llm-basics.yaml')
    assert foundation['source_sha256']==sha(ROOT/'questions/foundations.yaml')
    assert check['ui_sha256']==foundation['ui_sha256']==sha(ROOT.parents[2]/'src/screens/Exam.tsx')
    assert all(sha(ROOT/p)==h for p,h in before['protected_sources'].items())
    assert all(x['exit_code']==0 and sha(ROOT/x['log'])==x['sha256'] for x in check['commands'])
    frows=read(ROOT/'practice/runtime-evidence/foundation-question-review/review.json')['rows']
    candidates=[]
    for keeper,replacement,reason in [
        (review['rows'][14],review['rows'][34],'Context không tự cập nhật trọng số và pretraining/inference cùng kiểm ranh giới học tham số; cần đề thay có thao tác khác trước khi tính hai câu độc lập.'),
        (frows[41],review['rows'][31],'foundations Q42 và llm-basics Q32 cùng kiểm mock/replay không chứng minh model quality; bối cảnh khác nhưng quyết định gần nhau.')]:
        candidates.append(dict(keep=dict(id=keeper['id'],stem=keeper['after']['stem']),candidate_replace=dict(id=replacement['id'],stem=replacement['after']['stem']),reason=reason,approval_received=False,applied=False,replacement_stem_proposed=False))
    (OUT/'semantic-candidates.json').write_text(json.dumps(dict(rows=candidates,fully_duplicate_free=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pending=read(OUT/'pending-stem.json')
    lines=['# Review 40 câu LLM basics', '',
        'Đọc riêng stem, lựa chọn, đáp án và lời giải của đủ40 câu. Sửa28 explanation và hai lựa chọn đúng '
        'ở Q2/Q8 để bỏ khái quát sai; đổi thứ tự lựa chọn và cập nhật answer tương ứng. Giữ toàn bộ stem, '
        'type, difficulty, thứ tự câu và ID. Các câu không có lỗi trong phạm vi đọc vẫn có nhận xét riêng.', '',
        '## Các sửa factual cần chú ý', '',
        '- Q1: temperature không là đơn vị tính phí, nhưng sampling có thể đổi độ dài output; so usage/config/request '
        'trước khi quy nguyên nhân tăng tiền cho ngôn ngữ.',
        '- Q2: bỏ đáp án mọi API LLM là stateless. Request cần dữ liệu hoặc tham chiếu state theo hợp đồng; '
        'dịch vụ quản lý state không đồng nghĩa model đã học trọng số mới.',
        '- Q8: refund policy liên quan chủ đề hoàn tiền, không đồng nghĩa hoàn toàn với hoàn trả tiền. '
        'Sửa lựa chọn/giải thích, nhưng lỗi gọi cả hai cụm là tiếng Việt còn nằm trong stem và chưa được phép đổi ID.',
        '- Q3/Q14: low/high temperature là xu hướng khi model hỗ trợ, không là bảo đảm lặp tuyệt đối, đúng sự thật hoặc luôn đa dạng.',
        '- Q6/Q9/Q11: tách context budget với usage, exact dot/cosine với ANN/latency, output truncation với refusal/lỗi khác.',
        '- Q22/Q23/Q26/Q38: nullable khác required; Pydantic có coercion mặc định; annotation format date chưa chắc được thực thi. '
        'Các mối quan hệ nghiệp vụ vẫn cần kiểm rõ.', '',
        '## Nhận xét từng câu', '', '| Câu | Nhận xét | Trường thay đổi |', '|---|---|---|']
    for row in review['rows']:lines.append(f"| Q{row['number']} | {row['review_note']} | {', '.join(row['changed_fields']) or 'Giữ'} |")
    lines += ['', '## Stem và trùng ý chưa giải quyết', '',
        f"Q8: `{pending['old_id']}` → `{pending['proposed_id']}` **chưa áp dụng**.", '',
        pending['proposed_stem'], '',
        'Đề đầy đủ ở [pending-stem.json](practice/runtime-evidence/llm-question-review/pending-stem.json). '
        'Đây là sửa mô tả ngôn ngữ, không phải đã duyệt hoặc thay một câu trùng.', '',
        'Thêm hai nhóm ứng viên trùng quyết định: LLM Q15/Q35, và foundations Q42/LLM Q32. '
        'Cộng ba cặp của bank nền tảng thành năm nhóm đang mở trong 90 câu đã rà. '
        'Chưa viết stem thay cho hai nhóm mới; không tự xóa hoặc chuyển ID. '
        '[Chi tiết](practice/runtime-evidence/llm-question-review/semantic-candidates.json).', '',
        '## Thực hành và kiểm giao diện', '',
        'Python cục bộ dùng Pydantic2.14.4 và jsonschema4.26.0: thiếu required key bị loại, explicit null được nhận '
        'khi schema nullable; chuỗi3 được model thường chuyển số, strict model từ chối; enum không nhận critical; '
        'date annotation mặc định không chặn 2027-02-31, FormatChecker và Pydantic date chặn; 2028-02-29 được nhận. '
        'Tổng trọng số attention minh họa bằng5; ba unit-vector dot scores bằng cosine scores.', '',
        '[Native receipt](practice/runtime-evidence/llm-question-review/native-references.json) ghi14 kết quả quan sát. '
        'Đây không là chạy Transformer, embedding model, ANN backend hoặc structured-output API của nhà cung cấp.', '',
        'Worker grade/normalize thật được trích và chạy trong Node24:296 lượt, gồm mọi lựa chọn single, '
        'mọi tập con multi và các accepted text variants. React Exam thực đạt120 lượt/40 câu ở desktop/mobile/dark. '
        'Phản hồi check được cấp từ worker-core probe qua API fixture, không D1/model thật. '
        'validate/content:check exit0;350 ID câu giữ nguyên,87 file nguồn ngoài bank giữ hash đầu lô.', '',
        'Cumulative hiện hành:90/350 câu,646 lượt worker-core và270 lượt UI từ hai lô có source/UI hashes khớp. '
        'Đây là ghép độ phủ hai nguồn không đổi, không phải một lần chạy liên tục90 câu. Còn260 câu và '
        'review ngữ nghĩa324 thẻ; không nhận hết trùng hoặc nghiệm thu toàn track.', '',
        '## Nguồn đối chiếu và giới hạn', '',
        '- State và nối lượt: [OpenAI conversation state](https://developers.openai.com/api/docs/guides/conversation-state). '
        'Refusal/incomplete và giới hạn schema: [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).',
        '- Required/null: [JSON Schema object](https://json-schema.org/understanding-json-schema/reference/object). '
        'Format: [JSON Schema string](https://json-schema.org/understanding-json-schema/reference/string#format). '
        'Coercion/strict: [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/).',
        '- Attention ở mức trực giác: [Attention Is All You Need](https://arxiv.org/abs/1706.03762). '
        'Không dùng ví dụ một chiều thay toàn bộ kiến trúc.',
        '- [Lost in the Middle](https://arxiv.org/abs/2307.03172) là kết quả trên những nhiệm vụ/model nghiên cứu, '
        'không một luật của mọi model hiện hành. [M3-Embedding](https://arxiv.org/abs/2402.03216) minh họa '
        'nghiên cứu retrieval đa ngôn ngữ, không xác nhận score của hai cụm trong câu hỏi local.', '',
        'Các trang được đọc qua công cụ web, không nhận đã GET trực tiếp hoặc benchmark provider. '
        'Trang counting-tokens không đọc được trong lượt này và không được tính vào nguồn đã xác minh. '
        'Giữ nguyên23 trường hợp card migration đang chờ; không seed/deploy.', '']
    report=ROOT/'llm-question-review.md';report.write_text('\n'.join(lines),encoding='utf-8')
    current=dict(before['protected_sources']);current['questions/llm-basics.yaml']=check['source_sha256']
    chain=dict(passed=True,reviewed_banks={'foundations':50,'llm-basics':40},reviewed_questions=90,
        total_bank=350,remaining_questions=260,source_sha256=current,question_id_changes=0,
        worker_checks=646,browser_presentations=270,ui_sha256=check['ui_sha256'],
        phases=[dict(name='foundations',check_sha256=sha(ROOT/'practice/runtime-evidence/foundation-question-review/check.json')),
                dict(name='llm-basics',check_sha256=sha(OUT/'check.json'))],
        semantic_candidate_groups=5,pending_stem_proposal='practice/runtime-evidence/llm-question-review/pending-stem.json',
        fully_duplicate_free=False,full_track_review_complete=False,seeded=False,deployed=False)
    (ROOT/'practice/runtime-evidence/question-review-chain.json').write_text(json.dumps(chain,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    status_path=ROOT/'lecture-review-validation.json';status=read(status_path)
    status['latest_llm_question_review']=dict(evidence='practice/runtime-evidence/llm-question-review/check.json',
        reviewed_questions=40,explanations_changed=28,correct_option_text_corrections=[2,8],
        id_changes=0,pending_stem_changes=1,worker_checks=296,browser_presentations=120)
    status['current_question_review_chain']=dict(evidence='practice/runtime-evidence/question-review-chain.json',
        reviewed_questions=90,total=350,remaining=260,semantic_candidates=5,id_changes=0)
    status['full_track_review_complete']=False
    status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=ROOT/'review-progress.md';old=p.read_text(encoding='utf-8');marker='<!-- llm-bank-current -->';assert marker not in old
    prefix=marker+'\n\nHiện hành: đã rà90/350 câu qua foundations50 và llm-basics40, còn260 câu. Lô LLM sửa28 lời giải và hai lựa chọn factual, giữ mọi stem/ID;296 lượt worker và120 lượt UI đạt. Năm nhóm ứng viên trùng ý còn mở, stem Q8 cần sửa mô tả hai ngôn ngữ vẫn chờ duyệt. [Review LLM](llm-question-review.md), [chain nguồn hiện hành](practice/runtime-evidence/question-review-chain.json). Báo cáo foundations bên dưới là mốc lô trước; các receipt cũ được giữ, không chạy lại assertion mọi nguồn khác còn nguyên khi lô tiếp theo đã sửa một bank. Chưa review ngữ nghĩa hết324 thẻ, chưa nghiệm thu toàn track hoặc seed/deploy.\n\n'
    p.write_text(prefix+old,encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed_questions=90,remaining=260,semantic_candidates=5,id_changes=0)))


if __name__=='__main__':main()
