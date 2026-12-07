"""Reproduce stale refill after invalidation using real threads and a private in-memory SQLite DB."""
from pathlib import Path
from contextlib import closing
from threading import Thread,Event,Lock
from time import monotonic
import hashlib,json,sqlite3,uuid

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    source=R/'learn/caching.yaml';sha=hashlib.sha256(source.read_bytes()).hexdigest()
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    assert sha==next(f['sha256'] for f in baseline['source_files'] if f['path']=='learn/caching.yaml')
    uri='file:cache-review-'+uuid.uuid4().hex+'?mode=memory&cache=shared'
    keeper=sqlite3.connect(uri,uri=True)
    keeper.execute('CREATE TABLE product (id INTEGER PRIMARY KEY, value TEXT NOT NULL, version INTEGER NOT NULL)')
    keeper.execute("INSERT INTO product VALUES (1,'old',1)");keeper.commit()
    cache={};cache_lock=Lock();read_finished=Event();allow_fill=Event();events=[];errors=[];ttl=60
    def reader():
        try:
            with closing(sqlite3.connect(uri,uri=True)) as conn:
                with closing(conn.execute('SELECT value,version FROM product WHERE id=1')) as cursor:value,version=cursor.fetchone()
                events.append(dict(action='reader fetched database snapshot',value=value,version=version));read_finished.set()
                assert allow_fill.wait(5),'Writer did not release reader'
                with cache_lock:cache['product:1']=dict(value=value,version=version,expires=monotonic()+ttl)
                events.append(dict(action='reader filled cache after invalidation',value=value,version=version))
        except Exception as error:errors.append(repr(error));read_finished.set()
    thread=Thread(target=reader,daemon=True)
    try:
        thread.start();assert read_finished.wait(5) and not errors,errors
        keeper.execute("UPDATE product SET value='new',version=2 WHERE id=1");keeper.commit()
        events.append(dict(action='writer committed database change',value='new',version=2))
        with cache_lock:cache.pop('product:1',None)
        events.append(dict(action='writer invalidated cache'))
        allow_fill.set();thread.join(timeout=5);assert not thread.is_alive() and not errors,errors
        with cache_lock:cached=dict(cache['product:1'])
        database=keeper.execute('SELECT value,version FROM product WHERE id=1').fetchone()
        remaining=cached['expires']-monotonic()
        assert cached['value']=='old' and database==('new',2) and remaining>0
        result=dict(passed=True,scope='One deliberately scheduled cache-aside interleaving;private SQLite and dictionary cache;not Redis or distributed-consistency verification',
            source_sha256={'learn/caching.yaml':sha},events=events,cached_value=cached['value'],cached_version=cached['version'],
            database_value=database[0],database_version=database[1],configured_ttl_s=ttl,remaining_ttl_positive=remaining>0,
            stale_refill_observed=True,reader_thread_finished=True,sqlite_fixture_only=True,
            fixture_database_mutations=['CREATE TABLE','INSERT old value','UPDATE new value'],project_database_writes=0,
            external_api_calls=0,source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
        (E/'cache-invalidation-race-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({k:v for k,v in result.items() if k not in ['events','source_sha256']}))
    finally:
        allow_fill.set()
        if thread.is_alive():thread.join(timeout=5)
        keeper.close()

if __name__=='__main__':main()
