"""Apply measured layout fixes only;retain teaching facts, identities and the initial baselines."""
from pathlib import Path
import ast,copy,hashlib,json,yaml

TRACKS=Path(__file__).resolve().parents[2]
OLD_CALL='notebookutils.notebook.run("Clean_Silver", 600, {"load_date": "2026-11-29"})'
NEW_CALL='notebookutils.notebook.run(\n    "Clean_Silver", 600, {"load_date": "2026-11-29"}\n)'

def main():
    plans=[]
    for tid,name in [('kafka','learn/kafka-event-flow.yaml'),('dp600','library/pyspark-essentials.md')]:
        root=TRACKS/tid;e=root/'practice/runtime-evidence';receipt=e/'presentation-amendment.json'
        assert not receipt.exists(),'Already applied:'+tid
        path=root/name;before=path.read_text(encoding='utf-8')
        initial=json.loads((e/'initial-inventory.json').read_text(encoding='utf-8'))
        original=next(f for f in initial['source_files'] if f['path']==name)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==original['sha256']
        if tid=='kafka':
            after=before.replace('kind: service, x: 80, y: 30','kind: service, x: 76, y: 30')
            after=after.replace('    - { id: e3, from: topic, to: p1, label: "other keys" }','    - { id: e3, from: topic, to: p1 }')
            sentence='      Topic là tên logic; dữ liệu thực tế nằm trong các partition. Mỗi partition có log và offset riêng, nên hai partition không có thứ tự chung.\n'
            assert after.count(sentence)==1
            after=after.replace(sentence,sentence+'    note: "other keys: nhánh tới Partition 1 biểu diễn các key khác."\n')
            old=yaml.safe_load(before);expected=copy.deepcopy(old)
            next(n for n in expected['diagram']['nodes'] if n['id']=='consumer')['x']=76
            next(edge for edge in expected['diagram']['edges'] if edge['id']=='e3').pop('label')
            expected['steps'][1]['note']='other keys: nhánh tới Partition 1 biểu diễn các key khác.'
            assert yaml.safe_load(after)==expected
            changes=['diagram.nodes[consumer].x:80->76','diagram.edges[e3].label moved to steps[1].note']
        else:
            old='- `'+OLD_CALL+'` chạy notebook khác; `runMultiple` chạy song song.'
            assert before.count(old)==1
            new='- `notebookutils.notebook.run` chạy notebook khác; `runMultiple` chạy song song:\n\n  ```python\n'+''.join('  '+line+'\n' for line in NEW_CALL.splitlines())+'  ```'
            after=before.replace(old,new)
            assert ast.dump(ast.parse(OLD_CALL))==ast.dump(ast.parse(NEW_CALL))
            assert before.split('---',2)[1]==after.split('---',2)[1]
            changes=['long inline notebookutils call moved to a multiline fenced Python block;AST identical']
        assert before!=after
        plans.append((path,after,receipt,dict(path=name,before_text=before,after_text=after,
            before_sha256=original['sha256'],changed_fields=changes,scope='Presentation only;not a blueprint or technical-content rewrite',
            card_ids_changed=0,question_ids_changed=0,lesson_ids_changed=0,seeded=False,deployed=False)))
    for path,after,receipt,log in plans:
        path.write_text(after,encoding='utf-8');log['after_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Applied two measured presentation fixes;all IDs and PySpark expression semantics retained.')

if __name__=='__main__':main()
