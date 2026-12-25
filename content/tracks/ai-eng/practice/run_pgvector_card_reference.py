"""Run real pgvector SQL in an extracted, private PostgreSQL cluster under WSL.

Prerequisite: official Ubuntu package archives extracted to the fixed temporary root.
No package installation scripts, system service, existing DB or public listener are used.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b3-card-review'
RUNTIME=Path(os.environ.get('AI_B3_PGVECTOR_RUNTIME', Path(tempfile.gettempdir())/'ai-b3-pgvector-reference'))


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    prefix=RUNTIME/'root';binary=prefix/'usr/lib/postgresql/16/bin'
    assert binary.joinpath('postgres').is_file()
    work=Path(tempfile.mkdtemp(prefix='ai-b3-pgvector-cluster-'));data=work/'data';socket=work/'socket';socket.mkdir(mode=0o700)
    env=dict(os.environ,LD_LIBRARY_PATH=str(prefix/'usr/lib/x86_64-linux-gnu'),PGSYSCONFDIR=str(work),PGAPPNAME='isolated-card-reference')
    log=(work/'commands.log').open('w')
    def command(args,check=True):
        result=subprocess.run([str(x) for x in args],env=env,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=40)
        log.write(result.stdout+result.stderr);log.flush()
        if check and result.returncode:raise RuntimeError(result.stderr[-1600:])
        return result
    command([binary/'initdb','-D',data,'-L',prefix/'usr/share/postgresql/16','--no-locale','--encoding=UTF8','--auth=trust'])
    started=False;checks=[]
    def sql(text,check=True):
        return command([binary/'psql','-X','-qAt','-h',socket,'-p','55491','-d','postgres','-v','ON_ERROR_STOP=1','-c',text],check)
    def rows(text):return sql(text).stdout.strip().splitlines()
    def check(name,text,expected):
        actual=rows(text);checks.append(dict(name=name,sql=text,actual=actual,expected=expected,passed=actual==expected));assert actual==expected,(name,actual,expected)
    try:
        started=True
        command([binary/'pg_ctl','-D',data,'-l',work/'server.log','-o',f'-k {socket} -p 55491 -c listen_addresses= -c jit=off','-w','start'])
        check('unix-socket-only','SHOW listen_addresses',[])
        sql('CREATE EXTENSION vector')
        server=rows('SHOW server_version')[0];extension=rows("SELECT extversion FROM pg_extension WHERE extname='vector'")[0]
        check('l2-operator',"SELECT round(('[1,0]'::vector <-> '[0,1]'::vector)::numeric,6)",['1.414214'])
        check('cosine-distance-operator',"SELECT '[1,0]'::vector <=> '[0,1]'::vector",['1'])
        check('negative-inner-product',"SELECT round(('[1,0]'::vector <#> '[0.6,0.8]'::vector)::numeric,6)",['-0.600000'])
        sql("CREATE TABLE docs(id text PRIMARY KEY,tenant text,embedding vector(2)); INSERT INTO docs VALUES('A','A','[1,0]'),('B','A','[0.6,0.8]'),('C','A','[-1,0]')")
        config=json.loads((ROOT/'b3-card-review-config.json').read_text(encoding='utf-8'))
        example=config['decks']['ai-llm-rag'][26]['example'].split(';',1)[0]+';'
        assert example=="SELECT id FROM docs ORDER BY embedding <=> '[1,0]' LIMIT 2;"
        check('actual-card-query',example,['A','B'])
        check('unit-l2-order',"SELECT id FROM docs ORDER BY embedding <-> '[1,0]'",['A','B','C'])
        check('unit-inner-product-order',"SELECT id FROM docs ORDER BY embedding <#> '[1,0]'",['A','B','C'])
        check('non-unit-dot-vs-cosine',"SELECT '[10,1]'::vector <#> '[1,0]'::vector < '[1,0]'::vector <#> '[1,0]'::vector, '[10,1]'::vector <=> '[1,0]'::vector > '[1,0]'::vector <=> '[1,0]'::vector",['t|t'])
        sql('CREATE INDEX docs_hnsw ON docs USING hnsw(embedding vector_cosine_ops) WITH(m=8,ef_construction=32)')
        plan=json.loads(sql("SET enable_seqscan=off; EXPLAIN(FORMAT JSON) SELECT id FROM docs ORDER BY embedding <=> '[1,0]' LIMIT 2").stdout)
        assert 'docs_hnsw' in json.dumps(plan)
        check('real-hnsw-tiny-fixture',"SET enable_seqscan=off; SET hnsw.ef_search=4; SELECT id FROM docs ORDER BY embedding <=> '[1,0]' LIMIT 2",['A','B'])
        sql('DROP INDEX docs_hnsw; CREATE INDEX docs_ivf ON docs USING ivfflat(embedding vector_cosine_ops) WITH(lists=1)')
        ivf_plan=json.loads(sql("SET enable_seqscan=off; SET ivfflat.probes=1; EXPLAIN(FORMAT JSON) SELECT id FROM docs ORDER BY embedding <=> '[1,0]' LIMIT 2").stdout)
        assert 'docs_ivf' in json.dumps(ivf_plan)
        check('real-ivfflat-tiny-fixture',"SET enable_seqscan=off; SET ivfflat.probes=1; SELECT id FROM docs ORDER BY embedding <=> '[1,0]' LIMIT 2",['A','B'])
        sql("CREATE TABLE candidates(id text,tenant text,embedding vector(2)); INSERT INTO candidates VALUES('private','B','[1,0]'),('own1','A','[0.99,0.01]'),('own2','A','[0.9,0.1]')")
        check('post-candidate-filter-shortfall',"WITH pool AS MATERIALIZED(SELECT * FROM candidates ORDER BY embedding <=> '[1,0]' LIMIT 2) SELECT count(*) FROM pool WHERE tenant='A'",['1'])
        check('filtered-exact-reference-has-two',"SELECT count(*) FROM(SELECT id FROM candidates WHERE tenant='A' ORDER BY embedding <=> '[1,0]' LIMIT 2)s",['2'])
        sql('CREATE TABLE wide(embedding vector(2001))')
        rejected=sql('CREATE INDEX wide_hnsw ON wide USING hnsw(embedding vector_l2_ops)',check=False)
        assert rejected.returncode and '2000' in rejected.stderr
        checks.append(dict(name='storage-dimension-not-index-dimension',passed=True,stored_column_dimensions=2001,hnsw_index_rejected=True,error_mentions_limit=2000))
        # Fixed role policy, not a client-set tenant setting masquerading as identity.
        sql("CREATE ROLE tenant_a_reader; INSERT INTO docs VALUES('private','B','[0.8,0.2]'); GRANT USAGE ON SCHEMA public TO tenant_a_reader; GRANT SELECT ON docs TO tenant_a_reader; ALTER TABLE docs ENABLE ROW LEVEL SECURITY; CREATE POLICY only_a ON docs FOR SELECT TO tenant_a_reader USING(tenant='A')")
        check('fixed-reader-role-row-boundary',"SET ROLE tenant_a_reader; SELECT id FROM docs ORDER BY id",['A','B','C'])
        denied=sql("SET ROLE tenant_a_reader; DELETE FROM docs",check=False)
        assert denied.returncode and 'permission denied' in denied.stderr
        checks.append(dict(name='reader-write-denied',passed=True))
        halfvec=rows("SELECT EXISTS(SELECT 1 FROM pg_type WHERE typname='halfvec')")[0]=='t'
        l1=sql("SELECT '[1,0]'::vector <+> '[0,1]'::vector",check=False)
        iterative=sql('SHOW hnsw.iterative_scan',check=False)
        version_limits=dict(halfvec_available=halfvec,l1_operator_available=l1.returncode==0,iterative_scan_setting_available=iterative.returncode==0,
            note='Installed Ubuntu extension 0.6.0 differs from current README; newer type/operator/scan claims are documentation-only in this run.')
    finally:
        if started:command([binary/'pg_ctl','-D',data,'-m','fast','-w','stop'])
        log.close()
    status=subprocess.run([str(binary/'pg_ctl'),'-D',str(data),'status'],env=env,cwd=work,capture_output=True,text=True)
    assert status.returncode==3
    review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),postgresql_version=server,pgvector_version=extension,
        checks=checks,hnsw_plan=plan,ivfflat_plan=ivf_plan,version_specific_limits=version_limits,
        source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),
        package_archives_sha256={p.name:sha(p) for p in RUNTIME.glob('*.deb')},
        globally_installed_packages=False,system_service_created=False,project_database_writes=0,
        public_tcp_listener=False,private_server_stopped=True,
        limits=['Tiny synthetic SQL/index/role checks, not a production recall/latency/capacity benchmark.',
                'Explicit post-pool filtering demonstrates the mechanism; no claim of a probabilistic ef_search shortfall in every HNSW query.',
                'Extension 0.6.0 does not verify halfvec, L1 or iterative scans of newer versions.',
                'A fixed-role SELECT/RLS example is not a full audit of procedures, every privilege or distributed deletion.'])
    (OUT/'pgvector-real.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,postgresql=server,pgvector=extension,checks=len(checks),server_stopped=True)))


if __name__=='__main__':main()
