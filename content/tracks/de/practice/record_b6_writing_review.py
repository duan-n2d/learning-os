"""Refresh current review pointers; preserve historical phase evidence."""
from pathlib import Path
import json

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))

def main():
    proof=read('b6-writing-question-additions-check.json');assert proof['passed']
    path=R/'lecture-review-validation.json';d=json.loads(path.read_text(encoding='utf-8'))
    d['status']='all-planned-bank-inventory-targets-met-original-stems-front-and-semantic-acceptance-pending'
    d['inventory']['questions']=330
    for key,name in [('bank_chain','bank-chain-check.json'),('protected_id_audit','protected-id-check.json'),
                     ('question_migration_check','question-migration-check.json'),('bank_stage_mapping','bank-stage-map-check.json'),
                     ('current_stage_coverage','stage-coverage-map.json'),('current_render','current-render-check.json')]:
        d[key]=read(name)
    d['b6_writing_question_additions']=proof
    d['latest_npm']=dict(scope='B6 writing appended;330 current questions;320 prior rows and IDs unchanged',
                         node='v24.23.0',validate=0,validate_log='b6-writing-validate.log',
                         content_check=0,content_check_log='b6-writing-content-check.log',seeded=False,deployed=False)
    d['stage_map_status']='All330 questions mapped;planned additions0;ten original held rows;reserve10;no automatic stage filter'
    d['next_work']=[
        'Await approval for ten original stems and Grad front;three original semantic groups remain unresolved.',
        'Planned bank additions0;reserve10 only if pending original questions remain unresolved,not authored or counted yet.',
        'Stage selection in app remains a separate code proposal;fixed checkpoint worksheets are not filtered live domains.',
        'Continue remaining specialist tracks;do not claim all-track completion from inventory counts.']
    progress=d['question_bank_review_progress']
    progress.update(manual_rows_reviewed=330,new_rows=205,unique_ids=330,difficulty=[89,173,68],
                    not_held_hard=67,reading_contexts=32,essay_tasks=20,
                    review_scope='Original125 reviewed with held proposals;205 additions reviewed in separate batch reports;not accepted duplicate-free')
    review=d['bank_review']
    review.update(manual_rows_reviewed=330,new_questions_reviewed=205,current_unique_ids=330,
                  reading_contexts=32,new_reading_contexts=19,worker_grading_calls=660,render_presentations=990,
                  essay_rubric_delegations=20,
                  manual_semantic_review_phase='Original125 and205 append rows reviewed;ten original stems/three semantic groups still held')
    review['reading_contexts_by_append_batch']['b6-reading']={g:2 for g in 'OPQRS'}
    review['limits']=[
        'Mechanical checks do not independently establish linguistic correctness or empirical difficulty.',
        'Ten original stem proposals,Grad front and three original semantic groups remain unresolved;inventory targets are met.',
        'Cumulative990 UI presentations reuse unchanged-source evidence with unchanged app baseline b74da4c;not one continuous run.',
        'Twenty essays used rubric-delivery stubs;no real model grading-quality test or learner proficiency assessment.']
    d['full_track_review_complete']=False;d['seeded']=False;d['deployed']=False
    path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Updated current330-row report pointers;acceptance remains false.')

if __name__=='__main__':main()
