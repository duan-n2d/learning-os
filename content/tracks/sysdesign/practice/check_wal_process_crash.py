"""Crash a private child process after one commit;verify SQLite WAL recovery,not power-loss durability."""
from pathlib import Path
from tempfile import TemporaryDirectory,gettempdir
import hashlib,json,sqlite3,subprocess,sys

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
CHILD='''import json,os,sqlite3,sys
db=sqlite3.connect(sys.argv[1])
assert db.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
db.execute('PRAGMA synchronous=FULL')
db.execute('PRAGMA wal_autocheckpoint=0')
db.execute('INSERT INTO sample VALUES(1,?)',('committed',));db.commit()
db.execute('BEGIN')
db.execute('INSERT INTO sample VALUES(2,?)',('uncommitted',))
print(json.dumps({'committed':1,'uncommitted':2,'exit':'abrupt'}),flush=True)
os._exit(23)
'''

def main():
    source=R/'learn/storage-engines.yaml';sha=hashlib.sha256(source.read_bytes()).hexdigest()
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    assert sha==next(f['sha256'] for f in baseline['source_files'] if f['path']=='learn/storage-engines.yaml')
    temp_root=Path(gettempdir()).resolve();owned=TemporaryDirectory(prefix='learning-os-sysdesign-wal-');directory=Path(owned.name).resolve()
    def check_owned():
        assert directory.is_relative_to(temp_root) and directory!=temp_root and directory.name.startswith('learning-os-sysdesign-wal-')
    check_owned();path=directory/'fixture.sqlite'
    try:
        db=sqlite3.connect(path)
        try:
            assert db.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
            db.execute('PRAGMA synchronous=FULL');db.execute('CREATE TABLE sample(id INTEGER PRIMARY KEY,value TEXT)');db.commit()
        finally:db.close()
        before=hashlib.sha256(path.read_bytes()).hexdigest()
        child=subprocess.run([sys.executable,'-c',CHILD,str(path)],capture_output=True,text=True,timeout=15)
        assert child.returncode==23 and json.loads(child.stdout)['committed']==1,(child.returncode,child.stderr)
        wal=Path(str(path)+'-wal');assert wal.is_file() and wal.stat().st_size>0
        wal_size=wal.stat().st_size;main_unchanged=hashlib.sha256(path.read_bytes()).hexdigest()==before
        assert main_unchanged
        reopened=sqlite3.connect(path)
        try:
            rows=reopened.execute('SELECT id,value FROM sample ORDER BY id').fetchall()
            assert rows==[(1,'committed')]
            assert reopened.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            checkpoint=reopened.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone();assert checkpoint[0]==0
        finally:reopened.close()
        result=dict(passed=True,scope='Abrupt exit of one child process with private SQLite WAL/FULL;not host crash,power loss or LSM-engine verification',
            source_sha256={'learn/storage-engines.yaml':sha},sqlite_version=sqlite3.sqlite_version,child_exit_code=23,
            wal_bytes_before_recovery=wal_size,main_file_unchanged_before_recovery=main_unchanged,recovered_rows=rows,
            uncommitted_row_absent=True,integrity_check='ok',checkpoint_busy=checkpoint[0],synchronous='FULL',
            power_failure_tested=False,lsm_engine_tested=False,project_database_writes=0,fixture_database_only=True,
            source_edits=0,ids_changed=0,external_api_calls=0,seeded=False,deployed=False,full_track_complete=False)
    finally:
        check_owned();owned.cleanup()
    assert not directory.exists()
    result['owned_temp_fixture_cleaned']=True
    (E/'wal-process-crash-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='source_sha256'}))

if __name__=='__main__':main()
