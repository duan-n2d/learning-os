// Execute the actual Worker essay grade body; AI grading is an explicit stub.
import assert from 'node:assert/strict'
import { readFileSync,writeFileSync,existsSync } from 'node:fs'
import { resolve } from 'node:path'
import { createHash } from 'node:crypto'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'
import { parse } from 'yaml'
const root=resolve('content/tracks/en'),out=resolve(root,'practice/runtime-evidence/2026-12-05-approved-writing-table')
assert(!existsSync(resolve(out,'worker.json')))
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
const q=parse(readFileSync(resolve(root,'questions/writing.yaml'),'utf8')).questions[3]
const id='s_'+createHash('sha1').update(['en','writing',q.stem.trim()].join('\0')).digest('hex').slice(0,16)
assert.equal(id,'s_b83d033683a3e736')
const response=`The table compares the proportions of household waste that were recycled in three towns in 2010, 2015 and 2020.

Overall, the recycling rate rose in Town A and fell in Town B, while the figure for Town C remained unchanged. Town B had the highest rate at the beginning, but Town A ranked first by the final year.

In 2010, Town B recycled 60% of its household waste, compared with 30% in Town C and 20% in Town A. By 2015, the figure for Town B had fallen to 40%, whereas Town A had increased its rate to 35%. Town C still recorded 30%, putting it below the other two towns at that point.

In 2020, Town A reached 50%, an increase of 30 percentage points over the period. Town B dropped to 20%, a fall of 40 percentage points from its initial level. The rate in Town C was again 30%, so it finished between Town A and Town B.`
assert(response.split(/\s+/).length>=150)
const source=readFileSync('worker/exam.ts','utf8'),calls=[]
const grade=source.match(/async function grade\([\s\S]*?\n\}/)[0]
const normalize=source.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)[0]
let fail=false
const box={exports:{},parseJson:(v,f)=>{try{return JSON.parse(v)}catch{return f}},judgeText:()=>{throw Error('No AI')},gradeEssay:async(env,payload)=>{calls.push(payload);if(fail)throw Error('Fixture grader unavailable');return {score:8,feedback:'Fixture rubric delegation only; not a real IELTS score.'}}}
vm.createContext(box);vm.runInContext(stripTypeScriptTypes(normalize+'\n'+grade+'\nexports.grade=grade;',{mode:'strip'}),box)
const row={...q,answer:JSON.stringify(q.answer)}
const result=await box.exports.grade({},row,response,'IELTS 7.0+')
assert.equal(result.score,.8);assert.equal(result.correct,1)
assert.equal(calls[0].stem,q.stem);assert.equal(calls[0].rubric,q.answer);assert.equal(calls[0].response,response)
const empty=await box.exports.grade({},row,'','IELTS 7.0+')
assert.equal(empty.score,0);assert.equal(calls.length,1)
fail=true;const unavailable=await box.exports.grade({},row,response,'IELTS 7.0+')
assert.equal(unavailable.score,null);assert.equal(unavailable.correct,null)
const receipt={passed:true,id,question:q,response,response_words:response.trim().split(/\s+/).length,result,empty,unavailable,essay_calls:calls.length,worker_sha256:sha('worker/exam.ts'),question_file_sha256:sha(resolve(root,'questions/writing.yaml')),helper_sha256:sha('content/tracks/en/practice/check_approved_writing_worker.mjs'),real_AI_calls:0,real_database_writes:0,scope:'Actual grade function, rubric delegation/failure checks only; score 8/10 is a fixed stub, not a writing-quality or IELTS assessment.'}
writeFileSync(resolve(out,'worker.json'),JSON.stringify(receipt,null,2)+'\n')
console.log(JSON.stringify({passed:true,id,worker_cases:3,response_words:receipt.response_words,real_AI_calls:0}))
