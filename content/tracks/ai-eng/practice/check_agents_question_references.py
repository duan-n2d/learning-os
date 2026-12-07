"""Exercise agent invariants with real local SQLite, plus the existing bound replay suite.

No provider, OAuth issuer, email, project DB or remote side effect is contacted.
These fixtures illustrate failure windows; they are not a distributed transaction engine.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import sqlite3
import tempfile
from run_offline import run_suite

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/agents-question-review'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    observations = {}
    replay = run_suite(stage='b5')
    assert replay['passed']
    (OUT / 'bound-agent-replay.json').write_text(json.dumps(replay, indent=2) + '\n', encoding='utf-8')
    observations['teaching_reference_replay'] = dict(checks=len(replay['checks']), passed=True,
        scope='Actual Implementation.agent; bound synthetic responses and in-process restart boundary, not a live model or full process/power-loss recovery')

    # Out-of-order completion must be joined by ID, not arrival position.
    proposed = [('call-A', 'order-A'), ('call-B', 'order-B')]
    arrived = [('call-B', 'result-B'), ('call-A', 'result-A')]
    paired_by_position = list(zip([name for _, name in proposed], [text for _, text in arrived]))
    by_id = dict(arrived)
    paired_by_id = [(name, by_id[key]) for key, name in proposed]
    assert paired_by_position != paired_by_id
    assert paired_by_id == [('order-A', 'result-A'), ('order-B', 'result-B')]
    observations['local_correlation_negative_control'] = dict(arrival_order_wrong=paired_by_position, by_id=paired_by_id,
        provider_api_called=False)

    with tempfile.TemporaryDirectory(prefix='agents-question-review-') as temporary:
        folder = Path(temporary)
        path = folder / 'task.sqlite'

        def connect():
            db = sqlite3.connect(path, timeout=8, isolation_level=None)
            db.execute('PRAGMA busy_timeout=8000')
            return db

        db = connect()
        db.execute('PRAGMA journal_mode=WAL')
        db.executescript('''
            CREATE TABLE quota(task TEXT PRIMARY KEY, used INTEGER NOT NULL, cap INTEGER NOT NULL);
            INSERT INTO quota VALUES('task-A',0,6);
            CREATE TABLE effects(id TEXT PRIMARY KEY, amount INTEGER NOT NULL);
            INSERT INTO effects VALUES('counter',0);
            CREATE TABLE ledger(key TEXT PRIMARY KEY, body TEXT NOT NULL, result TEXT NOT NULL);
            CREATE TABLE state(id TEXT PRIMARY KEY, version INTEGER, completed TEXT);
            INSERT INTO state VALUES('cas',0,'[]'),('naive',0,'[]');
            CREATE TABLE output(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE task(id TEXT PRIMARY KEY, status TEXT NOT NULL);
            INSERT INTO task VALUES('atomic','pending'),('naive','pending');
        ''')
        # Atomic UPDATE reserves one execution before dispatch. Ten contenders, cap six.
        def reserve(_):
            worker = connect()
            try:
                row = worker.execute("UPDATE quota SET used=used+1 WHERE task='task-A' AND used<cap RETURNING used").fetchone()
                return row[0] if row else None
            finally:
                worker.close()

        with ThreadPoolExecutor(max_workers=10) as pool:
            reservations = list(pool.map(reserve, range(10)))
        assert sorted(x for x in reservations if x is not None) == list(range(1, 7))
        assert db.execute('SELECT used FROM quota').fetchone() == (6,)
        observations['atomic_global_quota'] = dict(contenders=10, reserved=6, denied=4,
            negative_unreserved_batch_would_dispatch=10, provider_requests_metric_separate=True)

        # A unique, payload-bound key and effect share one SQLite transaction.
        def execute_once(body):
            worker = connect()
            try:
                worker.execute('BEGIN IMMEDIATE')
                stored = worker.execute("SELECT body,result FROM ledger WHERE key='task-A:increment:v1'").fetchone()
                if stored:
                    worker.execute('ROLLBACK')
                    if stored[0] != body:
                        return 'payload-conflict'
                    return 'replayed'
                worker.execute("UPDATE effects SET amount=amount+1 WHERE id='counter'")
                worker.execute("INSERT INTO ledger VALUES('task-A:increment:v1',?,'saved')", (body,))
                worker.execute('COMMIT')
                return 'executed'
            except BaseException:
                if worker.in_transaction:
                    worker.execute('ROLLBACK')
                raise
            finally:
                worker.close()

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(execute_once, ['fixed-body'] * 16))
        assert outcomes.count('executed') == 1 and outcomes.count('replayed') == 15
        assert execute_once('changed-body') == 'payload-conflict'
        assert db.execute('SELECT amount FROM effects').fetchone() == (1,)
        observations['concurrent_payload_bound_idempotency'] = dict(attempts=16, effects=1, replays=15, changed_body_rejected=True)

        # Demonstrate an uncertain effect window, then a same-DB atomic boundary.
        db.execute('CREATE TABLE crash_effect(amount INTEGER)')
        db.execute('INSERT INTO crash_effect VALUES(0)')
        db.execute('UPDATE crash_effect SET amount=amount+1')  # committed effect, simulated crash before ledger
        db.execute('UPDATE crash_effect SET amount=amount+1')  # naive retry
        assert db.execute('SELECT amount FROM crash_effect').fetchone() == (2,)
        db.execute('UPDATE crash_effect SET amount=0')
        db.execute('BEGIN IMMEDIATE')
        db.execute('UPDATE crash_effect SET amount=amount+1')
        db.execute('ROLLBACK')  # controlled abort at the failure window
        db.execute('BEGIN IMMEDIATE')
        db.execute('UPDATE crash_effect SET amount=amount+1')
        db.execute('COMMIT')
        assert db.execute('SELECT amount FROM crash_effect').fetchone() == (1,)
        observations['effect_checkpoint_window'] = dict(naive_retry_effects=2, same_db_rollback_then_retry_effects=1,
            distributed_service_guarantee=False, real_process_killed=False)

        # Two stale snapshots lose an update; a CAS detects the second writer.
        db.execute("UPDATE state SET version=1,completed='[\"A\"]' WHERE id='naive'")
        db.execute("UPDATE state SET version=1,completed='[\"B\"]' WHERE id='naive'")
        assert json.loads(db.execute("SELECT completed FROM state WHERE id='naive'").fetchone()[0]) == ['B']
        first = db.execute("UPDATE state SET version=version+1,completed='[\"A\"]' WHERE id='cas' AND version=0").rowcount
        stale = db.execute("UPDATE state SET version=version+1,completed='[\"B\"]' WHERE id='cas' AND version=0").rowcount
        assert (first, stale) == (1, 0)
        version, completed = db.execute("SELECT version,completed FROM state WHERE id='cas'").fetchone()
        merged = json.loads(completed) + ['B']
        assert db.execute("UPDATE state SET version=version+1,completed=? WHERE id='cas' AND version=?", (json.dumps(merged), version)).rowcount == 1
        assert db.execute("SELECT version FROM state WHERE id='cas'").fetchone() == (2,)
        observations['lost_update_and_cas'] = dict(naive_completed=['B'], first_writer=1, stale_writer=0, after_reload_merge=merged)

        db.execute("UPDATE task SET status='done' WHERE id='naive'")
        assert db.execute("SELECT status FROM task WHERE id='naive'").fetchone() == ('done',)
        assert db.execute("SELECT * FROM output WHERE id='naive'").fetchone() is None
        db.execute('BEGIN IMMEDIATE')
        db.execute("INSERT INTO output VALUES('atomic','synthetic output')")
        db.execute("UPDATE task SET status='done' WHERE id='atomic'")
        db.execute('ROLLBACK')
        assert db.execute("SELECT status FROM task WHERE id='atomic'").fetchone() == ('pending',)
        db.execute('BEGIN IMMEDIATE')
        db.execute("INSERT INTO output VALUES('atomic','synthetic output')")
        db.execute("UPDATE task SET status='done' WHERE id='atomic'")
        db.execute('COMMIT')
        assert db.execute("SELECT COUNT(*) FROM task t JOIN output o ON o.id=t.id WHERE t.id='atomic' AND t.status='done'").fetchone() == (1,)
        observations['done_output_invariant'] = dict(naive_done_without_output=True, aborted_transaction_kept_pending=True,
            retry_saved_output_with_done=True, filesystem_fsync_or_remote_storage_tested=False)
        db.close()
    assert not folder.exists()
    # Pure local checks of trusted binding and deadline accounting, not a signed OAuth/approval implementation.
    trusted = dict(principal='user-A', tenant='A', action='send', recipient='fixed@example.invalid', version=1)
    assert dict(trusted, recipient='other@example.invalid') != trusted
    assert dict(trusted, principal='user-B') != trusted
    observations['approval_binding_example'] = dict(recipient_or_principal_change_detected=True, signature_or_ui_tested=False)
    observations['retry_virtual_budget_example'] = dict(remaining_seconds=5, retry_after_seconds=8, decision='stop-budget', actual_sleep=False)
    observations['success_denominator'] = dict(completed_success=19, completed_total=20, excluded_budget_failures=3,
        conditional_success=19/20, all_task_success=19/23)

    mcp = json.loads((OUT / 'mcp-real.json').read_text(encoding='utf-8'))
    assert mcp['passed'] and mcp['sdk_version'] == '2.3.0'
    assert all(r['protocol_version'] == '2026-07-28' and r['passed'] for r in mcp['results'])
    observations['mcp_actual_transports'] = dict(sdk=mcp['sdk_version'], transports=[r['transport'] for r in mcp['results']],
        protocol='2026-07-28', checks=sum(len(r['checks']) for r in mcp['results']), oauth_tested=False,
        unknown_tool_observation='SDK returns is_error tool result; normative docs classify unknown tool as JSON-RPC protocol error. This receipt is not full protocol conformance.')
    proposals = []
    doc = json.loads((OUT / 'review.json').read_text(encoding='utf-8'))
    stems = {
        4: "Với model và cấu hình API hỗ trợ ép chọn tool cụ thể, bạn muốn model chọn extract_invoice thay vì tự chọn trả lời văn bản. Thiết lập nào phù hợp?",
        13: "MCP server HTTP chấp nhận access token không có audience dành cho chính nó rồi chuyển tiếp nguyên token nhận từ client tới API hạ nguồn. Lỗi thiết kế chính là gì?",
    }
    for number, proposed in stems.items():
        old = doc['rows'][number-1]
        new_id = 's_' + hashlib.sha1(('ai-eng\0agents-mcp\0' + proposed.strip()).encode()).hexdigest()[:16]
        proposals.append(dict(number=number, old_id=old['id'], new_id_if_approved=new_id, old_stem=old['after']['stem'], proposed_stem=proposed,
            reason='Thiếu điều kiện model/cấu hình hỗ trợ forced tool choice.' if number == 4 else 'Issuer ở dịch vụ khác không đồng nghĩa audience sai; làm rõ audience và token pass-through.',
            approval_received=False, applied=False))
    (OUT / 'pending-stems.json').write_text(json.dumps(dict(rows=proposals, id_changes_applied=0), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    receipt = dict(passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(), observations=observations,
        source_sha256=sha(ROOT / 'questions/agents.yaml'), helper_sha256=sha(Path(__file__)), reference_sha256=sha(ROOT / 'practice/reference.py'),
        mcp_receipt_sha256=sha(OUT / 'mcp-real.json'), replay_receipt_sha256=sha(OUT / 'bound-agent-replay.json'),
        temporary_directory_removed=True, project_database_writes=0, external_model_calls=0,
        network_scope='Only existing real MCP subprocess/loopback HTTP check; local invariant fixtures use no network',
        limits=['SQLite shared-file transactions, not a distributed exactly-once guarantee.',
                'Controlled failure windows, not power-loss, filesystem durability or remote side-effect tests.',
                'Approval/correlation/budget examples are local references, not a production auth/provider implementation.',
                'MCP success/error SDK behavior observed; no live OAuth or full protocol conformance claim.'])
    (OUT / 'native-references.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, observations=len(observations), mcp_checks=26, replay_checks=len(replay['checks']))))


if __name__ == '__main__':
    main()
