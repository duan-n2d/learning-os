from contextlib import closing
import copy
import unittest

from b3_cdc import apply_events,prepare,publish_range,source_changes,state,line_mart_is_current


class CDC(unittest.TestCase):
    def test_trigger_is_part_of_source_transaction(self):
        with closing(prepare()) as db:
            db.execute('BEGIN');db.execute("DELETE FROM source_orders WHERE order_id='O001'");db.execute('ROLLBACK')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM change_log').fetchone()[0],0)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM source_orders').fetchone()[0],5)
            self.assertEqual([e['op'] for e in source_changes(db)],['u','u','d'])

    def test_prefix_waits_for_missing_positions_and_replay(self):
        with closing(prepare()) as db:
            events=source_changes(db);apply_events(db,[events[2]])
            self.assertEqual(state(db)['committed_prefix'],0)
            apply_events(db,events[:2]);first=state(db);apply_events(db,list(reversed(events)))
            self.assertEqual(first,state(db));self.assertEqual(first,dict(live_orders=4,tombstones=1,paid_cents=19000,committed_prefix=3))

    def test_delete_before_stale_create_does_not_resurrect(self):
        with closing(prepare()) as db:
            events=source_changes(db);apply_events(db,[events[2]])
            stale={**events[2],'seq':1,'op':'c','amount_cents':2000,'status':'paid'}
            apply_events(db,[stale])
            self.assertEqual(db.execute("SELECT is_deleted,source_seq FROM mirror_orders WHERE order_id='O003'").fetchone(),(1,3))

    def test_sink_failure_rolls_back_data_and_progress(self):
        with closing(prepare()) as db:
            events=source_changes(db);before=state(db)
            with self.assertRaises(RuntimeError):apply_events(db,events,fail_after=2)
            self.assertEqual(state(db),before)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM received_positions').fetchone()[0],0)
            apply_events(db,events);self.assertEqual(state(db)['paid_cents'],19000)

    def test_same_position_different_payload_is_rejected(self):
        with closing(prepare()) as db:
            events=source_changes(db);apply_events(db,events);bad=copy.deepcopy(events[0]);bad['status']='refunded'
            with self.assertRaisesRegex(ValueError,'conflicting_source_position'):apply_events(db,[bad])
            self.assertEqual(state(db)['paid_cents'],19000)

    def test_quality_gate_and_backfill_leave_previous_publish_intact(self):
        with closing(prepare()) as db:
            initial=publish_range(db,'2026-01-01','2026-01-03')
            events=source_changes(db)
            with self.assertRaisesRegex(ValueError,'quality_gate_failed'):publish_range(db,'2026-01-01','2026-01-03')
            self.assertEqual(db.execute('SELECT * FROM published_daily ORDER BY day').fetchall(),initial)
            apply_events(db,events);db.execute("INSERT INTO published_daily VALUES('2025-12-31',88)")
            a=publish_range(db,'2026-01-01','2026-01-03');b=publish_range(db,'2026-01-01','2026-01-03')
            self.assertEqual(a,b);self.assertEqual(a,[('2026-01-01',16000),('2026-01-02',3000)])
            self.assertEqual(db.execute("SELECT paid_cents FROM published_daily WHERE day='2025-12-31'").fetchone()[0],88)

    def test_equal_total_with_wrong_key_does_not_pass_quality(self):
        with closing(prepare()) as db:
            db.execute("UPDATE mirror_orders SET order_id='wrong-key' WHERE order_id='O005'")
            self.assertEqual(state(db)['paid_cents'],17000)
            with self.assertRaisesRegex(ValueError,'quality_gate_failed'):publish_range(db,'2026-01-01','2026-01-03')

    def test_previous_b2_line_mart_cannot_be_silently_called_current(self):
        with closing(prepare()) as db:
            self.assertTrue(line_mart_is_current(db))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM fct_order_lines').fetchone()[0],6)
            events=source_changes(db);apply_events(db,events)
            self.assertFalse(line_mart_is_current(db))
            self.assertEqual(db.execute("SELECT SUM(amount_cents) FROM fct_order_lines WHERE status='paid'").fetchone()[0],17000)
            self.assertEqual(state(db)['paid_cents'],19000)


if __name__=='__main__':unittest.main(verbosity=2)
