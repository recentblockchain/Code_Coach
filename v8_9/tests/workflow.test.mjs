import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import fs from 'node:fs';
import app from '../src/server.mjs';
import {assess,labs,languages,basicOutputLanguages} from '../src/engine.mjs';
import {curriculum} from '../src/curriculum.mjs';
import {syllabi,syllabusMarkdown} from '../src/syllabi.mjs';
import {tutor} from '../src/ai.mjs';
import {xlsx,pdf} from '../src/reports.mjs';
function database(){const sql=new DatabaseSync(':memory:');sql.exec(fs.readFileSync(new URL('../drizzle/0000_classroom.sql',import.meta.url),'utf8'));return {prepare(q){return {bind(...p){const t=sql.prepare(q);return {first:async()=>t.get(...p)??null,all:async()=>({results:t.all(...p)}),run:async()=>({meta:{changes:Number(t.run(...p).changes)}})}}}}}}
function fixture(){const env={DB:database()};async function request(path,{uid='owner',demo=false,data,csrf=true}={}){const headers={...(uid?{'oai-authenticated-user-id':uid}:{}),'x-codecoach-demo':demo?'1':'0'};if(data!==undefined)Object.assign(headers,{'content-type':'application/json',...(csrf?{'origin':'https://private.example','x-codecoach-request':'1'}:{})});const req=new Request('https://private.example/api/'+path,{method:data===undefined?'GET':'POST',headers,...(data===undefined?{}:{body:JSON.stringify(data)})});const res=await app.fetch(req,env);return {res,body:res.headers.get('content-type')?.includes('json')?await res.json():null}}
return {env,request}}
test('six starter labs use restricted trace; deliberate error is detected',()=>{for(const l of labs.slice(0,6)){const r=assess(l.starter,l.lang,l.expected);if(l.id==='p3')assert.equal(r.findings[0].code,'zero_divisor');else assert.equal(r.contract,'matched');assert.ok(r.trace.length)}});
test('contract mismatch vs unsupported language',()=>{assert.equal(assess('print(3)','Python','4\n').contract,'mismatched');assert.equal(assess('import os\nos.system("unsafe")','Python','').status,'abstained');assert.equal(assess('for x in range(2): print(x)','Python','').status,'abstained');assert.equal(assess('x = 1 / 2\nprint(x)','Python','0.5\n').status,'abstained')});
test('undefined variables, zero and C++ signed integer division',()=>{assert.equal(assess('print(a)','Python').findings[0].code,'undefined_variable');assert.equal(assess('print(8 / 0)','Python').status,'defect');assert.equal(assess('int main() {\n std::cout << -7 / 3 << std::endl;\n}', 'C++').output,'-2\n')});
test('identity, role, and CSRF protection',async()=>{let {request}=fixture();assert.equal((await request('state',{uid:null})).res.status,401);assert.equal((await request('state')).body.role,'instructor');assert.equal((await request('state',{uid:'intruder'})).body.role,'learner');assert.equal((await request('state',{uid:'intruder',demo:true})).res.status,403);assert.equal((await request('classes',{data:{title:'Test'},csrf:false})).res.status,403);assert.equal((await request('classes',{uid:'intruder',data:{title:'Test'}})).res.status,403)});
test('instructor and learner end-to-end; cross-scope denied; no auto grade; report authorization',async()=>{const {request}=fixture();await request('state');let c=(await request('classes',{data:{title:'Python'}})).body;assert.equal(c.code.length,16);let aid=(await request('assignments',{data:{class_id:c.id,title:'Output',prompt:'Print 4',expected:'4\n',starter:'print(3)',lang:'Python'}})).body.id;assert.equal((await request('submit',{uid:'outsider',data:{assignment_id:aid,source:'print(4)'}})).res.status,404);assert.equal((await request('join',{demo:true,data:{code:c.code,alias:'Test Learner'}})).res.status,200);assert.equal((await request('state',{demo:true})).body.assignments.length,1);let sub=await request('submit',{demo:true,data:{assignment_id:aid,source:'print(4)'}});assert.equal(sub.res.status,201);assert.equal(sub.body.score,null);assert.equal(sub.body.evidence.contract,'matched');assert.equal((await request('review',{demo:true,data:{submission_id:sub.body.id,score:100,feedback:'Great'}})).res.status,403);assert.equal((await request('review',{data:{submission_id:sub.body.id,score:95,feedback:'Explain output.'}})).res.status,200);assert.equal((await request('state',{demo:true})).body.submissions[0].score,95);assert.equal((await request('state',{uid:'outsider'})).body.submissions.length,0);for(const f of ['xlsx','pdf']){let r=await request('report?format='+f,{demo:true});assert.equal(r.res.status,200);let bytes=new Uint8Array(await r.res.arrayBuffer());assert.ok(bytes.length>100);fs.mkdirSync(new URL('../test-artifacts/',import.meta.url),{recursive:true});fs.writeFileSync(new URL('../test-artifacts/progress.'+f,import.meta.url),bytes)}});
test('consent and no key uses labeled local fallback without traffic',async()=>{let hits=0;const t=async()=>{hits++;throw Error()};let r=await tutor({},'print(3)',assess('print(3)','Python','4\n'),'Print 4',true,t);assert.equal(r.mode,'deterministic');assert.equal(hits,0);r=await tutor({OPEN_MODEL_API_KEY:'test',OPEN_MODEL_ID:'test'},'print(3)',assess('print(3)','Python','4\n'),'Print 4',false,t);assert.equal(hits,0)});
test('three live-adapter stages tested with mocked transport; reject invalid verifier',async()=>{const env={OPEN_MODEL_API_KEY:'fixture-only',OPEN_MODEL_ID:'model-fixture'},rc=assess('print(3)','Python','4\n');let count=0;const tr=async(url,opt)=>{assert.equal(url,'https://openrouter.ai/api/v1/chat/completions');assert.ok(opt.headers.Authorization.startsWith('Bearer '));const content=['Mismatch observed','Which statement creates the different output?','PASS'][count++];return new Response(JSON.stringify({choices:[{message:{content}}]}),{status:200})};let r=await tutor(env,'print(3)',rc,'Print 4',true,tr);assert.equal(r.mode,'live_advisory');assert.equal(r.live_requests,3);assert.equal(count,3);count=0;const bad=async()=>new Response(JSON.stringify({choices:[{message:{content:['diagnosis','What?','FAIL'][count++]}}]}));r=await tutor(env,'print(3)',rc,'Print 4',true,bad);assert.equal(r.mode,'deterministic');assert.equal(r.live_requests,3)});
test('spreadsheet and PDF magic and formula treated as string',()=>{let b=xlsx([['Header'],['=1+1']]);assert.deepEqual([...b.slice(0,4)],[80,75,3,4]);assert.match(new TextDecoder().decode(b),/t="inlineStr"/);assert.equal(new TextDecoder().decode(pdf([['Header'],['text']])).slice(0,8),'%PDF-1.4')});
test('all three stage states and privacy-preserving payload',async()=>{
 const calls=[],env={OPEN_MODEL_API_KEY:'fixture-secret',OPEN_MODEL_ID:'fixture-model'};
 const tr=async(u,o)=>{calls.push(JSON.parse(o.body));assert.equal(o.redirect,'error');return Response.json({choices:[{finish_reason:'stop',message:{content:['Observed mismatch','Which value differs?','PASS'][calls.length-1]}}]})};
 const r=await tutor(env,'# hidden comment\nprint(3)',assess('print(3)','Python','4\n'),'Print 4',true,tr);
 assert.equal(r.mode,'live_advisory');assert.deepEqual(r.stages.map(s=>s.status),['responded','responded','accepted']);assert.equal(r.live_requests,3);assert.ok(calls.every(x=>x.provider.data_collection==='deny'));assert.ok(!JSON.stringify(calls).includes('hidden comment'));assert.ok(!JSON.stringify(r).includes('fixture-secret'));
});
for(const [name,stage,status,response] of [
 ['bad credentials',0,'authentication_failed',()=>new Response('',{status:401})],
 ['credits',0,'credits_required',()=>new Response('',{status:402})],
 ['rate limit',1,'rate_limited',()=>new Response('',{status:429})],
 ['provider error in 200',1,'invalid_response',()=>Response.json({error:{message:'sensitive'}})],
 ['choice error in 200',2,'invalid_response',()=>Response.json({choices:[{error:{message:'sensitive'},message:{content:'PASS'}}]})],
 ['truncated answer',1,'invalid_response',()=>Response.json({choices:[{finish_reason:'length',message:{content:'What?'}}]})],
 ['refusal',1,'invalid_response',()=>Response.json({choices:[{message:{refusal:'No',content:'What?'}}]})],
 ['invalid JSON',2,'transport_or_parse_error',()=>new Response('abc')],
 ['timeout',0,'timeout',()=>{throw new DOMException('sensitive','TimeoutError')}]
]){
 test('agent fault: '+name,async()=>{let n=0;const r=await tutor({OPEN_MODEL_API_KEY:'secret',OPEN_MODEL_ID:'m'},'print(3)',assess('print(3)','Python','4\n'),'Print 4',true,async()=>{const idx=n++;return idx===stage?response():Response.json({choices:[{message:{content:['Diagnosis','Which value differs?','PASS'][idx]}}]})});assert.equal(r.mode,'deterministic');assert.equal(r.live_requests,stage+1);assert.equal(r.stages[stage].status,status);assert.ok(r.stages.slice(stage+1).every(s=>s.status==='not_run'));assert.ok(!JSON.stringify(r).includes('sensitive'));});
}
test('verifier cannot override local no-code policy',async()=>{let n=0;const r=await tutor({OPEN_MODEL_API_KEY:'fake',OPEN_MODEL_ID:'m'},'print(3)',assess('print(3)','Python','4\n'),'Print 4',true,async()=>Response.json({choices:[{message:{content:['Diagnosis','Use print(4), okay?','PASS'][n++]}}]}));assert.equal(r.mode,'deterministic');assert.equal(r.stages[2].status,'rejected')});
test('bounded trusted input, variable keyword rejection and no runtime input by default',()=>{
 const source='a = input()\nb = input()\nprint(a + b)';
 assert.equal(assess(source,'Python','abcd\n',['ab','cd']).contract,'matched');
 assert.equal(assess(source,'Python','abcd\n').status,'abstained');
 assert.equal(assess(source,'Python','abcd\n',['ab']).status,'abstained');
 assert.equal(assess('for = 3\nprint(for)','Python','3\n').status,'abstained');
});
test('six language tracks, three unique practice exercises in each',()=>{
 const lang=['Python','C++','C','Java','R','Go'];assert.equal(labs.length,27);assert.equal(new Set(labs.map(l=>l.id)).size,27);
 for(const x of lang)assert.equal(labs.filter(l=>l.lang===x).length,3);
});
for(const lang of ['C','Java','R','Go']){
 test(lang+' starter output, arithmetic, deliberately broken exercise and fixed trace',()=>{
  const [first,math,debug]=labs.filter(l=>l.lang===lang);
  for(const x of [first,math]){const r=assess(x.starter,lang,x.expected);assert.equal(r.contract,'matched');assert.ok(r.trace.length);assert.equal(r.output,x.expected)}
  const fail=assess(debug.starter,lang,debug.expected);
  assert.equal(fail.findings[0].code,lang==='R'?'output_contract':'zero_divisor');
  const source=lang==='R'?debug.starter.replace('a + b','a * b'):debug.starter.replace(/b( int)? = 0/,'b$1 = 3');
  const fixed=assess(source,lang,debug.expected);assert.equal(fixed.contract,'matched');assert.ok(fixed.trace.every(x=>Number.isInteger(x.line)));
  const malformed=assess(first.starter+'\nnot_supported()',lang,first.expected);assert.equal(malformed.status,'abstained');
 });
 test(lang+' abstains on unsupported expression and runtime calls',()=>{
  const x=labs.find(l=>l.lang===lang&&l.title.includes('arithmetic'))||labs.find(l=>l.lang===lang&&l.title.includes('variables'));
  assert.equal(assess(x.starter.replace('6','system("unsafe")').replace('18','system("unsafe")'),lang,x.expected).status,'abstained');
 });
}
test('all six language assignments are scoped, submitted, reportable and not auto-graded',async()=>{
 const {request}=fixture();await request('state');
 const c=(await request('classes',{data:{title:'Six language test'}})).body;
 await request('join',{demo:true,data:{code:c.code,alias:'Synthetic learner'}});
 for(const lang of ['Python','C++','C','Java','R','Go']){
  const l=labs.find(x=>x.lang===lang);
  const a=await request('assignments',{data:{class_id:c.id,title:l.title,prompt:l.prompt,expected:l.expected,starter:l.starter,lang}});
  assert.equal(a.res.status,201);
  const sub=await request('submit',{demo:true,data:{assignment_id:a.body.id,source:l.starter}});
  assert.equal(sub.res.status,201);assert.equal(sub.body.evidence.contract,'matched');assert.equal(sub.body.score,null);
  const hint=await request('tutor',{demo:true,data:{assignment_id:a.body.id,source:l.starter,consent:true}});
  assert.equal(hint.body.mode,'deterministic');
 }
 const s=await request('state',{demo:true});assert.equal(s.body.submissions.length,6);
 assert.equal((await request('state',{uid:'outside'})).body.submissions.length,0);
 const report=await request('report?format=xlsx',{demo:true});const data=new TextDecoder().decode(await report.res.arrayBuffer());for(const l of ['Python','C++','C','Java','R','Go'])assert.ok(data.includes('>'+l+'</t>'));
 const bad=await request('assignments',{data:{class_id:c.id,title:'Bad',prompt:'Bad',expected:'',starter:'',lang:'NotALanguage'}});assert.equal(bad.res.status,400);
});
test('all 15 language sections contain 3 distinct substantive modules and valid knowledge checks',()=>{
 assert.equal(languages.length,15);assert.deepEqual(curriculum.map(x=>x.lang),languages);assert.equal(curriculum.flatMap(x=>x.modules).length,45);
 for(const section of curriculum){
  assert.deepEqual(section.modules.map(m=>m.level),['Basics','Intermediate','Advanced']);
  assert.deepEqual(section.modules.map(m=>m.mode),['practice','guided','guided']);
  assert.equal(new Set(section.modules.map(m=>m.title)).size,3);
  for(const m of section.modules){for(const k of ['title','concept','example','expected','challenge','question','explanation'])assert.ok(typeof m[k]==='string'&&m[k].length>(k==='expected'?0:5),section.lang+' '+m.level+' '+k);
    assert.equal(m.options.length,3);assert.equal(new Set(m.options).size,3);assert.ok(Number.isInteger(m.answer)&&m.answer>=0&&m.answer<3);
  }
 }
});
for(const lang of basicOutputLanguages)test(lang+' single literal lab matches, mismatch is detected, other code abstains',()=>{
 const l=labs.find(x=>x.lang===lang);assert.equal(assess(l.starter,lang,l.expected).contract,'matched');
 assert.equal(assess(l.starter.replace('Hello, CodeCoach!','Wrong message'),lang,l.expected).contract,'mismatched');
 for(const src of [l.starter+'\nextra();',l.starter.replace('Hello, CodeCoach!','{injected}'),l.starter.replace('Hello, CodeCoach!','"; call(); //')])assert.equal(assess(src,lang,l.expected).status,'abstained');
});
test('authenticated curriculum API; all 15 language assignments, submissions and report rows',async()=>{
 const {request}=fixture();assert.equal((await request('curriculum',{uid:null})).res.status,401);
 assert.equal((await request('curriculum')).body.length,15);
 const c=(await request('classes',{data:{title:'Language tracks QA'}})).body;
 await request('join',{demo:true,data:{code:c.code,alias:'Synthetic learner'}});
 for(const lang of languages){
  const l=labs.find(x=>x.lang===lang);
  const a=await request('assignments',{data:{class_id:c.id,title:l.title,prompt:l.prompt,expected:l.expected,starter:l.starter,lang}});
  assert.equal(a.res.status,201,lang);
  const sub=await request('submit',{demo:true,data:{assignment_id:a.body.id,source:l.starter}});
  assert.equal(sub.res.status,201);assert.equal(sub.body.evidence.contract,'matched');assert.equal(sub.body.score,null);
  assert.equal((await request('tutor',{demo:true,data:{assignment_id:a.body.id,source:l.starter,consent:false}})).body.mode,'deterministic');
 }
 assert.equal((await request('state',{demo:true})).body.submissions.length,15);
 assert.equal((await request('state',{uid:'outside'})).body.submissions.length,0);
 const report=await request('report?format=xlsx',{demo:true});const data=new TextDecoder().decode(await report.res.arrayBuffer());for(const lang of languages)assert.ok(data.includes('>'+lang+'</t>'),lang);
});
test('all 14 supplied syllabi have the original three phases, exact per-language topic counts, projects and tools',()=>{
 assert.deepEqual(syllabi.map(s=>s.lang),languages.filter(l=>l!=='R'));
 const counts={C:[6,5,5],'C++':[5,5,5],Java:[5,5,5]};
 for(const s of syllabi){
  assert.deepEqual(s.phases.map(p=>p.level),['Basics','Intermediate','Advanced']);
  assert.deepEqual(s.phases.map(p=>p.title),['Phase 1: Foundations','Phase 2: Intermediate Concepts','Phase 3: Advanced Topics']);
  assert.deepEqual(s.phases.map(p=>p.topics.length),counts[s.lang]||[4,5,5]);
  for(const k of ['title','description','prerequisites','capstone','tools'])assert.ok(typeof s[k]==='string'&&s[k].length>0,s.lang+' '+k);
  assert.equal(s.miniProjects.length,2);
  for(const p of s.phases){assert.equal(new Set(p.topics).size,p.topics.length);for(const t of p.topics)assert.ok(t.endsWith('.'))}
 }
 assert.equal(syllabi.flatMap(s=>s.phases.flatMap(p=>p.topics)).length,200);
 assert.equal(syllabi.flatMap(s=>s.miniProjects).length,28);
 assert.equal(curriculum.find(x=>x.lang==='R').syllabus,null);
 assert.equal(curriculum.find(x=>x.lang==='R').modules.length,3);
 assert.equal(syllabi.find(s=>s.lang==='C').title,'C Programming: From Zero to Systems Proficiency');
 assert.ok(syllabi.find(s=>s.lang==='C#').phases[1].topics.includes('Collections (List<T>, Dictionary<TKey,TValue>) and generics.'));
 assert.ok(syllabi.find(s=>s.lang==='PHP').phases[0].topics.includes('Functions, arrays, and superglobals ($_GET, $_POST).'));
 assert.ok(syllabi.find(s=>s.lang==='Swift').phases[2].topics.includes('Concurrency: async/await, actors, @MainActor, Sendable.'));
});
for(const s of syllabi)test(s.lang+' syllabus is correctly associated, fully downloadable and readable by synthetic learner',async()=>{
 const {request}=fixture();const instructor=(await request('curriculum')).body;
 assert.deepEqual(instructor.find(x=>x.lang===s.lang).syllabus,s);
 const learner=(await request('curriculum',{demo:true})).body;
 assert.deepEqual(learner.find(x=>x.lang===s.lang).syllabus,s);
 const r=await request('syllabus?lang='+encodeURIComponent(s.lang),{demo:true});
 assert.equal(r.res.status,200);assert.ok(r.res.headers.get('content-type').startsWith('text/markdown'));
 const slug=s.lang==='C++'?'cpp':s.lang==='C#'?'csharp':s.lang.toLowerCase();assert.equal(r.res.headers.get('content-disposition'),'attachment; filename="codecoach-'+slug+'-syllabus.md"');
 const body=await r.res.text();assert.equal(body,syllabusMarkdown(s));const unescaped=body.replace(/\\([<>])/g,'$1');
 for(const v of [s.title,s.description,s.prerequisites,s.capstone,s.tools,...s.phases.flatMap(p=>[p.title,...p.topics]),...s.miniProjects])assert.ok(unescaped.includes(v),s.lang+' missing '+v);
});
test('syllabus access requires identity; unknown language and preserved R return accurate 404',async()=>{
 const {request}=fixture();assert.equal((await request('syllabus?lang=Python',{uid:null})).res.status,401);
 await request('state');
 assert.equal((await request('syllabus?lang=C%23',{uid:'outsider',demo:true})).res.status,403);
 assert.equal((await request('syllabus?lang=NotALanguage')).res.status,404);
 assert.equal((await request('syllabus?lang=R')).res.status,404);
 assert.equal((await request('curriculum')).body.length,15);
});
