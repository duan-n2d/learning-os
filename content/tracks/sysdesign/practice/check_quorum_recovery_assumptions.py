"""Check set intersection, a naive quorum protocol, and recovery-objective arithmetic."""
from pathlib import Path
from itertools import combinations
from fractions import Fraction
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    names=['learn/cap-consistency.yaml','learn/transactions-isolation.yaml','learn/redundancy-failover.yaml',
           'questions/data.yaml','questions/reliability.yaml','decks/sd-data-storage.yaml','decks/sd-comm-reliability.yaml']
    hashes={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in names}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={f['path']:f['sha256'] for f in initial['source_files']}
    amended=json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))
    allowed={r['path']:r['after_sha256'] for r in amended['rows']}
    assert all(sha==allowed.get(name,old[name]) for name,sha in hashes.items())
    configs=[]
    for n in range(1,8):
        for r in range(1,n+1):
            for w in range(1,n+1):
                reads=[set(x) for x in combinations(range(n),r)]
                writes=[set(x) for x in combinations(range(n),w)]
                minimum=min(len(a&b) for a in reads for b in writes)
                assert minimum==max(0,r+w-n)
                configs.append(dict(n=n,r=r,w=w,min_intersection=minimum))
    assert len(configs)==140
    replicas={name:sqlite3.connect(':memory:') for name in 'ABC'}
    try:
        for db in replicas.values():
            db.executescript('CREATE TABLE register(id INTEGER PRIMARY KEY,tag INTEGER,value TEXT);'
                             "INSERT INTO register VALUES(1,1,'old');")
        def put(name,tag,value):
            with replicas[name]:replicas[name].execute('UPDATE register SET tag=?,value=? WHERE id=1',(tag,value))
        def read(names,repair=False):
            values=[replicas[name].execute('SELECT tag,value FROM register WHERE id=1').fetchone() for name in names]
            result=max(values,key=lambda x:x[0])
            if repair:
                for name in names:put(name,*result)
            return result
        put('A',2,'new')
        first=read('AB');second=read('BC')
        assert first==(2,'new') and second==(1,'old')
        # The in-flight write can finish after both reads; no node failure is required.
        put('B',2,'new')
        sequential=[read(names) for names in ['AB','AC','BC']]
        assert all(value==(2,'new') for value in sequential)
        for name in replicas:put(name,1,'old')
        put('A',2,'new')
        repaired_first=read('AB',repair=True);repaired_second=read('BC')
        assert repaired_first==repaired_second==(2,'new')
    finally:
        for db in replicas.values():db.close()
    single=Fraction(999,1000)
    independent_pair=1-(1-single)**2
    fully_correlated_pair=single
    shared_lb=single*independent_pair
    assert independent_pair==Fraction(999999,1000000)
    assert fully_correlated_pair<independent_pair and shared_lb<single
    # Hypothetical incident metadata, not a timed failover drill.
    incident,recovery_point,restored=120,105,195
    rpo_target,rto_target=10,60
    recovery_window=incident-recovery_point;recovery_time=restored-incident
    assert recovery_window==15 and recovery_time==75
    result=dict(passed=True,scope='Exhaustive small-set mathematics and reviewer-defined SQLite protocol;not CAP proof or vendor quorum implementation',
        source_sha256=hashes,quorum_configurations_checked=len(configs),quorum_configs=configs,
        naive_quorum=dict(n=3,r=2,w=2,read1=list(first),read2=list(second),inflight_write_reached_only_A_at_read_time=True,
            in_flight_write_completes_after_reads=True,read_repair_disabled=True,monotonic_reads_violated=True),
        completed_write_no_concurrent_write=dict(all_three_read_quorums_see_latest=True),
        repaired_schedule=dict(read1=list(repaired_first),read2=list(repaired_second),same_schedule_monotonic=True,
                               general_linearizability_proved=False),
        availability_math=dict(per_node=float(single),independent_pair=float(independent_pair),
            fully_correlated_pair=float(fully_correlated_pair),independent_pair_with_shared_lb=float(shared_lb),
            observed_production_availability=False),
        hypothetical_recovery=dict(rpo_target_seconds=rpo_target,rto_target_seconds=rto_target,
            recovery_point_age_at_incident_seconds=recovery_window,service_recovery_seconds=recovery_time,
            rpo_target_met=recovery_window<=rpo_target,rto_target_met=recovery_time<=rto_target,actual_failover_drill=False),
        sqlite_connections_closed=3,fixture_database_writes=True,project_database_writes=0,network_partition_tested=False,
        cassandra_etcd_runtime_tested=False,external_api_calls=0,source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'quorum-recovery-assumption-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,quorum_configurations=140,naive_reads=[first,second],repair_schedule_reads=[repaired_first,repaired_second],
        independent_pair=float(independent_pair),correlated_pair=float(fully_correlated_pair),
        hypothetical_recovery_seconds=recovery_time,hypothetical_recovery_point_age_seconds=recovery_window)))

if __name__=='__main__':main()
