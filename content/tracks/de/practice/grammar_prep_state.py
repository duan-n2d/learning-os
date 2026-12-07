"""Verify the additive compound-subject preparation without discarding the old article."""
from pathlib import Path
import hashlib, json

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
SLUG = 'present-sein-haben'
SECTION = '''## Chủ ngữ ghép: nhìn cả thành phần, không đếm chữ und

Khi **hai người hoặc hai sự vật riêng** cùng làm chủ ngữ và được nối bằng **und** trong mẫu này, chia động từ theo số nhiều: *Die Mutter und der Vater wohnen in Bonn.* (Người mẹ và người cha sống ở Bonn.) Tách ra để kiểm: *Die Mutter wohnt in Bonn. Der Vater wohnt in Bonn.* Hai câu riêng dùng wohnt; câu gộp có cả hai người nên dùng wohnen. Không giữ đuôi -t chỉ vì danh từ gần động từ nhất đang ở số ít.

Không phải cứ thấy und là đổi động từ sang số nhiều: *Die Mutter kauft Brot und Milch.* (Người mẹ mua bánh mì và sữa.) Ở đây chỉ **die Mutter** là chủ ngữ; Brot und Milch là hai thứ được mua. Vì vậy vẫn là **kauft**. Hãy tìm ai/cái gì thực hiện hành động trước khi áp dụng bảng chia; trong câu gộp mẫu đầu, cả hai người cùng thực hiện.

Tự kiểm trước khi xem đáp án: (1) *Der Bruder und die Schwester ___ Deutsch.* Dùng lernen. (2) *Die Schwester ___ Tee und Kaffee.* Dùng kaufen. Viết lại câu (1) thành hai câu riêng và giải thích vì sao không đổi câu (2) sang số nhiều.

Đối chiếu: (1) **lernen**; *Der Bruder lernt Deutsch. Die Schwester lernt Deutsch.* (Anh/em trai học tiếng Đức. Chị/em gái học tiếng Đức.) (2) **kauft**; chỉ người chị/em gái mua trà và cà phê. Nếu sai, gạch dưới toàn bộ chủ ngữ rồi mới chọn đuôi. Đây là mẫu phối hợp hai chủ thể bằng und; chưa khái quát sang mọi cấu trúc nối khác hoặc các thành ngữ đặc biệt. Dành thêm khoảng hai phút cho phần chuẩn bị này.

'''


def expected_after(before):
    assert before.count('minutes: 9') == 1
    marker = '## Gốc cần nguyên âm đệm và gốc có âm xát'
    assert before.count(marker) == 1
    section = SECTION.replace('\n', '\r\n') if '\r\n' in before else SECTION
    return before.replace('minutes: 9', 'minutes: 11', 1).replace(marker, section + marker, 1)


def verified_article():
    receipt = json.loads((E / 'b6-grammar-prep-amendment.json').read_text(encoding='utf-8'))
    assert receipt['slug'] == SLUG and receipt['status'] == 'applied-additive-no-seed'
    before = receipt['before_text']
    current = (R / 'library' / (SLUG + '.md')).read_bytes().decode('utf-8')
    assert hashlib.sha256(before.encode()).hexdigest() == receipt['before_sha256']
    assert current == expected_after(before)
    sha = hashlib.sha256(current.encode()).hexdigest()
    assert sha == receipt['after_sha256']
    return before, current, sha


def main():
    receipt = E / 'b6-grammar-prep-amendment.json'
    assert not receipt.exists(), 'Already applied'
    p = R / 'library' / (SLUG + '.md')
    before = p.read_bytes().decode('utf-8')
    historical = json.loads((E / 'foundation-library-render/article-render-results.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(before.encode()).hexdigest() == historical['source_sha256'][SLUG]
    after = expected_after(before)
    p.write_bytes(after.encode())
    log = dict(status='applied-additive-no-seed', slug=SLUG, before_text=before,
               before_sha256=hashlib.sha256(before.encode()).hexdigest(),
               after_sha256=hashlib.sha256(after.encode()).hexdigest(), old_minutes=9, new_minutes=11,
               article_id_changed=False, original_text_preserved=True, seeded=False, deployed=False)
    receipt.write_text(json.dumps(log, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    verified_article()
    print('Added compound-subject preparation; original article preserved; minutes 9 -> 11.')


if __name__ == '__main__':
    main()
