"""Run B4 examples on disposable SQLite DBs; model safety examples are limited fixtures."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
import hashlib
import json
import math
import re
import sqlite3
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/b4-card-review'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(name):
    return json.loads((OUT / name).read_text(encoding='utf-8'))

def main():
    review = read('review.json')
    assert all(sha(ROOT / n) == h for n, h in review['source_sha256'].items())
    cards = {r['front']: r['after'] for r in review['rows']}
    observations = {}
    def record(name, **values):
        observations[name] = values
    def fails(db, sql, exception=sqlite3.DatabaseError, params=()):
        try:
            db.execute(sql, params).fetchall()
        except exception:
            return True
        raise AssertionError('Expected denial: ' + sql)

    db = sqlite3.connect(':memory:')
    db.execute('PRAGMA foreign_keys=ON')
    assert db.execute('PRAGMA foreign_keys').fetchone() == (1,)
    db.executescript('''
      CREATE TABLE customer(id TEXT PRIMARY KEY NOT NULL);
      CREATE TABLE ticket(tenant_id TEXT NOT NULL, ticket_id TEXT NOT NULL,
        customer_id TEXT REFERENCES customer(id), PRIMARY KEY(tenant_id,ticket_id));
      INSERT INTO customer VALUES ('C1'),('C2');
      INSERT INTO ticket VALUES ('A','T1','C1'),('B','T1','C1');
      CREATE TABLE event(ticket_id TEXT, seq INTEGER);
      INSERT INTO event VALUES ('T1',1),('T1',2),('T1',3);
    ''')
    assert db.execute('SELECT COUNT(*) FROM ticket').fetchone() == (2,)
    assert db.execute('SELECT COUNT(*) FROM ticket t JOIN event e USING(ticket_id)').fetchone() == (6,)
    # Deliberately incomplete join: ticket_id is not globally unique. Include tenant in real schema/join.
    assert 'tenant_id, ticket_id' in cards['Primary key']['example']
    assert fails(db, "INSERT INTO ticket VALUES ('A','T1','C1')", sqlite3.IntegrityError)
    assert fails(db, "INSERT INTO ticket VALUES ('A','T2','missing')", sqlite3.IntegrityError)
    db.rollback()
    db.execute("INSERT INTO ticket VALUES ('A','T2',NULL)")
    record('grain_and_composite_identity', tickets=2, incomplete_join_rows=6,
           duplicate_key_rejected=True, orphan_rejected=True, nullable_fk_accepted=True,
           note='Event fixture intentionally lacks tenant; it demonstrates an unsafe join, not a recommended schema.')

    quirk = sqlite3.connect(':memory:')
    quirk.executescript('CREATE TABLE p(id TEXT PRIMARY KEY); INSERT INTO p VALUES (NULL),(NULL);')
    assert quirk.execute('SELECT COUNT(*) FROM p').fetchone() == (2,)
    quirk.execute('CREATE TABLE strict_key(id TEXT PRIMARY KEY NOT NULL)')
    assert fails(quirk, 'INSERT INTO strict_key VALUES (NULL)', sqlite3.IntegrityError)
    fkoff = sqlite3.connect(':memory:')
    fkoff.execute('PRAGMA foreign_keys=OFF')
    fkoff.executescript('CREATE TABLE p(id TEXT UNIQUE); CREATE TABLE c(id TEXT REFERENCES p(id));')
    fkoff.execute("INSERT INTO c VALUES ('orphan')")
    fkoff.commit()
    fkoff.execute('PRAGMA foreign_keys=ON')
    assert fails(fkoff, "INSERT INTO c VALUES ('orphan2')", sqlite3.IntegrityError)
    fkoff.execute("INSERT INTO p VALUES ('valid')")
    fkoff.execute("INSERT INTO c VALUES ('valid')")
    record('sqlite_constraint_configuration', text_primary_key_null_rows=2,
           explicit_not_null_rejected=True, foreign_key_off_accepts_orphan=True,
           foreign_key_on_rejects_new_orphan=True, unique_parent_accepted=True)

    assert db.execute("SELECT NULL=NULL, NULL IS NULL, '' IS NULL, 0 IS NULL").fetchone() == (None,1,0,0)
    counts = db.execute('''SELECT c.id,COUNT(*),COUNT(t.ticket_id)
      FROM customer c LEFT JOIN ticket t ON t.customer_id=c.id GROUP BY c.id ORDER BY c.id''').fetchall()
    assert counts == [('C1',2,2),('C2',1,0)]
    groups = db.execute('SELECT customer_id,COUNT(*) FROM ticket WHERE customer_id IS NOT NULL GROUP BY customer_id HAVING COUNT(*)>1').fetchall()
    assert groups == [('C1',2)]
    record('null_and_group_semantics', null_comparison_is_unknown=True,
           left_join_counts=counts, having_counts=groups,
           group_by_order_claim='Not tested by observing one order; SQL ordering contract requires ORDER BY.')

    db.executescript("CREATE TABLE login(name TEXT); INSERT INTO login VALUES ('safe'),('other');")
    payload = "x' OR 1=1 --"
    assert 'x\' OR 1=1 --' in cards['SQL injection']['example']
    assert db.execute('SELECT name FROM login WHERE name=?',(payload,)).fetchall() == []
    assert len(db.execute("SELECT name FROM login WHERE name='"+payload+"'").fetchall()) == 2
    assert db.execute('SELECT ? FROM login LIMIT 1',('name',)).fetchone() == ('name',)
    record('binding_values_not_identifiers', bound_attack_rows=0, unsafe_concatenation_rows=2,
           bound_column_name_is_literal=True, real_targets_contacted=0)

    effects = []
    with tempfile.TemporaryDirectory(prefix='ai-b4-readonly-') as tmp:
        path=Path(tmp)/'db.sqlite'; writer=sqlite3.connect(path)
        writer.executescript('CREATE TABLE t(x); INSERT INTO t VALUES (1);');writer.close()
        ro=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
        ro.create_function('host_effect',0,lambda: effects.append('called') or 1)
        assert ro.execute('SELECT host_effect()').fetchone() == (1,)
        assert fails(ro,'INSERT INTO t VALUES (2)')
        ro.close()
    assert effects == ['called']
    record('readonly_is_not_side_effect_free', db_insert_denied=True, host_udf_effects=len(effects),
           external_side_effect='Only a Python list append; no filesystem/network side effect attempted.')

    guarded=sqlite3.connect(':memory:')
    guarded.executescript("CREATE TABLE public(id INTEGER); INSERT INTO public VALUES (1); CREATE TABLE secret(email TEXT); INSERT INTO secret VALUES ('fake@example.test');")
    guard_calls=[]
    def authorize(action,arg1,arg2,database,source):
        guard_calls.append([action,arg1,arg2,database,source])
        if action==sqlite3.SQLITE_SELECT: return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_READ and arg1=='public' and arg2 in ['id','']: return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    guarded.set_authorizer(authorize)
    assert guarded.execute('SELECT id FROM public').fetchall()==[(1,)]
    bad=[
      'SELECT email FROM secret', 'SELECT s.email FROM secret s',
      'WITH x AS (SELECT email FROM secret) SELECT * FROM x',
      'SELECT (SELECT email FROM secret) FROM public',
      'SELECT upper(id) FROM public', 'DELETE FROM public',
      "ATTACH DATABASE ':memory:' AS extra", 'PRAGMA database_list',
      'SELECT invented_column FROM public',
    ]
    for sql in bad: assert fails(guarded,sql)
    record('sqlite_authorizer_resolved_objects', positive_query=True, denied_cases=len(bad),
           checks=bad, observed_private_read=any(c[0]==sqlite3.SQLITE_READ and c[1]=='secret' for c in guard_calls),
           limits='Tiny deny-by-default reference, not production tenant auth, a full SQL parser, or all SQLite versions.')

    ticks=[]
    db.set_progress_handler(lambda: ticks.append(1) or int(len(ticks)>=4),100)
    assert fails(db,'WITH RECURSIVE n(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM n WHERE x<100000) SELECT SUM(x) FROM n')
    db.set_progress_handler(None,0)
    assert db.execute('SELECT 1').fetchone()==(1,)
    record('query_instruction_budget', aborted=True, callback_calls=len(ticks), connection_reusable=True,
           wall_clock_timeout_tested=False, limits='Instruction callback budget; no remote cancellation or retry guarantee.')
    db.executescript('CREATE TABLE amounts(x); INSERT INTO amounts VALUES (1),(2),(3),(4);')
    calls=[]
    db.create_function('count_work',1,lambda x:calls.append(x) or x)
    assert db.execute('SELECT SUM(count_work(x)) FROM amounts LIMIT 1').fetchone()==(10,)
    assert len(calls)==4
    assert len(db.execute("SELECT zeroblob(10000) LIMIT 1").fetchone()[0])==10000
    record('row_limit_not_work_or_bytes_limit', returned_rows=1, udf_input_visits=4, one_cell_bytes=10000)

    assert set(['A','A','B'])==set(['A','B'])
    assert Counter(['A','A','B'])!=Counter(['A','B'])
    assert Counter(['A','A','B'])==Counter(['B','A','A'])
    assert math.isclose(0.1+0.2,0.3,rel_tol=1e-12,abs_tol=1e-12)
    record('result_multiplicity_and_tolerance', set_hides_duplicate=True, multiset_detects_duplicate=True,
           multiset_ignores_order=True, configured_float_tolerance_passes=True,
           limits='Tolerance is task-specific; no universal coercion of integer/text/NULL/decimal.')
    db.executescript('CREATE TABLE value(x); INSERT INTO value VALUES (4),(5);')
    pair=lambda:[db.execute('SELECT x FROM value WHERE '+p).fetchall() for p in ['x != 5','x IS NOT 5']]
    assert pair()[0]==pair()[1]
    db.execute('INSERT INTO value VALUES (NULL)')
    results=pair();assert results[0]!=results[1]
    record('fixture_equivalence_counterexample', non_null_fixture_matches=True, null_fixture_diverges=results)
    average=(9/10+1/100)/2; overall=(9+1)/(10+100)
    assert math.isclose(average,0.455) and math.isclose(overall,1/11)
    record('metric_numerator_denominator', mean_group_rate=average, total_rate=overall,
           limits='Different business metrics; no universal preference independent of the question.')

    db.executescript('''CREATE TABLE orders(id INTEGER PRIMARY KEY,amount INTEGER);
      INSERT INTO orders VALUES (1,100),(2,100);
      CREATE TABLE line(order_id INTEGER); INSERT INTO line VALUES (1),(1),(2),(2);''')
    fanout=db.execute('SELECT SUM(o.amount) FROM orders o JOIN line l ON o.id=l.order_id').fetchone()[0]
    distinct=db.execute('SELECT SUM(DISTINCT o.amount) FROM orders o JOIN line l ON o.id=l.order_id').fetchone()[0]
    corrected=db.execute('SELECT SUM(o.amount) FROM orders o JOIN (SELECT DISTINCT order_id FROM line) l ON o.id=l.order_id').fetchone()[0]
    assert (fanout,distinct,corrected)==(400,100,200)
    plan=db.execute('EXPLAIN QUERY PLAN SELECT * FROM orders WHERE id=1').fetchall()
    assert plan and all(len(row)==4 for row in plan)
    record('fanout_and_independent_oracle', hand_total=200, bad_join=fanout,
           bad_sum_distinct=distinct, fixed_join=corrected, query_plan_rows=plan,
           limits='Plan observed, latency/SLA and actual engine profiling not measured.')

    # Limited safety references. These fixtures demonstrate failure modes, not app controls.
    email=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
    nested={'tool':{'error':'Contact fake@example.test'}}
    raw=json.dumps(nested); redacted=email.sub('[EMAIL]',raw)
    assert 'fake@example.test' not in redacted
    assert email.sub('[EMAIL]','fake [at] example [dot] test')=='fake [at] example [dot] test'
    record('limited_redaction', nested_email_removed=True, obfuscated_email_not_caught=True,
           limits='String regex demo, not a complete PII detector or anonymizer.')
    fake_id='customer-42'; digest=hashlib.sha256(fake_id.encode()).hexdigest()
    lookup={hashlib.sha256(f'customer-{i}'.encode()).hexdigest():f'customer-{i}' for i in range(100)}
    assert lookup[digest]==fake_id
    mapping={'C7':'customer-42'};assert mapping['C7']==fake_id
    record('pseudonym_linkability', separate_map_links_identity=True, small_candidate_dictionary_matches_hash=True,
           hash_inversion_claim=False, all_identifiers_synthetic=True)
    def allowed_url(value):
        try:
            u=urlsplit(value)
            return u.scheme=='https' and u.hostname=='api.example.com' and u.port in (None,443) and not u.username and not u.password
        except ValueError: return False
    assert allowed_url('https://api.example.com/ticket/1')
    for bad_url in ['https://api.example.com.attacker.test','https://api.example.com@attacker.test',
                    'http://api.example.com','https://api.example.com:444','https://user@api.example.com',
                    'https://127.0.0.1','https://[::1]']:
        assert not allowed_url(bad_url)
    assert not allowed_url('http://127.0.0.1/redirect-target')
    record('limited_url_parser', good_url_accepted=True, bad_urls_rejected=7,
           redirected_target_denied_by_same_parser=True, network_requests=0,
           dns_pinning_tested=False, runtime_egress_enforcement_tested=False)

    grants={'session-A':{'tenant':'A','enabled':True}}
    def may_read(session,tenant):
        return grants[session]['enabled'] and grants[session]['tenant']==tenant
    assert may_read('session-A','A') and not may_read('session-A','B')
    grants['session-A']['enabled']=False
    assert not may_read('session-A','A')
    record('authorization_revocation_fixture', cross_tenant_denied=True, resume_after_revoke_denied=True,
           production_authorization_tested=False, note='Trusted toy grant map; model-supplied admin text is never consulted.')
    group_a=(1,2);group_b=(20,100)
    assert group_a[0]/group_a[1]==0.5 and group_b[0]/group_b[1]==0.2
    assert (group_a[0]+1)/group_a[1]==1.0
    person={'name':'Synthetic A','evidence':[2,3]};other={**person,'name':'Synthetic B'}
    assert [k for k in person if person[k]!=other[k]]==['name']
    gate=lambda leaks,valid:leaks==0 and valid>=9
    assert gate(0,9) and not gate(1,10) and not gate(0,0)
    record('safety_measurement_fixture', subgroup_a=group_a, subgroup_b=group_b,
           one_more_group_a_error_changes_rate_to=1.0, counterfactual_changed_fields=['name'],
           gate_accepts_0_leaks_9_valid=True, gate_rejects_1_leak_10_valid=True,
           gate_rejects_deny_everything=True, real_model_fairness_assessed=False)

    references={
      'sqlite_quirks':'https://www.sqlite.org/quirks.html',
      'sqlite_foreign_keys':'https://www.sqlite.org/foreignkeys.html',
      'python_sqlite_api':'https://docs.python.org/3/library/sqlite3.html',
      'ssrf':'https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html',
      'gdpr_bases':'https://www.edpb.europa.eu/sme/be-compliant/process-personal-data-lawfully_en',
      'copyright':'https://www.wipo.int/en/web/copyright/faq-copyright',
    }
    # Bind literal examples carrying numeric/API claims to the source text under review.
    for front,anchor in [('SQL NULL','NULL = NULL'),('Result-set comparison','[A, A, B]'),
                        ('Execution equivalence','x != 5'),('Semantic metric','10/110'),
                        ('Business oracle','400'),('Subgroup error rate','20/100'),
                        ('Safety acceptance gate','chín trong mười')]:
        assert anchor in cards[front]['example'],front
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),
        source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),
        sqlite_version=sqlite3.sqlite_version,groups=len(observations),observations=observations,
        official_references=references,project_database_writes=0,external_model_calls=0,
        limits=['SQL tests run against disposable native SQLite, not D1 or every SQL dialect.',
          'Progress handler demonstrates instruction abort, not a wall-clock timeout or remote cancellation.',
          'URL/redaction/auth/gate fixtures do not audit app security, real network/DNS controls or model behavior.',
          'Legal principles are contextual documentation checks, not tests proving a dataset lawful.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,groups=len(observations),sqlite_version=sqlite3.sqlite_version,
                          project_database_writes=0,external_model_calls=0)))

if __name__=='__main__':main()
