"""Space the per-card editorial notes naturally; keep all deck content and the baseline immutable."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b6-card-review'
notes=[
 'Giữ định nghĩa đúng; thêm dữ liệu, quyền và config vào bộ artifact, ví dụ đích kèm dịch Việt.',
 'Offline không chỉ chạy trước deploy và bộ ca không bất biến mãi; thêm version, điều kiện so và giới hạn tổng quát hóa.',
 'Thêm mẫu số, workload và nhiễu; không suy quan hệ nhân quả chỉ từ feedback giảm sau release.',
 'Bỏ mặc định set phải nhỏ hoặc mọi bug tự thêm; cần quyền dữ liệu, review nhãn và bộ nghiệm thu độc lập.',
 'Thêm so theo ca/nhóm, gate an toàn, chi phí và latency; tổng điểm tăng không bù regression nghiêm trọng.',
 'Bỏ tỷ lệ 30% như mặc định; giữ giao thức độc lập và ghi nghi trùng Test split B1, chưa xóa/gộp.',
 'Giữ recall/hit/ANN riêng, thêm oracle, ID trùng và ca không có evidence đúng; ghi trùng mục tiêu với thẻ B3.',
 'Thêm mẫu số, no-hit, cutoff/tie và ví dụ MRR tính tay; first hit không đo đủ nhiều nguồn.',
 'Giữ unsupported khác incorrect; thêm nguồn lỗi thời, đơn vị claim và giới hạn judge, không áp migration cũ.',
 'Thêm phản ví dụ ngày giao hàng/hoàn tiền; relevance không thay completeness, correctness hoặc faithfulness.',
 'Bỏ số 50 như bảo đảm hiệu chuẩn đủ; nhãn người cũng cần review và kiểm bất đồng theo nhóm.',
 'Sửa chỉ giữ cặp nhất quán thành phải báo coverage/bất đồng; tập giữ lại rỗng không có accuracy hoàn hảo.',
 'Câu dài thắng riêng lẻ chưa chứng minh bias; kiểm chất lượng tương đương, không hứa rubric ngắn tự sửa được.',
 'Đổi họ model không bảo đảm hết self-preference; kiểm có che nguồn và đối chiếu nhãn đã review.',
 'Thang nhị phân không mặc nhiên hơn thang 1–10 có mô tả rõ; thêm mức điểm, abstain và đơn vị claim.',
 'Sửa trace luôn đầy đủ request; thêm sampling, export, topology và thời gian span song song, không lưu secret mặc định.',
 'Có trace chưa chứng minh nguyên nhân; thiếu span chưa chứng minh bước không chạy, cần đối chiếu coverage.',
 'Versioning cần bộ artifact tương thích; quay riêng prompt không quay dữ liệu, quyền hoặc external effect.',
 '5% chỉ là minh họa; xét workload, đơn vị phân bổ, gate và rollback, không suy nhân quả từ trung bình.',
 'Sửa tử số/mẫu số: tính cả retry và task thất bại, chia task thành công duy nhất; giá chỉ là đơn vị giả.',
 'Bỏ bảo đảm cache luôn rẻ/nhanh; kiểm usage và điều kiện API, tách prefix cache khỏi response cache.',
 'Model nhỏ/lớn không luôn tương ứng rẻ/tốt; tính lỗi router, fallback và toàn chi phí tác vụ.',
 'Tách first byte/metadata khỏi token đầu ra; nêu clock và completion latency, không hứa streaming giảm suy luận.',
 'P95 phụ thuộc phương pháp, cỡ mẫu và cửa sổ; không là worst-case hoặc SLA cho mọi người dùng.',
 'Giữ nhiều lớp theo threat model; thêm quyền runtime và FPR/FNR, schema-pass không là safety-pass.',
 'Giữ ranh giới chỉ dẫn/authority và giảm hậu quả; không tự áp migration Prompt injection đang chờ.',
 'Nguồn được phép đọc vẫn có thể chứa chỉ dẫn trái quyền; quyền đọc khác quyền làm theo dữ liệu.',
 'Thêm phạm vi thử được phép, dữ liệu giả và cách tái hiện; không tìm ra lỗi chưa chứng minh không còn lỗi.',
 'Thêm mẫu số FPR/FNR; phân biệt tỷ lệ trên ca hợp lệ với phần chặn sai trong số bị chặn.',
 'Approval gắn actor/action/recipient/version và còn hiệu lực; human không thay quyền backend hoặc luôn đúng.',
 'Bổ sung quyền, version, tín hiệu xóa và kiểm đường serving; lịch chạy hourly không chứng minh freshness.',
 'Content hash chưa đủ khi encoder/parser/chunk/metadata đổi; phân biệt cập nhật metadata với re-embedding.',
 'Sửa same hash luôn khỏi gọi embed; xét chuẩn hóa, config, quyền và collision, không gộp tenant bằng hash.',
 'Giữ hợp đồng encoder tương thích; thêm metric, preprocess và cutover/rollback tôn trọng quyền/xóa hiện hành.',
 'Tách SLA/SLO và cửa sổ; đo từ sự kiện nguồn tới query/cache thực dùng, không chỉ timestamp index.',
 'Lineage cần evidence/span/version/coverage; ID không tự chứng minh hỗ trợ claim hoặc quan hệ nhân quả.',
 'Filter retrieval chưa bảo vệ toàn luồng; kiểm provenance quyền và thu hồi qua parent/rerank/cache/output.',
 'Vector có thể giữ hoặc cho suy ra PII, không phải lúc nào cũng có PII; mask/mã hóa không chứng minh ẩn danh.',
 'Xóa theo doc_id đơn thuần chưa đủ; kiểm event ordering, stale cache, tránh xóa bản mới hoặc làm sống lại bản cũ.',
 'Định nghĩa theo phạm vi track; AI/ML/software/data roles có thể chồng nhau, không đưa khẳng định tuyển dụng hiện thời.',
 'Giữ so vai trò có điều kiện; chất lượng/ngữ nghĩa/quyền dữ liệu là trách nhiệm chung, không chỉ của DE.',
 'Bỏ hứa 60 câu luôn hơn demo khác; dữ liệu giả hợp lệ, baseline và tái lập quan trọng hơn số lượng ca.',
 'Giữ ẩn dụ chiều sâu/chiều rộng; lộ trình DA→DE không tự chứng minh năng lực AI.',
 'Giữ dự án nhỏ có phép và số đo; pilot LLM không là bước bắt buộc hoặc bảo đảm chuyển nghề.'
]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
target=OUT/'editorial-notes-amendment.json';assert not target.exists()
assert not (OUT/'check.json').exists()
config_path=ROOT/'b6-card-review-config.json';review_path=OUT/'review.json'
cfg=json.loads(config_path.read_text(encoding='utf-8'));review=json.loads(review_path.read_text(encoding='utf-8'))
assert len(notes)==len(review['rows'])==len(cfg['decks']['ai-career-llmops'])==44
assert all(sha(ROOT/p)==h for p,h in review['source_sha256'].items())
before=dict(config_sha256=sha(config_path),review_sha256=sha(review_path));changes=[]
for row,note,config in zip(review['rows'],notes,cfg['decks']['ai-career-llmops']):
    assert row['front']==config['front'];changes.append(dict(id=row['id'],old_note=row['review_note'],new_note=note))
    row['review_note']=note;config['review']=note
config_path.write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
review['config_sha256']=sha(config_path)
review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
target.write_text(json.dumps(dict(reason='Editorial spacing/clarity of review notes only; no card text changed.',before=before,
  source_sha256=review['source_sha256'],changes=changes,card_id_changes=0,baseline_sha256=sha(OUT/'before.json'),
  helper_sha256=sha(Path(__file__))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('44 editorial notes clarified; deck bytes and original baseline unchanged.')
