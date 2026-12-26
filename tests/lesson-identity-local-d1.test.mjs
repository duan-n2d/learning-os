import {Miniflare,convertV4MiniflareOptions} from 'miniflare';
import {build} from 'esbuild';
import {execFileSync} from 'node:child_process';
import {readFileSync,unlinkSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {randomUUID} from 'node:crypto';
import {resolve} from 'node:path';
import {parse} from 'yaml';
import assert from 'node:assert/strict';
const old='862120db918cc0949888caf547a4aaf14153f439';
const wrapper=`
import {learnApi as current} from './worker/learn';
import {app as full} from './worker/index';
import {learnApi as old} from 'qa-old-learn';
for(const app of [current,old]) app.onError((e,c)=>c.json({error:e.message},e.status??500));
export default {async fetch(req,env,ctx){const u=new URL(req.url); if(u.pathname==='/api/tracks')return full.fetch(req,env,ctx); const rollback=u.pathname.startsWith('/old/');u.pathname=u.pathname.replace(/^\\/(old|new)/,'');return (rollback?old:current).fetch(new Request(u,req),env,ctx)}};
`;
const packed=await build({stdin:{contents:wrapper,resolveDir:process.cwd(),loader:'ts'},plugins:[{name:'exact-old-worker',setup(b){b.onResolve({filter:/^qa-old-learn$/},()=>({path:'old',namespace:'fixture'}));b.onLoad({filter:/.*/,namespace:'fixture'},()=>({contents:execFileSync('git',['show',old+':worker/learn.ts'],{encoding:'utf8'}),loader:'ts',resolveDir:resolve('worker')}))}}],bundle:true,format:'esm',platform:'browser',write:false});
const mf=new Miniflare(convertV4MiniflareOptions({workers:[{name:'qa',modules:true,script:packed.outputFiles[0].text,compatibilityDate:'2026-11-01',compatibilityFlags:['nodejs_compat'],d1Databases:{DB:'synthetic-local-lesson-identity',EMPTY:'synthetic-local-no-ledger'},bindings:{APP_TOKEN:'synthetic-test-token'}}]}));
try{
const db=await mf.getD1Database('DB');
const migrations=JSON.parse(execFileSync('python',['-B','-c',`
import sqlite3,pathlib,json
result=[]
for p in sorted(pathlib.Path('migrations').glob('*.sql')):
 s=''; stmts=[]
 for c in p.read_text(encoding='utf-8'):
  s+=c
  if c==';' and sqlite3.complete_statement(s):
   stmts.append(s.strip());s=''
 result.append([p.name,stmts])
print(json.dumps(result))
`],{encoding:'utf8'}));
for(const [name,stmts] of migrations){await db.batch(stmts.map(s=>db.prepare(s)));console.log('MIGRATION',name,'PASS')}
const run=(sql,...args)=>db.prepare(sql).bind(...args).run();
const first=(sql,...args)=>db.prepare(sql).bind(...args).first();
const all=async(sql,...args)=>(await db.prepare(sql).bind(...args).all()).results;
async function request(path,method='GET',body){const res=await mf.dispatchFetch('http://local.test'+path,{method,headers:{'content-type':'application/json',authorization:'Bearer synthetic-test-token'},...(body?{body:JSON.stringify(body)}:{})});return {status:res.status,body:await res.json()};}
// The actual emitted sql (not a reimplemented fixture guard) must begin with admission.
const emitted=[];
const emptyDb=await mf.getD1Database('EMPTY');
for(const scoped of [false,true]){
 const out=resolve(tmpdir(),`learning-os-seed-${randomUUID()}.sql`);
 try {
  execFileSync(process.execPath,['scripts/seed.mjs','--emit-sql',out,...(scoped?['--lesson-chat-only']:[])],{encoding:'utf8'});
  const sql=readFileSync(out,'utf8');
  const guard=sql.split('\n')[0];
  assert.match(guard,/^SELECT .*revision_seed_admission;$/);
  assert.equal((await first(guard)).revision_seed_admission,1);
  assert.equal((await first(guard)).revision_seed_admission,1);
  await assert.rejects(()=>emptyDb.prepare(guard).first(),/no such table/i);
  assert.match(sql.slice(guard.length),/INSERT INTO learn_lessons/);
  if(!scoped)assert.match(sql,/DELETE FROM learn_lessons/);
  emitted.push(guard);
 } finally { try{unlinkSync(out)}catch(e){if(e.code!=='ENOENT')throw e} }
}
// This isolated schema marker exercises the conservative card-ledger presence fence.
await run('CREATE TABLE card_revision_activation (fixture INTEGER)');
for(const guard of emitted)await assert.rejects(()=>first(guard),/integer overflow/i);
await run('DROP TABLE card_revision_activation');
const f='content/tracks/zh/learn/hsk2-r1-01.yaml';
const A=parse(execFileSync('git',['show','65fdbf6:'+f],{encoding:'utf8'})),B=parse(readFileSync(f,'utf8'));
function data(L){const nodes=L.diagram?.nodes??[],edges=L.diagram?.edges??[];return JSON.stringify({learn:(L.learn??[]).map(String),diagram:nodes.length?{nodes,edges}:null,steps:L.steps.map(st=>({title:String(st.title),tag:st.tag??null,body:String(st.body),key:st.key??null,note:st.note??null,show:st.show??null,flow:st.flow??[],focus:st.focus??[]})),check:L.check.map(c=>({q:String(c.q),options:c.options.map(String),answer:c.answer,why:c.why??''}))});}
assert.notEqual(JSON.stringify(A.check),JSON.stringify(B.check));
const id='zh/hsk2-r1-01', successor=id+'-v2', path='/learn/'+id, next='/learn/'+successor;
await run("INSERT INTO tracks(id,kind,name,source,created_at) VALUES('zh','language','Synthetic Chinese','seed',0)");
await run("INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,source,created_at) VALUES(?,'zh','hsk2-r1-01','fixture','Synthetic HSK',?,?,'seed',1)",id,A.steps.length,data(A));
const before=(await request('/new'+path)).body, practice={response:'Synthetic attempt',reflection:'',self_scores:[1,1,1,1]};
assert.equal((await request('/new'+path+'/progress','PUT',{revision:before.revision,step:2,done:true,quiz_score:80,checked:[0]})).status,200);
assert.equal((await request('/old'+path+'/attempts','POST',practice)).status,201);
const history=async()=>JSON.stringify([await first('SELECT * FROM learn_lessons WHERE id=?',id),await first('SELECT * FROM learn_progress WHERE lesson_id=?',id),await all('SELECT * FROM practice_attempts WHERE lesson_id=?',id)]);
const snapshot=await history();
const summary=async()=>{const tr=await request('/api/tracks');assert.equal(tr.status,200);return tr.body.find(t=>t.id==='zh')};
assert.equal((await summary()).learn_total,1);
assert.equal((await summary()).learn_done,1);
const activate='INSERT INTO lesson_revision_activation VALUES(?,?,?,?,?,?,?)';
const args=[id,successor,'hsk2-r1-01-v2',data(A),data(B),B.steps.length,123];
assert.equal((await request('/new'+next)).status,404);
assert.equal((await request('/old'+next)).status,404);
await run("INSERT INTO learn_lessons(id,track_id,slug,chapter,title,steps,data,created_at) VALUES(?,'zh','hsk2-r1-01-v2','fixture','preexisting',?,?,1)",successor,B.steps.length,data(B));
await assert.rejects(()=>run(activate,...args),/invalid lesson revision receipt/);
assert.equal((await first('SELECT count(*) n FROM lesson_revision_activation')).n,0);
await run('DELETE FROM learn_lessons WHERE id=?',successor);
await assert.rejects(()=>run(activate,id,'zh/no-index','no-index',data(A),data(B),B.steps.length,123),/search receipt/);
assert.equal((await first('SELECT count(*) n FROM lesson_revision_activation')).n,0);
assert.equal(await history(),snapshot);
await run("CREATE TRIGGER injected BEFORE INSERT ON lesson_step_documents WHEN NEW.lesson_id='"+successor+"' BEGIN SELECT RAISE(ABORT,'interrupted'); END");
await assert.rejects(()=>run(activate,...args),/interrupted/);
assert.equal((await first('SELECT count(*) n FROM lesson_revision_activation')).n,0);
assert.equal((await request('/new'+next)).status,404);
await run('DROP TRIGGER injected');
const raced=await Promise.allSettled([run(activate,...args),run(activate,...args)]);
assert.deepEqual(raced.map(r=>r.status),['fulfilled','fulfilled']);
assert.equal((await first('SELECT count(*) n FROM lesson_revision_activation')).n,1);
assert.equal((await run(activate,...args)).meta.changes,0);
assert.equal(await history(),snapshot);
const protectedRows=async()=>JSON.stringify([await all('SELECT * FROM learn_lessons ORDER BY id'),await all('SELECT * FROM lesson_revision_activation'),await all('SELECT * FROM learn_progress'),await all('SELECT * FROM practice_attempts'),await all('SELECT * FROM lesson_step_documents ORDER BY lesson_id,step_index')]);
const protectedBefore=await protectedRows();
for(const guard of emitted){
 await assert.rejects(()=>first(guard),/integer overflow/i);
 assert.equal(await protectedRows(),protectedBefore);
}
console.log('Actual full/scoped seed admission PASS: empty receipt ledger admits; activated receipt rejects before mutation.');
const current=(await request('/new'+next)).body;
assert.equal(current.quiz_score,null);assert.equal(current.step,0);
assert.equal((await summary()).learn_total,1);
assert.equal((await summary()).learn_done,0);
assert.notEqual(current.revision,before.revision);
for(const version of ['old','new']){
 const archived=await request('/'+version+path);
 assert.equal(archived.status,200);
 assert.equal(archived.body.quiz_score,80);
 assert.deepEqual(archived.body.check, before.check);
}
assert.deepEqual((await request('/new/learn?track=zh')).body.map(l=>l.id),[successor]);
assert.equal((await request('/old/learn?track=zh')).body.length,2,'rollback availability floor');
assert.equal((await first('SELECT count(*) n FROM lesson_step_documents WHERE lesson_id=?',id)).n,0);
assert.equal((await first('SELECT count(*) n FROM lesson_step_documents WHERE lesson_id=?',successor)).n,B.steps.length);
for(const version of ['old','new']){
 const hits=await request('/'+version+'/learn/search?track=zh&q=HSK');
 assert.equal(hits.status,200);assert(hits.body.some(h=>h.lesson_id===successor));assert(hits.body.every(h=>h.lesson_id!==id));
}
for(const version of ['new','old']){
 const status=version==='new'?409:500;
 assert.equal((await request('/'+version+path+'/progress','PUT',{quiz_score:1})).status,status);
 assert.equal((await request('/'+version+path+'/attempts','POST',practice)).status,status);
}
assert.equal((await request('/new'+next+'/progress','PUT',{revision:before.revision,quiz_score:1})).status,409);
assert.equal((await request('/new'+next+'/attempts','POST',{...practice,revision:before.revision})).status,409);
assert.equal((await request('/new'+next+'/progress','PUT',{revision:current.revision,done:true,quiz_score:100})).status,200);
assert.equal((await request('/new'+next+'/attempts','POST',{...practice,revision:current.revision})).status,201);
assert.equal((await summary()).learn_total,1);
assert.equal((await summary()).learn_done,1);
// Workerd's default recursive_triggers=0 is precisely the REPLACE bypass regression.
assert.equal((await first('PRAGMA recursive_triggers')).recursive_triggers,0);
const archivedAttempt=await first('SELECT id FROM practice_attempts WHERE lesson_id=?',id);
const activeAttempt=await first('SELECT id FROM practice_attempts WHERE lesson_id=?',successor);
await assert.rejects(()=>run("INSERT OR REPLACE INTO practice_attempts(id,lesson_id,response,reflection,created_at) VALUES(?,?, 'overwrite', '', 1)",archivedAttempt.id,successor),/archived lesson/);
await assert.rejects(()=>run("UPDATE OR REPLACE practice_attempts SET id=? WHERE id=?",archivedAttempt.id,activeAttempt.id),/archived lesson/);
await assert.rejects(()=>run("INSERT OR REPLACE INTO learn_progress(lesson_id,step,done,updated_at) VALUES(?,0,0,1)",id),/archived lesson/);
await run("INSERT OR REPLACE INTO practice_attempts(id,lesson_id,response,reflection,created_at) VALUES(?,?, 'active replacement', '', 1)",activeAttempt.id,successor);
assert.equal((await first('SELECT response FROM practice_attempts WHERE id=?',activeAttempt.id)).response,'active replacement');
assert.equal(await history(),snapshot);
for(const target of [id,successor]){
 await assert.rejects(()=>run('DELETE FROM learn_lessons WHERE id=?',target),/protected lesson/);
 await assert.rejects(()=>run("UPDATE learn_lessons SET data='{}' WHERE id=?",target),/protected lesson/);
 await assert.rejects(()=>run('INSERT OR REPLACE INTO learn_lessons SELECT * FROM learn_lessons WHERE id=?',target),/protected lesson/);
}
await assert.rejects(()=>run("DELETE FROM tracks WHERE id='zh'"),/protected lesson|FOREIGN KEY/);
await assert.rejects(()=>run("UPDATE lesson_revision_activation SET activated_at=456 WHERE old_id=?",id),/immutable lesson receipt/);
await assert.rejects(()=>run("DELETE FROM lesson_revision_activation WHERE old_id=?",id),/immutable lesson receipt/);
await assert.rejects(()=>run(activate,...args.slice(0,6),456),/invalid lesson revision receipt/);
assert.equal(await history(),snapshot);
assert.deepEqual(await all('PRAGMA foreign_key_check'),[]);
console.log('PASS atomic activation, exact replay, source/search receipts, historical old route, archived writes blocked in both workers, new revision writes, seed mutation guards, FK; rollback list still includes archived identity');
}finally{await mf.dispose()}
