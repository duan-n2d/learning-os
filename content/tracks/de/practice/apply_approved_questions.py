"""Apply only the two explicitly approved German proposals;never seed."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    target=E/'approved-question-migrations.json';assert not target.exists(),'Already applied'
    proposal=json.loads((E/'pending-question-replacements.json').read_text(encoding='utf-8'))
    assert proposal['status']=='pending-explicit-approval-not-applied' and len(proposal['migrations'])==2
    path=R/'questions/grammar.yaml';before=path.read_text(encoding='utf-8');bank=yaml.safe_load(before)
    starts=[m.start() for m in re.finditer(r'^  - type:',before,re.M)];assert len(starts)==len(bank['questions']);starts.append(len(before))
    after=before
    for row in sorted(proposal['migrations'],key=lambda r:r['index'],reverse=True):
        i=row['index'];assert bank['questions'][i]==row['old'];assert row['old']['type']==row['proposed']['type'] and row['old']['difficulty']==row['proposed']['difficulty']
        rendered=yaml.safe_dump([row['proposed']],allow_unicode=True,sort_keys=False,width=105)
        block=''.join('  '+line+'\n' for line in rendered.rstrip().splitlines())
        after=after[:starts[i]]+block+after[starts[i+1]:]
    parsed=yaml.safe_load(after);expected=json.loads(json.dumps(bank))
    for row in proposal['migrations']:expected['questions'][row['index']]=row['proposed']
    assert parsed==expected and parsed['questions'][10]==bank['questions'][10]
    path.write_text(after,encoding='utf-8')
    approved={**proposal,'status':'approved-applied-no-seed','approval':{'date':'2026-12-03','user_answer':'Cho phép thay cả hai, ghi old→new; không seed'},'before_text':before,'after_text':after,'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'old_id_deleted':False,'shared_old_id_preserved':True,'seeded':False,'deployed':False}
    target.write_text(json.dumps(approved,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'applied_rows':[9,10],'kept_row':11,'shared_old_id':approved['shared_old_id'],'new_ids':[r['new_id'] for r in approved['migrations']],'seeded':False}))
if __name__=='__main__':main()
