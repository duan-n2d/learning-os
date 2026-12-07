// Exercise the actual worker grade/normalize bodies with current YAML;no API or D1.
import { readFileSync,writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { resolve,dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'
const here=dirname(fileURLToPath(import.meta.url)),repo=resolve(here,'../../../..'),root=resolve(here,'..'),out=resolve(here,'runtime-evidence')
const hash=s=>createHash('sha256').update(s).digest('hex')
const chain=JSON.parse(readFileSync(resolve(out,'bank-chain-check.json'),'utf8'))
if(!chain.passed)throw new Error('Run check_bank_chain.py before grading the current sources')
const source=readFileSync(resolve(repo,'worker/exam.ts'),'utf8')
const normalizeSource=source.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)?.[0]
const gradeSource=source.match(/async function grade\([\s\S]*?\n\}/)?.[0]
if(!normalizeSource||!gradeSource)throw new Error('Worker function boundaries changed;inspect before running')
const essayCalls=[],textCalls=[]
const sandbox={exports:{},parseJson:(v,fallback)=>{try{return JSON.parse(v)}catch{return fallback}},judgeText:async()=>{textCalls.push(true);throw new Error('External model disabled in this probe')},gradeEssay:async(_env,payload)=>{essayCalls.push(payload);return {score:8,feedback:'Fixture kiểm tra luồng rubric;không phải điểm AI thật.'}}}
vm.createContext(sandbox)
const js=stripTypeScriptTypes(normalizeSource+'\n'+gradeSource+'\nexports.grade=grade;exports.normalize=normalize;', {mode:'strip'})
vm.runInContext(js,sandbox,{timeout:2000})
const rows=[],source_sha256={}
const essaySamples=[
 'Liebe Lena, vielen Dank für deine Einladung zur Geburtstagsfeier am Samstag. Leider kann ich nicht kommen, weil ich an diesem Tag arbeiten muss. Hast du am Sonntag Zeit? Wir könnten zusammen frühstücken und danach spazieren gehen. Ich wünsche dir eine schöne Feier und viel Spaß mit deinen Gästen! Liebe Grüße An',
 'Hallo Katrin, am Wochenende war ich bei Freunden in einer anderen Stadt. Wir haben ein kleines Museum besucht. Das Wetter war leider regnerisch und ziemlich kühl, aber das war kein Problem. Die Ausstellung war interessant und das Wochenende hat mir sehr gut gefallen. Wie war dein Wochenende? Viele Grüße An',
 'Sehr geehrte Damen und Herren, ich habe ein Zimmer in Ihrem Hotel gebucht. Leider ist es dort sehr laut und die Heizung funktioniert nicht. Deshalb ist es im Zimmer auch ziemlich kalt. Könnten Sie mir bitte ein anderes Zimmer geben? Vielen Dank für Ihre Hilfe. Mit freundlichen Grüßen An',
]
for(const domain of ['grammar','vocabulary','reading','writing']){
 const file=resolve(root,'questions',domain+'.yaml'),raw=readFileSync(file);source_sha256[domain]=hash(raw)
 if(source_sha256[domain]!==chain.source_sha256[domain])throw new Error('Source changed since validated chain: '+domain)
 for(const [i,q] of parse(raw.toString('utf8')).questions.entries()){
  const id='s_'+createHash('sha1').update(['de',domain,q.stem.trim()].join('\0')).digest('hex').slice(0,16)
  const model={...q,answer:JSON.stringify(q.answer)}
  const good=q.type==='single'?q.answer:q.type==='multi'?[...q.answer].reverse():q.type==='text'?q.answer[0]:(chain.essay_fixtures[id]?.response??essaySamples[i])
  if(q.type==='essay'&&typeof good!=='string')throw new Error('Missing explicit essay practice fixture '+id)
  const bad=q.type==='single'?(q.answer+1)%q.options.length:q.type==='multi'?q.options.map((_,n)=>n).filter(n=>!q.answer.includes(n)):q.type==='text'?'':'zu kurz'
  const good_result=await sandbox.exports.grade({},model,good,'Tiếng Đức'),bad_result=await sandbox.exports.grade({},model,bad,'Tiếng Đức')
  if(good_result.correct!==1||bad_result.correct!==0)throw new Error('Unexpected grading '+domain+'/'+(i+1))
  if(q.type==='essay'){
   const call=essayCalls.at(-1);if(call.stem!==q.stem||call.rubric!==q.answer||call.response!==good)throw new Error('Rubric delegation mismatch')
   if(good_result.score!==0.8)throw new Error('Essay score normalization changed')
  }
  const variants=[]
  if(q.type==='text')for(const value of q.answer){const response=' “'+value.toUpperCase()+'. ” ';const result=await sandbox.exports.grade({},model,response,'Tiếng Đức');if(result.correct!==1)throw new Error('Normalization failure');variants.push({response,result})}
  rows.push({domain,row:i+1,id,type:q.type,good_response:good,bad_response:bad,good_result,bad_result,variants})
 }
}
const essayCount=rows.filter(r=>r.type==='essay').length
if(rows.length!==chain.current_questions||essayCalls.length!==essayCount||essayCount!==chain.essay_count||textCalls.length!==0)throw new Error('Coverage or unplanned text-model call')
if(sandbox.exports.normalize('müde')===sandbox.exports.normalize('mude'))throw new Error('Normalizer removed an umlaut')
const result={passed:true,worker_source_sha256:hash(source),source_sha256,rows,questions:125,objective_questions:122,essay_rubric_delegations:3,main_grading_calls:250,extra_text_variant_calls:rows.reduce((n,r)=>n+r.variants.length,0),external_api_calls:0,database_writes:0,scope:'Actual worker grade/normalize bodies transpiled in a VM;parseJson supplied for JSON inputs;essay model stub records rubric delivery and returns a fixture score;no AI quality evaluation',limits:['Correctness here means agreement with authored answer keys,not independent linguistic correctness.','Ten proposed stem fixes remain unapplied.','Essay scoring quality and live AI/provider/server integration were not tested.']}
Object.assign(result,{questions:rows.length,objective_questions:rows.length-essayCount,essay_rubric_delegations:essayCount,main_grading_calls:rows.length*2,appended_essay_fixtures:Object.keys(chain.essay_fixtures).length})
writeFileSync(resolve(out,'bank-worker-grading-check.json'),JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({passed:true,questions:rows.length,main_grading_calls:rows.length*2,essay_rubric_delegations:essayCount,external_api_calls:0}))
