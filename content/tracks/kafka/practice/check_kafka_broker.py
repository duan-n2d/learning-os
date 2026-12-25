"""Private single-node KRaft review: real offsets, replay and controlled failure windows.

Run on Linux/WSL with --kafka-home and --java-home, using requirements-review.txt.
This is not a load, replication/failover, Connect or production-sink test.
"""
from pathlib import Path
from contextlib import closing
import argparse
import hashlib
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import traceback

from kafka import KafkaAdminClient, KafkaConsumer, KafkaProducer, TopicPartition
from kafka.admin import NewTopic
from importlib.metadata import version

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def consumer(bootstrap, group=None):
    return KafkaConsumer(bootstrap_servers=bootstrap, group_id=group,
        enable_auto_commit=False, auto_offset_reset='earliest',
        request_timeout_ms=12000, session_timeout_ms=6000, heartbeat_interval_ms=1500,
        fetch_max_wait_ms=100)


def receive(client, count, seconds=15):
    records = []
    deadline = time.monotonic() + seconds
    while len(records) < count and time.monotonic() < deadline:
        batch = client.poll(timeout_ms=300, max_records=count - len(records))
        records.extend(record for rows in batch.values() for record in rows)
    assert len(records) == count, (len(records), count)
    return records


def sink(db_path, event):
    with closing(sqlite3.connect(db_path)) as db:
        with db:
            db.executescript('CREATE TABLE IF NOT EXISTS naive(event_id TEXT); '
                'CREATE TABLE IF NOT EXISTS dedup(event_id TEXT PRIMARY KEY);')
            db.execute('INSERT INTO naive VALUES(?)', (event,))
            db.execute('INSERT OR IGNORE INTO dedup VALUES(?)', (event,))


def sink_child(bootstrap, topic, db_path):
    client = consumer(bootstrap, 'review-replay')
    client.assign([TopicPartition(topic, 0)])
    record = receive(client, 1)[0]
    sink(db_path, record.value.decode())
    print(json.dumps(dict(sink_committed=True, offset=record.offset, kafka_offset_committed=False)), flush=True)
    os._exit(23)  # Deliberate abrupt process exit after durable SQLite commit, before Kafka commit.


def port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def group_assignment(bootstrap, topic):
    stop = threading.Event()
    snapshots = {}
    failures = []
    lock = threading.Lock()

    def worker(index):
        client = None
        try:
            client = consumer(bootstrap, 'review-three-members')
            client.subscribe([topic])
            while not stop.is_set():
                client.poll(timeout_ms=250, max_records=50)
                assigned = sorted(tp.partition for tp in client.assignment())
                with lock:
                    snapshots[index] = assigned
        except Exception:
            with lock:
                failures.append(traceback.format_exc())
            stop.set()
        finally:
            if client is not None:
                client.close(autocommit=False)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(3)]
    for thread in threads:
        thread.start()
    stable_since = None
    result = None
    deadline = time.monotonic() + 35
    try:
        while time.monotonic() < deadline and not stop.is_set():
            with lock:
                current = {k: list(v) for k, v in snapshots.items()}
            flat = [partition for row in current.values() for partition in row]
            valid = len(current) == 3 and sorted(flat) == [0, 1] and sorted(map(len, current.values())) == [0, 1, 1]
            if valid:
                stable_since = stable_since or time.monotonic()
                if time.monotonic() - stable_since >= 2:
                    result = current
                    break
            else:
                stable_since = None
            time.sleep(0.1)
    finally:
        stop.set()
        for thread in threads:
            thread.join(timeout=15)
    assert not failures, failures
    assert all(not thread.is_alive() for thread in threads)
    assert result is not None, snapshots
    return dict(assignments=result, active_partition_owners=2, idle_members=1,
        protocol='Classic subscribe/group assignment with kafka-python', threads_stopped=True)


def run(kafka_home, java_home):
    E.mkdir(exist_ok=True)
    sources = ['track.yaml', 'path.yaml', 'decks/kafka-data-engineering-foundations.yaml',
        'questions/foundations.yaml', 'learn/kafka-event-flow.yaml', 'learn/kafka-cdc-contracts.yaml',
        'library/kafka-delivery-semantics.md', 'library/kafka-roadmap-for-data-engineers.md']
    hashes = {p: hashlib.sha256((R / p).read_bytes()).hexdigest() for p in sources}
    environment = dict(os.environ, JAVA_HOME=str(java_home), KAFKA_HEAP_OPTS='-Xms256m -Xmx512m',
        PYTHONDONTWRITEBYTECODE='1')
    environment['PATH'] = str(java_home / 'bin') + os.pathsep + environment['PATH']
    broker = producer = admin = None
    result = None
    failure = None
    with tempfile.TemporaryDirectory(prefix='learning-os-kafka-review-') as directory:
        root = Path(directory)
        broker_port, controller_port = port(), port()
        assert broker_port != controller_port
        bootstrap = '127.0.0.1:' + str(broker_port)
        config = root / 'server.properties'
        config.write_text('\n'.join([
            'process.roles=broker,controller', 'node.id=1',
            f'listeners=PLAINTEXT://127.0.0.1:{broker_port},CONTROLLER://127.0.0.1:{controller_port}',
            f'advertised.listeners=PLAINTEXT://127.0.0.1:{broker_port}',
            'listener.security.protocol.map=PLAINTEXT:PLAINTEXT,CONTROLLER:PLAINTEXT',
            'inter.broker.listener.name=PLAINTEXT', 'controller.listener.names=CONTROLLER',
            f'controller.quorum.bootstrap.servers=127.0.0.1:{controller_port}',
            f'log.dirs={root / "logs"}', 'num.partitions=2', 'offsets.topic.replication.factor=1',
            'offsets.topic.num.partitions=1', 'transaction.state.log.replication.factor=1',
            'transaction.state.log.min.isr=1', 'transaction.state.log.num.partitions=1',
            'group.initial.rebalance.delay.ms=0', 'auto.create.topics.enable=false']) + '\n')
        cluster_id = subprocess.check_output([kafka_home / 'bin/kafka-storage.sh', 'random-uuid'], env=environment, text=True, timeout=30).strip()
        formatted = subprocess.run([kafka_home / 'bin/kafka-storage.sh', 'format', '--standalone', '-t', cluster_id,
            '-c', config], env=environment, capture_output=True, text=True, timeout=45)
        (E / 'broker-format.log').write_text(formatted.stdout + formatted.stderr, encoding='utf-8')
        assert formatted.returncode == 0, formatted.stderr
        print('KRaft storage formatted;starting private broker', flush=True)
        with (E / 'broker-runtime.log').open('w', encoding='utf-8') as log:
            try:
                broker = subprocess.Popen([kafka_home / 'bin/kafka-server-start.sh', config],
                    env=environment, stdout=log, stderr=subprocess.STDOUT)
                deadline = time.monotonic() + 45
                while time.monotonic() < deadline:
                    assert broker.poll() is None, 'broker exited during startup'
                    try:
                        with socket.create_connection(('127.0.0.1', broker_port), timeout=0.3):
                            break
                    except OSError:
                        time.sleep(0.25)
                admin = KafkaAdminClient(bootstrap_servers=bootstrap, request_timeout_ms=15000)
                admin.create_topics([NewTopic('review-orders', 2, 1), NewTopic('review-crash', 1, 1), NewTopic('review-gap', 1, 1)])
                producer = KafkaProducer(bootstrap_servers=bootstrap, acks='all', enable_idempotence=True,
                    max_in_flight_requests_per_connection=1, request_timeout_ms=15000)
                sent = []
                for seq in range(12):
                    for key in [b'order-A', b'order-B']:
                        ack = producer.send('review-orders', key=key, value=json.dumps(dict(seq=seq)).encode()).get(timeout=15)
                        sent.append(dict(key=key.decode(), seq=seq, partition=ack.partition, offset=ack.offset))
                reader = consumer(bootstrap)
                try:
                    reader.assign([TopicPartition('review-orders', p) for p in range(2)])
                    records = receive(reader, 24)
                finally:
                    reader.close(autocommit=False)
                per_key = {}
                for record in records:
                    per_key.setdefault(record.key.decode(), []).append((record.partition, json.loads(record.value)['seq']))
                assert all([seq for _, seq in rows] == list(range(12)) and len({p for p, _ in rows}) == 1 for rows in per_key.values())
                print('24 real records read;checking three group members', flush=True)
                groups = group_assignment(bootstrap, 'review-orders')
                print('group assignments verified;checking crash/replay', flush=True)

                producer.send('review-crash', key=b'event-1', value=b'event-1').get(timeout=15)
                db_path = root / 'sink.sqlite'
                child = subprocess.run([sys.executable, __file__, '--sink-child', bootstrap, 'review-crash', str(db_path)],
                    capture_output=True, text=True, timeout=25, env=environment)
                (E / 'sink-child.log').write_text(child.stdout + child.stderr, encoding='utf-8')
                assert child.returncode == 23, (child.returncode, child.stderr)
                tp = TopicPartition('review-crash', 0)
                reader = consumer(bootstrap, 'review-replay')
                try:
                    reader.assign([tp])
                    before_commit = reader.committed(tp)
                    assert before_commit is None
                    replayed = receive(reader, 1)[0]
                    assert replayed.offset == 0 and replayed.value == b'event-1'
                    sink(db_path, replayed.value.decode())
                    reader.commit()
                    committed = reader.committed(tp)
                    assert committed == 1
                finally:
                    reader.close(autocommit=False)
                with closing(sqlite3.connect(db_path)) as db:
                    naive = db.execute('SELECT count(*) FROM naive').fetchone()[0]
                    dedup = db.execute('SELECT count(*) FROM dedup').fetchone()[0]
                assert (naive, dedup) == (2, 1)
                reader = consumer(bootstrap, 'review-replay')
                try:
                    reader.assign([tp])
                    after_committed = [x for rows in reader.poll(timeout_ms=1000).values() for x in rows]
                    assert after_committed == []
                finally:
                    reader.close(autocommit=False)
                reader = consumer(bootstrap, 'review-independent')
                try:
                    reader.assign([tp])
                    independent = receive(reader, 1)[0]
                    assert independent.offset == 0
                finally:
                    reader.close(autocommit=False)
                reader = consumer(bootstrap, 'review-commit-first')
                try:
                    reader.assign([tp])
                    receive(reader, 1)
                    reader.commit()  # Controlled failure schedule: no sink effect after this point.
                finally:
                    reader.close(autocommit=False)
                reader = consumer(bootstrap, 'review-commit-first')
                try:
                    reader.assign([tp])
                    assert not any(reader.poll(timeout_ms=1000).values())
                finally:
                    reader.close(autocommit=False)

                for seq in range(2):
                    producer.send('review-gap', key=b'one-key', value=str(seq).encode()).get(timeout=15)
                gap_tp = TopicPartition('review-gap', 0)
                reader = consumer(bootstrap, 'review-completion-gap')
                try:
                    reader.assign([gap_tp])
                    gap_records = receive(reader, 2)
                    assert [x.offset for x in gap_records] == [0, 1]
                    completed_effects = [gap_records[1].value.decode()]  # Scheduled completion of offset 1 only.
                    reader.commit()  # Commits next offset 2 despite offset 0 effect not completed.
                    gap_commit = reader.committed(gap_tp)
                    assert gap_commit == 2
                finally:
                    reader.close(autocommit=False)
                reader = consumer(bootstrap, 'review-completion-gap')
                try:
                    reader.assign([gap_tp])
                    assert not any(reader.poll(timeout_ms=1000).values())
                finally:
                    reader.close(autocommit=False)
                assert completed_effects == ['1']
                result = dict(passed=True, scope='Real single-node KRaft broker and private SQLite sink with explicit failure schedules',
                    kafka_version='4.1.2', kafka_python_version=version('kafka-python'), source_sha256=hashes,
                    key_order=dict(sent=sent, records_read=24, per_key_single_partition_and_sequence_verified=True,
                        producer_idempotence_enabled=True, producer_retry_failure_injected=False),
                    consumer_group=groups,
                    replay=dict(abrupt_child_exit_code=23, committed_before_restart=before_commit, replayed_offset=0,
                        committed_next_offset=committed, naive_sink_rows=naive, unique_sink_rows=dedup,
                        independent_group_can_read_same_record=True, source_record_deleted_by_read=False),
                    commit_before_effect=dict(controlled_failure_schedule=True, effect_performed=False, record_skipped_on_restart=True),
                    completion_gap=dict(controlled_completion_order=True, actual_parallel_workers_tested=False,
                        read_offsets=[0, 1], completed_effects=completed_effects, committed_next_offset=gap_commit,
                        offset_zero_skipped_on_restart=True),
                    replication_factor=1, ha_failover_tested=False, compaction_tested=False,
                    kafka_transactions_tested=False, debezium_or_schema_registry_tested=False,
                    project_database_writes=0, fixture_database_writes=True, source_edits=0, ids_changed=0,
                    full_track_complete=False, seeded=False, deployed=False)
            except Exception:
                failure = traceback.format_exc()
            finally:
                close_errors = []
                for client in [producer, admin]:
                    if client is not None:
                        try:
                            client.close()
                        except Exception:
                            close_errors.append(traceback.format_exc())
                if broker is not None and broker.poll() is None:
                    broker.terminate()
                    try:
                        broker.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        broker.kill()
                        broker.wait(timeout=5)
                if close_errors and failure is None:
                    failure = '\n'.join(close_errors)
                if result is not None:
                    result['broker_stopped'] = broker is not None and broker.poll() is not None
                    result['broker_exit_code'] = broker.returncode
        if failure:
            (E / 'kafka-broker-check-failed.json').write_text(json.dumps(dict(passed=False, failure=failure,
                broker_stopped=broker is None or broker.poll() is not None), indent=2) + '\n', encoding='utf-8')
            raise RuntimeError(failure)
    result['fixture_directory_removed'] = True
    result['fixture_sqlite_connections_closed'] = True
    result['broker_log_sha256'] = hashlib.sha256((E / 'broker-runtime.log').read_bytes()).hexdigest()
    (E / 'kafka-broker-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, records_read=24, active_group_members=2, idle_group_members=1,
        replayed_offset=0, committed_next_offset=1, sink_rows=[2, 1], gap_commit=2,
        broker_stopped=result['broker_stopped'], fixture_directory_removed=True)), flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--sink-child':
        sink_child(*sys.argv[2:])
    else:
        parser = argparse.ArgumentParser()
        parser.add_argument('--kafka-home', type=Path, required=True)
        parser.add_argument('--java-home', type=Path, required=True)
        args = parser.parse_args()
        run(args.kafka_home.resolve(), args.java_home.resolve())
