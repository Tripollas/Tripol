'use strict';
// Audit the actual public documentation, not handwritten substitute probes.
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const decode=s=>s.replace(/&(?:amp|lt|gt|quot|apos|#\d+|#x[\da-f]+);/gi,m=>{const e=m.slice(1,-1);if(e[0]==='#'){const n=e[1].toLowerCase()==='x'?parseInt(e.slice(2),16):Number(e.slice(1));return n<=0x10ffff?String.fromCodePoint(n):m}return({amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"})[e]??m});
const ref=process.argv[2]||'origin/gh-pages';
const files=cp.execFileSync('git',['ls-tree','-r','--name-only',ref,'docs'],{encoding:'utf8'}).trim().split('\n').filter(p=>p.endsWith('.html'));
const snippets=[];
const currentVersion=JSON.parse(cp.execFileSync('git',['show',ref+':docs/version.json'],{encoding:'utf8'})).published;
const workspace=fs.mkdtempSync(path.join(os.tmpdir(),'tripol-docs-'));
const assetRoot='playground/engine-native-dev/';
const siteAsset=name=>cp.execFileSync('git',['show',ref+':'+assetRoot+name],{maxBuffer:16*1024*1024});
const manifest=JSON.parse(siteAsset('manifest.json').toString('utf8'));
function asset(name){
 const data=siteAsset(name);
 if(crypto.createHash('sha256').update(data).digest('hex')!==manifest.files[name])throw Error('Published engine checksum mismatch: '+name);
 return data;
}
fs.writeFileSync(path.join(workspace,'wasm-host.js'),asset('wasm-host.js'));
const {runTripolWasm}=require(path.join(workspace,'wasm-host.js'));
const independent=asset('tripol-compiler.wasm');
const libraries=new Map(Object.entries(JSON.parse(asset('libraries.json').toString('utf8'))).map(([name,source])=>['/stdlib/'+name,source]));
async function independentExample(source,input){
 const files=new Map(libraries);
 files.set('/project/main.tri',source);
 let binary,diagnostic='',output='';
 await runTripolWasm(independent,chunk=>diagnostic+=chunk,{readLine:()=> 'build',files,writeFile(name,bytes){
   if(name!=='/output/program.wasm'||binary)throw Error('Unexpected compiler output: '+name);
   binary=bytes.slice();
 }});
 if(!binary||!WebAssembly.validate(binary))throw Error(diagnostic||'Invalid independent compiler output');
 const lines=String(input||'').split(/\r?\n/);
 await runTripolWasm(binary,chunk=>output+=chunk,{readLine:()=>lines.shift()??null});
 return output;
}
for(const file of files){
 const html=cp.execFileSync('git',['show',ref+':'+file],{encoding:'utf8',maxBuffer:4*1024*1024});
 // Match explicit TRIPOL blocks, excluding function signatures and implementation source.
 const main=html.split(/<section\s+class="function-card"/i)[0];
 let n=0;
 for(const m of main.matchAll(/<pre\b([^>]*)>\s*<code\b[^>]*class=["'][^"']*\blanguage-tripol\b[^"']*["'][^>]*>([\s\S]*?)<\/code>\s*<\/pre>/gi)){
  const source=decode(m[2]);if(source.trim())snippets.push({file,index:++n,source,current:html.includes('data-tripol-version="sidebar">TRIPOL / '+currentVersion+'</div>'),native:/\bdata-native-only\b/i.test(m[1]),input:decode(m[1].match(/\bdata-input="([^"]*)"/)?.[1]||'')})
 }
}
require('./wasm_exec.js');const host=require('./host-r3.js');
(async()=>{
 const go=new Go();const {instance}=await WebAssembly.instantiate(fs.readFileSync(path.join(__dirname,'tripol-compiler.wasm')),go.importObject);go.run(instance);
 const rows=[];
 for(const {file,index,source,native,input,current} of snippets){
  const row={file,index,source};
  if(native){rows.push({...row,status:'native-only'});continue}
  try{
   const compiled=tripolCompileWeb(source);
   if(!compiled.ok){
    if(current){
      try{
        const output=await independentExample(source,input);
        rows.push({...row,status:'executed',engine:'published-independent',legacyDiagnostic:compiled.error,output});
      }catch(e){rows.push({...row,status:'compiler-rejected',legacyDiagnostic:compiled.error,diagnostic:e.message})}
    }else rows.push({...row,status:'compiler-rejected',diagnostic:compiled.error});
    continue
   }
   if(!WebAssembly.validate(compiled.wasm)){rows.push({...row,status:'invalid-wasm'});continue}
   try{const r=host.execute(compiled.wasm,{input});rows.push({...row,status:'executed',engine:'reference',output:r.output})}
   catch(e){rows.push({...row,status:'runtime-error',diagnostic:e.message})}
  }catch(e){rows.push({...row,status:'audit-error',diagnostic:e.message})}
 }
 const counts={};for(const r of rows)counts[r.status]=(counts[r.status]||0)+1;
 const report={commit:process.env.GITHUB_SHA||'',pagesRef:ref,pages:files.length,total:rows.length,counts,rows};
 fs.writeFileSync(path.join(__dirname,'docs-parity-report.json'),JSON.stringify(report,null,2));
 for(const row of rows.filter(r=>!['executed','native-only'].includes(r.status)))console.error('DOCS FAILURE',row.file,row.index,row.diagnostic);
 console.log('DOCS AUDIT',JSON.stringify({pages:report.pages,total:report.total,counts}));fs.rmSync(workspace,{recursive:true,force:true});process.exit(rows.some(row=>!['executed','native-only'].includes(row.status))?1:0)
})().catch(e=>{console.error(e);process.exit(1)});
