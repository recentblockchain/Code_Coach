// Bounded deterministic teaching interpreter. No eval, subprocesses, imports, network or arbitrary execution.
export const labs=[
 {id:'p1',lang:'Python',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'print("Hello, CodeCoach!")',expected:'Hello, CodeCoach!\n'},
 {id:'p2',lang:'Python',title:'Variables and arithmetic',prompt:'Calculate 7 + 5 and print 12.',starter:'a = 7\nb = 5\nprint(a + b)',expected:'12\n'},
 {id:'p3',lang:'Python',title:'Fix a division',prompt:'Print the result of 12 divided by 3.',starter:'a = 12\nb = 0\nprint(a / b)',expected:'4.0\n'},
 {id:'c1',lang:'C++',title:'First output',prompt:'Print Hello, CodeCoach!',starter:'#include <iostream>\nint main() {\n  std::cout << "Hello, CodeCoach!" << std::endl;\n  return 0;\n}',expected:'Hello, CodeCoach!\n'},
 {id:'c2',lang:'C++',title:'Integer variables',prompt:'Print 42 using multiplication.',starter:'#include <iostream>\nint main() {\n  int a = 6;\n  int b = 7;\n  std::cout << a * b << std::endl;\n  return 0;\n}',expected:'42\n'},
 {id:'c3',lang:'C++',title:'Integer division',prompt:'Print 2 using integer division of 7 by 3.',starter:'#include <iostream>\nint main() {\n  int a = 7;\n  int b = 3;\n  std::cout << a / b << std::endl;\n  return 0;\n}',expected:'2\n'}
];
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
 if(typeof source!=='string'||source.length>12000||!['Python','C++'].includes(lang))return {status:'abstained',findings:[{line:0,code:'budget_or_language',message:'Unsupported input.'}],trace:[],output:'',contract:'not_checked'};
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
