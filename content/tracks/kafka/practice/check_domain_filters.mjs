// Exercise current createExam with source fixtures and an in-memory DB adapter only.
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {stripTypeScriptTypes} from 'node:module'
import {parse} from 'yaml'
import vm from 'node:vm'
import assert from 'node:assert/strict'

const here=dirname(fileURLToPath(import.meta.url)),root=resolve(here,'..'),repo=resolve(here,'../../../..')
const text=readFileSync(resolve(repo,'worker/exam.ts'),'utf8')
const body=text.match(/export async function createExam\([\s\S]*?\n\}/)?.[0]
assert.ok(body,'Inspect changed worker function boundaries before re-running')
const inventory=JSON.parse(readFileSync(resolve(here,'runtime-evidence/initial-inventory.json'),'utf8'))
const pathText=readFileSync(resolve(root,'path.yaml'),'utf8')
const sha=x=>createHash('sha256').update(x).digest('hex')
const pool=[],questionHashes={}
for(const name of readdirSync(resolve(root,'questions')).filter(n=>n.endsWith('.yaml'))){
  const source=readFileSync(resolve(root,'questions',name),'utf8'),doc=parse(source)
  questionHashes['questions/'+name]=sha(source)
  for(const q of doc.questions){
    const id='s_'+createHash('sha1').update(['kafka',doc.domain,q.stem.trim()].join('\0')).digest('hex').slice(0,16)
    pool.push({id,domain:q.domain??doc.domain,type:q.type})
  }
}
const pathHash=sha(pathText)
const currentIds=new Set(pool.map(q=>q.id)),originalIds=new Set(inventory.questions.map(q=>q.id))
assert.ok([...originalIds].every(id=>currentIds.has(id)),'Existing question IDs must remain present')
assert.equal(currentIds.size,pool.length,'Question IDs must be unique across all banks')
const originalPath=parse(inventory.source_files.find(f=>f.path==='path.yaml').text)
const currentPath=parse(pathText)
const originalLessonIds=new Set(originalPath.chapters.flatMap(c=>c.lessons.map(l=>l.id)))
const currentLessonIds=new Set(currentPath.chapters.flatMap(c=>c.lessons.map(l=>l.id)))
assert.ok([...originalLessonIds].every(id=>currentLessonIds.has(id)),'Existing path lesson IDs must remain present')
assert.equal(currentPath.chapters.length,6)
const checkpointRows=currentPath.chapters.map(chapter=>{
  const last=chapter.lessons.at(-1)
  assert.equal(last.id,chapter.id+'-checkpoint',chapter.id+' checkpoint must end its chapter')
  assert.equal(last.domain,chapter.id)
  assert.equal(last.deck,'kafka-data-engineering-foundations')
  assert.equal(last.minutes,20)
  assert.equal((last.guide.match(/Tôi làm được:/g)||[]).length,6)
  return {chapter:chapter.id,checkpoint:last.id,domain:last.domain,minutes:last.minutes}
})
const currentQuestions=[]
for(const name of readdirSync(resolve(root,'questions')).filter(n=>n.endsWith('.yaml'))){
  const doc=parse(readFileSync(resolve(root,'questions',name),'utf8'))
  currentQuestions.push(...doc.questions.map(q=>({domain:q.domain??doc.domain,stem:q.stem,difficulty:q.difficulty,type:q.type,answer:q.answer,options:q.options})))
}
const normalized=currentQuestions.map(q=>q.stem.toLowerCase().normalize('NFKC').replace(/[^\p{L}\p{N}]+/gu,' ').trim())
assert.equal(new Set(normalized).size,normalized.length,'Exact normalized stems must be unique')
const track=parse(readFileSync(resolve(root,'track.yaml'),'utf8')),fakeInserts=[],selects=[]
class HttpError extends Error{constructor(status,message){super(message);this.status=status}}
const sandbox={HttpError,loadTrack:async()=>({...track,exam:null}),parseJson:(v,f)=>{try{return JSON.parse(v)}catch{return f}},
  clampInt:(v,min,max,f)=>Math.max(min,Math.min(max,Number.isFinite(Number(v))?Math.floor(Number(v)):f)),
  shuffle:xs=>[...xs],uid:()=>`fixture-exam-${fakeInserts.length+1}`}
const env={DB:{prepare(sql){let values=[];return {bind(...args){values=args;return this},
  async all(){selects.push(sql);if(sql.startsWith('SELECT id, domain, type FROM questions'))return {results:pool};
    if(sql.includes('FROM exam_answers'))return {results:[]};throw new Error('Unexpected fixture SELECT')},
  async run(){assert.ok(sql.includes('INSERT INTO exams'));fakeInserts.push({sql,values});return {success:true}}}}}}
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(body.replace(/^export /,'')+'\nglobalThis.createFixtureExam=createExam'),sandbox)
const domains=[...new Set(parse(pathText).chapters.flatMap(c=>c.lessons.map(l=>l.domain)).filter(Boolean))],rows=[]
for(const domain of domains){
  const matching=pool.filter(q=>q.domain===domain)
  assert.ok(matching.length>=10,domain+' needs at least 10 source questions')
  const bank=currentQuestions.filter(q=>q.domain===domain)
  assert.equal(bank.length,10,domain+' bank must match the checkpoint size')
  assert.deepEqual([1,2,3].map(n=>bank.filter(q=>q.difficulty===n).length),[4,4,2],domain+' difficulty target')
  assert.equal(bank.filter(q=>q.type==='multi').length,1,domain+' should include one multi-select')
  const positions=bank.filter(q=>q.type==='single').map(q=>q.answer)
  assert.equal(new Set(positions).size,4,domain+' must vary correct answer positions')
  const before=fakeInserts.length;await sandbox.createFixtureExam(env,{track_id:'kafka',mode:'short',count:10,domain})
  assert.equal(fakeInserts.length,before+1);assert.equal(JSON.parse(fakeInserts.at(-1).values[4]).length,10)
  const selected=JSON.parse(fakeInserts.at(-1).values[4])
  assert.ok(selected.every(id=>matching.some(q=>q.id===id)),domain+' selector returned an out-of-domain ID')
  rows.push({domain,source_questions:matching.length,status:200,selected_questions:10})}
for(const domain of ['kafka-foundations',undefined]){
  const before=fakeInserts.length;await sandbox.createFixtureExam(env,{track_id:'kafka',mode:'short',count:10,domain})
  assert.equal(fakeInserts.length,before+1);assert.equal(JSON.parse(fakeInserts.at(-1).values[4]).length,10)
  rows.push({domain:domain??'(no filter)',status:200,selected_questions:10})}
const result={passed:true,scope:'Actual worker createExam body with current Kafka source pool;not a browser/button reproduction or live D1 test',
  worker_source_sha256:sha(text),question_source_sha256:questionHashes,path_source_sha256:pathHash,rows,
  original_question_ids_preserved:originalIds.size,added_question_ids:pool.length-originalIds.size,
  original_question_ids:[...originalIds].sort(),all_current_question_ids:[...currentIds].sort(),
  original_path_lesson_ids_preserved:originalLessonIds.size,added_checkpoint_lessons:checkpointRows,empty_path_filters:0,
  original_path_lesson_ids:[...originalLessonIds].sort(),all_current_path_lesson_ids:[...currentLessonIds].sort(),
  fake_exam_inserts:fakeInserts.length,real_database_writes:0,external_api_calls:0,
  full_track_complete:false,seeded:false,deployed:false}
writeFileSync(resolve(here,'runtime-evidence/domain-filter-check.json'),JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({passed:true,stage_domains:domains.length,stage_domains_with_10_questions:rows.filter(r=>domains.includes(r.domain)&&r.status===200).length,exact_stem_duplicates:0,real_database_writes:0}))
