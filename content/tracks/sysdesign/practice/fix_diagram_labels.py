"""Repair eight measured label collisions/clips while preserving all teaching bodies/IDs."""
from pathlib import Path
import copy,hashlib,json,re,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
TARGETS={'consistent-hashing':['e2','e3'],'transactions-isolation':['e4'],'redundancy-failover':['e5'],
         'rate-limiting':['e3'],'authentication-authorization':['e_role'],'design-news-feed':['e_q'],'design-chat':['e_bus']}

def main():
    receipt=E/'diagram-geometry-amendments.json';assert not receipt.exists(),'Already applied'
    report=json.loads((E/'initial-all-diagrams/render-results.json').read_text(encoding='utf-8'))
    assert not report['passed'] and report['lessons']==30 and len(report['states'])==699 and len(report['animations'])==30
    observed={(s['lesson'],i.get('tag',i.get('label'))) for s in report['states'] for i in s['issues']}
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    initial={f['path']:f['sha256'] for f in baseline['source_files']};plans=[];handled=set()
    for slug,edge_ids in TARGETS.items():
        path=R/'learn'/(slug+'.yaml');name=path.relative_to(R).as_posix();before=path.read_text(encoding='utf-8')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==initial[name]
        old=yaml.safe_load(before);expected=copy.deepcopy(old);after=before;actions=[]
        names={n['id']:n['label'] for n in expected['diagram']['nodes']}
        for edge_id in edge_ids:
            edge=next(e for e in expected['diagram']['edges'] if e['id']==edge_id);label=edge.pop('label')
            assert (slug,label) in observed;handled.add((slug,label))
            index=next(i for i,s in enumerate(expected['steps']) if edge_id in s.get('flow',[]))
            note=(expected['steps'][index].get('note','')+' · '+label+': '+names[edge['from']]+' → '+names[edge['to']]).strip(' ·')
            expected['steps'][index]['note']=note
            lines=after.splitlines(keepends=True);found=0
            for i,line in enumerate(lines):
                if re.search(r'\bid: '+re.escape(edge_id)+r',',line):
                    replacement=re.sub(r', label: (?:"'+re.escape(label)+'"|'+re.escape(label)+r')(?=\s*\})','',line)
                    assert replacement!=line;lines[i]=replacement;found+=1
            assert found==1
            after=''.join(lines);starts=[m.start() for m in re.finditer(r'^  - title:',after,re.M)]
            start=starts[index];end=starts[index+1] if index+1<len(starts) else after.index('\ncheck:')
            block=after[start:end];line='    note: '+json.dumps(note,ensure_ascii=False)+'\n'
            if re.search(r'^    note:',block,re.M):block=re.sub(r'^    note:.*\n',lambda _:line,block,flags=re.M)
            else:block=block.rstrip('\n')+'\n'+line
            after=after[:start]+block+after[end:]
            actions.append(dict(edge=edge_id,label_moved_to_note=label,step=index+1))
        assert yaml.safe_load(after)==expected
        plans.append((path,after,dict(path=name,before_text=before,after_text=after,before_sha256=initial[name],actions=actions,
                                     card_ids_changed=0,question_ids_changed=0,lesson_ids_changed=0)))
    assert handled==observed and len(handled)==8 and len(plans)==7
    rows=[]
    for path,after,row in plans:
        path.write_text(after,encoding='utf-8');row['after_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();rows.append(row)
    receipt.write_text(json.dumps(dict(scope='Presentation only;eight measured labels moved to relevant existing notes;all node/edge identities and teaching bodies retained',
                                      rows=rows,seeded=False,deployed=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Reflowed eight measured labels across seven lessons;all IDs and teaching bodies retained.')

if __name__=='__main__':main()
