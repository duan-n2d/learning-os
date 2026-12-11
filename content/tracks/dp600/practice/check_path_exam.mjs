// Exercise the current worker functions with source questions and an in-memory D1 adapter.
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import {createHash,webcrypto} from 'node:crypto'
import {dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {stripTypeScriptTypes} from 'node:module'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {parse} from 'yaml'

const here=dirname(fileURLToPath(import.meta.url)),root=resolve(here,'..'),repo=resolve(here,'../../../..')
const sha=s=>createHash('sha256').update(s).digest('hex')
const sid=(...parts)=>'s_'+createHash('sha1').update(parts.join('\0')).digest('hex').slice(0,16)
const worker=readFileSync(resolve(repo,'worker/exam.ts'),'utf8'),util=readFileSync(resolve(repo,'worker/util.ts'),'utf8')
function extract(text,name){const body=text.match(new RegExp('(?:export )?(?:async )?function '+name+'(?:<[^\\n]+>)?\\([\\s\\S]*?\\n\\}'))?.[0];assert.ok(body,name);return body.replace(/^export /,'')}
const trackSource=readFileSync(resolve(root,'track.yaml'),'utf8'),track=parse(trackSource)
const pool=[],hashes={'track.yaml':sha(trackSource),'path.yaml':sha(readFileSync(resolve(root,'path.yaml')))}
for(const name of readdirSync(resolve(root,'questions')).filter(n=>n.endsWith('.yaml'))){
  const path='questions/'+name,source=readFileSync(resolve(root,path),'utf8'),doc=parse(source);hashes[path]=sha(source)
  for(const row of doc.questions)pool.push({id:sid(track.id,doc.domain,row.stem.trim()),domain:row.domain??doc.domain,type:row.type})
}
assert.equal(pool.length,148)
const inserts=[],selects=[];let history=[]
const env={DB:{prepare(sql){let args=[];return {bind(...values){args=values;return this},
  async first(){assert.ok(sql.startsWith('SELECT id, name, kind, lang, exam FROM tracks'));assert.equal(args[0],track.id);return {...track,exam:JSON.stringify(track.exam)}},
  async all(){selects.push(sql);if(sql.startsWith('SELECT id, domain, type FROM questions'))return {results:pool};
    if(sql.includes('FROM exam_answers'))return {results:history};throw new Error('Unexpected SELECT')},
  async run(){assert.ok(sql.includes('INSERT INTO exams'));inserts.push(args);return {success:true}}}}}}
class HttpError extends Error{constructor(status,message){super(message);this.status=status}}
const sandbox={HttpError,crypto:webcrypto};vm.createContext(sandbox)
const source=['parseJson','clampInt','shuffle','uid'].map(n=>extract(util,n)).concat(['loadTrack','apportion','createExam'].map(n=>extract(worker,n))).join('\n')
vm.runInContext(stripTypeScriptTypes(source+'\nglobalThis.runFixtureExam=createExam'),sandbox)
const run=async body=>{await sandbox.runFixtureExam(env,{track_id:track.id,...body});const a=inserts.at(-1);return {id:a[0],mode:a[2],title:a[3],ids:JSON.parse(a[4]),time_limit_s:a[5],pass_pct:a[6]}}
const path=parse(readFileSync(resolve(root,'path.yaml'),'utf8')),domains=[...new Set(path.chapters.flatMap(c=>c.lessons.map(l=>l.domain)).filter(Boolean))],short=[]
for(const domain of domains){const result=await run({mode:'short',count:10,domain});assert.equal(result.ids.length,10);assert.equal(result.time_limit_s,null)
  assert.ok(result.ids.every(id=>pool.find(q=>q.id===id).domain===domain));short.push({domain,selected:10,time_limit_s:result.time_limit_s,pass_pct:result.pass_pct})}
const mocks=[]
for(let i=0;i<2;i++){const result=await run({mode:'long'});assert.equal(result.ids.length,40);assert.equal(new Set(result.ids).size,40);assert.equal(result.time_limit_s,6000);assert.equal(result.pass_pct,70)
  const counts=Object.fromEntries(track.exam.domains.map(d=>[d.id,result.ids.filter(id=>pool.find(q=>q.id===id).domain===d.id).length]));assert.deepEqual(counts,{maintain:11,prepare:19,semantic:10});mocks.push({...result,counts})}
history=[{question_id:pool[0].id,correct:0},{question_id:pool[1].id,correct:1}]
const prioritized=await run({mode:'short',count:3});assert.ok(prioritized.ids.includes(pool[0].id));assert.ok(!prioritized.ids.includes(pool[1].id))
let invalid;try{await run({mode:'short',domain:'not-a-source-domain'})}catch(e){invalid=e};assert.equal(invalid?.status,400)
const result={passed:true,scope:'Actual worker createExam/apportion/loadTrack/util functions with source pool and an in-memory D1 adapter;not browser/live D1',
  source_sha256:hashes,worker_sha256:sha(worker),util_sha256:sha(util),short_tests:short,mocks,
  observed_mock_overlap:mocks[0].ids.filter(id=>mocks[1].ids.includes(id)).length,
  history_priority_verified:true,invalid_domain_status:400,fake_exam_inserts:inserts.length,real_database_writes:0,
  browser_verified:false,seeded:false,deployed:false,full_track_complete:false}
writeFileSync(resolve(here,'runtime-evidence/path-exam-check.json'),JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({passed:true,short_domains:domains.length,mock_counts:mocks[0].counts,mock_seconds:6000,observed_mock_overlap:result.observed_mock_overlap,real_database_writes:0}))
