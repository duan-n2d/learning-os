// Execute current worker grading for every option, using the actual edited source bank.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {stripTypeScriptTypes} from 'node:module'
import vm from 'node:vm'
import {parse} from 'yaml'
const here=dirname(fileURLToPath(import.meta.url)),root=resolve(here,'..'),repo=resolve(here,'../../../..'),out=resolve(here,'runtime-evidence/foundation-question-review')
const sha=b=>createHash('sha256').update(b).digest('hex')
const source=readFileSync(resolve(repo,'worker/exam.ts'),'utf8')
const grade=source.match(/async function grade\([\s\S]*?\n\}/)?.[0]
if(!grade)throw new Error('Inspect changed worker function boundaries')
const sandbox={exports:{},parseJson:(v,f)=>{try{return JSON.parse(v)}catch{return f}},judgeText:()=>{throw new Error('External AI forbidden')},gradeEssay:()=>{throw new Error('External AI forbidden')}}
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(grade+'\nexports.grade=grade;',{mode:'strip'}),sandbox,{timeout:2000})
const raw=readFileSync(resolve(root,'questions/foundations.yaml')),doc=parse(raw.toString('utf8')),rows=[]
for(const [index,q] of doc.questions.entries()){
 const results=[]
 for(const response of [0,1,2,3,null,-1,String(q.answer)]){
  const result=await sandbox.exports.grade({}, {...q,answer:JSON.stringify(q.answer)},response,'AI Engineering')
  const expected=typeof response==='number'&&response===q.answer?1:0
  if(result.correct!==expected||result.score!==expected)throw new Error('Incorrect grading at '+index)
  results.push({response,result})
 }
 const id='s_'+createHash('sha1').update(['ai-eng',doc.domain,q.stem.trim()].join('\0')).digest('hex').slice(0,16)
 rows.push({number:index+1,id,correct_response:q.answer,results})
}
const result={passed:true,questions:rows.length,checks:rows.reduce((n,r)=>n+r.results.length,0),rows,source_sha256:sha(raw),worker_sha256:sha(readFileSync(resolve(repo,'worker/exam.ts'))),helper_sha256:sha(readFileSync(fileURLToPath(import.meta.url))),api_calls:0,database_writes:0,external_ai_calls:0}
writeFileSync(resolve(out,'worker-grading.json'),JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({passed:true,questions:result.questions,checks:result.checks}))
