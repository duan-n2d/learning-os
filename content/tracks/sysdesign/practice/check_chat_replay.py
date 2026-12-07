"""Real WebSocket replay with an explicit omitted-message schedule and SQL presence race."""
from pathlib import Path
from importlib.metadata import version
import asyncio,hashlib,json,sqlite3
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

async def run():
    names=['learn/design-chat.yaml','questions/architecture.yaml','decks/sd-architecture.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    old={p['path']:p['sha256'] for p in json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))['source_files']}
    allowed={p['path']:p['after_sha256'] for p in json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))['rows']}
    assert all(sha==allowed.get(p,old[p]) for p,sha in hashes.items())
    db=sqlite3.connect(':memory:');acks=[];deliveries=[];client_ids=set();client_seq=set();callbacks=[]
    db.executescript("""CREATE TABLE messages(seq INTEGER PRIMARY KEY,message_id TEXT UNIQUE,body TEXT);
      INSERT INTO messages VALUES(1,'M1','one'),(2,'M2','two'),(3,'M3','three');
      CREATE TABLE presence(user_id TEXT PRIMARY KEY,session_id TEXT,gateway TEXT);
      INSERT INTO presence VALUES('bob','new-session','gateway-B');""")
    try:
        # A stale disconnect deleting solely by user loses the newer session.
        db.execute("DELETE FROM presence WHERE user_id='bob'");db.commit()
        naive_deleted_new_session=db.execute('SELECT count(*) FROM presence').fetchone()[0]==0
        db.execute("INSERT INTO presence VALUES('bob','new-session','gateway-B')");db.commit()
        guarded=db.execute("DELETE FROM presence WHERE user_id='bob' AND session_id='old-session'").rowcount;db.commit()
        assert naive_deleted_new_session and guarded==0
        assert db.execute('SELECT gateway FROM presence').fetchone()[0]=='gateway-B'
        async def handler(ws):
            hello=json.loads(await ws.recv());assert hello['kind']=='hello'
            since=hello['since'];assert type(since) is int and 0<=since<=3
            rows=db.execute('SELECT seq,message_id,body FROM messages WHERE seq>? ORDER BY seq',(since,)).fetchall()
            if hello['mode']=='live':rows=[row for row in rows if row[0]!=2]  # Explicit application omission,not TCP reordering.
            for seq,message_id,body in rows:
                await ws.send(json.dumps(dict(kind='message',seq=seq,message_id=message_id,body=body)))
                deliveries.append(seq)
            await ws.send(json.dumps(dict(kind='end')))
            while True:
                msg=json.loads(await ws.recv())
                if msg['kind']=='close':break
                assert msg['kind']=='ack' and msg['seq'] in [1,2,3];acks.append(msg['seq'])
            await ws.close()
        async with serve(handler,'127.0.0.1',0) as server:
            port=server.sockets[0].getsockname()[1];uri=f'ws://127.0.0.1:{port}'
            async def session(mode,since,ack_all):
                seen=[]
                async with connect(uri) as ws:
                    await ws.send(json.dumps(dict(kind='hello',mode=mode,since=since)))
                    while True:
                        msg=json.loads(await ws.recv())
                        if msg['kind']=='end':break
                        seen.append(msg['seq'])
                        if msg['message_id'] not in client_ids:
                            client_ids.add(msg['message_id']);client_seq.add(msg['seq']);callbacks.append(msg['seq'])
                        if ack_all or msg['seq']==1:await ws.send(json.dumps(dict(kind='ack',seq=msg['seq'])))
                    await ws.send(json.dumps(dict(kind='close')))
                return seen
            live=await asyncio.wait_for(session('live',0,False),5)
            assert live==[1,3] and sorted(client_seq)==[1,3]
            maximum=max(client_seq);contiguous=0
            while contiguous+1 in client_seq:contiguous+=1
            assert maximum==3 and contiguous==1
            naive=await asyncio.wait_for(session('replay',maximum,True),5)
            assert naive==[] and 2 not in client_seq
            recovery=await asyncio.wait_for(session('replay',contiguous,True),5)
            assert recovery==[2,3] and sorted(client_seq)==[1,2,3]
        assert deliveries==[1,3,2,3] and acks==[1,2,3]
        assert callbacks==[1,3,2] and len(client_ids)==3
        result=dict(passed=True,scope='Real local WebSocket sessions with scheduled application omission;not production chat,gateway authentication or TCP-loss simulation',
            websockets_version=version('websockets'),source_sha256=hashes,
            wire=dict(sessions=3,live_sequences=live,naive_resume_since=maximum,naive_replayed=naive,
                safe_resume_since=contiguous,recovered_sequences=recovery,all_delivery_sequences=deliveries,acks_received=acks),
            client=dict(unique_message_ids=sorted(client_ids),dedup_callbacks_in_arrival_order=callbacks,
                final_display_order=sorted(client_seq),assumes_contiguous_known_committed_sequence=True,
                persistence_across_device_crash_tested=False,exactly_once_end_to_end_proved=False),
            presence=dict(old_disconnect_by_user_removed_new_session=naive_deleted_new_session,session_scoped_delete_affected_rows=guarded,
                newer_gateway_preserved=True,actual_gateway_redis_race_tested=False,multiple_device_policy_tested=False),
            tls_auth_or_room_membership_tested=False,apns_fcm_tested=False,cassandra_hbase_tested=False,
            fixture_database_writes=True,project_database_writes=0,external_network_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:db.close()
    result['websocket_server_closed']=True;result['fixture_sqlite_closed']=True
    (E/'chat-replay-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,websockets=version('websockets'),deliveries=deliveries,acks=acks,
        naive_recovery=naive,recovery_after_contiguous_cursor=recovery,unique_client_messages=len(client_ids),presence_guard_preserved_new_session=True)))

if __name__=='__main__':asyncio.run(run())
