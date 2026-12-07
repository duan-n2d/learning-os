"""Reconstruct the bank from the original snapshot,approved stems and logged nonstem edits."""
from pathlib import Path
import copy,hashlib,json,yaml
from bank_batches import applied_batches
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def verified_bank():
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];approved=json.loads((E/'approved-question-migrations.json').read_text(encoding='utf-8'))
    assert approved['status']=='approved-applied-no-seed' and approved['approval']['user_answer']=='Cho phép thay cả hai, ghi old→new; không seed'
    expected={n:yaml.safe_load(t) for n,t in snapshot.items() if n.startswith('questions/')};assert len(expected)==4
    for row in approved['migrations']:
        qs=expected[row['file']]['questions'];assert qs[row['index']]==row['old'];qs[row['index']]=copy.deepcopy(row['proposed'])
    log=json.loads((E/'bank-stable-field-review.json').read_text(encoding='utf-8'));assert log['status']=='applied-nonstem-fields-only' and len(log['rows'])==40 and len(log['files'])==4
    assert log['stems_changed']==log['ids_changed']==log['difficulty_changed']==log['type_changed']==0
    for f in log['files']:
        assert yaml.safe_load(f['before_text'])==expected[f['path']]
        if f['domain']=='grammar':assert f['before_sha256']==approved['source_sha256']
        else:assert f['before_text']==snapshot[f['path']]
    seen=set()
    for row in log['rows']:
        domain=row['domain'];key=(domain,row['index']);assert key not in seen;seen.add(key)
        qs=expected['questions/'+domain+'.yaml']['questions'];old=qs[row['index']];new=row['after'];assert old==row['before']
        assert row['changed_fields']==[k for k in new if new[k]!=old.get(k)]
        assert set(row['changed_fields'])<=({'answer','explanation'} if domain=='writing' else {'options','explanation'})
        for k in ['stem','type','difficulty']:assert new[k]==old[k]
        if domain!='writing':assert new['answer']==old['answer']
        qs[row['index']]=copy.deepcopy(new)
    for f in log['files']:assert yaml.safe_load(f['after_text'])==expected[f['path']]
    difficulty_file=E/'bank-difficulty-review.json'
    if difficulty_file.exists():
        difficulty=json.loads(difficulty_file.read_text(encoding='utf-8'))
        assert difficulty['status']=='applied-difficulty-only' and difficulty['labels_changed']==4 and len(difficulty['rows'])==125
        assert difficulty['stems_changed']==difficulty['ids_changed']==difficulty['types_changed']==difficulty['answers_changed']==0
        assert hashlib.sha256((E/'bank-manual-review.json').read_bytes()).hexdigest()==difficulty['manual_review_sha256']
        previous={f['path']:f for f in log['files']};seen=set();edits={('grammar',19):(3,2),('grammar',27):(3,2),('vocabulary',22):(3,1),('vocabulary',24):(3,2)}
        for f in difficulty['files']:
            assert f['before_text']==previous[f['path']]['after_text'] and f['before_sha256']==previous[f['path']]['after_sha256']
            assert yaml.safe_load(f['before_text'])==expected[f['path']]
        for row in difficulty['rows']:
            key=(row['domain'],row['index']);assert key not in seen;seen.add(key)
            qs=expected['questions/'+row['domain']+'.yaml']['questions'];old=qs[row['index']];new=row['after'];assert old==row['before']
            assert set(new)==set(old) and {k:v for k,v in old.items() if k!='difficulty'}=={k:v for k,v in new.items() if k!='difficulty'}
            if key in edits:assert (old['difficulty'],new['difficulty'])==edits[key] and row['decision']=='change'
            else:assert old==new and row['decision'] in ['keep','held-pending-stem']
            qs[row['index']]=copy.deepcopy(new)
        assert len(seen)==125 and len(difficulty['files'])==4
        latest=difficulty['files']
    else:latest=log['files']
    for spec in applied_batches():
        batch,before_count,added_count,after_count,stage=spec['slug'],spec['before'],spec['added'],spec['after'],spec['stage']
        additions_file=E/(batch+'-question-additions.json')
        if not additions_file.exists():continue
        additions=json.loads(additions_file.read_text(encoding='utf-8'));assert additions['status']=='applied-append-only-no-seed'
        assert additions['questions_before']==before_count and additions['questions_added']==added_count and len(additions['rows'])==added_count
        assert additions['original_rows_changed']==additions['original_ids_changed']==0
        previous={f['path']:f for f in latest};assert len(additions['files'])==4
        for f in additions['files']:
            assert f['before_text']==previous[f['path']]['after_text'] and f['before_sha256']==previous[f['path']]['after_sha256']
            assert yaml.safe_load(f['before_text'])==expected[f['path']]
        oldids={'s_'+hashlib.sha1(('de\0'+d['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16] for d in expected.values() for q in d['questions']}
        assert len(oldids)==before_count;added=set()
        for row in additions['rows']:
            domain=row['domain'];qs=expected['questions/'+domain+'.yaml']['questions']
            assert domain in spec['domains'] and row['index']==len(qs) and row['row']==len(qs)+1
            q=row['question'];sid='s_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
            assert sid==row['id'] and sid not in added|oldids;added.add(sid)
            if q['type']=='single':
                assert set(q)=={'type','difficulty','stem','options','answer','explanation'}
                assert len(q['options'])==len(set(q['options']))==4 and 0<=q['answer']<4
            else:
                assert q['type']=='essay' and domain=='writing'
                assert set(q)=={'type','difficulty','stem','answer','explanation'}
                assert isinstance(q['answer'],str) and q['answer'].strip()
                assert isinstance(row['practice_response'],str) and row['practice_response'].strip()
                assert row['word_min']<=len(row['practice_response'].split())<=row['word_max']
                assert len(row['required_points'])>=3 and all(point['points']>0 and point['label'] for point in row['required_points'])
                assert sum(point['points'] for point in row['required_points'])==3
            assert row['primary_stage']==stage and row['target'] and row['source'] and row['novelty']
            qs.append(copy.deepcopy(q))
        assert added==set(additions['new_ids']) and sum(len(d['questions']) for d in expected.values())==after_count
        latest=additions['files']
    for f in latest:
        p=R/f['path'];assert p.read_text(encoding='utf-8')==f['after_text'] and hashlib.sha256(p.read_bytes()).hexdigest()==f['after_sha256']
        assert yaml.safe_load(f['after_text'])==expected[f['path']]
    return expected,log


def bank_at_question_batch(batch):
    verified_bank()  # Validate the actual current file and full receipt chain first.
    log=json.loads((E/(batch+'-question-additions.json')).read_text(encoding='utf-8'))
    return {f['path']:yaml.safe_load(f['after_text']) for f in log['files']},{f['domain'] if 'domain' in f else yaml.safe_load(f['after_text'])['domain']:f['after_sha256'] for f in log['files']}
