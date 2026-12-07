"""Review fixtures for hidden assumptions;not a production latency benchmark."""
from pathlib import Path
from fractions import Fraction
from itertools import combinations
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def average_occupancy(intervals,horizon):
    events={Fraction(0):0,horizon:0}
    for start,end in intervals:
        assert 0<=start<end<=horizon
        events[start]=events.get(start,0)+1;events[end]=events.get(end,0)-1
    active=0;previous=Fraction(0);area=Fraction(0)
    for t,delta in sorted(events.items()):
        area+=active*(t-previous);active+=delta;assert active>=0;previous=t
    assert active==0
    return area/horizon

def main():
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    paths=['learn/request-lifecycle.yaml','learn/latency-throughput.yaml','questions/foundations.yaml']
    hashes={}
    amendments=json.loads((E/'foundation-technical-amendments.json').read_text(encoding='utf-8'))
    amendment_by_path={row['path']:row for row in amendments['rows']}
    for name in paths:
        original=next(f for f in baseline['source_files'] if f['path']==name)
        hashes[name]=hashlib.sha256((R/name).read_bytes()).hexdigest()
        assert name in amendment_by_path
        assert amendment_by_path[name]['before_sha256']==original['sha256']
        assert amendment_by_path[name]['after_sha256']==hashes[name]
        assert amendment_by_path[name]['after_text']==(R/name).read_text(encoding='utf-8')
    request=(R/'learn/request-lifecycle.yaml').read_text(encoding='utf-8')
    latency=(R/'learn/latency-throughput.yaml').read_text(encoding='utf-8')
    question=(R/'questions/foundations.yaml').read_text(encoding='utf-8')
    assert 'HTTP/3 chạy trên QUIC, không theo mô hình TCP này.' in request
    assert 'Cache hit có thể bỏ qua lần đọc database cho dữ liệu này' in request
    assert 'Đây không đồng nghĩa cần đúng 100 thread/worker' in latency
    assert 'Phép nhân này phụ thuộc giả định độc lập.' in latency
    assert 'Cần nêu transport để có một đáp án duy nhất.' in question
    arrivals=[Fraction(i,20) for i in range(100)];wait=service=Fraction(1,20)
    system=[(a,a+wait+service) for a in arrivals];execution=[(a+wait,a+wait+service) for a in arrivals]
    horizon=system[-1][1];rate=100/horizon;mean_time=wait+service
    occupancy=average_occupancy(system,horizon);executing=average_occupancy(execution,horizon)
    assert occupancy==rate*mean_time and executing==rate*service and occupancy==2*executing
    p=Fraction(1,100);independent=1-(1-p)**100;correlated=p
    assert independent>Fraction(63,100) and independent<Fraction(64,100) and correlated==Fraction(1,100)
    quorum=[]
    for n in range(2,8):
        size=n//2+1;sets=[set(c) for c in combinations(range(n),size)]
        assert all(a&b for a in sets for b in sets)
        quorum.append(dict(nodes=n,majority_size=size,all_minimal_majorities_intersect=True))
    result=dict(passed=True,scope='Exact arithmetic/synthetic traces for reviewer assumptions;not a server load test or full Raft implementation',
        source_sha256=hashes,
        finite_trace=dict(requests=100,horizon_s=float(horizon),arrival_rate=float(rate),mean_system_s=float(mean_time),
                          average_in_system=float(occupancy),average_executing=float(executing),same_boundary_identity_exact=True,
                          worker_thread_requirement_inferred=False),
        fan_out=dict(calls=100,marginal_slow_probability=float(p),independent_any_slow=float(independent),perfectly_correlated_any_slow=float(correlated)),
        quorum_cases=quorum,content_edits=3,ids_changed=0,external_api_calls=0,real_database_writes=0,
        language_or_curriculum_acceptance=False,seeded=False,deployed=False,full_track_complete=False)
    (E/'foundation-assumption-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
