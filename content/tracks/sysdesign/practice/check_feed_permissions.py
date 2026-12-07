"""SQL materialization/replay/permission examples,not a news-feed service benchmark."""
from pathlib import Path
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    names=['learn/design-news-feed.yaml','questions/architecture.yaml','decks/sd-architecture.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    old={p['path']:p['sha256'] for p in json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))['source_files']}
    allowed={p['path']:p['after_sha256'] for p in json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))['rows']}
    assert all(sha==allowed.get(p,old[p]) for p,sha in hashes.items())
    db=sqlite3.connect(':memory:')
    try:
        db.executescript("""CREATE TABLE posts(id TEXT PRIMARY KEY,author TEXT,deleted INTEGER,published INTEGER);
          INSERT INTO posts VALUES('P1','A',0,100),('P2','A',0,100),('P3','B',0,101);
          CREATE TABLE follows(viewer TEXT,author TEXT,active INTEGER,PRIMARY KEY(viewer,author));
          INSERT INTO follows VALUES('reader','A',1),('reader','B',1);
          CREATE TABLE naive_feed(position INTEGER PRIMARY KEY,viewer TEXT,post_id TEXT);
          CREATE TABLE inbox(viewer TEXT,post_id TEXT,PRIMARY KEY(viewer,post_id));
        """)
        for _ in range(2):
            db.execute("INSERT INTO naive_feed(viewer,post_id) VALUES('reader','P1')")
            db.execute("INSERT OR IGNORE INTO inbox VALUES('reader','P1')")
        db.commit()
        assert db.execute('SELECT count(*) FROM naive_feed').fetchone()[0]==2
        assert db.execute('SELECT count(*) FROM inbox').fetchone()[0]==1
        def visible():
            return db.execute("""SELECT p.id FROM inbox i JOIN posts p ON p.id=i.post_id
              JOIN follows f ON f.viewer=i.viewer AND f.author=p.author
              WHERE i.viewer='reader' AND p.deleted=0 AND f.active=1 ORDER BY p.published DESC,p.id DESC""").fetchall()
        assert visible()==[('P1',)]
        db.execute("UPDATE follows SET active=0 WHERE viewer='reader' AND author='A'");db.commit()
        stale_after_unfollow=db.execute('SELECT post_id FROM inbox').fetchall()
        assert stale_after_unfollow==[('P1',)] and visible()==[]
        db.execute("UPDATE follows SET active=1 WHERE viewer='reader' AND author='A'")
        db.execute("UPDATE posts SET deleted=1 WHERE id='P1'");db.commit()
        assert db.execute('SELECT post_id FROM inbox').fetchall()==[('P1',)] and visible()==[]
        # Late replay cannot change the authoritative tombstone;read policy still filters the cached ID.
        db.execute("INSERT OR IGNORE INTO inbox VALUES('reader','P1')");db.commit();assert visible()==[]
        db.executescript("CREATE TABLE pushed(post_id TEXT);INSERT INTO pushed VALUES('P1'),('P2');"
                         "CREATE TABLE pulled(post_id TEXT);INSERT INTO pulled VALUES('P2'),('P3');")
        naive=db.execute('SELECT post_id FROM pushed UNION ALL SELECT post_id FROM pulled').fetchall()
        merged=db.execute("""SELECT p.id FROM (SELECT post_id FROM pushed UNION SELECT post_id FROM pulled) x
          JOIN posts p ON p.id=x.post_id JOIN follows f ON f.author=p.author AND f.viewer='reader'
          WHERE p.deleted=0 AND f.active=1 ORDER BY p.published DESC,p.id DESC""").fetchall()
        assert naive==[('P1',),('P2',),('P2',),('P3',)] and merged==[('P3',),('P2',)]
        result=dict(passed=True,scope='Actual SQLite on a small materialized feed;not Redis fan-out,ranking latency or distributed authorization',
            source_sha256=hashes,replayed_fanout=dict(event_deliveries=2,naive_entries=2,unique_inbox_entries=1),
            unfollow=dict(stale_cache_id_remained=True,read_policy_filtered_it=True),
            deletion=dict(stale_cache_id_remained=True,read_policy_filtered_it=True,late_replay_did_not_restore_visibility=True),
            hybrid_merge=dict(naive_ids=[r[0] for r in naive],deduplicated_authorized_ids=[r[0] for r in merged],
                stable_order='published DESC,id DESC',ranking_snapshot_or_global_cursor_proved=False),
            fixture_database_writes=True,project_database_writes=0,external_network_calls=0,source_edits=0,ids_changed=0,
            real_redis_cache_tested=False,multi_service_privacy_enforcement_tested=False,full_track_complete=False,seeded=False,deployed=False)
    finally:db.close()
    result['fixture_sqlite_closed']=True
    (E/'feed-permission-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,replayed_fanout_entries=[2,1],unfollow_and_delete_filtered=True,hybrid_visible_ids=[r[0] for r in merged],project_database_writes=0)))

if __name__=='__main__':main()
