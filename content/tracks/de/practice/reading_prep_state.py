"""One additive prerequisite amendment; preserve the original B5 article and key."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
SLUG='reading-evidence-and-short-texts'
SECTION='''## Chuẩn bị trước bộ đọc G–N: nhận diện phần bổ nghĩa

Đọc phần này trước bộ G–N trong ngân hàng. Mục tiêu chỉ là nhận diện một mẫu câu quan hệ với **die** làm chủ ngữ và vài cụm từ; chưa yêu cầu viết toàn bộ bảng đại từ quan hệ theo các cách. Dành thêm khoảng 4 phút trong phiên đọc; thời lượng bài tăng từ 12 lên 16 phút. Phần làm câu hỏi có thể tiếp tục ở phiên thực hành, không coi 25 phút của lesson là đã gồm mọi câu trong ngân hàng.

### Die thay cho danh từ nào?

*Danach kommt eine E-Mail, die nur den Eingang bestätigt.* (Sau đó có một email chỉ xác nhận việc đã nhận được.)

Tách nghĩa thành hai câu: *Eine E-Mail kommt. Die E-Mail bestätigt nur den Eingang.* (Có một email. Email ấy chỉ xác nhận việc đã nhận được.) Trong câu ghép, **die** thay cho **eine E-Mail**, không thay cho *Eingang*. Ở mẫu này *die* là chủ ngữ của phần bổ nghĩa, nên **bestätigt** là động từ chia ở cuối phần đó. Dấu phẩy giúp nhận ra chỗ bắt đầu. Đây là phần bổ nghĩa cho danh từ, khác *dass* mở nội dung sau *sagen/wissen* ở bài mệnh đề phụ.

Không dùng một câu mẫu để suy mọi đại từ quan hệ đều là die: hình thức còn tùy giống/số và vai trong mệnh đề. Bộ đọc này chỉ cần nhận mẫu vừa giải thích, không bắt tự suy một bảng mới. Khi diễn đạt lại, có thể dùng hai câu chính rõ nghĩa nếu chưa viết được câu quan hệ.

### Ba cụm nhận diện trong văn bản

| Cụm | Cách hiểu theo ngữ cảnh | Điều chưa được suy thêm |
|---|---|---|
| *Am Haupteingang nimmt niemand Werkzeuge an.* | Ở cửa chính không ai nhận dụng cụ. *Annehmen* là nhận/tiếp nhận; *nimmt ... an* là dạng tách. | Không có nghĩa dụng cụ bị cấm tồn tại ở mọi nơi. |
| *wie viele Leihfahrräder frei werden* | có bao nhiêu xe cho mượn sẽ trở nên sẵn có | Chưa có số lượng nếu câu chính nói chưa biết. |
| *als Entwurf gespeichert* | được lưu dưới dạng bản nháp | Không tự nói đã gửi đến bên nhận. |

Các cụm là mẫu để nhận nghĩa khi đọc, không phải hướng dẫn thao tác trên một dịch vụ thật.

### Tự kiểm mẫu mới

Đọc *Eine Nachricht kommt, die einen Termin nennt.* (Có một tin nhắn nêu một cuộc hẹn.) Trước khi xem đáp án, trả lời ba việc: **die** thay danh từ nào; đâu là động từ chia của phần bổ nghĩa; có thể viết lại thành hai câu chính thế nào?

Đối chiếu: die thay **eine Nachricht**; động từ phần bổ nghĩa là **nennt**. Hai câu: *Eine Nachricht kommt. Die Nachricht nennt einen Termin.* (Có một tin nhắn. Tin đó nêu một cuộc hẹn.) *Kommt* thuộc câu chính, không phải động từ chia của phần sau dấu phẩy. Nếu nhầm, gạch danh từ trước dấu phẩy và tìm động từ ở cuối phần bổ nghĩa; chưa cần tạo thêm câu phức khác để vượt mốc.

'''

def expected_after(before):
    assert before.count('minutes: 12')==1 and before.count('## Văn bản A: thay đổi lịch lớp')==1
    newline='\r\n' if '\r\n' in before else '\n'
    section=SECTION.replace('\n',newline)
    return before.replace('minutes: 12','minutes: 16',1).replace('## Văn bản A: thay đổi lịch lớp',section+'## Văn bản A: thay đổi lịch lớp',1)

def verified_article():
    receipt=E/'b5-reading-prep-amendment.json';p=R/'library'/(SLUG+'.md')
    raw=p.read_bytes();current=raw.decode('utf-8')
    original=json.loads((E/'b5-path-review.json').read_text(encoding='utf-8'))['new_library'][0]['sha256']
    if not receipt.exists():
        assert hashlib.sha256(raw).hexdigest()==original
        return current,current,original
    log=json.loads(receipt.read_text(encoding='utf-8'))
    assert log['status']=='applied-additive-preparation-no-seed' and log['slug']==SLUG
    before=log['before_text'];assert hashlib.sha256(before.encode()).hexdigest()==log['before_sha256']==original
    assert expected_after(before)==log['after_text']==current
    assert hashlib.sha256(raw).hexdigest()==log['after_sha256']
    return before,current,log['after_sha256']

def main():
    receipt=E/'b5-reading-prep-amendment.json';assert not receipt.exists(),'Already applied'
    before,_,sha=verified_article();after=expected_after(before)
    p=R/'library'/(SLUG+'.md');p.write_bytes(after.encode('utf-8'))
    log=dict(status='applied-additive-preparation-no-seed',slug=SLUG,before_text=before,after_text=after,before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),old_minutes=12,new_minutes=16,original_examples_and_answer_key_preserved=True,article_id_changed=False,question_ids_changed=0,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');verified_article();print('Added relative-clause recognition before G–N;original article/key retained;12→16 estimated minutes;no ID changes.')
if __name__=='__main__':main()
