"""Version a completed proposal batch, retaining all earlier catalogs and receipts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import yaml
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('batch');parser.add_argument('previous_catalog');parser.add_argument('new_catalog')
    args=parser.parse_args()
    assert all(re.fullmatch(r'[0-9]{2}',s) for s in [args.batch,args.previous_catalog,args.new_catalog])
    phase='question-cross-bank-drafts-'+args.batch;OUT=ROOT/'practice/runtime-evidence'/phase
    target=ROOT/('question-cross-bank-draft-progress-'+args.new_catalog+'.json')
    assert not (OUT/'review.json').exists() and not target.exists(),'Keep previous review/catalog before rerun'
    native=read(OUT/'native.json');grading=read(OUT/'draft-worker-grading.json');render=read(OUT/'draft-render.json')
    before=read(OUT/'before.json');commands=read(OUT/'commands.json');doc=read(ROOT/(phase+'.json'))
    count=len(doc['drafts']);assert count==native['drafts_checked']==len(native['mappings'])
    assert native['passed'] and grading['passed'] and render['passed']
    assert grading['checks']==10*count and len(render['cases'])==6*count and not render['page_errors']
    assert all(value==0 for value in commands.values())
    source=verify()['current_source_sha256'];assert source==native['source_sha256']==before['source_sha256']
    assert sha(ROOT/(phase+'.json'))==native['draft_sha256']==grading['draft_sha256']==render['draft_sha256']
    assert sha(OUT/'native.json')==before['native_sha256']
    assert sha(ROOT/'practice'/('check_cross_bank_drafts_'+args.batch+'.py'))==native['helper_sha256']
    for name,digest in before['repo_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
    for name,digest in render['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
    for name,digest in render['screenshots_sha256'].items():assert sha(OUT/name)==digest
    for name,digest in native['previous_draft_sha256'].items():assert sha(ROOT/name)==digest
    if native.get('actual_MCP_stdio_pagination_tested'):
        assert read(OUT/'process-cleanup.json')==dict(mcp_fixture_processes_remaining=0)
        assert sha(ROOT/'practice'/('mcp_pagination_fixture_'+args.batch+'.py'))==native['mcp_server_fixture_sha256']
        mcp=next(row for row in native['oracles'] if row['kind']=='mcp_opaque_cursor_empty_page')
        assert sha(OUT/'mcp-cursors.jsonl')==mcp['result']['server_observation_sha256']
    path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8-sig'))
    lessons={lesson['id'] for chapter in path['chapters'] for lesson in chapter['lessons']}
    for d in doc['drafts']:
        assert d['proposed_earliest_checkpoint'] in lessons,d['proposed_earliest_checkpoint']
        assert all((ROOT/name).is_file() for name in d['prerequisite_targets'])

    previous=ROOT/('question-cross-bank-draft-progress-'+args.previous_catalog+'.json')
    catalog=read(previous);catalog['previous_catalog']=previous.name;catalog['previous_catalog_sha256']=sha(previous)
    mapped={(m['bank'],m['number']):m for m in native['mappings']}
    for row in catalog['targets']:
        key=(row['bank'],row['number'])
        if key not in mapped:continue
        assert not row['full_draft_written'] and row['old_id']==mapped[key]['old_id']
        row.update(full_draft_written=True,proposed_new_id=mapped[key]['proposed_new_id'],draft_file=phase+'.json',
                   prerequisite_teaching_complete=False,native_oracle_passed=True,worker_grading_function_checked=True,
                   proposal_presentations=6,render_fixture_only=True,approval_received=False,applied=False)
    written=sum(row['full_draft_written'] for row in catalog['targets'])
    taught=sum(row.get('prerequisite_teaching_complete',False) for row in catalog['targets'])
    remaining=len(catalog['targets'])-written;total=29+written
    assert total==native['previous_proposed_IDs_compared']+count
    catalog.update(scope=f'{written} of 42 additional targets drafted; {taught} taught; {remaining} remain unwritten; no live changes',
                   additional_full_drafts=written,remaining_targets_without_full_draft=remaining,total_full_draft_proposals=total,
                   additional_draft_prerequisites_taught=taught,additional_drafts_missing_prerequisites=written-taught)
    write(target,catalog)
    drafts=[]
    for name in list(native['previous_draft_sha256'])+[phase+'.json']:drafts.extend(read(ROOT/name)['drafts'])
    assert len(drafts)==total
    replacements={(d['bank'],d['number']):d['question'] for d in drafts};assert len(replacements)==total
    live=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')['questions']
    actual={};projected={}
    for row in live:
        actual.setdefault(row['bank'],Counter()).update([row['question']['difficulty']])
        projected.setdefault(row['bank'],Counter()).update([replacements.get((row['bank'],row['number']),row['question'])['difficulty']])
    projection={bank:dict(current=[actual[bank][i] for i in [1,2,3]],proposed=[projected[bank][i] for i in [1,2,3]]) for bank in actual}
    write(OUT/'difficulty-projection.json',dict(proposal_count=total,domains=projection,applied=False))
    report=ROOT/(phase+'.md');text=report.read_text(encoding='utf-8')
    assert all(m['old_id'] in text and m['proposed_new_id'] in text for m in native['mappings'])
    helpers=[Path(__file__).name,'prepare_draft_ui.py','check_cross_bank_drafts_'+args.batch+'.py',
             'check_draft_batch_grading.mjs','render_draft_batch.py','check_cross_bank_draft_ids_v2.mjs']
    if native.get('actual_MCP_stdio_pagination_tested'):helpers.append('mcp_pagination_fixture_'+args.batch+'.py')
    review=dict(passed=True,kind='additional-unapplied-proposals',drafts=count,native_oracles=count,boundary_cases=len(native['boundary_cases']),
                worker_function_checks=grading['checks'],proposal_presentations=len(render['cases']),mobile_screenshots_visually_reviewed=count,
                floating_chat_occlusion_observed=True,full_hit_target_review_passed=False,
                teaching_source_changes=0,live_question_ID_changes=0,live_questions_compared=350,total_proposed_IDs=total,
                additional_targets_drafted=written,remaining_additional_targets=remaining,
                remaining_kinds=dict(Counter(row['kind'] for row in catalog['targets'] if not row['full_draft_written'])),
                prerequisite_teaching_complete=False,source_sha256=source,report_sha256=sha(report),catalog_sha256=sha(target),catalog=target.name,
                evidence_sha256={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()},
                helpers_sha256={name:sha(ROOT/'practice'/name) for name in helpers},
                all_pair_semantic_review_complete=False,fully_duplicate_free=False,full_track_review_complete=False,
                production_or_app_database_writes=0,approval_received=False,applied=False,seeded=False,deployed=False)
    write(OUT/'review.json',review)
    validation=read(ROOT/'lecture-review-validation.json')
    validation['question_cross_bank_draft_batch_'+args.batch]={**{k:v for k,v in review.items() if k not in ['source_sha256','evidence_sha256','helpers_sha256','report_sha256','catalog_sha256']},
                                                           'report':report.name,'evidence':'practice/runtime-evidence/'+phase+'/review.json'}
    validation['current_additional_proposal_catalog']=dict(catalog=target.name,additional_full_drafts=written,prerequisites_taught=taught,remaining_targets_without_full_draft=remaining,total_proposals=total,applied=False)
    write(ROOT/'lecture-review-validation.json',validation)
    print(json.dumps(dict(passed=True,batch=args.batch,total_proposals=total,additional_written=written,remaining=remaining,source_changes=0,live_ID_changes=0)))


if __name__=='__main__':main()
