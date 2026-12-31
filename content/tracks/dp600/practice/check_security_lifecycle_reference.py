"""Reuse native PostgreSQL authorization lab and run private Git conflicts;not Fabric/DAX/XMLA."""
from pathlib import Path, PureWindowsPath
import argparse
import hashlib
import json
import subprocess
import tempfile

R=Path(__file__).resolve().parents[1]
REPO=R.parents[2]
E=R/'practice/runtime-evidence'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wsl_path(path):
    p=PureWindowsPath(path.resolve())
    assert len(p.drive)==2 and p.drive[1]==':'
    return '/mnt/'+p.drive[0].lower()+'/'+ '/'.join(p.parts[1:])


def main(runtime):
    source=REPO/'content/tracks/data-eng/practice/b4_postgres.py'
    command=['wsl','--distribution','Ubuntu','--','env','PYTHONDONTWRITEBYTECODE=1','/usr/bin/python3',
        wsl_path(source),'--runtime',runtime,'--out',wsl_path(E/'security-postgres-reference.json')]
    process=subprocess.run(command,capture_output=True,timeout=100)
    log=process.stdout+process.stderr
    (E/'security-postgres-reference.log').write_bytes(log)
    assert process.returncode==0,log.decode('utf-8',errors='replace')
    pg=json.loads((E/'security-postgres-reference.json').read_text(encoding='utf-8'))
    assert pg['passed'] and pg['denied_checks']==12 and pg['mapping_scoped']
    assert pg['visible_count_paid_cents']=={'maria':'2|16000','tuan':'2|3000','nomap':'0|0'}
    assert [pg[k] for k in ['owner_before_force','owner_after_force','bypass_after_force','superuser_after_force']]==[4,0,4,4]
    assert not pg['tcp_enabled']
    shared=['content/tracks/data-eng/practice/'+n for n in ['b4_postgres.py','b3_cdc.py','b2_model.py','b1_lab.py',
        'fixtures/b1-orders.json','fixtures/b2-model.json']]+['content/tracks/data-eng/library/access-control-rbac-rls-cls.md']
    assert pg['script_sha256']==sha(source) and pg['article_sha256']==sha(REPO/shared[-1])
    pg_proof=dict(passed=True,command=command,exit_code=process.returncode,log='practice/runtime-evidence/security-postgres-reference.log',
        log_sha256=hashlib.sha256(log).hexdigest(),shared_source_sha256={p:sha(REPO/p) for p in shared},
        scope='Actual existing PostgreSQL RLS/column-grant lab;not Fabric T-SQL,DAX,OneLake or Entra',
        source_edits=0,project_database_writes=0,seeded=False,deployed=False)
    (E/'security-postgres-reuse.json').write_text(json.dumps(pg_proof,indent=2)+'\n',encoding='utf-8')

    commands=[]
    with tempfile.TemporaryDirectory(prefix='learning-os-dp600-git-') as temporary:
        root=Path(temporary)
        def git(*args,expect=0):
            result=subprocess.run(['git','-c','commit.gpgsign=false',*args],cwd=root,capture_output=True,timeout=20)
            commands.append(dict(args=list(args),exit_code=result.returncode,
                stdout=result.stdout.decode('utf-8',errors='replace'),stderr=result.stderr.decode('utf-8',errors='replace')))
            assert result.returncode==expect,commands[-1]
            return result.stdout.decode('utf-8',errors='replace').strip()
        git('init','--initial-branch=main')
        git('config','user.name','Private review fixture')
        git('config','user.email','review@example.invalid')
        measure=root/'measure.dax'
        measure.write_text('Revenue = SUM(Sales[Amount])\n',encoding='utf-8')
        git('add','measure.dax');git('commit','-m','Initial synthetic measure')
        original=git('rev-parse','HEAD')
        git('switch','-c','feature-a')
        measure.write_text('Revenue = SUM(Sales[NetAmount])\n',encoding='utf-8')
        git('commit','-am','Change to net amount')
        git('switch','-c','feature-b',original)
        measure.write_text('Revenue = SUM(Sales[GrossAmount])\n',encoding='utf-8')
        git('commit','-am','Change to gross amount')
        git('switch','main');git('merge','--ff-only','feature-a')
        git('merge','--no-edit','feature-b',expect=1)
        conflict=git('diff','--name-only','--diff-filter=U')
        assert conflict=='measure.dax' and '<<<<<<<' in measure.read_text(encoding='utf-8')
        git('merge','--abort')
        assert measure.read_text(encoding='utf-8')=='Revenue = SUM(Sales[NetAmount])\n'
        git('revert','--no-edit','HEAD')
        assert measure.read_text(encoding='utf-8')=='Revenue = SUM(Sales[Amount])\n'
        assert git('status','--porcelain')==''
        assert not git('remote')
    result=dict(passed=True,scope='Private native Git merge conflict/abort/revert;DAX file is opaque text,not validated by a DAX engine',
        commands=commands,merge_conflict_detected=True,abort_preserved_main=True,revert_restored_source_text=True,
        no_remotes=True,fixture_directory_removed=True,fabric_git_integration_tested=False,
        deployment_pipeline_tested=False,xmla_tested=False,dax_engine_tested=False,source_edits=0,
        project_database_writes=0,seeded=False,deployed=False)
    (E/'lifecycle-git-reference.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,postgres_denials=12,git_conflict_abort_revert=True,fabric_tested=False,fixture_removed=True)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--postgres-runtime',required=True)
    main(parser.parse_args().postgres_runtime)
