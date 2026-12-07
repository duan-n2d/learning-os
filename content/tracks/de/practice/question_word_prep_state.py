"""Preserve the clause article while adding prerequisite indirect W-question examples."""
from pathlib import Path
import hashlib, json

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
SLUG = 'clause-meaning-and-practice'
SECTION = '''## Câu hỏi gián tiếp: giữ đúng điều còn chưa biết

Học bảng Nominativ/Dativ và Perfekt trước phần này. **Ob** chỉ phù hợp với câu hỏi có/không: *Hat Lan die E-Mail geschickt?* (Lan đã gửi email chưa?) → *Ich weiß nicht, ob Lan die E-Mail geschickt hat.* (Tôi không biết Lan đã gửi email hay chưa.) Nếu đang hỏi một người, thời điểm hoặc nơi cụ thể, cần giữ từ hỏi phù hợp; không thay mọi câu hỏi bằng ob.

### Giữ từ hỏi, đổi khung câu

*Wann fährt der Bus ab?* (Khi nào xe buýt khởi hành?) → *Ich weiß nicht, wann der Bus abfährt.* (Tôi không biết khi nào xe buýt khởi hành.) Wann giữ thông tin thời điểm chưa biết; abfährt viết liền trong khung phải của mệnh đề gián tiếp. Không giữ câu hỏi trực tiếp *wann fährt der Bus ab* sau Ich weiß nicht trong mẫu viết trung tính này.

Với Perfekt đơn đang học: *Wer hat die E-Mail geschrieben?* (Ai đã viết email?) → *Ich weiß nicht, wer die E-Mail geschrieben hat.* (Tôi không biết ai đã viết email.) Động từ chia **hat** ở sau **geschrieben** trong phần gián tiếp. Cách nói “không biết” không tự phủ định hành động viết; nó chỉ cho biết chưa xác định được người viết.

### Wer hay wem phụ thuộc vai cần tìm

| Câu hỏi trực tiếp | Câu gián tiếp | Phần chưa biết |
|---|---|---|
| *Wer hat Lea das Buch gegeben?* | *Ich weiß nicht, wer Lea das Buch gegeben hat.* | Ai đưa sách cho Lea; wer là người đưa ở Nominativ. |
| *Wem hat Lea das Buch gegeben?* | *Ich weiß nicht, wem Lea das Buch gegeben hat.* | Lea đưa sách cho ai; wem là người nhận ở Dativ. |

Câu thứ nhất nghĩa là “Tôi không biết ai đã đưa sách cho Lea”; câu thứ hai là “Tôi không biết Lea đã đưa sách cho ai”. **Lea** không đổi cách viết, nhưng vai của Lea trong hai câu khác nhau. Đừng chọn wer/wem chỉ vì thấy một tên người ở sau: xác định người đưa, vật được đưa và người nhận theo cấu trúc geben trước. Das Buch là vật được đưa ở cả hai câu.

Tự kiểm: biết Lan đã viết tin nhắn, chưa biết Lan gửi tin nhắn cho ai. Chọn wer hay wem và hoàn thành *Ich weiß nicht, ___ Lan die Nachricht geschickt hat.* Đối chiếu: **wem**; câu đầy đủ là *Ich weiß nicht, wem Lan die Nachricht geschickt hat.* (Tôi không biết Lan đã gửi tin nhắn cho ai.) Người gửi đã biết là Lan; điều còn thiếu là người nhận. Viết wer ở đây sẽ chuyển Lan thành người nhận trong một câu khác, không giữ dữ kiện. Nếu chỉ chưa biết có gửi hay không, mới dùng ob. Nếu kẹt, ghi ba vai bằng tiếng Việt rồi quay lại câu Đức.

Phần này chỉ luyện các mẫu viết với động từ tách ở Präsens và Perfekt đơn. Không khái quát thứ tự vừa học sang mọi cụm Perfekt có modal hoặc mọi kiểu mệnh đề phức. Dành thêm khoảng ba phút; phần tự tạo câu mới có thể làm ở phiên thực hành riêng.

'''


def expected_after(before):
    marker = '## Thực hành: báo lịch cho nhóm'
    assert before.count('minutes: 10') == before.count(marker) == 1
    section = SECTION.replace('\n', '\r\n') if '\r\n' in before else SECTION
    return before.replace('minutes: 10', 'minutes: 13', 1).replace(marker, section + marker, 1)


def verified_article():
    log = json.loads((E / 'b6-grammar-b-prep-amendment.json').read_text(encoding='utf-8'))
    assert log['slug'] == SLUG and log['status'] == 'applied-additive-no-seed'
    before = log['before_text']
    current = (R / 'library' / (SLUG + '.md')).read_bytes().decode('utf-8')
    assert hashlib.sha256(before.encode()).hexdigest() == log['before_sha256']
    assert current == expected_after(before)
    sha = hashlib.sha256(current.encode()).hexdigest()
    assert sha == log['after_sha256']
    return before, current, sha


def main():
    receipt = E / 'b6-grammar-b-prep-amendment.json'
    assert not receipt.exists(), 'Already applied'
    p = R / 'library' / (SLUG + '.md')
    before = p.read_bytes().decode('utf-8')
    histories = [json.loads((E / (b + '-library-render/article-render-results.json')).read_text(encoding='utf-8'))
                 for b in ['foundation', 'cases', 'verbs', 'final']]
    prior = [h['source_sha256'][SLUG] for h in histories if SLUG in h['source_sha256']]
    assert prior == [hashlib.sha256(before.encode()).hexdigest()]
    after = expected_after(before)
    p.write_bytes(after.encode())
    receipt.write_text(json.dumps(dict(
        status='applied-additive-no-seed', slug=SLUG, before_text=before,
        before_sha256=hashlib.sha256(before.encode()).hexdigest(),
        after_sha256=hashlib.sha256(after.encode()).hexdigest(),
        old_minutes=10, new_minutes=13, original_text_preserved=True,
        article_id_changed=False, seeded=False, deployed=False), ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    verified_article()
    print('Added indirect W-question preparation; original article preserved; minutes 10 -> 13.')


if __name__ == '__main__':
    main()
