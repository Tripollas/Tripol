'use strict';
// Run the new learning examples using the shipped independent TRIPOL compiler.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const root = path.resolve(__dirname, '..');
const engine = path.join(root, 'playground/engine-native-dev');
const manifest = JSON.parse(fs.readFileSync(path.join(engine,'manifest.json'),'utf8'));
function asset(name) {
    const bytes = fs.readFileSync(path.join(engine,name));
    assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),manifest.files[name],name);
    return bytes;
}
const compiler = asset('tripol-compiler.wasm');
const library = JSON.parse(asset('libraries.json').toString('utf8'));
asset('wasm-host.js');
const {runTripolWasm} = require(path.join(engine,'wasm-host.js'));
function decode(s) {
    return s.replace(/&(?:amp|lt|gt|quot|apos|#39);/g, m=>({'&amp;':'&','&lt;':'<','&gt;':'>','&quot;':'"','&apos;':"'",'&#39;':"'"})[m]);
}
async function main() {
    let passed=0, native=0;
    for(const name of ['named-arguments','methods','optionals','closures','async','typed-json']) {
        const html=fs.readFileSync(path.join(root,'docs/learn-'+name+'.html'),'utf8');
        const article=html.slice(html.indexOf('<article'),html.indexOf('</article>'));
        const matches=[...article.matchAll(/<pre([^>]*)><code class="language-tripol">([\s\S]*?)<\/code><\/pre>(?:<div class="doc-expected">[\s\S]*?<code class="language-output">([\s\S]*?)<\/code><\/pre><\/div>)?/g)];
        assert.equal(matches.length,2,name+' must contain two examples');
        for(const [index,match] of matches.entries()) {
            if(match[1].includes('data-native-only')) {native++;continue;}
            const source=decode(match[2]);
            const files=new Map(Object.entries(library).map(([n,s])=>['/stdlib/'+n,s]));
            files.set('/project/main.tri',source);
            let binary, diagnostics='', output='';
            await runTripolWasm(compiler, chunk=>diagnostics+=chunk,{
                readLine:()=> 'build', files,
                writeFile(name,bytes) {assert.equal(name,'/output/program.wasm');binary=bytes.slice();}
            });
            assert.ok(binary, name+' example '+(index+1)+': '+diagnostics);
            assert.ok(WebAssembly.validate(binary));
            await runTripolWasm(binary, chunk=>output+=chunk,{readLine:()=>null});
            if(match[3]!==undefined)assert.equal(output.trimEnd(),decode(match[3]).trimEnd(), name+' example '+(index+1));
            console.log(name+' example '+(index+1)+': '+JSON.stringify(output.trimEnd()));
            passed++;
        }
    }
    const language=fs.readFileSync(path.join(root,'docs/language.html'),'utf8');
    const syntax=language.slice(language.indexOf('<h2 id="syntax-r4">'),language.indexOf('<h2 id="source">'));
    const syntaxExamples=[...syntax.matchAll(/<pre([^>]*)><code class="language-tripol">([\s\S]*?)<\/code><\/pre>/g)];
    assert.equal(syntaxExamples.length,5,'SYNTAX R4 reference must contain four portable examples and one native example');
    const outputs=['[60, 80]','10 42\n10 60','80\nAna true 1 2','Unknown\nUser: Unknown\n0'];
    let syntaxPassed=0;
    for (const match of syntaxExamples) {
        if(match[1].includes('data-native-only')) continue;
        const files=new Map(Object.entries(library).map(([n,s])=>['/stdlib/'+n,s]));
        files.set('/project/main.tri',decode(match[2]));
        let binary,diagnostics='',output='';
        await runTripolWasm(compiler,chunk=>diagnostics+=chunk,{
            readLine:()=> 'build',files,
            writeFile(name,bytes){assert.equal(name,'/output/program.wasm');binary=bytes.slice();}
        });
        assert.ok(binary,'SYNTAX R4 example '+(syntaxPassed+1)+': '+diagnostics);
        assert.ok(WebAssembly.validate(binary));
        await runTripolWasm(binary,chunk=>output+=chunk,{readLine:()=>null});
        assert.equal(output.trimEnd(),outputs[syntaxPassed],'SYNTAX R4 example '+(syntaxPassed+1));
        syntaxPassed++;
    }
    assert.equal(syntaxPassed,4);
    console.log('SYNTAX R4 language reference: 4 real WebAssembly examples passed; 1 native-only example excluded.');
    assert.equal(passed,10);
    assert.equal(native,2);
    console.log('Advanced learning: '+passed+' real WebAssembly examples passed; '+native+' native-only examples excluded.');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
