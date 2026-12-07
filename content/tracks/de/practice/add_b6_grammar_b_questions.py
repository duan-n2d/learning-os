"""Finish the B6 grammar inventory with five distinct cumulative tasks."""
from add_b6_grammar_a_questions import apply_tasks

TASKS = []


def task(level, stem, options, answer, explanation, lesson, target, source, novelty):
    TASKS.append(dict(
        question=dict(type='single', difficulty=level, stem=stem, options=options,
                      answer=answer, explanation=explanation),
        primary_stage='B6', remediation_lesson=lesson, target=target,
        source=source, novelty=novelty))


task(2,
     'Cả hai câu đều nói bạn tự rửa cho chính mình, không làm cho người khác. '
     'Ở câu đầu chỉ rõ bộ phận được rửa; câu sau nói rửa người. Điền đại từ phản thân theo du: '
     'Du wäschst ___ die Hände. Am Abend wäschst du ___. Chọn cặp đúng theo thứ tự.',
     ['dich / dich', 'dir / dir', 'dir / dich', 'dich / dir'], 2,
     'Du wäschst dir die Hände. Am Abend wäschst du dich. '
     '(Bạn rửa tay mình. Buổi tối bạn rửa người.) Ở câu đầu, die Hände là tân ngữ Akkusativ, '
     'đại từ chỉ người có tay được rửa là dir ở Dativ. Ở câu sau, người được rửa chính là du, '
     'nên dùng dich ở Akkusativ. Cặp dich/dich áp một dạng Akkusativ cho cả hai cấu trúc; '
     'dir/dir lại dùng Dativ cho cả hai. Không biến hai ví dụ thành luật mọi động từ phản thân '
     'đều có cùng một cách hoặc mọi câu có hai tân ngữ đều được xử lý giống hệt.',
     'cases-overview', 'Chọn cách của đại từ phản thân theo cấu trúc có hoặc không có bộ phận được rửa',
     'library/personal-pronouns.md; library/pronoun-order-and-reflexives.md',
     'Ngân hàng trước lô có đại từ tân ngữ nhưng chưa kiểm cặp phản thân dich/dir trong hai cấu trúc '
     'waschen. Đây không phải đổi người nhận trong G58/G59: du vừa là người làm vừa là người được '
     'tác động, và sự có mặt của die Hände làm thay đổi cách của đại từ.')

task(2,
     'Bạn mô tả các phòng hiện có rồi nêu loại phòng đang tìm. Dùng ruhig ở cả hai ô, '
     'chú ý das Zimmer là giống trung: Die Zimmer sind ___. Wir suchen ein ___ Zimmer. '
     'Chọn cặp giữ đúng cách dùng vị ngữ và tính từ trước danh từ.',
     ['ruhig / ruhiges', 'ruhige / ruhiges', 'ruhig / ruhigen', 'ruhigen / ruhig'], 0,
     'Die Zimmer sind ruhig. Wir suchen ein ruhiges Zimmer. '
     '(Các phòng thì yên tĩnh. Chúng tôi tìm một phòng yên tĩnh.) Ruhig sau sind là tính từ vị ngữ, '
     'không thêm đuôi cách chỉ vì Zimmer ở số nhiều. Ở câu sau, ruhiges đứng trước danh từ giống '
     'trung trong cụm ein ruhiges Zimmer, tân ngữ Akkusativ của suchen. Ruhige/ruhiges ở lựa chọn '
     'thứ hai chỉ đúng ô thứ hai; ruhig/ruhigen lại sai đuôi của cụm giống trung ở ô thứ hai. '
     'Không chuyển đuôi của tính từ trước danh từ sang mọi vị trí của cùng từ đó.',
     'adjective-endings', 'Đối chiếu tính từ vị ngữ không đuôi với thuộc ngữ sau ein ở Akkusativ trung',
     'library/adjective-endings.md; library/adjective-comparison-and-practice.md',
     'G19/G20/G41/G73 đều điền tính từ trước danh từ; G79 so hai khung số nhiều. Câu mới yêu cầu '
     'nhận ra cùng tính từ chuyển chức năng vị ngữ/thuộc ngữ, nên không chỉ áp lại một ô của bảng đuôi.')

task(3,
     'Nam nói trực tiếp với bà Becker bằng Sie. Nam muốn xem hộ chiếu của bà (der Pass), '
     'đồng thời nói mình đang tìm túi của chính mình (die Tasche). Chọn hai câu giữ đúng cả chủ sở hữu, '
     'cách xưng hô lịch sự và đuôi ở Akkusativ; không đổi chủ sở hữu theo giống của đồ vật.',
     ['Kann ich Ihre Pass sehen? Ich suche meine Tasche.',
      'Kann ich Ihren Pass sehen? Ich suche Ihre Tasche.',
      'Kann ich meinen Pass sehen? Ich suche Ihre Tasche.',
      'Kann ich Ihren Pass sehen? Ich suche meine Tasche.'], 3,
     'Kann ich Ihren Pass sehen? Ich suche meine Tasche. '
     '(Tôi có thể xem hộ chiếu của bà không? Tôi đang tìm túi của mình.) Ihr- viết hoa chỉ sở hữu '
     'của người đang được xưng Sie; đuôi -en của Ihren do Pass là giống đực ở Akkusativ, không do '
     'người sở hữu là phụ nữ. Tasche là giống cái ở Akkusativ, người sở hữu là người nói ich, nên '
     'dùng meine Tasche. Lựa chọn thứ hai có câu đầu đúng nhưng chuyển túi sang của bà Becker. '
     'Ihre Pass thiếu đuôi phù hợp, còn meinen Pass đổi hộ chiếu thành của Nam.',
     'cases-overview', 'Tách chủ sở hữu khỏi giống/cách của vật sở hữu khi dùng Ihr- và mein-',
     'library/cases-overview.md; library/pronoun-order-and-reflexives.md',
     'G59/G83 kiểm đại từ nhân xưng và hướng hành động, không kiểm từ sở hữu đứng trước danh từ. '
     'Ở đây phải quyết định chủ sở hữu trước, rồi chia đuôi theo vật sở hữu ở hai giống khác nhau; '
     'không thể chọn Ihre chỉ vì người nhận là phụ nữ hoặc dùng cùng Ihr- cho cả hai đồ vật.')

task(3,
     'Biết chắc bà Klein đã nhận chìa khóa; chưa biết ai đã đưa chìa khóa cho bà. '
     'Báo lại đúng phần chưa biết bằng Ich weiß nicht, ... và Perfekt của geben. '
     'Đề đang hỏi người đưa, không hỏi người nhận. Chọn câu đúng cả vai của từ hỏi và khung mệnh đề gián tiếp.',
     ['Ich weiß nicht, wem Frau Klein den Schlüssel gegeben hat.',
      'Ich weiß nicht, wer Frau Klein den Schlüssel gegeben hat.',
      'Ich weiß nicht, wer hat Frau Klein den Schlüssel gegeben.',
      'Ich weiß, dass Frau Klein den Schlüssel gegeben hat.'], 1,
     'Ich weiß nicht, wer Frau Klein den Schlüssel gegeben hat. '
     '(Tôi không biết ai đã đưa chìa khóa cho bà Klein.) Wer hỏi người thực hiện hành động, ở '
     'Nominativ; Frau Klein là người nhận ở Dativ, den Schlüssel là vật được đưa ở Akkusativ. '
     'Trong mẫu Perfekt của câu hỏi gián tiếp này, hat đứng sau gegeben. Lựa chọn với wem là câu '
     'đúng ngữ pháp nhưng hỏi bà Klein đã đưa chìa khóa cho ai, đảo vai người đưa/người nhận so '
     'với dữ kiện. Wer hat ... là trật tự của câu hỏi trực tiếp, không đặt nguyên khung đó sau '
     'Ich weiß nicht, ... ở đây. Câu dùng dass lại khẳng định bà Klein đã đưa chìa khóa, không '
     'giữ đúng sự việc đã biết và phần còn chưa biết.',
     'subordinate-clauses', 'Chọn wer/wem theo vai chưa biết và chuyển khung câu hỏi sang gián tiếp Perfekt',
     'library/cases-overview.md; library/subordinate-clauses.md; library/clause-meaning-and-practice.md',
     'G65 chọn Wem với gehören; G78 phân biệt hỏi thời điểm với hỏi có/không ở hiện tại. Tác vụ mới '
     'giữ người nhận đã biết, chỉ để người đưa chưa biết, rồi phối hợp cách của từ hỏi với khung '
     'Perfekt gián tiếp. Distractor wem có ngữ pháp hợp lệ nhưng trả lời một câu hỏi khác.')

task(3,
     'Phiếu diện tích giả: Zimmer A 20 m², Zimmer B 30 m², Zimmer C 30 m². '
     'Bạn báo B rộng hơn A, B rộng bằng C, rồi nói đang tìm một phòng lớn hơn. '
     'Chọn bộ theo mẫu viết chuẩn đã học: so sánh hơn với als, so bằng với so ... wie '
     'và đuôi của tính từ so sánh trong cụm ein ... Zimmer ở Akkusativ.',
     ['Zimmer B ist größer als Zimmer A. Zimmer B ist so groß wie Zimmer C. Wir suchen ein größeres Zimmer.',
      'Zimmer B ist größer wie Zimmer A. Zimmer B ist so groß wie Zimmer C. Wir suchen ein größeres Zimmer.',
      'Zimmer B ist größer als Zimmer A. Zimmer B ist so größer wie Zimmer C. Wir suchen ein größeres Zimmer.',
      'Zimmer B ist größer als Zimmer A. Zimmer B ist so groß wie Zimmer C. Wir suchen ein größer Zimmer.'], 0,
     'Zimmer B ist größer als Zimmer A. Zimmer B ist so groß wie Zimmer C. Wir suchen ein größeres Zimmer. '
     '(Phòng B rộng hơn phòng A. Phòng B rộng bằng phòng C. Chúng tôi tìm một phòng lớn hơn.) '
     '30 lớn hơn 20, còn 30 bằng 30. Mẫu so sánh hơn đang học dùng größer als; so bằng dùng dạng '
     'gốc so groß wie, không dùng so größer wie. Trước danh từ giống trung ở ein ... Zimmer, '
     'dạng so sánh größer vẫn nhận thêm đuôi -es thành größeres. Lựa chọn cuối đúng hai phép so '
     'nhưng thiếu đuôi ở cụm danh từ. Đề giới hạn mẫu viết chuẩn trong bài; không từ đây kết luận '
     'mọi cách nói größer wie ở mọi vùng/khẩu ngữ đều không tồn tại. Phiếu chỉ cho diện tích, '
     'không cho biết giá, độ sáng hoặc độ yên tĩnh.',
     'adjective-endings', 'Phối hợp so hơn/so bằng và đuôi thuộc ngữ của dạng so sánh trong một bản mô tả',
     'library/adjective-endings.md; library/adjective-comparison-and-practice.md',
     'G67 chỉ chọn lieber trong so sánh sở thích; các câu đuôi trước đây không kiểm dạng so sánh '
     'größer kết hợp -es. Câu mới buộc giữ quan hệ hơn/bằng của dữ liệu và phân biệt dạng vị ngữ '
     'với dạng đứng trước danh từ, không chỉ điền một từ thay cho gern.')


if __name__ == '__main__':
    apply_tasks(TASKS, 'b6-grammar-b', 295, [0, 2, 3])
