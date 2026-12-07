"""Exact sizing arithmetic for review;does not benchmark a database or cloud SKU."""
from pathlib import Path
from fractions import Fraction
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    source=['learn/napkin-math.yaml','learn/vertical-horizontal.yaml','learn/load-balancing.yaml',
            'questions/foundations.yaml','questions/scaling.yaml']
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));hashes={}
    amendments=[]
    for filename in ['foundation-technical-amendments.json','scaling-technical-amendments.json']:
        amendments.extend(json.loads((E/filename).read_text(encoding='utf-8'))['rows'])
    amendment_by_path={row['path']:row for row in amendments}
    for name in source:
        hashes[name]=hashlib.sha256((R/name).read_bytes()).hexdigest()
        if name in amendment_by_path:
            row=amendment_by_path[name]
            assert row['before_sha256']==next(f['sha256'] for f in baseline['source_files'] if f['path']==name)
            assert row['after_sha256']==hashes[name] and row['after_text']==(R/name).read_text(encoding='utf-8')
        else:
            assert hashes[name]==next(f['sha256'] for f in baseline['source_files'] if f['path']==name)
    requests=10_000_000*20;exact_qps=Fraction(requests,86400);rounded_qps=Fraction(requests,100000)
    assert float(exact_qps)>2314 and rounded_qps==2000
    under=1-rounded_qps/exact_qps;assert under==Fraction(17,125)
    text_daily=10_000_000*1000;image_daily=10_000_000*200_000
    assert text_daily==10_000_000_000 and image_daily==2_000_000_000_000
    year_text=text_daily*365;three_copies=year_text*3
    assert three_copies==10_950_000_000_000
    serial=Fraction(9,10);speedup=1/(serial+(1-serial)/4)
    assert speedup==Fraction(40,37) and 1/serial==Fraction(10,9)
    members=3;capacity_each=100;arrival=250
    assert members*capacity_each>arrival and (members-1)*capacity_each<arrival
    result=dict(passed=True,scope='Exact arithmetic and explicitly assumed capacities;not a throughput benchmark',source_sha256=hashes,
        qps=dict(daily_requests=requests,exact_average=float(exact_qps),rounded_average=float(rounded_qps),
                 relative_underestimate=float(under),peak_factor_assumed=5,exact_peak=float(exact_qps*5),rounded_peak=float(rounded_qps*5)),
        storage=dict(units='Decimal KB=1000B,GB=10^9B,TB=10^12B;365 days;no compression,index or metadata',
                     text_bytes_per_day=text_daily,text_bytes_per_year=year_text,text_bytes_three_copies_year=three_copies,image_bytes_per_day=image_daily),
        parallelism=dict(assumed_serial_fraction=float(serial),parallel_resource_factor=4,speedup=float(speedup),infinite_parallel_speedup_limit=float(1/serial)),
        failover_capacity=dict(assumed_per_backend_rps=capacity_each,arrival_rps=arrival,healthy_capacity_rps=300,one_backend_lost_capacity_rps=200,excess_arrival_rps=50),
        source_edits=3,ids_changed=0,external_api_calls=0,real_database_writes=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'scaling-assumption-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
