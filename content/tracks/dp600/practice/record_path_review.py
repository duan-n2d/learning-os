"""Bind 29 path-guide notes and source/worker evidence without applying a blueprint or content edits."""
from pathlib import Path
import copy,hashlib,json,re
import yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
REPO=R.parents[2]


def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    total=read('technical-lecture-review-ledger.json');hashes=total['source_sha256']
    for path,digest in hashes.items():assert sha(R/path)==digest,path
    initial=read('initial-inventory.json')
    old=yaml.safe_load(next(x['text'] for x in initial['source_files'] if x['path']=='path.yaml'))
    doc=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));assert doc==old
    report=(R/'path-lecture-review.md').read_text(encoding='utf-8')
    notes={}
    for line in report.splitlines():
        match=re.match(r'\| ([a-z0-9-]+) \| (.+) \|$',line)
        if match:notes[match[1]]=match[2]
    rows=[]
    for chapter in doc['chapters']:
        for lesson in chapter['lessons']:
            assert lesson['id'] in notes,lesson['id']
            rows.append(dict(chapter=chapter['id'],id=lesson['id'],source_row=lesson,
                review_note=notes[lesson['id']],changed=False,accepted_complete=False))
    assert len(rows)==len(notes)==len({x['id'] for x in rows})==29
    assert sum(x['source_row'].get('minutes',25) for x in rows)==725
    links=read('path-link-audit.json')
    assert links['path_sha256']==hashes['path.yaml'] and links['lesson_count']==29
    assert links['external_unique']==73 and all(x['status']==200 for x in links['external_rows'])
    assert links['internal_resource_count']==29 and not links['unresolved']
    assert not links['checkpoint_ids'] and not links['learn_resource_links']
    exam=read('path-exam-check.json')
    assert exam['passed'] and exam['real_database_writes']==0 and len(exam['mocks'])==2
    for path,digest in exam['source_sha256'].items():assert hashes[path]==digest
    assert sha(REPO/'worker/exam.ts')==exam['worker_sha256'] and sha(REPO/'worker/util.ts')==exam['util_sha256']
    assert all(m['time_limit_s']==6000 and len(m['ids'])==len(set(m['ids']))==40 for m in exam['mocks'])
    assert all(m['counts']==dict(maintain=11,prepare=19,semantic=10) and m['pass_pct']==70 for m in exam['mocks'])
    assert len(exam['short_tests'])==3 and all(x['selected']==10 and x['time_limit_s'] is None for x in exam['short_tests'])
    assert exam['history_priority_verified'] and exam['invalid_domain_status']==400
    checks=read('path-review-checks.json');assert checks['passed'] and len(checks['commands'])==2
    for row in checks['commands']:assert row['exit_code']==0 and sha(R/row['log'])==row['log_sha256']
    audit=copy.deepcopy(read('remaining-content-id-audit.json'))
    for item in audit['rows']:
        src=yaml.safe_load((R/item['path']).read_text(encoding='utf-8'))
        original=yaml.safe_load(next(x['text'] for x in initial['source_files'] if x['path']==item['path']))
        assert src==original and item['before']==item['after']
    before=[l['id'] for c in old['chapters'] for l in c['lessons']];after=[x['id'] for x in rows]
    assert before==after
    audit.update(path_lesson_ids_before=before,path_lesson_ids_after=after,path_lesson_id_changes=0,path_source_changed=False)
    write(E/'path-review-id-audit.json',audit)
    phase=dict(scope='29 path guides first-pass reviewed,not a blueprint or accepted corrected path',
        rows=rows,reviewed_path_guides=29,path_minutes_declared=725,minimum_minutes_with_two_100_min_mocks=875,
        checkpoint_id_count=0,learn_resource_link_count=0,source_sha256=hashes,source_edits=0,ids_changed=0,
        actual_worker_exam_creation_fixture_verified=True,actual_browser_exam_verified=False,actual_fabric_runtime_verified=False,
        path_report_sha256=sha(R/'path-lecture-review.md'),runtime_helper_sha256={'practice/check_path_exam.mjs':sha(R/'practice/check_path_exam.mjs')},
        validation=checks,full_track_review_complete=False,seeded=False,deployed=False)
    write(E/'path-review-ledger.json',phase)
    total.update(reviewed_path_guides=29,path_guides_first_pass_reviewed=True,path_guides_review_complete=False,
        path_review_receipt='path-review-ledger.json',source_card_question_id_audit='path-review-id-audit.json')
    write(E/'technical-lecture-review-ledger.json',total)
    path=R/'lecture-review-validation.json';status=json.loads(path.read_text(encoding='utf-8'))
    status.update(status='all-source-first-pass-notes-including-path-recorded-fixes-dedup-and-blueprint-pending',
        path_guide_first_pass_review=phase,cumulative_technical_review=total,full_track_review_complete=False)
    write(path,status)
    print(json.dumps(dict(path_guides_reviewed=29,path_minutes=725,minimum_minutes_correcting_mocks=875,
        external_urls_http200=73,checkpoint_ids=0,learn_links=0,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':main()
