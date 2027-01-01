// Bounded deterministic teaching interpreter. No eval, subprocesses, imports, network or arbitrary execution.
export const languages=["C","C++","Java","Python","JavaScript","TypeScript","Go","Rust","C#","PHP","Ruby","Kotlin","Swift","SQL","R"];
const originalLanguages=["Python","C++","C","Java","R","Go"];
export const labs=[
 {id:'p1',lang:'Python',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'print("Hello, CodeCoach!")',expected:'Hello, CodeCoach!\n'},
 {id:'p2',lang:'Python',title:'Variables and arithmetic',prompt:'Calculate 7 + 5 and print 12.',starter:'a = 7\nb = 5\nprint(a + b)',expected:'12\n'},
 {id:'p3',lang:'Python',title:'Fix a division',prompt:'Print the result of 12 divided by 3.',starter:'a = 12\nb = 0\nprint(a / b)',expected:'4.0\n'},
 {id:'c1',lang:'C++',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'#include <iostream>\nint main() {\n  std::cout << "Hello, CodeCoach!" << std::endl;\n  return 0;\n}',expected:'Hello, CodeCoach!\n'},
 {id:'c2',lang:'C++',title:'Integer variables',prompt:'Print 42 using multiplication.',starter:'#include <iostream>\nint main() {\n  int a = 6;\n  int b = 7;\n  std::cout << a * b << std::endl;\n  return 0;\n}',expected:'42\n'},
 {id:'c3',lang:'C++',title:'Integer division',prompt:'Print 2 using integer division of 7 by 3.',starter:'#include <iostream>\nint main() {\n  int a = 7;\n  int b = 3;\n  std::cout << a / b << std::endl;\n  return 0;\n}',expected:'2\n'}
 ,{id:'c-lang1',lang:'C',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'#include <stdio.h>\nint main(void) {\n  printf("Hello, CodeCoach!\\n");\n  return 0;\n}',expected:'Hello, CodeCoach!\n'}
 ,{id:'c-lang2',lang:'C',title:'Integer arithmetic',prompt:'Multiply 6 and 7 and print 42.',starter:'#include <stdio.h>\nint main(void) {\n  int a = 6;\n  int b = 7;\n  printf("%d\\n", a * b);\n  return 0;\n}',expected:'42\n'}
 ,{id:'c-lang3',lang:'C',title:'Debug integer division',prompt:'Fix the divisor so 12 divided by 3 prints 4.',starter:'#include <stdio.h>\nint main(void) {\n  int a = 12;\n  int b = 0;\n  printf("%d\\n", a / b);\n  return 0;\n}',expected:'4\n'}
 ,{id:'j1',lang:'Java',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'public class Main {\n  public static void main(String[] args) {\n    System.out.println("Hello, CodeCoach!");\n  }\n}',expected:'Hello, CodeCoach!\n'}
 ,{id:'j2',lang:'Java',title:'Integer arithmetic',prompt:'Add 18 and 24 and print 42.',starter:'public class Main {\n  public static void main(String[] args) {\n    int a = 18;\n    int b = 24;\n    System.out.println(a + b);\n  }\n}',expected:'42\n'}
 ,{id:'j3',lang:'Java',title:'Debug integer division',prompt:'Fix the divisor so 12 divided by 3 prints 4.',starter:'public class Main {\n  public static void main(String[] args) {\n    int a = 12;\n    int b = 0;\n    System.out.println(a / b);\n  }\n}',expected:'4\n'}
 ,{id:'r1',lang:'R',title:'First output',prompt:'Print Hello, CodeCoach! using cat.',starter:'cat("Hello, CodeCoach!", "\\n", sep = "")',expected:'Hello, CodeCoach!\n'}
 ,{id:'r2',lang:'R',title:'Numeric variables',prompt:'Multiply 6 and 7 and print 42.',starter:'a <- 6\nb <- 7\ncat(a * b, "\\n", sep = "")',expected:'42\n'}
 ,{id:'r3',lang:'R',title:'Debug arithmetic',prompt:'Adjust the expression to print 42 instead of 13.',starter:'a <- 6\nb <- 7\ncat(a + b, "\\n", sep = "")',expected:'42\n'}
 ,{id:'g1',lang:'Go',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'package main\nimport "fmt"\nfunc main() {\n  fmt.Println("Hello, CodeCoach!")\n}',expected:'Hello, CodeCoach!\n'}
 ,{id:'g2',lang:'Go',title:'Integer arithmetic',prompt:'Multiply 6 and 7 and print 42.',starter:'package main\nimport "fmt"\nfunc main() {\n  var a int = 6\n  var b int = 7\n  fmt.Println(a * b)\n}',expected:'42\n'}
 ,{id:'g3',lang:'Go',title:'Debug integer division',prompt:'Fix the divisor so 12 divided by 3 prints 4.',starter:'package main\nimport "fmt"\nfunc main() {\n  var a int = 12\n  var b int = 0\n  fmt.Println(a / b)\n}',expected:'4\n'}
];
const outputSyntax={
 JavaScript:['console.log("','");'], TypeScript:['console.log("','");'],
 Rust:['fn main() {\n    println!("','");\n}'],
 'C#':['using System;\nclass Program {\n    static void Main() {\n        Console.WriteLine("','");\n    }\n}'],
 PHP:['<?php\necho "', '\\n";'], Ruby:['puts "', '"'],
 Kotlin:['fun main() {\n    println("','")\n}'], Swift:['print("','")'],
 SQL:["SELECT '","' AS message;"]
};
export const basicOutputLanguages=Object.keys(outputSyntax);
for(const [lang,[start,end]] of Object.entries(outputSyntax)){
 labs.push({id:'intro-'+lang.toLowerCase().replace('#','sharp'),lang,title:lang==='SQL'?'Select a literal':'First output',prompt:lang==='SQL'?'Select the text Hello, CodeCoach! as a single message column.':'Print Hello, CodeCoach! on one line.',starter:start+'Hello, CodeCoach!'+end,expected:'Hello, CodeCoach!\n'});
}

class Fault extends Error{constructor(code,msg){super(msg);this.code=code}}
const fail=(code,msg)=>{throw new Fault(code,msg)};
function tokenize(s){
 const a=[];let pos=0;
 while(pos<s.length){if(/\s/.test(s[pos])){pos++;continue}
 const m=/^(?:\d+(?:\.\d+)?|"(?:[^"\\]|\\["\\nrt])*"|'(?:[^'\\]|\\['\\nrt])*'|[A-Za-z_]\w*|[()+\-*/%])/.exec(s.slice(pos));
 if(!m)fail('unsupported_expression','Only numeric/string literals, variables and simple arithmetic are supported.');
 a.push(m[0]);pos+=m[0].length;if(a.length>150)fail('budget','Expression is too long.')}
 return a;
}
const pythonReserved=new Set("False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" "));
function expr(s,vars,lang,input=null){
 const t=tokenize(s);let i=0;
 function atom(){const x=t[i++];if(x===undefined)fail('syntax','Expected an operand.');
 if(x==='('){const v=sum();if(t[i++]!==')')fail('syntax','Missing closing parenthesis.');return v}
 if(x==='+'||x==='-'){const v=atom();if(typeof v!=='number')fail('type','Unary operation requires a number.');return x==='-'?-v:v}
 if(/^\d/.test(x)){if(x.includes('.'))fail('unsupported_expression','Floating literals are outside this restricted simulator.');return Number(x)}
 if(/^["']/.test(x)){if(lang==='C++'&&x[0]==="'")fail('unsupported_expression','C++ simulator supports double-quoted strings only.');return x.slice(1,-1).replace(/\\([nrt'"\\])/g,(_,y)=>({n:'\n',r:'\r',t:'\t'}[y]??y))}
 if(lang==='Python'&&x==='input'&&t[i]==='('&&t[i+1]===')'){i+=2;if(!input||!input.length)fail('unsupported_input','No trusted input fixture remains.');return input.shift()}
 if(/^[A-Za-z_]\w*$/.test(x)){if(lang==='Python'&&pythonReserved.has(x))fail('unsupported_expression','Reserved keyword.');if(!Object.hasOwn(vars,x))fail('undefined_variable','Variable '+x+' is not initialized.');return vars[x]}
 fail('syntax','Invalid expression.')}
 function op(a,b,o){if(o==='+'&&typeof a==='string'&&typeof b==='string'&&lang==='Python')return a+b;if(typeof a!=='number'||typeof b!=='number')fail('unsupported_type','This simulator does not support that type combination.');if((o==='/'||o==='%')&&b===0)fail('zero_divisor','Division or remainder by zero.');
 let v=o==='+'?a+b:o==='-'?a-b:o==='*'?a*b:o==='/'?(lang==='C++'?Math.trunc(a/b):a/b):(lang==='Python'?((a%b)+b)%b:a%b);if(!Number.isFinite(v)||Math.abs(v)>2147483647)fail('numeric_limit','Result outside this simulator’s supported numeric range.');return v}
 function product(){let x=atom();while(['*','/','%'].includes(t[i])){let o=t[i++];x=op(x,atom(),o)}return x}
 function sum(){let x=product();while(['+','-'].includes(t[i])){let o=t[i++];x=op(x,product(),o)}return x}
 let v=sum();if(i!==t.length)fail('syntax','Unexpected expression suffix.');if(typeof v==='number'&&(!Number.isFinite(v)||Math.abs(v)>2147483647))fail('numeric_limit','Number outside supported range.');return v;
}
export function assess(source,lang,expected=null,inputFixtures=null){
 const input=Array.isArray(inputFixtures)&&inputFixtures.length<=8&&inputFixtures.every(s=>typeof s==="string"&&s.length<=1000&&!/[\r\n]/.test(s))?[...inputFixtures]:null;
 if(typeof source!=='string'||source.length>12000||!languages.includes(lang))return {status:'abstained',findings:[{line:0,code:'budget_or_language',message:'Unsupported input.'}],trace:[],output:'',contract:'not_checked'};
 if(!originalLanguages.includes(lang))return assessLiteralOutput(source,lang,expected);
 if(!['Python','C++'].includes(lang))return assessAdditional(source,lang,expected);
 const vars=Object.create(null),trace=[],findings=[];let output='',line=0,main=false,closed=false,returned=false;
 const bad=(code,message)=>findings.push({line,code,message});
 try{const lines=source.split(/\r?\n/);if(lines.length>150)fail('budget','Maximum 150 lines.');
 for(const raw of lines){line++;const s=raw.trim();if(!s)continue;
 if(lang==='Python'){if(s.startsWith('#'))continue;if(/^\s/.test(raw))fail('unsupported_statement','Indentation, loops and functions need the full language runtime.');
 let m=/^([A-Za-z_]\w*)\s*=\s*(.+)$/.exec(s);
 if(m){if(['print','input'].includes(m[1])||pythonReserved.has(m[1]))fail('unsupported_statement','Reserved/builtin binding is not supported.');if(m[2].includes('/'))fail('unsupported_expression','Store integer expressions only; use division directly in print.');vars[m[1]]=expr(m[2],vars,lang,input)}
 else if((m=/^print\((.+)\)$/.exec(s))){let val=expr(m[1],vars,lang,input);let rendered=String(val);if(typeof val==='number'&&m[1].includes('/')&&Number.isInteger(val))rendered=val.toFixed(1);else if(typeof val==='number'&&m[1].includes('%')&&m[1].includes('.'))fail('unsupported_expression','Floating remainder is unsupported.');output+=rendered+'\n'}
 else fail('unsupported_statement','Supported Python: simple assignment, arithmetic and print.');
 } else {
 if(s.startsWith('//'))continue;if(s==='#include <iostream>'&&!main)continue;
 if(s==='int main() {'&&!main){main=true;continue}if(s==='}'&&main&&!closed){closed=true;continue}
 if(!main||closed||returned)fail('unsupported_statement','Use a single int main() block.');
 let m=/^int\s+([A-Za-z_]\w*)\s*=\s*(.+);$/.exec(s);
 if(m){if(Object.hasOwn(vars,m[1]))fail('unsupported_statement','Duplicate declaration.');const v=expr(m[2],vars,lang);if(typeof v!=='number'||!Number.isInteger(v))fail('unsupported_type','Expected an integer expression.');vars[m[1]]=v}
 else if((m=/^([A-Za-z_]\w*)\s*=\s*(.+);$/.exec(s))){if(!Object.hasOwn(vars,m[1]))fail('undefined_variable','Declare the variable first.');const v=expr(m[2],vars,lang);if(typeof v!=='number'||!Number.isInteger(v))fail('unsupported_type','Expected an integer.');vars[m[1]]=v}
 else if((m=/^std::cout\s*<<\s*(.+?)\s*<<\s*std::endl;$/.exec(s)))output+=String(expr(m[1],vars,lang))+'\n';
 else if(s==='return 0;')returned=true;
 else fail('unsupported_statement','Supported C++: int variables, arithmetic, std::cout and return 0.');
 }
 if(output.length>4096)fail('budget','Output limit reached.');
 trace.push({line,statement:s,variables:{...vars},output});
 }if(lang==='C++'&&(!main||!closed))fail('unsupported_statement','Expected a complete int main() block.');
 }catch(e){bad(e.code||'internal',e.message);return {status:['zero_divisor','undefined_variable'].includes(e.code)?'defect':'abstained',findings,trace,output,contract:'not_checked'}}
 const contract=expected===null?'not_supplied':output===expected?'matched':'mismatched';
 if(contract==='mismatched')bad('output_contract','The simulated output differs from the instructor’s recorded output.');
 return {status:'analyzed',findings,trace,output,contract};
}
export function localHint(result){const f=result.findings[0];if(!f)return 'What changes if you alter one input or variable? Explain why each statement produces its output.';
 if(f.code==='zero_divisor')return 'Which variable or expression becomes zero? Trace its value before the division. What condition must hold for the operation?';
 if(f.code==='output_contract')return 'Compare the simulated output with the expected output, character by character. Which statement creates the first difference?';
 if(f.code==='undefined_variable')return 'Where should this variable receive its first value? Identify its first use and trace assignments before it.';
 return 'Which part of the program is outside the supported simulator? Simplify the expression or ask your instructor to review it.';
}

// Narrow language-specific grammar; all execution is symbolic, not compiler or shell execution.
function assessAdditional(source,lang,expected){
 const trace=[],findings=[],vars=Object.create(null),declared=new Set(),used=new Set();let output='',line=0;
 const result=(status,contract)=>({status,contract,findings,trace,output});
 const rows=source.split(/\r?\n/).map((raw,i)=>({s:raw.trim(),line:i+1})).filter(x=>x.s&&!(lang==='R'?x.s.startsWith('#'):x.s.startsWith('//')));
 const wrapper={C:[['#include <stdio.h>','int main(void) {'],['return 0;','}']],Java:[['public class Main {','public static void main(String[] args) {'],['}','}']],Go:[['package main','import "fmt"','func main() {'],['}']],R:[[],[]]}[lang];
 // Use a conservative identifier subset; avoids language keywords and preset aliases.
 const validName=n=>/^[a-z][a-z0-9_]*$/.test(n)&&!new Set('auto break case char const continue default do double else enum extern float for goto if inline int long register restrict return short signed sizeof static struct switch typedef union unsigned void volatile while class public private protected package import func var type range select defer go chan map interface fallthrough const true false nil null new final try catch throw throws synchronized extends implements instanceof assert this super native transient abstract strictfp boolean byte do while record yield sealed print printf cat fmt system main args'.split(' ')).has(n);
 const ops=[];
 try {
  if(rows.length>150)fail('budget','Maximum 150 lines.');
  const [start,end]=wrapper;
  if(rows.length<start.length+end.length||!start.every((s,i)=>rows[i].s===s)||!end.every((s,i)=>rows[rows.length-end.length+i].s===s))fail('unsupported_statement','Use the exact starter program structure for this language.');
  function valueSpec(v,allowString){
   if(allowString&&/^"(?:[^"\\\r\n]|\\["\\nrt])*"$/.test(v))return {literal:expr(v,{},'C++')};
   const ts=tokenize(v);
   if(!ts.length||!ts.every(t=>/^(?:0|[1-9]\d*|[a-z][a-z0-9_]*|[()+*/%\-])$/.test(t)))fail('unsupported_expression','Supported expressions: decimal integers, variables and simple arithmetic.');
   if(/\+\+|--|\/\/|\/\*/.test(v)||lang==='R'&&ts.some(x=>x==='/'||x==='%'))fail('unsupported_expression','Unsupported operators in this language subset.');
   for(const t of ts)if(/^[a-z]/.test(t)){if(!validName(t))fail('unsupported_expression','Unsupported identifier.');if(!declared.has(t))fail('undefined_variable','Variable '+t+' is not initialized.');used.add(t)}
   return {expression:v};
  }
  for(const row of rows.slice(start.length,rows.length-end.length)){
   line=row.line;const s=row.s;let m,isDeclaration=true;
   const decl={C:/^int\s+([a-z][a-z0-9_]*)\s*=\s*(.+);$/,Java:/^int\s+([a-z][a-z0-9_]*)\s*=\s*(.+);$/,Go:/^var\s+([a-z][a-z0-9_]*)\s+int\s*=\s*(.+)$/,R:/^([a-z][a-z0-9_]*)\s*<-\s*(.+)$/}[lang];
   const assign=lang==='Go'?/^([a-z][a-z0-9_]*)\s*=\s*(.+)$/:/^([a-z][a-z0-9_]*)\s*=\s*(.+);$/;
   m=decl.exec(s);
   if(!m&&lang==='Go')m=/^([a-z][a-z0-9_]*)\s*:=\s*(.+)$/.exec(s);
   if(!m&&lang!=='R'){m=assign.exec(s);isDeclaration=false}
   if(m){
    const name=m[1];if(!validName(name))fail('unsupported_statement','Unsupported variable name.');
    if(isDeclaration&&lang!=='R'&&declared.has(name))fail('unsupported_statement','Duplicate declaration.');
    if(!isDeclaration&&!declared.has(name))fail('undefined_variable','Declare the variable first.');
    const v=valueSpec(m[2],false);declared.add(name);ops.push({...row,name,v});continue
   }
   let v;
   if(lang==='C'){
    if((m=/^printf\("%d\\n",\s*(.+)\);$/.exec(s)))v=valueSpec(m[1],false);
    else if((m=/^printf\(("(?:[^"\\%]|\\["\\nrt])*")\);$/.exec(s))){
      const literal=expr(m[1],{},'C++');if(!literal.endsWith('\n'))fail('unsupported_statement','Use a newline-terminated printf literal.');v={literal:literal.slice(0,-1)}
    }
   }else{
    const re={Java:/^System\.out\.println\((.+)\);$/,Go:/^fmt\.Println\((.+)\)$/,R:/^cat\((.+),\s*"\\n",\s*sep\s*=\s*""\)$/}[lang];
    if((m=re.exec(s)))v=valueSpec(m[1],true)
   }
   if(!v)fail('unsupported_statement','Use the language-specific starter syntax; loops, libraries and arbitrary execution are not supported.');
   ops.push({...row,v});
  }
  if(lang==='Go'&&[...declared].some(n=>!used.has(n)))fail('unsupported_statement','The Go subset requires every declared variable to be used.');
  for(const op of ops){
   line=op.line;const v=Object.hasOwn(op.v,'literal')?op.v.literal:expr(op.v.expression,vars,'C++');
   if(op.name){if(typeof v!=='number'||!Number.isInteger(v))fail('unsupported_type','Expected integer value.');vars[op.name]=v}
   else output+=String(v)+'\n';
   if(output.length>4096)fail('budget','Output limit reached.');
   trace.push({line,statement:op.s,variables:{...vars},output});
  }
 }catch(e){findings.push({line,code:e.code||'internal',message:e.code?e.message:'Unable to analyze this program.'});return result(['zero_divisor','undefined_variable'].includes(e.code)?'defect':'abstained','not_checked')}
 const contract=expected===null?'not_supplied':output===expected?'matched':'mismatched';
 if(contract==='mismatched')findings.push({line,code:'output_contract',message:'Simulated output differs from the instructor’s recorded output.'});
 return result('analyzed',contract);
}

// Nine introductory syntaxes: only a single literal output operation, never arbitrary code.
function assessLiteralOutput(source,lang,expected){
 const failResult=()=>({status:'abstained',contract:'not_checked',output:'',trace:[],findings:[{line:0,code:'unsupported_statement',message:'Only the exact starter structure with one plain-text literal is supported. Use a native runtime for other programs.'}]});
 const spec=outputSyntax[lang];if(!spec)return failResult();
 const [start,end]=spec;source=source.trim().replace(/\r\n/g,'\n');
 if(!source.startsWith(start)||!source.endsWith(end)||source.length<start.length+end.length)return failResult();
 const value=source.slice(start.length,source.length-end.length);
 // Disallow interpolation, escape syntax, format directives, extra statements and line breaks.
 if(value.length>500||!(/^[a-zA-Z0-9 .,!?_:;()-]*$/).test(value))return failResult();
 const output=value+'\n',contract=expected===null?'not_supplied':output===expected?'matched':'mismatched';
 const line=start.split('\n').length,statement=source.split('\n')[line-1];
 return {status:'analyzed',contract,output,trace:[{line,statement,variables:{},output}],findings:contract==='mismatched'?[{line,code:'output_contract',message:'The simulated output differs from the instructor’s recorded output.'}]:[]};
}
