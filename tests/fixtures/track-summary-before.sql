SELECT t.*,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = t.id AND c.suspended = 0 AND ${retiredSeedCardPredicate}) AS cards,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id JOIN card_state cs ON cs.card_id = c.id
          WHERE d.track_id = t.id AND c.suspended = 0 AND ${retiredSeedCardPredicate} AND cs.due <= ?1) AS due,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id LEFT JOIN card_state cs ON cs.card_id = c.id
          WHERE d.track_id = t.id AND c.suspended = 0 AND ${retiredSeedCardPredicate} AND cs.card_id IS NULL) AS new_available,
       (SELECT count(*) FROM questions q WHERE q.track_id = t.id AND q.active = 1) AS questions,
       (SELECT count(*) FROM learn_lessons ll WHERE ll.track_id = t.id) AS learn_total,
       (SELECT count(*) FROM track_plans tp WHERE tp.track_id = t.id) AS has_plan,
       (SELECT count(*) FROM learn_lessons ll JOIN learn_progress lp ON lp.lesson_id = ll.id WHERE ll.track_id = t.id AND lp.done = 1) AS learn_done,
       (SELECT count(*) FROM lessons l WHERE l.track_id = t.id) AS lessons_total,
       (SELECT count(*) FROM lessons l JOIN lesson_progress lp ON lp.lesson_id = l.id
          WHERE l.track_id = t.id AND lp.status = 'mastered') AS lessons_mastered,
       (SELECT count(*) FROM lessons l JOIN lesson_progress lp ON lp.lesson_id = l.id
          WHERE l.track_id = t.id AND lp.status = 'learning') AS lessons_learning
     FROM tracks t
     ORDER BY CASE t.kind WHEN 'language' THEN 0 WHEN 'tech' THEN 1 ELSE 2 END, t.created_at, t.name
