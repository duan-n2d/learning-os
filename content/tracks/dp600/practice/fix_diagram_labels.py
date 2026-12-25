"""Move four measured colliding/clipped edge labels into their existing teaching steps."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
TARGETS=[('lakehouse-vs-warehouse','e3'),('dataflow-pipeline-notebook','e2'),
         ('direct-lake-fallback','e5'),('deployment-pipelines-git','e3')]

def main():
    receipt=E/'diagram-geometry-amendments.json';assert not receipt.exists(),'Already applied'
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    original={f['path']:f['sha256'] for f in baseline['source_files']};plans=[]
    for slug,edge_id in TARGETS:
        path=R/'learn'/(slug+'.yaml');before=path.read_text(encoding='utf-8')
        name=path.relative_to(R).as_posix();assert hashlib.sha256(path.read_bytes()).hexdigest()==original[name]
        old=yaml.safe_load(before);expected=copy.deepcopy(old)
        edge=next(e for e in expected['diagram']['edges'] if e['id']==edge_id);label=edge.pop('label')
        index=next(i for i,s in enumerate(expected['steps']) if edge_id in s.get('flow',[]))
        names={n['id']:n['label'] for n in expected['diagram']['nodes']}
        note=(expected['steps'][index].get('note','')+' · '+label+': '+names[edge['from']]+' → '+names[edge['to']]).strip(' ·')
        expected['steps'][index]['note']=note
        lines=before.splitlines(keepends=True);found=0
        for i,line in enumerate(lines):
            if re.search(r'\bid: '+re.escape(edge_id)+r',',line):
                updated=re.sub(r', label: (?:"'+re.escape(label)+'"|'+re.escape(label)+r')(?=\s*\})','',line)
                assert updated!=line;lines[i]=updated;found+=1
        assert found==1
        after=''.join(lines);starts=[m.start() for m in re.finditer(r'^  - title:',after,re.M)]
        start=starts[index];end=starts[index+1] if index+1<len(starts) else after.index('\ncheck:')
        block=after[start:end];line='    note: '+json.dumps(note,ensure_ascii=False)+'\n'
        if re.search(r'^    note:',block,re.M):block=re.sub(r'^    note:.*\n',lambda _:line,block,flags=re.M)
        else:block=block.rstrip('\n')+'\n'+line
        after=after[:start]+block+after[end:]
        assert yaml.safe_load(after)==expected
        plans.append((path,after,dict(path=name,before_text=before,after_text=after,before_sha256=original[name],
                     action=dict(edge=edge_id,label_moved_to_note=label,step=index+1),
                     lesson_ids_changed=0,card_ids_changed=0,question_ids_changed=0)))
    rows=[]
    for path,after,row in plans:
        path.write_text(after,encoding='utf-8');row['after_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();rows.append(row)
    receipt.write_text(json.dumps(dict(scope='Geometry/presentation only;edge directions and step teaching text retained',rows=rows,seeded=False,deployed=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Moved four measured edge labels into relevant existing notes;IDs,edges and teaching bodies retained.')

if __name__=='__main__':main()
