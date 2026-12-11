"""Execute seven unapplied SQL draft oracles on real private SQLite fixtures."""
from contextlib import closing, ExitStack
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import sys

import yaml
from check_teaching_review_chain import verify

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/question-cross-bank-drafts-02'


def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def rows(db,query,args=()):return [list(row) for row in db.execute(query,args).fetchall()]


def literal_prefix(value):
    return value.replace('!','!!').replace('%','!%').replace('_','!_')+'%'


def wal_fixture(oracle,mode='first-read-after-B'):
    # The implicit recursive cleanup target is verified inside this workspace.
    temporary=tempfile.TemporaryDirectory(prefix='wal-',dir=str(OUT.resolve()))
    folder=Path(temporary.name).resolve()
    assert folder.is_relative_to(OUT.resolve()) and folder!=OUT.resolve()
    try:
        path=folder/'exercise.sqlite'
        with ExitStack() as stack:
            writer=stack.enter_context(closing(sqlite3.connect(path,isolation_level=None,timeout=2)))
            assert rows(writer,'PRAGMA journal_mode=WAL')==[['wal']]
            writer.executescript('CREATE TABLE tickets(id TEXT PRIMARY KEY NOT NULL);')
            writer.execute('INSERT INTO tickets VALUES(?)',(oracle['initial_id'],))
            reader=stack.enter_context(closing(sqlite3.connect(path,isolation_level=None,timeout=2)))
            assert rows(reader,'PRAGMA read_uncommitted')==[[0]]
            assert rows(writer,'PRAGMA read_uncommitted')==[[0]]
            if mode!='autocommit':reader.execute('BEGIN DEFERRED')
            if mode=='first-read-before-B' or mode=='autocommit':
                count=rows(reader,'SELECT COUNT(*) FROM tickets')[0][0]
            writer.execute('INSERT INTO tickets VALUES(?)',(oracle['committed_before_first_read'],))
            if mode=='first-read-after-B':count=rows(reader,'SELECT COUNT(*) FROM tickets')[0][0]
            writer.execute('INSERT INTO tickets VALUES(?)',(oracle['committed_after_first_read'],))
            during=[row[0] for row in rows(reader,'SELECT id FROM tickets ORDER BY id')]
            if mode!='autocommit':reader.execute('COMMIT')
            after=[row[0] for row in rows(reader,'SELECT id FROM tickets ORDER BY id')]
            result=dict(mode=mode,count=count,during=during,after=after,journal_mode='wal',read_uncommitted=False,
                        writer_commits_completed=True,interleaved_two_connections_one_process=True)
        return result
    finally:
        # Connections have exited above, before TemporaryDirectory removes its verified target.
        temporary.cleanup()


def main():
    OUT.mkdir(exist_ok=True)
    assert not (OUT/'native.json').exists(), 'Preserve the existing receipt before rerun'
    chain=verify();source=chain['current_source_sha256']
    doc=read(ROOT/'question-cross-bank-drafts-02.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    originals={(q['bank'],q['number']):q for q in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,document in banks.items():
        for number,question in enumerate(document['questions'],1):assert question==originals[bank,number]['question']
    live={q['id'] for q in ledger['questions']};assert len(live)==350
    previous_files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+['question-cross-bank-drafts-01.json']
    previous_sha={name:sha(ROOT/name) for name in previous_files}
    previous_proposed=set();previous_targets=set()
    for name in previous_files:
        for d in read(ROOT/name)['drafts']:
            domain=banks[d['bank']]['domain'];previous_proposed.add(qid(domain,d['question']['stem']))
            previous_targets.add(qid(domain,banks[d['bank']]['questions'][d['number']-1]['stem']))
    assert len(previous_proposed)==len(previous_targets)==35
    pending=read(ROOT/'question-cross-bank-draft-progress-02.json')
    allowed={(x['bank'],x['number']):x for x in pending['targets'] if not x['full_draft_written']}
    mappings,observations,boundaries=[],[],[];new_ids=set()

    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))

    for d in doc['drafts']:
        key=d['bank'],d['number'];assert key in allowed and d['bank']=='text-to-sql'
        question=d['question'];old=originals[key]['id'];new=qid(banks[d['bank']]['domain'],question['stem'])
        assert old==allowed[key]['old_id'] and old not in previous_targets
        assert new not in live|previous_proposed|new_ids;new_ids.add(new)
        assert question['type']=='single' and len(question['options'])==len(set(question['options']))==4
        assert question['difficulty'] in [1,2,3] and 0<=question['answer']<4
        oracle=d['oracle'];kind=oracle['kind'];result={}
        if kind=='wal_first_read_snapshot':
            result=wal_fixture(oracle)
            assert result['count']==oracle['expected_count']==2
            assert result['during']==oracle['expected_during']==['A','B']
            assert result['after']==oracle['expected_after']==['A','B','C']
            earlier=wal_fixture(oracle,'first-read-before-B')
            boundary('snapshot_first_read_before_B',earlier['count']==1 and earlier['during']==['A'])
            automatic=wal_fixture(oracle,'autocommit')
            boundary('separate_implicit_transactions_can_disagree',automatic['count']==1 and automatic['during']==['A','B','C'])
            boundary('new_transaction_sees_new_commits',earlier['after']==automatic['after']==['A','B','C'])
            boundary('WAL_writer_commits_while_reader_open',result['writer_commits_completed'])
            assert question['answer']==3
            result.update(boundary_schedules=[earlier,automatic],temporary_files_cleaned=True)
        else:
            with closing(sqlite3.connect(':memory:')) as db:
                db.executescript(oracle['setup'])
                if 'queries' in oracle:
                    actual=[rows(db,query) for query in oracle['queries']]
                    assert actual==oracle['expected'],(kind,actual,oracle['expected'])
                    result=dict(queries=oracle['queries'],actual=actual)
                if kind=='integer_division_cast':
                    expressions=[query.removeprefix('SELECT ').removesuffix(' FROM work') for query in oracle['queries']]
                    types=rows(db,'SELECT '+','.join('typeof('+x+')' for x in expressions)+' FROM work')[0]
                    assert types==oracle['expected_sql_types']==['integer','real','real']
                    result['sql_types']=types
                    db.execute('UPDATE work SET done=-2')
                    boundary('negative_integer_division_truncates_toward_zero',[rows(db,q) for q in oracle['queries']]==[[[0]],[[0.0]],[[-0.4]]])
                    db.execute('UPDATE work SET total=0')
                    boundary('SQLite_division_by_zero_null',[rows(db,q) for q in oracle['queries']]==[[[None]],[[None]],[[None]]])
                    db.execute('DELETE FROM work')
                    boundary('empty_sum_remains_null',[rows(db,q) for q in oracle['queries']]==[[[None]],[[None]],[[None]]])
                    assert question['answer']==1
                elif kind=='where_having_grain':
                    try:rows(db,'SELECT customer_id,SUM(amount) FROM orders WHERE SUM(amount)>10 GROUP BY customer_id')
                    except sqlite3.OperationalError:boundary('aggregate_not_allowed_in_this_WHERE',True)
                    else:raise AssertionError('Aggregate WHERE accepted')
                    db.execute("INSERT INTO orders VALUES('C',10)")
                    boundary('small_rows_can_form_large_group',rows(db,oracle['queries'][1])==[['A',12],['B',11],['C',12]])
                    boundary('row_filter_still_discards_each_small_C_order',rows(db,oracle['queries'][0])==[['B',11]])
                    db.execute('DELETE FROM orders')
                    boundary('no_groups_for_empty_input',rows(db,oracle['queries'][1])==[])
                    assert question['answer']==2
                elif kind=='outer_join_count_null':
                    db.execute("INSERT INTO events VALUES('E3','B',NULL)")
                    boundary('real_event_with_null_kind',rows(db,oracle['queries'][0])==[['A',2,2,1],['B',1,1,0]])
                    db.execute("INSERT INTO events VALUES('E4','A',NULL)")
                    boundary('additional_null_attribute_increments_only_row_and_key',rows(db,oracle['queries'][0])==[['A',3,3,1],['B',1,1,0]])
                    db.execute('DELETE FROM events')
                    boundary('all_missing_events_still_outer_rows',rows(db,oracle['queries'][0])==[['A',1,0,0],['B',1,0,0]])
                    assert question['answer']==0
                elif kind=='timestamp_offset_order':
                    boundary('equal_instants_different_offset_strings',rows(db,"SELECT julianday('2026-12-04T09:00:00+07:00')=julianday('2026-12-04T02:00:00Z')")==[[1]])
                    boundary('malformed_time_not_zero_instant',rows(db,"SELECT julianday('not-a-timestamp')")==[[None]])
                    db.execute("INSERT INTO events VALUES('A2','2026-12-04T02:00:00Z')")
                    boundary('explicit_id_tie_rule',rows(db,oracle['queries'][1])==[['A'],['A2'],['B']])
                    boundary('offset_difference_one_hour',abs(rows(db,"SELECT julianday('2026-12-04T03:00:00Z')-julianday('2026-12-04T09:00:00+07:00')")[0][0]-1/24)<1e-9)
                    assert question['answer']==1
                elif kind=='like_literal_prefix':
                    pattern=literal_prefix(oracle['prefix']);assert pattern==oracle['expected_pattern']
                    actual=rows(db,oracle['query'],(pattern,));assert actual==oracle['expected']==[['A']]
                    naive=rows(db,oracle['query'],(oracle['prefix']+'%',));assert naive==oracle['naive_expected']
                    patterns=['cost_20%%','cost!_20!%','cost!_20!%%','cost!_20%%']
                    options=[rows(db,oracle['query'],(p,)) for p in patterns]
                    boundary('four_distinct_pattern_results',options==[[['A'],['B'],['C']],[],[['A']],[['A'],['C']]])
                    for index,prefix in enumerate(['bang!_20%','quote\'_%','under_','percent%','bang!']):
                        key='X'+str(index);db.execute('INSERT INTO names VALUES(?,?)',(key,prefix+'tail'))
                        expected_ids=[row[0] for row in rows(db,'SELECT id,name FROM names ORDER BY id') if row[1].startswith(prefix)]
                        boundary('literal_prefix_special_'+str(index),[row[0] for row in rows(db,oracle['query'],(literal_prefix(prefix),))]==expected_ids)
                    boundary('bound_quote_did_not_change_table',rows(db,'SELECT COUNT(*) FROM names')==[[8]])
                    result=dict(query=oracle['query'],pattern=pattern,actual=actual,naive=naive,option_results=options)
                    assert question['answer']==2
                elif kind=='exists_correlation':
                    db.execute('DELETE FROM orders')
                    boundary('empty_orders_both_false',[rows(db,q) for q in oracle['queries']]==[[],[]])
                    db.execute("INSERT INTO orders VALUES('ON',NULL)")
                    boundary('null_foreign_key_global_true_correlated_false',[rows(db,q) for q in oracle['queries']]==[[['A'],['B']],[]])
                    db.execute('DELETE FROM orders');db.execute("INSERT INTO orders VALUES('OX','X')")
                    boundary('unrelated_customer_global_true_correlated_false',[rows(db,q) for q in oracle['queries']]==[[['A'],['B']],[]])
                    db.execute('DELETE FROM orders');db.execute("INSERT INTO orders VALUES('OB','B')")
                    boundary('correlation_changes_with_outer_row',[rows(db,q) for q in oracle['queries']]==[[['A'],['B']],[['B']]])
                    db.execute("INSERT INTO orders VALUES('OB2','B')")
                    boundary('EXISTS_does_not_multiply_customer',rows(db,oracle['queries'][1])==[['B']])
                    assert question['answer']==3
                else:raise AssertionError(kind)
        observations.append(dict(bank=d['bank'],number=d['number'],kind=kind,passed=True,result=result))
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=old,proposed_new_id=new,
                             old_difficulty=banks[d['bank']]['questions'][d['number']-1]['difficulty'],proposed_difficulty=question['difficulty'],applied=False))
    assert len(new_ids)==len(observations)==7
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    assert all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    shared=['content/tracks/data-eng/library/b1-sql-grain-and-null.md','content/tracks/data-eng/library/b1-ingestion-and-transactions.md']
    result=dict(passed=True,drafts_checked=7,mappings=mappings,oracles=observations,boundary_cases=boundaries,
                sqlite_version=sqlite3.sqlite_version,python=sys.version,source_sha256=source,previous_draft_sha256=previous_sha,
                draft_sha256=sha(ROOT/'question-cross-bank-drafts-02.json'),helper_sha256=sha(Path(__file__)),
                shared_read_only_reference_sha256={n:sha(ROOT.parents[2]/n) for n in shared},current_questions_compared=350,
                previous_proposed_IDs_compared=35,live_question_ID_changes=0,actual_SQLite_executed=True,
                real_multi_thread_race_or_other_engine_isolation_tested=False,production_or_app_database_writes=0,
                prerequisite_teaching_complete=False,all_pair_semantic_review_complete=False,
                approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=7,boundary_cases=len(boundaries),sqlite=sqlite3.sqlite_version,live_ID_changes=0)))


if __name__=='__main__':main()
