// General grading probe; independent of immutable receipts from earlier review batches.
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {stripTypeScriptTypes} from 'node:module'
import vm from 'node:vm'
import {parse} from 'yaml'
const bank=process.argv[2],batch=process.argv[3]
if(!bank||!batch||![bank,batch].every(x=>/^[a-z0-9-]+$/.test(x)))throw new Error('Supply bank and existing review-batch directory')
const here=dirname(fileURLToPath(import.meta.url)),root=resolve(here,'..'),repo=resolve(here,'../../../..'),out=resolve(here,'runtime-evidence',batch)
const sha=b=>createHash('sha256').update(b).digest('hex')
const source=readFileSync(resolve(repo,'worker/exam.ts'),'utf8')
const grade=source.match(/async function grade\([\s\S]*?\n\}/)?.[0],normalize=source.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)?.[0]
if(!grade||!normalize)throw new Error('Inspect changed worker function boundaries')
const essayPath=resolve(out,'essay-fixtures.json'),essayFixtures=existsSync(essayPath)?JSON.parse(readFileSync(essayPath,'utf8')):{},essayCalls=[]
let failEssay=false
const sandbox={exports:{},parseJson:(v,f)=>{try{return JSON.parse(v)}catch{return f}},judgeText:()=>{throw new Error('External AI disabled')},gradeEssay:async(_env,payload)=>{
 essayCalls.push(payload)
 if(failEssay)throw new Error('Injected grader unavailable; no external AI')
 const fixture=Object.values(essayFixtures).find(x=>x.response===payload.response)
 if(!fixture)throw new Error('Missing explicit essay fixture')
 return {score:fixture.score,feedback:fixture.feedback}
}}
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(normalize+'\n'+grade+'\nexports.grade=grade;',{mode:'strip'}),sandbox,{timeout:2000})
const raw=readFileSync(resolve(root,'questions',bank+'.yaml')),doc=parse(raw.toString('utf8')),rows=[]
for(const [index,q] of doc.questions.entries()){
 const id='s_'+createHash('sha1').update(['ai-eng',doc.domain,q.stem.trim()].join('\0')).digest('hex').slice(0,16)
 const responses=[]
 if(q.type==='single')responses.push(0,1,2,3,null,-1,String(q.answer))
 else if(q.type==='multi')for(let mask=0;mask<2**q.options.length;mask++)responses.push(q.options.map((_,i)=>i).filter(i=>mask&(1<<i)))
 else if(q.type==='text')responses.push(...q.answer,...q.answer.map(x=>'  '+x.toUpperCase()+'!  '),'')
 else if(q.type==='essay'){
  if(!essayFixtures[id])throw new Error('Supply explicit essay fixture '+id)
  responses.push(essayFixtures[id].response,'')
 }else throw new Error('Unsupported question type')
 const results=[]
 for(const response of responses){
  const result=await sandbox.exports.grade({}, {...q,answer:JSON.stringify(q.answer)},response,'AI Engineering')
  const expected=q.type==='single'?typeof response==='number'&&response===q.answer:q.type==='multi'?JSON.stringify([...response].sort((a,b)=>a-b))===JSON.stringify([...q.answer].sort((a,b)=>a-b)):response!==''
  const expectedScore=q.type==='essay'&&expected?Math.round(essayFixtures[id].score*10)/100:Number(expected)
  if(result.correct!==Number(expected)||result.score!==expectedScore)throw new Error('Incorrect grading at '+bank+'/'+(index+1))
  if(q.type==='essay'&&expected){const call=essayCalls.at(-1);if(call.stem!==q.stem||call.rubric!==q.answer||call.response!==response)throw new Error('Rubric delegation mismatch')}
  results.push({response,result})
 }
 if(q.type==='essay'){
  failEssay=true
  const result=await sandbox.exports.grade({}, {...q,answer:JSON.stringify(q.answer)},essayFixtures[id].response,'AI Engineering')
  failEssay=false
  if(result.correct!==null||result.score!==null)throw new Error('Unavailable essay grader must stay ungraded')
  results.push({response:essayFixtures[id].response,grader_failure:true,result})
 }
 rows.push({number:index+1,id,type:q.type,correct_response:q.type==='essay'?essayFixtures[id].response:q.type==='text'?q.answer[0]:q.answer,results,essay_result_is_stub:q.type==='essay'})
}
const result={passed:true,bank,questions:rows.length,checks:rows.reduce((n,r)=>n+r.results.length,0),rows,essayCalls,source_sha256:sha(raw),worker_sha256:sha(readFileSync(resolve(repo,'worker/exam.ts'))),helper_sha256:sha(readFileSync(fileURLToPath(import.meta.url))),database_writes:0,external_model_calls:0,scope:'Actual grade and normalize function bodies; essay grading is a stub, not model quality; not Worker HTTP/D1/provider integration'}
writeFileSync(resolve(out,'worker-grading.json'),JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({passed:true,questions:result.questions,checks:result.checks}))
