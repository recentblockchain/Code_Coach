import {curriculum} from './curriculum.mjs';
import {syllabi,syllabusMarkdown} from './syllabi.mjs';
import {assess,labs,languages,localHint} from './engine.mjs';
import {tutor} from './ai.mjs';
import {xlsx,pdf} from './reports.mjs';
import {HTML,CSS,JS} from './ui.mjs';
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{'content-type':'application/json; charset=utf-8','cache-control':'no-store','x-content-type-options':'nosniff'}});
const response=(body,type)=>new Response(body,{headers:{'content-type':type,'cache-control':'no-store','x-content-type-options':'nosniff','content-security-policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'self' https://chatgpt.com; base-uri 'none'; form-action 'self'",'referrer-policy':'no-referrer'}});
class HTTPError extends Error{constructor(status,msg){super(msg);this.status=status}}
const reject=(status,msg)=>{throw new HTTPError(status,msg)};
const id=()=>crypto.randomUUID(),now=()=>new Date().toISOString();
const query=(db,sql,...p)=>db.prepare(sql).bind(...p);
const first=async(db,sql,...p)=>await query(db,sql,...p).first();
const all=async(db,sql,...p)=>(await query(db,sql,...p).all()).results;
const run=async(db,sql,...p)=>await query(db,sql,...p).run();
const validText=(s,max,min=1)=>{if(typeof s!=='string'||s.length<min||s.length>max)reject(400,'Invalid text field.');return s};
const audit=(db,user,action,target)=>run(db,'INSERT INTO audit VALUES (?,?,?,?,?)',id(),user,action,target,now());
async function actor(request,env){
 const uid=request.headers.get('oai-authenticated-user-id');if(!uid)reject(401,'ChatGPT sign-in required.');
 if(!env.DB)reject(503,'Classroom storage not configured.');
 const db=env.DB;
 // Bootstrap only while Site dispatch is configured owner-private; before sharing verify the initialized owner.
 await run(db,'INSERT OR IGNORE INTO owner(singleton,uid) VALUES (1,?)',uid);
 const own=(await first(db,'SELECT uid FROM owner WHERE singleton=1')).uid===uid;
 const demo=request.headers.get('x-codecoach-demo')==='1';
 if(demo&&!own)reject(403,'Demo persona is owner-only.');
 return {uid:demo?uid+'#synthetic-demo':uid,role:own&&!demo?'instructor':'learner',demo,owner:own,db};
}
async function body(request){const type=request.headers.get('content-type')||'';if(!type.startsWith('application/json'))reject(415,'JSON required.');const text=await request.text();if(text.length>30000)reject(413,'Request too large.');try{const v=JSON.parse(text);if(!v||typeof v!=='object'||Array.isArray(v))throw 0;return v}catch{reject(400,'Invalid JSON.');}}
async function scope(db,a,assignment){const q=a.role==='instructor'?'SELECT a.* FROM assignments a JOIN classes c ON a.class_id=c.id WHERE a.id=? AND c.owner=?':'SELECT a.* FROM assignments a JOIN members m ON m.class_id=a.class_id WHERE a.id=? AND m.uid=?';const r=await first(db,q,assignment,a.uid);if(!r)reject(404,'Assignment not found.');return r}
function instructor(a){if(a.role!=='instructor')reject(403,'Instructor access required.')}
async function hasClass(db,a,cid){if(!await first(db,'SELECT id FROM classes WHERE id=? AND owner=?',cid,a.uid))reject(404,'Class not found.')}
async function state(a,env){
 const {db,uid,role}=a;
 const classes=await all(db,role==='instructor'?'SELECT c.*, (SELECT count(*) FROM members m WHERE m.class_id=c.id) AS members FROM classes c WHERE c.owner=? ORDER BY created DESC':'SELECT c.id,c.title,c.created FROM classes c JOIN members m ON m.class_id=c.id WHERE m.uid=? ORDER BY c.created DESC',uid);
 const assignments=await all(db,role==='instructor'?'SELECT a.*,c.title AS class_title FROM assignments a JOIN classes c ON c.id=a.class_id WHERE c.owner=? ORDER BY a.created DESC':'SELECT a.*,c.title AS class_title FROM assignments a JOIN classes c ON c.id=a.class_id JOIN members m ON m.class_id=c.id WHERE m.uid=? ORDER BY a.created DESC',uid);
 const submissions=await all(db,role==='instructor'?`SELECT s.*,a.title,a.lang,c.title AS class_title,COALESCE(m.alias,'Learner') AS alias FROM submissions s JOIN assignments a ON a.id=s.assignment_id JOIN classes c ON c.id=a.class_id LEFT JOIN members m ON m.class_id=c.id AND m.uid=s.uid WHERE c.owner=? ORDER BY s.created DESC LIMIT 1000`:`SELECT s.*,a.title,a.lang,c.title AS class_title,'Me' AS alias FROM submissions s JOIN assignments a ON a.id=s.assignment_id JOIN classes c ON c.id=a.class_id WHERE s.uid=? ORDER BY s.created DESC LIMIT 1000`,uid);
 return {role,demo:a.demo,canDemo:a.owner,providerReady:!!(env.OPEN_MODEL_API_KEY&&env.OPEN_MODEL_ID),classes,assignments,submissions:submissions.map(x=>({...x,evidence:JSON.parse(x.evidence)})),limits:{submissions:1000}};
}
async function handle(request,env){
 const url=new URL(request.url),p=url.pathname;
 if(p==='/'&&request.method==='GET')return response(HTML,'text/html; charset=utf-8');
 if(p==='/style.css'&&request.method==='GET')return response(CSS,'text/css; charset=utf-8');
 if(p==='/app.js'&&request.method==='GET')return response(JS,'text/javascript; charset=utf-8');
 if(!p.startsWith('/api/'))return json({error:'Not found'},404);
 if(!['GET','POST'].includes(request.method))return json({error:'Method not allowed'},405);
 if(request.method==='POST'&&(request.headers.get('origin')!==url.origin||request.headers.get('x-codecoach-request')!=='1'))reject(403,'Same-origin request required.');
 const a=await actor(request,env),{db,uid}=a;
 if(p==='/api/state'&&request.method==='GET')return json(await state(a,env));
 if(p==='/api/labs'&&request.method==='GET')return json(labs);
 if(p==='/api/curriculum'&&request.method==='GET')return json(curriculum);
 if(p==='/api/syllabus'&&request.method==='GET'){
  const s=syllabi.find(x=>x.lang===url.searchParams.get('lang'));
  if(!s)reject(404,'Syllabus not available for this language.');
  const slug=s.lang==='C++'?'cpp':s.lang==='C#'?'csharp':s.lang.toLowerCase();
  return new Response(syllabusMarkdown(s),{headers:{'content-type':'text/markdown; charset=utf-8','content-disposition':'attachment; filename="codecoach-'+slug+'-syllabus.md"','cache-control':'no-store','x-content-type-options':'nosniff'}})
 }
 if(p==='/api/report'&&request.method==='GET'){
 const s=await state(a,env);const rows=[['Class','Assignment','Learner','Language','Status','Score','Feedback','Submitted'],...s.submissions.map(x=>[x.class_title,x.title,x.alias,x.lang,x.score===null?'Pending':'Reviewed',x.score??'',x.feedback??'',x.created])];
 const format=url.searchParams.get('format');if(!['xlsx','pdf'].includes(format))reject(400,'Invalid export format.');return new Response(format==='xlsx'?xlsx(rows):pdf(rows),{headers:{'content-type':format==='xlsx'?'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':'application/pdf','content-disposition':'attachment; filename="codecoach-progress.'+format+'"','cache-control':'no-store','x-content-type-options':'nosniff'}});
 }
 if(request.method!=='POST')reject(404,'Not found.');
 const b=await body(request);
 if(p==='/api/classes'){instructor(a);const title=validText(b.title,100),cid=id(),code=crypto.randomUUID().replaceAll('-','').slice(0,16);await run(db,'INSERT INTO classes VALUES (?,?,?,?,?)',cid,uid,title,code,now());await audit(db,uid,'class_created',cid);return json({id:cid,code},201)}
 if(p==='/api/join'){if(a.role!=='learner')reject(403,'Learner access required.');const code=validText(b.code,16,16).toLowerCase(),alias=validText(b.alias,80);const cl=await first(db,'SELECT id FROM classes WHERE code=?',code);if(!cl)reject(404,'Class code not found.');await run(db,'INSERT OR IGNORE INTO members VALUES (?,?,?)',cl.id,uid,alias);await audit(db,uid,'joined',cl.id);return json({joined:true})}
 if(p==='/api/assignments'){instructor(a);await hasClass(db,a,b.class_id);const title=validText(b.title,100),prompt=validText(b.prompt,3000),expected=validText(b.expected,4096,0),starter=validText(b.starter,12000,0);if(!languages.includes(b.lang))reject(400,'Unsupported language.');const aid=id();await run(db,'INSERT INTO assignments VALUES (?,?,?,?,?,?,?,?)',aid,b.class_id,title,prompt,b.lang,expected,starter,now());await audit(db,uid,'assignment_created',aid);return json({id:aid},201)}
 if(p==='/api/assess'||p==='/api/tutor'||p==='/api/submit'){
 const source=validText(b.source,12000);let task;
 if(b.assignment_id)task=await scope(db,a,b.assignment_id);else task=labs.find(x=>x.id===b.lab_id);
 if(!task)reject(404,'Exercise not found.');
 const r=assess(source,task.lang,task.expected);
 if(p==='/api/assess')return json(r);
 if(p==='/api/submit'){if(a.role!=='learner'||!b.assignment_id)reject(403,'Learner assignment required.');const sid=id();await run(db,'INSERT INTO submissions(id,assignment_id,uid,source,evidence,created) VALUES (?,?,?,?,?,?)',sid,task.id,uid,source,JSON.stringify(r),now());await audit(db,uid,'submitted',sid);return json({id:sid,evidence:r,score:null},201)}
 const consent=b.consent===true;
 if(consent&&env.OPEN_MODEL_API_KEY&&env.OPEN_MODEL_ID){const day=now().slice(0,10);const change=await run(db,'INSERT INTO ai_quota VALUES (?,?,1) ON CONFLICT(uid,day) DO UPDATE SET count=count+1 WHERE count<20',uid,day);if(!change.meta?.changes)return json({mode:'deterministic',hint:localHint(r),reason:'Daily live request limit reached.',live_requests:0});}
 return json(await tutor(env,source,r,task.prompt,consent));
 }
 if(p==='/api/review'){instructor(a);const sub=await first(db,'SELECT s.id FROM submissions s JOIN assignments a ON a.id=s.assignment_id JOIN classes c ON c.id=a.class_id WHERE s.id=? AND c.owner=?',b.submission_id,uid);if(!sub)reject(404,'Submission not found.');if(!Number.isFinite(b.score)||b.score<0||b.score>100)reject(400,'Score must be between 0 and 100.');const feedback=validText(b.feedback,4000);await run(db,'UPDATE submissions SET score=?,feedback=?,reviewed=? WHERE id=?',b.score,feedback,now(),sub.id);await audit(db,uid,'reviewed',sub.id);return json({reviewed:true})}
 reject(404,'Not found.');
}
export default {async fetch(request,env){try{return await handle(request,env)}catch(e){return json({error:e instanceof HTTPError?e.message:'Unexpected server error.'},e instanceof HTTPError?e.status:500)}}};
