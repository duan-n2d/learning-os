"""Execute SQLite-backed teaching protocols;not PostgreSQL/MySQL replication."""
from pathlib import Path
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'

def main():
    names=['learn/replication.yaml','questions/data.yaml','decks/sd-data-storage.yaml']
    hashes={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in names}
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    original={f['path']:f['sha256'] for f in baseline['source_files']}
    assert all(sha==original[name] for name,sha in hashes.items())
    primary=sqlite3.connect(':memory:')
    follower=sqlite3.connect(':memory:')
    storage=sqlite3.connect(':memory:')
    try:
        for db in [primary,follower]:
            db.executescript("CREATE TABLE profile(id INTEGER PRIMARY KEY,value TEXT,version INTEGER);"
                             "INSERT INTO profile VALUES(1,'avatar-old',0);"
                             "CREATE TABLE replication_log(position INTEGER PRIMARY KEY,value TEXT);")
        def state(db):return db.execute('SELECT value,version FROM profile WHERE id=1').fetchone()
        def write_primary(value,position):
            with primary:
                primary.execute('UPDATE profile SET value=?,version=? WHERE id=1',(value,position))
                primary.execute('INSERT INTO replication_log VALUES(?,?)',(position,value))
            return position
        def receive(position):
            row=primary.execute('SELECT position,value FROM replication_log WHERE position=?',(position,)).fetchone()
            with follower:follower.execute('INSERT INTO replication_log VALUES(?,?)',row)
        def apply(position):
            row=follower.execute('SELECT position,value FROM replication_log WHERE position=?',(position,)).fetchone()
            assert row is not None
            with follower:follower.execute('UPDATE profile SET value=?,version=? WHERE id=1',(row[1],row[0]))
        def route(required,current_leader):
            if state(follower)[1]>=required:return 'follower',state(follower)
            if state(current_leader)[1]>=required:return 'leader',state(current_leader)
            return 'unavailable',None
        token=write_primary('avatar-v1',1)
        assert state(primary)==('avatar-v1',1) and state(follower)==('avatar-old',0)
        # Logical elapsed time, not a sleep or an observed production lag bound.
        elapsed,pin_window=30,5
        ttl_target=follower if elapsed>=pin_window else primary
        assert state(ttl_target)==('avatar-old',0)
        before_receive=route(token,primary)
        assert before_receive==('leader',('avatar-v1',1))
        receive(1)
        received=follower.execute('SELECT max(position) FROM replication_log').fetchone()[0]
        before_apply=state(follower)
        assert received==1 and before_apply[1]==0
        apply(1)
        after_apply=route(token,primary)
        assert after_apply==('follower',('avatar-v1',1))
        token2=write_primary('avatar-v2',2)
        # Promote the deliberately lagging follower without transferring position 2.
        old_primary=state(primary)
        promoted=state(follower)
        after_failover=route(token2,follower)
        assert old_primary==('avatar-v2',2) and promoted==('avatar-v1',1)
        assert after_failover==('unavailable',None)

        storage.executescript("CREATE TABLE guarded(id INTEGER PRIMARY KEY,epoch INTEGER,value TEXT);"
                              "INSERT INTO guarded VALUES(1,1,'old-owner');")
        with storage:
            storage.execute('UPDATE guarded SET epoch=2 WHERE id=1 AND epoch=1')
            accepted=storage.execute('UPDATE guarded SET value=? WHERE id=1 AND epoch=?',('new-owner',2)).rowcount
            rejected=storage.execute('UPDATE guarded SET value=? WHERE id=1 AND epoch=?',('stale-owner',1)).rowcount
        assert accepted==1 and rejected==0
        assert storage.execute('SELECT epoch,value FROM guarded').fetchone()==(2,'new-owner')
        result=dict(passed=True,scope='Actual SQL in three private in-memory SQLite connections;explicitly scheduled teaching protocols,not vendor replication',
            sqlite_version=sqlite3.sqlite_version,source_sha256=hashes,
            async_read_after_write=dict(leader=['avatar-v1',1],follower=['avatar-old',0]),
            fixed_time_pin=dict(logical_elapsed_seconds=elapsed,pin_seconds=pin_window,stale_after_expiry=True,wall_clock_lag_measured=False),
            receipt_vs_apply=dict(received_position=received,applied_version_before_apply=before_apply[1],applied_version_after_apply=1,
                                  durable_disk_receipt_tested=False),
            version_barrier_routing=dict(before_receive=list(before_receive),after_apply=list(after_apply),
                missing_version_after_promotion=list(after_failover),same_history_fixture_only=True),
            async_failover=dict(acknowledged_position=token2,old_primary=list(old_primary),promoted_follower=list(promoted),
                               latest_acknowledged_value_missing_on_new_leader=True,old_primary_copy_still_exists=True),
            fencing_guard=dict(new_epoch=2,new_owner_updates=accepted,old_owner_updates=rejected,
                               consensus_election_tested=False,distributed_token_issuance_tested=False),
            postgres_mysql_replication_tested=False,power_failure_tested=False,network_partition_tested=False,
            fixture_database_writes=True,project_database_writes=0,external_api_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:
        primary.close();follower.close();storage.close()
    result['connections_closed']=3
    (E/'replication-contract-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,stale_after_fixed_pin=True,received_not_yet_applied=True,
        failover_missing_acknowledged_write=True,stale_owner_update_rejected=True,connections_closed=3,project_database_writes=0)))

if __name__=='__main__':main()
