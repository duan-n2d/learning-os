"""Actual SQL version-coexistence/contract examples and read-only workflow inspection."""
from pathlib import Path
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    paths=['learn/cicd-deployments.yaml','questions/architecture.yaml','decks/sd-architecture.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));old={p['path']:p['sha256'] for p in initial['source_files']}
    assert all(sha==old[p] for p,sha in hashes.items())
    workflow=R.parents[2]/'.github/workflows/deploy.yml';text=workflow.read_text(encoding='utf-8')
    workflow_hash=hashlib.sha256(workflow.read_bytes()).hexdigest()
    assert text.count('npm run build')==2
    assert 'upload-artifact' not in text and 'download-artifact' not in text
    db=sqlite3.connect(':memory:')
    try:
        db.executescript("CREATE TABLE users(id INTEGER PRIMARY KEY,full_name TEXT);INSERT INTO users VALUES(1,'before');")
        def old_read():return db.execute('SELECT full_name FROM users WHERE id=1').fetchone()[0]
        def old_write(name):db.execute('UPDATE users SET full_name=? WHERE id=1',(name,));db.commit()
        def new_read():return db.execute('SELECT display_name FROM users WHERE id=1').fetchone()[0]
        db.execute('ALTER TABLE users ADD COLUMN display_name TEXT')
        db.execute('UPDATE users SET display_name=full_name WHERE display_name IS NULL');db.commit()
        assert old_read()==new_read()=='before'
        old_write('old-app-after-backfill')
        stale=dict(old_reader=old_read(),new_reader=new_read())
        assert stale==dict(old_reader='old-app-after-backfill',new_reader='before')
        # Same-meaning alias only;this trigger is not a universal migration recipe.
        db.executescript('''CREATE TRIGGER alias_sync AFTER UPDATE OF full_name ON users
          BEGIN UPDATE users SET display_name=NEW.full_name WHERE id=NEW.id;END;''')
        old_write('synchronized')
        assert old_read()==new_read()=='synchronized'
        db.execute("UPDATE users SET full_name='new-app',display_name='new-app' WHERE id=1");db.commit()
        assert old_read()==new_read()=='new-app'
        db.execute('DROP TRIGGER alias_sync');db.execute('ALTER TABLE users DROP COLUMN full_name');db.commit()
        assert new_read()=='new-app'
        old_error=None
        try:old_read()
        except sqlite3.OperationalError as exc:old_error=str(exc)
        assert old_error and 'full_name' in old_error
        result=dict(passed=True,scope='Actual SQLite schema/data compatibility examples;workflow read only,not a Kubernetes/blue-green rollout or CI trigger',
            sqlite_version=sqlite3.sqlite_version,source_sha256=hashes,
            post_backfill_old_writer=dict(**stale,schema_queries_both_valid=True,semantic_read_mismatch=True),
            alias_sync_fixture=dict(old_and_new_read_same_after_old_write=True,old_and_new_read_same_after_new_write=True,
                trigger_assumes_same_meaning_fields=True,general_migration_safety_proved=False),
            contract=dict(new_reader_works=True,old_reader_fails=old_error,old_binary_alone_not_sufficient_for_rollback=True),
            repository_workflow=dict(path='../../../.github/workflows/deploy.yml',sha256=workflow_hash,
                build_command_occurrences=2,artifact_upload_download_steps=False,workflow_modified=False,
                reproducible_build_equality_tested=False,ci_or_deploy_triggered=False),
            fixture_database_writes=True,project_database_writes=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:db.close()
    result['fixture_sqlite_closed']=True
    (E/'schema-rollback-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,post_backfill_mismatch=stale,old_reader_after_contract=old_error,
        workflow_build_occurrences=2,workflow_modified=False,project_database_writes=0)))

if __name__=='__main__':main()
