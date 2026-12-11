"""Append five cumulative editing tasks; preserve every prior question field and ID."""
from pathlib import Path
import copy, hashlib, json, yaml
from question_review_state import verified_bank

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
TASKS = []


def task(level, stem, options, answer, explanation, lesson, target, source, novelty):
    TASKS.append(dict(
        question=dict(type='single', difficulty=level, stem=stem, options=options,
                      answer=answer, explanation=explanation),
        primary_stage='B6', remediation_lesson=lesson, target=target,
        source=source, novelty=novelty))


task(1,
     'Phiếu có hai mục: Der Kurs beginnt am Montag. Die Prüfung beginnt am Montag. '
     'Gộp cả hai mục làm chủ ngữ nối bằng und, giữ đủ thông tin và chia động từ theo chủ ngữ mới. Chọn câu đúng.',
     ['Der Kurs und die Prüfung beginnt am Montag.',
      'Der Kurs und die Prüfung beginnen am Montag.',
      'Der Kurs beginnt am Montag, aber die Prüfung nicht.',
      'Die Prüfung beginnt am Montag.'], 1,
     'Der Kurs und die Prüfung beginnen am Montag. (Khóa học và kỳ thi bắt đầu vào thứ Hai.) '
     'Hai cụm danh từ cùng làm chủ ngữ, nối bằng und theo nghĩa cả hai, nên dùng số nhiều beginnen. '
     'Trong các lựa chọn, beginnt '
     'chỉ phù hợp khi chủ ngữ là một trong hai mục, không phù hợp với chủ ngữ ghép ở đây. '
     'Câu có aber die Prüfung nicht đổi thông tin về kỳ thi; câu cuối bỏ mất khóa học. '
     'Không khái quát rằng cứ thấy chữ und ở bất kỳ vị trí nào cũng phải chia số nhiều.',
     'present-sein-haben',
     'Gộp hai bản ghi thành chủ ngữ ghép và giữ đủ hai sự việc',
     'library/present-sein-haben.md; library/verb-position.md',
     'G47 chia theo wir; G51 nhận diện Sie đã cho sẵn. Đây là thao tác tạo chủ ngữ ghép từ hai mục '
     'số ít, đồng thời loại bản gộp làm mất hoặc phủ định một mục, không chỉ đổi tên trong câu chia động từ.')

task(2,
     'Bản nháp nhầm khoản đã trả. Dữ kiện đúng: tôi đã trả tiền thuê nhà (die Miete), '
     'chưa trả hóa đơn (die Rechnung). Sửa bằng Perfekt và cấu trúc đối chiếu nicht ... sondern ..., '
     'giữ đúng khoản được trả và khoản chưa trả. Chọn câu phù hợp.',
     ['Ich habe nicht die Miete bezahlt, sondern die Rechnung.',
      'Ich habe die Rechnung und die Miete bezahlt.',
      'Ich habe nicht die Rechnung bezahlt, sondern die Miete.',
      'Ich habe nicht die Rechnung bezahlt und auch nicht die Miete.'], 2,
     'Ich habe nicht die Rechnung bezahlt, sondern die Miete. (Tôi đã trả tiền thuê nhà, '
     'chứ không phải hóa đơn.) Nicht phủ định đối tượng die Rechnung; sondern nêu đối tượng thay thế '
     'đúng là die Miete. Câu đầu đúng ngữ pháp nhưng đảo hai khoản, nên sai dữ kiện. Câu nối bằng und '
     'nói đã trả cả hai; câu cuối nói chưa trả cả hai. Không được chỉ tìm haben + bezahlt rồi bỏ qua '
     'phạm vi phủ định và nội dung đối chiếu.',
     'negation', 'Kiểm phạm vi phủ định đối tượng khi sửa báo cáo hành động đã hoàn tất',
     'library/negation.md; library/negation-scope-and-practice.md; library/perfekt.md',
     'G17/G18/G42/G43 chọn kein/nicht hoặc phủ định trạng thái. Chưa có tác vụ sửa khoản thanh toán '
     'bằng nicht + đối tượng trong Perfekt và sondern + đối tượng thay thế. Các distractor đều là câu '
     'có thể dùng ở ngữ cảnh khác; cần kiểm đúng phạm vi chứ không chọn câu chỉ vì trông có lỗi chính tả.')

task(2,
     'Ông Weber nói trực tiếp với bà Klein: Ich rufe Sie morgen an. Danach schicken Sie mir die Adresse. '
     'Lan kể lại lịch hẹn cho Mai, dùng hiện tại, gọi tên hai người ở câu đầu rồi dùng đại từ ở câu sau. '
     'Sie trong lời ông Weber là cách xưng hô lịch sự với bà Klein. Chọn bản kể giữ đúng cả hai hướng hành động.',
     ['Herr Weber ruft Frau Klein morgen an. Danach schickt er ihr die Adresse.',
      'Frau Klein ruft Herrn Weber morgen an. Danach schickt sie ihm die Adresse.',
      'Herr Weber ruft Frau Klein morgen an. Danach schickt sie ihr die Adresse.',
      'Herr Weber ruft Frau Klein morgen an. Danach schickt sie ihm die Adresse.'], 3,
     'Herr Weber ruft Frau Klein morgen an. Danach schickt sie ihm die Adresse. '
     '(Ông Weber gọi cho bà Klein vào ngày mai. Sau đó bà ấy gửi địa chỉ cho ông ấy.) '
     'Ich là ông Weber; Sie trong hai câu gốc đều chỉ bà Klein theo lối lịch sự, còn mir là ông Weber. '
     'Khi Lan kể lại, bà Klein thành sie và người nhận ông Weber thành ihm. Anrufen giữ tiền tố an '
     'ở cuối câu chính. Câu đầu trong lựa chọn đầu đúng, nhưng er ihr ở câu sau đảo người gửi/người nhận. '
     'Câu thứ hai đảo người gọi. Câu thứ ba không giữ người nhận mir đã được xác định.',
     'cases-overview', 'Đổi góc kể từ lời xưng Sie sang ngôi thứ ba và kiểm đại từ theo vai',
     'library/cases-overview.md; library/separable-verbs.md; library/personal-pronouns.md',
     'G59 giữ hướng giúp/đưa trong lời trực tiếp; G70 đổi lời yêu cầu du/ihr/Sie. Tác vụ này chuyển '
     'góc kể của cả một lượt trao đổi, xử lý cùng Sie ở vị trí tân ngữ và chủ ngữ rồi chuyển mir thành ihm, '
     'đồng thời giữ khung động từ tách. Không chỉ thay hai tên trong câu Dativ cũ.')

task(3,
     'Biên bản ghi: hôm qua tàu không chạy nên An đã không đến; hôm nay An có thể đến. '
     'Viết lại theo mẫu weil đứng đầu, dùng Perfekt cho hai sự việc hôm qua và Präsens của können '
     'cho khả năng hôm nay. Chọn bản giữ đúng thì, phủ định, nguyên nhân và khung câu.',
     ['Weil der Zug gestern nicht gefahren ist, ist An gestern nicht gekommen. Heute kann An kommen.',
      'Weil der Zug gestern nicht ist gefahren, ist An gestern nicht gekommen. Heute kann An kommen.',
      'Weil der Zug gestern nicht gefahren ist, An ist gestern nicht gekommen. Heute kann An kommen.',
      'Weil der Zug gestern nicht gefahren ist, ist An gestern gekommen. Heute kann An nicht kommen.'], 0,
     'Weil der Zug gestern nicht gefahren ist, ist An gestern nicht gekommen. Heute kann An kommen. '
     '(Vì hôm qua tàu không chạy nên hôm qua An đã không đến. Hôm nay An có thể đến.) '
     'Trong mệnh đề weil ở mẫu Perfekt đơn này, ist đứng sau gefahren. Toàn mệnh đề phụ là ô đầu của '
     'câu chính, nên ngay sau dấu phẩy là ist rồi mới An; không giữ An ist như khi câu đứng độc lập. '
     'Nicht gekommen giữ việc không đến hôm qua; kann ... kommen là khả năng hôm nay, không khẳng định '
     'An chắc chắn đã đến. Lựa chọn cuối có khung hợp lệ nhưng đảo cả hai dữ kiện phủ định. '
     'Không suy quy tắc của mẫu Perfekt đơn này sang mọi tổ hợp nhiều động từ.',
     'subordinate-clauses', 'Tự kiểm hai khung Perfekt lồng nhau và không đổi khả năng hiện tại thành sự việc quá khứ',
     'library/subordinate-clauses.md; library/perfekt.md; library/modal-verbs.md',
     'G77 kiểm weil/đảo V2 ở hiện tại; G80 phối hợp thì trong các câu chính. Chưa có tác vụ kiểm '
     'đồng thời trợ động từ cuối mệnh đề phụ Perfekt, trợ động từ đầu câu chính sau dấu phẩy, hai phủ định '
     'và một khả năng hiện tại riêng. Không chỉ đổi địa điểm trong câu tàu bị hủy ở G77.')

task(3,
     'Văn phòng chỉ hướng dẫn cho trường hợp người nhận không thể thanh toán hôm nay: '
     'nếu không thanh toán được hôm nay thì gọi cho bà Klein vào ngày mai. Chưa biết người nhận có '
     'thanh toán được hay không. Dùng Wenn đứng đầu và lời yêu cầu lịch sự với Sie; chọn câu giữ '
     'đúng tính điều kiện, khung können và động từ tách anrufen.',
     ['Wenn Sie die Rechnung heute nicht können bezahlen, rufen Sie Frau Klein morgen an.',
      'Wenn Sie die Rechnung heute nicht bezahlen können, rufen Sie Frau Klein morgen an.',
      'Weil Sie die Rechnung heute nicht bezahlen können, rufen Sie Frau Klein morgen an.',
      'Wenn Sie die Rechnung heute nicht bezahlen können, Sie rufen Frau Klein morgen an.'], 1,
     'Wenn Sie die Rechnung heute nicht bezahlen können, rufen Sie Frau Klein morgen an. '
     '(Nếu hôm nay quý vị không thể thanh toán hóa đơn, hãy gọi cho bà Klein vào ngày mai.) '
     'Wenn đặt điều kiện chưa được xác nhận; weil ở lựa chọn thứ ba biến điều đó thành lý do được '
     'nêu là thực tế, khác dữ kiện đề. Trong mệnh đề phụ, nguyên mẫu bezahlen đứng trước können đã '
     'chia. Sau dấu phẩy, lời yêu cầu Sie có rufen Sie và tiền tố an ở cuối. Sie rufen ở lựa chọn '
     'cuối không phải khung lời yêu cầu được đề yêu cầu. Hôm nay gắn với thanh toán, ngày mai gắn với '
     'gọi điện; không chuyển cả hai về cùng một ngày.',
     'subordinate-clauses', 'Giữ điều kiện chưa biết, modal trong mệnh đề phụ và lời yêu cầu có động từ tách',
     'library/subordinate-clauses.md; library/modal-verbs.md; library/verb-position.md; library/separable-verbs.md',
     'G60 kiểm nghĩa bắt buộc/cấm trong câu chính; G70 kiểm người nhận của lời yêu cầu. Câu mới '
     'phối hợp một tiền đề chưa biết với modal ở khung phải và yêu cầu lịch sự ở mệnh đề sau; lựa chọn '
     'weil có ngữ pháp đúng nhưng biến điều kiện thành sự thật. Không thay phủ định bằng một lệnh cấm.')


def apply_tasks(tasks, batch, before_count, distribution, domain='grammar'):
    from apply_b5_path import clean
    receipt = E / (batch + '-question-additions.json')
    assert not receipt.exists(), 'Already applied'
    before, _ = verified_bank()
    assert sum(len(d['questions']) for d in before.values()) == before_count
    after = copy.deepcopy(before)
    assert 'questions/'+domain+'.yaml' in after
    qs = after['questions/'+domain+'.yaml']['questions']
    rows, files = [], []
    stems = {' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in tasks:
        q = {k: clean(v) if isinstance(v, str) else [clean(x) for x in v] if k == 'options' else v
             for k, v in entry['question'].items()}
        key = ' '.join(q['stem'].casefold().split())
        assert key not in stems
        stems.add(key)
        assert len(q['options']) == len(set(q['options'])) == 4
        sid = 's_' + hashlib.sha1(('de\0'+domain+'\0' + q['stem'].strip()).encode()).hexdigest()[:16]
        rows.append(dict(domain=domain, index=len(qs), row=len(qs)+1, id=sid,
                         question=q, **{k: v for k, v in entry.items() if k != 'question'}))
        qs.append(q)
    assert [sum(r['question']['difficulty'] == i for r in rows) for i in [1, 2, 3]] == distribution
    for name, doc in after.items():
        p = R / name
        text = p.read_text(encoding='utf-8')
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if doc != before[name]:
            p.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=105), encoding='utf-8')
        files.append(dict(path=name, before_text=text, after_text=p.read_text(encoding='utf-8'),
                          before_sha256=sha, after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log = dict(status='applied-append-only-no-seed', files=files, rows=rows,
               questions_before=before_count, questions_after=before_count+len(rows), questions_added=len(rows),
               original_rows_changed=0, original_ids_changed=0, new_ids=[r['id'] for r in rows],
               added_difficulty=distribution, full_track_complete=False, seeded=False, deployed=False)
    receipt.write_text(json.dumps(log, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Added {len(rows)} B6 {domain} tasks; all {before_count} prior rows/IDs retained; {before_count+len(rows)} questions.')


def main():
    apply_tasks(TASKS, 'b6-grammar-a', 290, [1, 2, 2])


if __name__ == '__main__':
    main()
