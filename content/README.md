# Nội dung (content/)

Mỗi track là một thư mục `content/tracks/<track-id>/`. `npm run seed` đọc toàn bộ và đổ vào D1
(`INSERT OR IGNORE`, id sinh từ nội dung nên chạy lại không bị trùng).

```
content/tracks/<track-id>/
  track.yaml
  decks/<deck-id>.yaml
  questions/<domain-id>.yaml
```

## track.yaml

```yaml
id: en                     # chữ thường, a-z0-9-
kind: language             # language | tech | cert
name: English — IELTS 7.0+
description: Từ vựng học thuật, ngữ pháp, viết Task 2.
lang: en-US                # giọng đọc TTS (en-US, fr-FR, zh-CN). Bỏ trống cho tech/cert.
exam:                      # blueprint cho bài thi dài
  title: English mock test
  questions: 30            # số câu
  minutes: 45
  pass_pct: 70
  domains:                 # id phải khớp tên file trong questions/
    - id: grammar
      name: Grammar
      weight: 40           # trọng số tương đối
    - id: vocabulary
      name: Vocabulary
      weight: 40
    - id: writing
      name: Writing
      weight: 20
```

## decks/<deck-id>.yaml

```yaml
id: en-academic-1
name: Academic vocabulary 1
description: AWL sublist 1
cards:
  - front: analyse
    back: phân tích
    reading: /ˈæn.əl.aɪz/     # IPA, pinyin… (tuỳ chọn)
    example: We analysed the data from three surveys.
    tags: [awl, verb]
```

Thẻ tiếng Trung có thêm trường `han_viet` (âm Hán Việt, vd `HỌC SINH`) thay vì viết vào `back`.

## path.yaml (lộ trình chương–bài)

Bài học **không chứa nội dung bài giảng**: chỉ có hướng dẫn ngắn, câu hỏi định hướng và link tài liệu ngoài.
Mỗi bài là một phiên học tập trung (mặc định 25 phút).

```yaml
chapters:
  - id: spark                 # duy nhất trong track
    title: Xử lý dữ liệu với Spark
    lessons:
      - id: spark-shuffle     # duy nhất trong track
        title: Shuffle và partition
        minutes: 25
        guide: |
          Đọc mục "Shuffle operations", rồi trả lời vào ô ghi nhanh:
          - Wide transformation nào gây shuffle?
          - Vì sao reduceByKey rẻ hơn groupByKey?
        resources:
          - title: Spark RDD Programming Guide, mục Shuffle operations
            url: https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations
        deck: de-sql-spark    # bộ thẻ liên quan (tuỳ chọn)
        domain: processing    # domain thi liên quan (tuỳ chọn)
```

## questions/<domain-id>.yaml

```yaml
domain: grammar
questions:
  - type: single             # một đáp án đúng; answer = chỉ số (bắt đầu từ 0)
    difficulty: 1            # 1 dễ · 2 vừa · 3 khó
    stem: She ___ in Hanoi since 2019.
    options: [lives, has lived, is living, lived]
    answer: 1
    explanation: "since + mốc thời gian → hiện tại hoàn thành."
  - type: multi              # nhiều đáp án đúng; answer = danh sách chỉ số
    stem: ...
    options: [...]
    answer: [0, 2]
    explanation: ...
  - type: text               # điền; answer = danh sách đáp án chấp nhận (so khớp không phân biệt hoa thường/dấu câu)
    stem: "Past participle of 'write': ___"
    answer: [written]
    explanation: ...
  - type: essay              # viết; answer = rubric để AI chấm thang 10
    stem: "Some people think... Discuss both views (250 words)."
    answer: "Task response, coherence, lexical resource, grammar range & accuracy."
    explanation: Gợi ý dàn ý...
```

Quy tắc soạn: nội dung tự viết, đúng sự thật, giải thích bằng tiếng Việt; câu hỏi chứng chỉ bám đề cương công khai,
không chép đề thi thật.
