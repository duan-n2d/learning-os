/** Characterize actual getExam/checkAnswer against disposable SQLite; no D1/AI. */
import assert from 'node:assert/strict'
import { DatabaseSync } from 'node:sqlite'
import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { resolve, join } from 'node:path'
import { getExam, checkAnswer } from '../../../../worker/exam.ts'

const root=resolve(process.argv[2] || '.')
const dir=join(root,'content/tracks/ai-eng/practice/runtime-evidence/published-question-contract-03')
const output=join(dir,'worker-history.json')
assert(!existsSync(output),'Do not overwrite an existing receipt.')
const input=JSON.parse(readFileSync(join(dir,'source-contracts.json'),'utf8'))
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
assert.equal(sha(join(root,'worker/exam.ts')),input.worker_sha256)
for(const [name,h] of Object.entries(input.local_question_file_sha256))assert.equal(sha(join(root,'content/tracks/ai-eng/questions',name)),h)
let networkCalls=0
globalThis.fetch=()=>{networkCalls++;throw Error('Network forbidden in this reproduction')}
const seedSource=readFileSync(join(root,'scripts/seed.mjs'),'utf8')
const positional=seedSource.match(/^const POSITIONAL = .+$/m)[0]
const start=seedSource.indexOf('      let answer = x.type')
const end=seedSource.indexOf('      sql.push(',start)
assert(start>0 && end>start)
const transform=new Function('x','t','fileDomain','hash',positional+';let opts=x.options?x.options.map(String):null;'+seedSource.slice(start,end)+';return {...x,id,options:opts,answer};')
const hash=(...parts)=>createHash('sha1').update(parts.join('\0')).digest('hex').slice(0,16)
const seeded=(q,item)=>{const r=transform(q,{id:'ai-eng'},item.id_anchor,hash);assert.equal(r.id,item.id);return r}
const rows=[]
function responses(q){
  if(q.type==='single')return q.options.map((_,i)=>i)
  if(q.type==='multi')return Array.from({length:2**q.options.length},(_,n)=>q.options.flatMap((_,i)=>n&(1<<i)?[i]:[]))
  return []
}
function correct(q,response){return q.type==='single'?response===q.answer:JSON.stringify([...response].sort())===JSON.stringify([...q.answer].sort())}
function selected(q,response){return (Array.isArray(response)?response:[response]).map(i=>q.options[i]??null)}
for(const item of input.rows){
  const before=seeded(item.before,item),after=seeded(item.after,item)
  if(!['single','multi'].includes(before.type)||before.type!==after.type)continue
  const sql=new DatabaseSync(':memory:')
  sql.exec(readFileSync(join(root,'migrations/0001_init.sql'),'utf8'))
  // D1's numbered parameters are expanded to positional parameters for node:sqlite.
  // The query text/values otherwise come directly from the production functions.
  const env={DB:{prepare(query){return {bind(...values){
    const args=[];const text=query.replace(/\?(\d+)/g,(_,n)=>{args.push(values[Number(n)-1]);return '?'})
    const stmt=sql.prepare(text)
    return {async first(){return stmt.get(...args)??null},async all(){return {results:stmt.all(...args)}},async run(){return stmt.run(...args)}}
  }}}}}
  sql.prepare('INSERT INTO tracks(id,kind,name,source,created_at) VALUES(?,?,?,?,?)').run('ai-eng','tech','Fixture track','seed',1)
  function setQuestion(q){sql.prepare('INSERT INTO questions(id,track_id,domain,type,stem,options,answer,explanation,difficulty,source,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET type=excluded.type,options=excluded.options,answer=excluded.answer,explanation=excluded.explanation,difficulty=excluded.difficulty').run(item.id,'ai-eng',item.bank,q.type,q.stem,JSON.stringify(q.options),JSON.stringify(q.answer),q.explanation,q.difficulty,'seed',1)}
  function exam(id,mode,done=false){sql.prepare('INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at) VALUES(?,?,?,?,?,?,?)').run(id,'ai-eng',mode,'Fixture exam',JSON.stringify([item.id]),Date.now(),done?Date.now():null)}
  setQuestion(before)
  const samples=[]
  for(const [i,response] of responses(before).entries()){
    const id='old-'+i;exam(id,'short')
    const graded=await checkAnswer(env,id,item.id,response)
    assert.equal(graded.correct,correct(before,response))
    const live=await getExam(env,id)
    assert.deepEqual(live.questions[0].options,before.options)
    assert.deepEqual(live.answers[0].response,response)
    const history='done-'+i;exam(history,'long',true)
    sql.prepare('INSERT INTO exam_answers(exam_id,question_id,response,correct,score) VALUES(?,?,?,?,?)').run(history,item.id,JSON.stringify(response),graded.correct?1:0,graded.score)
    samples.push({response,original_correct:graded.correct,original_selected:selected(before,response),old_exam:id,history_exam:history})
  }
  setQuestion(after)
  for(const [i,sample] of samples.entries()){
    for(const examId of [sample.old_exam,sample.history_exam]){
      const view=await getExam(env,examId)
      assert.deepEqual(view.questions[0].options,after.options)
      assert.deepEqual(view.questions[0].answer,after.answer)
      assert.deepEqual(view.answers[0].response,sample.response)
      assert.equal(view.answers[0].correct,sample.original_correct)
    }
    const id='new-'+i;exam(id,'short')
    // An old, ungraded numeric response survives until the payload is updated.
    sql.prepare('INSERT INTO exam_answers(exam_id,question_id,response) VALUES(?,?,?)').run(id,item.id,JSON.stringify(sample.response))
    const current=await checkAnswer(env,id,item.id,sample.response)
    assert.equal(current.correct,correct(after,sample.response))
    sample.current_selected=selected(after,sample.response)
    sample.selected_text_drift=JSON.stringify(sample.original_selected)!==JSON.stringify(sample.current_selected)
    sample.current_grade_for_same_response=current.correct
    sample.grade_drift=sample.original_correct!==current.correct
  }
  rows.push({id:item.id,bank:item.bank,number:item.published_number,seeded_before:before,seeded_after:after,contract_changed:item.contract_fields.length>0,response_cases:samples.length,samples})
  sql.close()
}
assert.equal(networkCalls,0)
const affected=rows.filter(r=>r.contract_changed),controls=rows.filter(r=>!r.contract_changed)
assert.equal(affected.length,46)
assert(controls.length>0 && controls.every(r=>r.samples.every(s=>!s.selected_text_drift&&!s.grade_drift)))
const result={passed:true,scope:'Actual worker getExam/checkAnswer with initial real schema and disposable in-memory SQLite. No HTTP/UI/D1 test or production-data assessment.',worker_sha256:input.worker_sha256,seed_helper_sha256:sha(join(root,'scripts/seed.mjs')),seed_option_transform:'Exact current seed block executed for before and after; domain anchor and IDs asserted.',helper_sha256:sha(join(root,'content/tracks/ai-eng/practice/check_exam_history_contract_v3.mjs')),matching_selectable_questions:rows.length,affected_questions:affected.length,control_questions:controls.length,response_cases:rows.reduce((n,r)=>n+r.response_cases,0),questions_with_selected_text_drift:affected.filter(r=>r.samples.some(s=>s.selected_text_drift)).length,questions_with_grade_drift:affected.filter(r=>r.samples.some(s=>s.grade_drift)).length,graded_history_and_pending_short_checks:true,network_calls:networkCalls,production_database_writes:0,question_source_changes:0,seeded:false,deployed:false,rows}
writeFileSync(output,JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({...result,rows:undefined}))
