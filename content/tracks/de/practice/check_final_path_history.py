"""Verify the exact final path change chain rather than treating old reports as current."""
from pathlib import Path
import hashlib,json,yaml
from stage_path_state import prior_stage_path
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def verify_later_path(verbs_after):
    f=json.loads((E/'final-library-review.json').read_text(encoding='utf-8'))
    p=json.loads((E/'final-path-prerequisites.json').read_text(encoding='utf-8'))
    assert yaml.safe_load(f['path_before'])==verbs_after
    intermediate=yaml.safe_load(f['path_after']);assert intermediate==p['before']
    current,path_sha=prior_stage_path()
    assert current==p['after'] and path_sha==p['after_sha256']
    before={l['id']:l for c in verbs_after['chapters'] for l in c['lessons']}
    middle={l['id']:l for c in intermediate['chapters'] for l in c['lessons']}
    after={l['id']:l for c in current['chapters'] for l in c['lessons']}
    assert list(before)==list(middle)==list(after) and len(after)==29
    for x,y in zip(verbs_after['chapters'],current['chapters']):assert {k:v for k,v in x.items() if k!='lessons'}=={k:v for k,v in y.items() if k!='lessons'}
    for id,x in before.items():
        m=middle[id];y=after[id]
        assert {k:v for k,v in x.items() if k!='resources'}=={k:v for k,v in m.items() if k!='resources'}
        assert all(r in m.get('resources',[]) for r in x.get('resources',[]))
        assert {k:v for k,v in m.items() if k not in ['resources','guide']}=={k:v for k,v in y.items() if k not in ['resources','guide']}
        assert (m['guide']!=y['guide'])==(id in p['changed_guides'])
        expected=list(m.get('resources',[]))
        if id in p['new_resource_lessons']:expected.append({'title':'Viết A2 theo người nhận — SMS và email','url':'/library/de/a2-writing-and-messages'})
        assert y.get('resources',[])==expected
        urls={r['url'] for r in m.get('resources',[])}
        for row in f['rows']:
            if '/library/de/'+row['slug'] in urls:assert '/library/de/'+row['continuation'] in urls
    assert sum(l['minutes'] for l in after.values())==725
    return current,set(p['changed_guides'])
