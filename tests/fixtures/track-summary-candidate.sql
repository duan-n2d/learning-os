WITH card_counts AS (
       SELECT d.track_id, count(*) AS cards,
         sum(CASE WHEN cs.due <= ?1 THEN 1 ELSE 0 END) AS due,
         sum(CASE WHEN cs.card_id IS NULL THEN 1 ELSE 0 END) AS new_available
       FROM cards c JOIN decks d ON d.id = c.deck_id
       LEFT JOIN card_state cs ON cs.card_id = c.id
       WHERE c.suspended = 0 GROUP BY d.track_id
     ), question_counts AS (
       SELECT track_id, count(*) AS questions FROM questions WHERE active = 1 GROUP BY track_id
     ), learn_counts AS (
       SELECT ll.track_id, count(*) AS learn_total,
         sum(CASE WHEN lp.done = 1 THEN 1 ELSE 0 END) AS learn_done
       FROM learn_lessons ll LEFT JOIN learn_progress lp ON lp.lesson_id = ll.id GROUP BY ll.track_id
     ), lesson_counts AS (
       SELECT l.track_id, count(*) AS lessons_total,
         sum(CASE WHEN lp.status = 'mastered' THEN 1 ELSE 0 END) AS lessons_mastered,
         sum(CASE WHEN lp.status = 'learning' THEN 1 ELSE 0 END) AS lessons_learning
       FROM lessons l LEFT JOIN lesson_progress lp ON lp.lesson_id = l.id GROUP BY l.track_id
     )
     SELECT t.*, coalesce(c.cards, 0) AS cards, coalesce(c.due, 0) AS due,
       coalesce(c.new_available, 0) AS new_available, coalesce(q.questions, 0) AS questions,
       coalesce(ll.learn_total, 0) AS learn_total, coalesce(ll.learn_done, 0) AS learn_done,
       EXISTS (SELECT 1 FROM track_plans tp WHERE tp.track_id = t.id) AS has_plan,
       coalesce(l.lessons_total, 0) AS lessons_total,
       coalesce(l.lessons_mastered, 0) AS lessons_mastered, coalesce(l.lessons_learning, 0) AS lessons_learning
     FROM tracks t LEFT JOIN card_counts c ON c.track_id = t.id
     LEFT JOIN question_counts q ON q.track_id = t.id
     LEFT JOIN learn_counts ll ON ll.track_id = t.id
     LEFT JOIN lesson_counts l ON l.track_id = t.id
     ORDER BY CASE t.kind WHEN 'language' THEN 0 WHEN 'tech' THEN 1 ELSE 2 END, t.created_at, t.name