"""Deterministic mapping counterexamples, not a deployed distributed database."""
from pathlib import Path
from bisect import bisect_left
from collections import Counter
from math import lcm
import hashlib,json

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'

def owner(point,ring):
    tokens=sorted(ring)
    i=bisect_left(tokens,point)%len(tokens)
    return ring[tokens[i]]

def h(value):
    return int.from_bytes(hashlib.sha256(value.encode()).digest()[:8],'big')

def make_ring(nodes,vnodes):
    ring={}
    for node in nodes:
        for i in range(vnodes):
            token=h(f'{node}:vnode:{i}')
            assert token not in ring
            ring[token]=node
    return ring

def main():
    names=['learn/replication.yaml','learn/sharding.yaml','learn/consistent-hashing.yaml',
           'questions/data.yaml','decks/sd-data-storage.yaml']
    hashes={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in names}
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    original={f['path']:f for f in baseline['source_files']}
    geometry=json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))
    amended={row['path']:row['after_sha256'] for row in geometry['rows']}
    assert all(sha==amended.get(name,original[name]['sha256']) for name,sha in hashes.items())
    modulo=[]
    for n,m in [(3,4),(4,5),(2,4)]:
        samples=list(range(lcm(n,m)))
        moved=sum(x%n!=x%m for x in samples)
        modulo.append(dict(before_nodes=n,after_nodes=m,samples=len(samples),moved=moved,fraction=moved/len(samples)))
    assert modulo[0]['fraction']==0.75 and modulo[1]['fraction']==0.8 and modulo[2]['fraction']==0.5

    old={0:'A',256:'B',512:'C',768:'D'}
    added={**old,128:'E'}
    domain=range(1024)
    changes=[x for x in domain if owner(x,old)!=owner(x,added)]
    assert changes==list(range(1,129))
    assert all(owner(x,old)=='B' and owner(x,added)=='E' for x in changes)
    removed={t:n for t,n in old.items() if n!='C'}
    removed_changes=[x for x in domain if owner(x,old)!=owner(x,removed)]
    assert len(removed_changes)==256
    assert all(owner(x,old)=='C' and owner(x,removed)=='D' for x in removed_changes)
    skewed={100:'A',200:'B',300:'C'}
    skewed_added={**skewed,900:'D'}
    skew_moved=sum(owner(x,skewed)!=owner(x,skewed_added) for x in domain)
    assert skew_moved==600 and skew_moved/1024>0.5

    keys=[h('key:'+str(i)) for i in range(20000)]
    distribution={}
    for vnodes in [1,64]:
        ring=make_ring(['A','B','C','D'],vnodes)
        load=Counter(owner(point,ring) for point in keys)
        distribution[str(vnodes)]=dict(counts=dict(sorted(load.items())),max_to_mean=max(load.values())/5000)
    assert distribution['64']['max_to_mean']<distribution['1']['max_to_mean']
    ring=make_ring(['A','B','C','D'],64)
    hot_owner=owner(h('celebrity'),ring)
    requests=Counter(owner(point,ring) for point in keys)
    requests[hot_owner]+=80000
    assert requests[hot_owner]>=80000

    replica_ring={10:'A',20:'A',30:'A',40:'B',50:'C'}
    naive=[replica_ring[t] for t in sorted(replica_ring)[:3]]
    distinct=[]
    for t in sorted(replica_ring):
        node=replica_ring[t]
        if node not in distinct:distinct.append(node)
        if len(distinct)==3:break
    assert naive==['A','A','A'] and distinct==['A','B','C']

    # An owner map change does not copy values to the new owner.
    stores={n:{} for n in ['A','B','C','D','E']}
    for key in domain:stores[owner(key,old)][key]=f'value-{key}'
    misses_before_copy=[key for key in domain if key not in stores[owner(key,added)]]
    assert misses_before_copy==changes
    for key in changes:stores[owner(key,added)][key]=stores[owner(key,old)][key]
    assert all(stores[owner(key,added)].get(key)==f'value-{key}' for key in domain)

    result=dict(passed=True,scope='Deterministic mathematical mapping and dictionary copy fixtures;not a cluster,live cache or migration protocol',
        source_sha256=hashes,modulo_changes=modulo,
        ring_add=dict(key_space=1024,old_nodes=4,new_nodes=5,moved=128,fraction=0.125,all_moved_to_new_owner=True),
        ring_remove=dict(moved=256,only_removed_owner_keys_moved=True,new_owner='D'),
        skewed_add=dict(key_space=1024,old_nodes=3,new_nodes=4,moved=600,fraction=600/1024),
        vnode_fixed_fixture=distribution,hot_key=dict(requests=80000,owner=hot_owner,weighted_requests=dict(sorted(requests.items()))),
        replica_selection=dict(naive_token_owners=naive,distinct_physical_owners=distinct),
        dictionary_migration=dict(missing_after_routing_change=len(misses_before_copy),missing_after_copy=0,
                                  concurrent_writes_tested=False,production_migration_verified=False),
        expected_added_fraction_under_exchangeable_uniform_tokens='1/(N_before+1);expectation,not per-ring guarantee',
        database_writes=0,project_database_writes=0,external_api_calls=0,source_edits=0,ids_changed=0,
        full_track_complete=False,seeded=False,deployed=False)
    (E/'partition-mapping-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,modulo_changes=modulo,ring_added_fraction=0.125,skewed_added_fraction=600/1024,
                         vnode_fixed_fixture=distribution,replicas_distinct=True,routing_alone_missing_values=128)))

if __name__=='__main__':main()
