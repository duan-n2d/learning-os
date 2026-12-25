"""Execute seven added SQL course blocks, then transfer their queries to draft fixtures."""
from collections import Counter
from contextlib import closing, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-sql-prerequisite-review-02'
SECTIONS=[
    ('sqlite-ticket-lab','## Lọc dòng bằng WHERE khác lọc nhóm bằng HAVING'),
    ('sqlite-ticket-lab','## EXISTS cần nói rõ đang kiểm cho row nào'),
    ('sqlite-ticket-lab','## COUNT theo hàng, key và thuộc tính thiếu dữ liệu'),
    ('sqlite-ticket-lab','## Chia integer: cast sau không khôi phục phần lẻ'),
    ('sqlite-ticket-lab','## Timestamp có offset: so TEXT khác so thời điểm'),
    ('sqlite-ticket-lab','## LIKE literal-prefix vẫn cần policy sau binding'),
    ('sql-minimum','## Count và danh sách: snapshot được cố định lúc nào?'),
]


def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def fences(text,language):return re.findall(r'^```'+language+r'\n(.*?)^```',text,re.M|re.S)
def rows(conn,sql,args=()):return [list(row) for row in conn.execute(sql,args).fetchall()]


def alternative_snapshot(first_read_before_writer=True,keep_transaction=True):
    with tempfile.TemporaryDirectory(prefix='snapshot-',dir=OUT.resolve()) as directory:
        directory=Path(directory).resolve();assert directory.is_relative_to(OUT.resolve()) and directory!=OUT.resolve()
        path=directory/'fixture.sqlite'
        with closing(sqlite3.connect(path,isolation_level=None)) as writer, closing(sqlite3.connect(path,isolation_level=None)) as reader:
            assert rows(writer,'PRAGMA journal_mode=WAL')==[['wal']]
            writer.executescript("CREATE TABLE tickets(id TEXT PRIMARY KEY);INSERT INTO tickets VALUES('A');")
            if keep_transaction:reader.execute('BEGIN DEFERRED')
            if first_read_before_writer:count=rows(reader,'SELECT COUNT(*) FROM tickets')[0][0]
            writer.execute("INSERT INTO tickets VALUES('B')")
            if not first_read_before_writer:count=rows(reader,'SELECT COUNT(*) FROM tickets')[0][0]
            writer.execute("INSERT INTO tickets VALUES('C')")
            during=rows(reader,'SELECT id FROM tickets ORDER BY id')
            if keep_transaction:reader.execute('COMMIT')
            after=rows(reader,'SELECT id FROM tickets ORDER BY id')
            return dict(count=count,during=during,after=after)


def main():
    assert not (OUT/'native.json').exists(), 'Keep an earlier receipt before rerunning'
    before=read(OUT/'before.json');selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8');assert text.count(heading+'\n')==1
        section=text.split(heading+'\n',1)[1].split('\n## ',1)[0]
        code=fences(section,'python');assert len(code)==1
        selected.append((slug,heading,code[0]))
    old_python=old_sql=0
    for name,copy in before['before_copies'].items():
        old=(OUT/copy).read_text(encoding='utf-8');new=(ROOT/name).read_text(encoding='utf-8')
        added=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(fences(new,'python'))==Counter(fences(old,'python'))+Counter(added)
        assert fences(new,'sql')==fences(old,'sql')
        old_python+=len(fences(old,'python'));old_sql+=len(fences(old,'sql'))
    assert old_python==4 and old_sql==2
    blocks,namespaces=[],{}
    for slug,heading,code in selected:
        output=io.StringIO();namespace={'__name__':'course_block'}
        with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),namespace)
        blocks.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
        namespaces[heading]=namespace
    boundaries,transfers=[],[]

    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))

    drafts=read(ROOT/'question-cross-bank-drafts-02.json')['drafts']
    for d in drafts:
        oracle=d['oracle'];kind=oracle['kind']
        if kind=='wal_first_read_snapshot':
            fn=namespaces[SECTIONS[6][1]]['snapshot_demo']
            count,during,after=fn(('A','B','C'))
            assert count==oracle['expected_count'] and [x[0] for x in during]==oracle['expected_during'] and [x[0] for x in after]==oracle['expected_after']
            early=alternative_snapshot(True,True)
            boundary('first_read_before_B_holds_old_snapshot',early==dict(count=1,during=[['A']],after=[['A'],['B'],['C']] ))
            automatic=alternative_snapshot(True,False)
            boundary('separate_reads_can_see_different_commits',automatic==dict(count=1,during=[['A'],['B'],['C']],after=[['A'],['B'],['C']]))
            late=alternative_snapshot(False,True)
            boundary('deferred_BEGIN_alone_does_not_freeze_data',late==dict(count=2,during=[['A'],['B']],after=[['A'],['B'],['C']]))
            transfers.append(dict(number=d['number'],kind=kind,passed=True,actual=[count,during,after],supplementary_schedules=[early,automatic,late]))
            continue
        with closing(sqlite3.connect(':memory:')) as conn:
            setup=oracle['setup']
            if kind=='timestamp_offset_order':setup=setup.replace('TABLE events','TABLE moments').replace('INTO events','INTO moments')
            conn.executescript(setup)
            if kind=='where_having_grain':
                ns=namespaces[SECTIONS[0][1]];queries=[ns['where_sql'],ns['having_sql']]
                actual=[rows(conn,q,(10,)) for q in queries];assert actual==oracle['expected']
                conn.execute("INSERT INTO orders VALUES('C',10)")
                boundary('small_orders_form_large_group',rows(conn,queries[1],(10,))==[['A',12],['B',11],['C',12]])
                boundary('row_filter_not_group_filter',rows(conn,queries[0],(10,))==[['B',11]])
                try:rows(conn,'SELECT customer_id,SUM(amount) FROM orders WHERE SUM(amount)>10 GROUP BY customer_id')
                except sqlite3.OperationalError:boundary('invalid_aggregate_WHERE_rejected',True)
                else:raise AssertionError('Aggregate WHERE accepted')
                conn.execute('DELETE FROM orders')
                boundary('empty_group_query',rows(conn,queries[1],(10,))==[])
            elif kind=='exists_correlation':
                ns=namespaces[SECTIONS[1][1]];queries=[ns['global_exists_sql'],ns['correlated_exists_sql']]
                actual=[rows(conn,q) for q in queries];assert actual==oracle['expected']
                conn.execute('DELETE FROM orders')
                boundary('empty_orders_false_for_both',[rows(conn,q) for q in queries]==[[],[]])
                conn.execute("INSERT INTO orders VALUES('N',NULL)")
                boundary('NULL_key_does_not_correlate',[rows(conn,q) for q in queries]==[[['A'],['B']],[]])
                conn.execute('DELETE FROM orders');conn.execute("INSERT INTO orders VALUES('X','X')")
                boundary('unmatched_customer_does_not_correlate',[rows(conn,q) for q in queries]==[[['A'],['B']],[]])
                conn.execute('DELETE FROM orders');conn.executemany('INSERT INTO orders VALUES(?,?)',[('B1','B'),('B2','B')])
                boundary('EXISTS_does_not_fanout',rows(conn,queries[1])==[['B']])
            elif kind=='outer_join_count_null':
                q=namespaces[SECTIONS[2][1]]['count_sql'];actual=[rows(conn,q)];assert actual==oracle['expected']
                conn.execute("INSERT INTO events VALUES('E3','B',NULL)")
                boundary('event_present_kind_missing',rows(conn,q)==[['A',2,2,1],['B',1,1,0]])
                conn.execute("INSERT INTO events VALUES('E4','A',NULL)")
                boundary('extra_null_attribute_does_not_increment_kind',rows(conn,q)==[['A',3,3,1],['B',1,1,0]])
                conn.execute('DELETE FROM events')
                boundary('outer_rows_remain_without_events',rows(conn,q)==[['A',1,0,0],['B',1,0,0]])
            elif kind=='integer_division_cast':
                queries=namespaces[SECTIONS[3][1]]['ratio_sql'];actual=[rows(conn,q) for q in queries];assert actual==oracle['expected']
                boundary('cast_after_cannot_restore_fraction',[type(x[0][0]).__name__ for x in actual]==['int','float','float'])
                conn.execute('UPDATE work SET done=-2')
                boundary('truncate_negative_towards_zero',[rows(conn,q) for q in queries]==[[[0]],[[0.0]],[[-0.4]]])
                conn.execute('UPDATE work SET total=0')
                boundary('division_zero_null',[rows(conn,q) for q in queries]==[[[None]],[[None]],[[None]]])
                conn.execute('DELETE FROM work')
                boundary('empty_aggregate_null',[rows(conn,q) for q in queries]==[[[None]],[[None]],[[None]]])
            elif kind=='timestamp_offset_order':
                ns=namespaces[SECTIONS[4][1]];queries=[ns['raw_order_sql'],ns['instant_order_sql'],ns['utc_sql']]
                actual=[rows(conn,q) for q in queries];assert actual==oracle['expected']
                boundary('equal_instants_different_strings',rows(conn,"SELECT julianday('2026-12-04T09:00:00+07:00')=julianday('2026-12-04T02:00:00Z')")==[[1]])
                boundary('invalid_time_is_not_epoch_zero',rows(conn,"SELECT julianday('not-a-timestamp')")==[[None]])
                conn.execute("INSERT INTO moments VALUES('A2','2026-12-04T02:00:00Z')")
                boundary('ID_tie_rule_after_instant',rows(conn,queries[1])==[['A'],['A2'],['B']])
            elif kind=='like_literal_prefix':
                ns=namespaces[SECTIONS[5][1]];fn=ns['literal_prefix'];q=ns['prefix_sql'];pattern=fn(oracle['prefix'])
                assert pattern==oracle['expected_pattern'];actual=rows(conn,q,(pattern,));assert actual==oracle['expected']
                boundary('binding_does_not_escape_wildcards',rows(conn,q,(oracle['prefix']+'%',))==oracle['naive_expected'])
                for i,prefix in enumerate(['bang!_20%','quote\'_%','under_','percent%','bang!']):
                    conn.execute('INSERT INTO names VALUES(?,?)',('X'+str(i),prefix+'tail'))
                    expected=[row[0] for row in rows(conn,'SELECT id,name FROM names ORDER BY id') if row[1].startswith(prefix)]
                    boundary('literal_special_'+str(i),[row[0] for row in rows(conn,q,(fn(prefix),))]==expected)
                try:fn(None)
                except ValueError:boundary('non_text_prefix_rejected',True)
                else:raise AssertionError('None prefix accepted')
                boundary('empty_prefix_contract_matches_all',len(rows(conn,q,(fn(''),)))==8)
                boundary('bound_quote_keeps_table',rows(conn,'SELECT COUNT(*) FROM names')==[[8]])
            else:raise AssertionError(kind)
            transfers.append(dict(number=d['number'],kind=kind,passed=True,actual=actual,
                                  fixture_table_rename='events -> moments' if kind=='timestamp_offset_order' else None))
    assert len(transfers)==7
    assert all(sha(ROOT/n)==v for n,v in before['pending_draft_sha256'].items())
    actual_source={n:sha(ROOT/n) for n in before['source_sha256']}
    changes={n:actual_source[n] for n in before['before_copies']}
    assert {n for n,v in actual_source.items() if v!=before['source_sha256'][n]}==set(changes)
    result=dict(passed=True,python_blocks=blocks,boundary_cases=boundaries,draft_fixture_transfers=transfers,
                preserved_existing_python_blocks=4,preserved_existing_sql_fences=2,unchanged_blocks_reexecuted_in_this_batch=False,
                python=sys.version,sqlite_version=sqlite3.sqlite_version,source_sha256=changes,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                seven_SQL_draft_prerequisite_topics_taught=True,actual_private_WAL_file_and_two_connections=True,
                multi_thread_race_other_engines_or_model_SQL_quality_tested=False,all_lock_or_error_paths_tested=False,
                production_or_app_database_writes=0,question_replacements_applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,new_python_blocks=7,kept_python_blocks=4,draft_transfers=7,boundary_cases=len(boundaries),sqlite=sqlite3.sqlite_version)))


if __name__=='__main__':main()
