"""Review the four known duplicate pairs without editing cards,IDs or databases."""
from pathlib import Path
import hashlib,json,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
DECISIONS={
 'Session store dùng chung':dict(keep='s_c53277991caa3609',duplicate='s_fd058e2fc009812f',
    review='Cùng hỏi nơi lưu session dùng chung để app server stateless. Bản foundations nói rõ cookie chỉ mang session id và cần dự phòng; bản architecture không tạo một mục tiêu nhớ khác. Lời thu hồi ngay cần hiểu mọi nơi xác thực dùng cùng nguồn session và không giữ cache cho phép truy cập tiếp.',
    factual='Trùng mục tiêu, chủ yếu khác mức chi tiết; chưa có bằng chứng hai ví dụ cụ thể đã chạy. Không gán mọi cơ chế cache/session đều thu hồi tức thì.'),
 'JWT':dict(keep='s_263a24da5cb2619a',duplicate='s_c46931daec3fd9d1',
    review='Cùng đối chiếu token tự chứa với session store, kiểm chữ ký và khó thu hồi. Bản foundations thêm payload không bí mật. Cả hai đang mô tả dạng JWS phổ biến mà chưa giới hạn tên JWT chung.',
    factual='Cần giới hạn phạm vi: JWT còn có dạng JWE mã hóa; không biến mô tả JWS ba phần thành định nghĩa mọi JWT. Đây là thiếu điều kiện kỹ thuật, ngoài vấn đề trùng ý.'),
 'Single point of failure (SPOF)':dict(keep='s_439b6deb3a7ab8bd',duplicate='s_868814c2ec3c0fa3',
    review='Cùng hỏi một thành phần hỏng kéo theo mất dịch vụ và cách dùng redundancy/failover. Bản comm-reliability nêu dự phòng độc lập và các tầng cụ thể, phù hợp nơi ôn reliability hơn.',
    factual='Khác độ chi tiết, chưa xác định sai sự thật ở cặp này. Dự phòng có cùng failure domain vẫn cần kiểm; không dùng câu mô tả như bằng chứng thiết kế đã chịu lỗi.'),
 'Split-brain':dict(keep='s_09942c4287ad075b',duplicate='s_07cf292c8c701c76',
    review='Cùng hỏi nhiều node tự coi là leader/primary và nhận ghi gây phân kỳ. Bản data-storage nêu quorum/fencing/STONITH, bản comm-reliability thêm số node lẻ. Không cần hai thẻ cùng một câu hỏi ở hai deck.',
    factual='Số node lẻ tự nó không ngăn split-brain; phải nêu giao thức bầu cử, quorum và cách ngăn leader cũ tiếp tục tác động. Hai thẻ có ý cốt lõi giống nhau, nhưng phần điều kiện phòng lỗi cần làm rõ.')
}

def main():
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));rows=[]
    for group in baseline['duplicate_front_groups']:
        front=group[0]['front'];decision=DECISIONS[front];assert len(group)==2
        cards=[]
        for row in group:
            path=R/row['path'];original=next(f for f in baseline['source_files'] if f['path']==row['path'])
            assert hashlib.sha256(path.read_bytes()).hexdigest()==original['sha256']
            card=yaml.safe_load(path.read_text(encoding='utf-8'))['cards'][row['row']-1]
            assert card['front']==front
            cards.append(dict(**row,card=card))
        assert {c['id'] for c in cards}=={decision['keep'],decision['duplicate']}
        rows.append(dict(front=front,cards=cards,proposal=decision,applied=False))
    result=dict(scope='Four exact-front pairs only;not a review of all211 cards',pairs_reviewed=4,rows=rows,
                cards_changed=0,ids_changed=0,archive_approval_received=False,seeded=False,deployed=False,full_track_complete=False)
    (E/'duplicate-card-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# System Design — review bốn cặp thẻ trùng','',
           'Chỉ review tám thẻ thuộc bốn front đã phát hiện; chưa review hết 211 thẻ. Không sửa/xóa thẻ, đổi ID, seed hoặc chạy migration. Bảng là đề xuất chờ duyệt, chưa phải xử lý trùng hoàn tất.','',
           '## Kết quả từng cặp','',
           '| Front | Đề xuất giữ | Bản trùng cần xử lý |','|---|---|---|']
    for row in rows:
        d=row['proposal'];cards={c['id']:c for c in row['cards']}
        lines+=['| '+row['front']+' | `'+d['keep']+'` trong `'+cards[d['keep']]['path']+'` | `'+d['duplicate']+'` trong `'+cards[d['duplicate']]['path']+'` |']
    for row in rows:
        d=row['proposal'];lines+=['','## '+row['front'],'']
        for card in row['cards']:
            lines+=['**`'+card['id']+'` — `'+card['path']+'` #'+str(card['row'])+'**','',
                    'Back hiện tại: '+card['card']['back'],'',
                    'Tags: '+', '.join(card['card'].get('tags',[]))+'.','']
        lines+=['**Đánh giá trùng:** '+d['review'],'','**Sự thật hay câu chữ:** '+d['factual'],'']
    lines+=['## Cách xử lý được đề xuất, chưa áp dụng','',
            'Giữ một thẻ nguồn theo bảng, lưu toàn bộ thẻ còn lại cùng ID trong hồ sơ archive và loại nó khỏi nguồn học hiện hành sau khi được duyệt. Nếu đã tồn tại trong D1, dùng đúng ID seed của thẻ trùng để suspend, giữ nguyên card_state/review_log; không tự chuyển số lần ôn hoặc điểm nhớ sang thẻ được giữ. Cần kiểm cả danh sách thẻ: suspended chỉ chứng minh không vào hàng ôn, không chứng minh mọi màn hình đều ẩn bản lưu trữ.','',
            'Nếu chọn phương án này, nguồn học từ 211 còn 207 thẻ; bốn ID rời manifest đang seed nhưng vẫn tồn tại trong archive và database cũ. Đây không phải tuyên bố bộ ID nguồn không đổi. Không xóa hàng lịch sử hoặc xóa rồi tạo lại ID. Chưa có migration/archive nào được áp dụng.','',
            'Chưa chọn phương án đổi front để tạo ID mới: đổi vài chữ nhưng giữ cùng mục tiêu vẫn là trùng ý. Nếu muốn giữ cả tám thẻ hoạt động thì phải thiết kế bốn tác vụ nhớ khác nhau và duyệt ID old→new trước.','',
            '## Giới hạn code đã kiểm','',
            '`scripts/seed.mjs` tính ID thẻ từ deck ID + front; seed chỉ INSERT/UPSERT, không tự xóa thẻ cũ khi dòng YAML bị bỏ. `worker/srs.ts` lọc `c.suspended = 0` cho cả thẻ đến hạn và thẻ mới. Schema `cards.suspended` giữ được hàng cũ; khóa card_state/review_log liên kết theo card_id. Đây là đọc code/schema hiện có, chưa chạy migration hoặc kiểm toàn bộ UI archive.','',
            '## Nguồn đối chiếu kỹ thuật','',
            '[RFC 7519, mục 3](https://www.rfc-editor.org/rfc/rfc7519.html#section-3) phân biệt JWT dạng JWS và JWE. Ghi chú JWT hiện cần giới hạn về JWS khi nói ba phần/chữ ký và payload đọc được.','',
            '[Bài báo Raft của Ongaro và Ousterhout](https://raft.github.io/raft.pdf), mục 5.2, mô tả nhận phiếu đa số và điều kiện theo term. Điều kiện này khác với chỉ đếm số node lẻ; không dùng số node lẻ đơn độc như bảo đảm an toàn ghi.','',
            'Bằng chứng nguồn/ID/back đầy đủ: `practice/runtime-evidence/duplicate-card-review.json`. Blueprint và quyết định xử lý bốn bản trùng vẫn chưa duyệt.','']
    (R/'duplicate-card-review.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Reviewed four pairs/eight cards;no source or ID edits;archive proposal explicitly unapplied.')

if __name__=='__main__':main()
