"""Verify every current System Design diagram and the narrow amendment/identity ledger."""
from pathlib import Path
import copy,hashlib,importlib.util,json,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
spec=importlib.util.spec_from_file_location('system_design_census',R.parent/'dp600/practice/census.py')
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    current=engine.census('sysdesign');baseline=read('initial-inventory.json')
    initial=read('initial-all-diagrams/render-results.json');final=read('final-all-diagrams/render-results.json')
    log=read('diagram-geometry-amendments.json')
    assert not initial['passed'] and final['passed'] and final['all_dark_steps']
    assert not final['page_errors'] and final['geometry_issue_count']==0
    hashes={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'learn').glob('*.yaml')}
    assert len(hashes)==30 and final['source_sha256']==hashes and final['lessons']==30
    wanted={(l['id'],m,i+1) for l in current['learn'] for m in ['desktop','mobile','dark'] for i in range(l['steps'])}
    assert len(final['states'])==699 and {(s['lesson'],s['viewport'],s['step']) for s in final['states']}==wanted
    assert all(not s['issues'] and not s['pageOverflow'] and s['state_matches_source'] for s in final['states'])
    assert len(final['animations'])==30 and {a['lesson'] for a in final['animations']}==set(hashes)
    assert all(a['moving_dot'] for a in final['animations'])
    assert all(c['method']=='GET' or c['method']=='PUT' and c['path'].endswith('/progress') for c in final['api_calls'])
    before={f['path']:f for f in baseline['source_files']};now={f['path']:f for f in current['source_files']}
    changed={p for p in before if before[p]['sha256']!=now[p]['sha256']}
    assert changed=={row['path'] for row in log['rows']} and len(changed)==7
    actions=[]
    for row in log['rows']:
        name=row['path'];assert before[name]['sha256']==row['before_sha256'] and now[name]['sha256']==row['after_sha256']
        assert before[name]['text']==row['before_text'] and now[name]['text']==row['after_text']
        expected=copy.deepcopy(yaml.safe_load(row['before_text']));actual=yaml.safe_load(row['after_text'])
        names={n['id']:n['label'] for n in expected['diagram']['nodes']}
        for action in row['actions']:
            edge=next(e for e in expected['diagram']['edges'] if e['id']==action['edge'])
            assert edge.pop('label')==action['label_moved_to_note']
            step=expected['steps'][action['step']-1];assert action['edge'] in step.get('flow',[])
            step['note']=(step.get('note','')+' · '+action['label_moved_to_note']+': '+names[edge['from']]+' → '+names[edge['to']]).strip(' ·')
            actions.append(action)
        assert actual==expected
    assert len(actions)==8 and baseline['cards']==current['cards'] and baseline['questions']==current['questions']
    assert current['totals']['library']==0 and current['totals']['path_lessons']==0
    assert len(current['duplicate_front_groups'])==4
    duplicate=read('duplicate-card-review.json');assumptions=read('foundation-assumption-check.json')
    assert duplicate['pairs_reviewed']==4 and duplicate['cards_changed']==0 and not duplicate['archive_approval_received']
    assert assumptions['passed'] and assumptions['content_edits']==0
    assert all(hashlib.sha256((R/name).read_bytes()).hexdigest()==sha for name,sha in assumptions['source_sha256'].items())
    result=dict(passed=True,scope='All existing System Design diagrams;presentation-only amendments;four duplicate pairs and two foundation lessons reviewed but unapplied',
                learn=30,steps=233,diagram_states=699,motion_checks=30,geometry_issues=0,page_errors=0,
                initial_geometry_issue_observations=initial['geometry_issue_count'],distinct_labels_reflowed=8,changed_source_files=sorted(changed),
                cards_compared=211,questions_compared=106,card_ids_changed=0,question_ids_changed=0,lesson_ids_changed=0,
                library=0,library_render_not_applicable=True,path_lessons=0,duplicate_front_groups_remaining=4,
                duplicate_archive_applied=False,foundation_technical_corrections_applied=False,source_hashes_current=True,
                real_database_writes=0,api_source='Current YAML fixtures intercepted in browser;actual React/CSS/SVG',
                full_track_complete=False,seeded=False,deployed=False)
    (E/'current-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
