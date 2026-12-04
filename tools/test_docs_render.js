'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../docs/docs.js'),'utf8');
class Element {
 constructor(tag, text=''){this.tag=tag;this.value=text;this.children=[];this.parent=null;this.dataset={};this.className='';}
 get classList(){const names=this.className.split(/\s+/).filter(Boolean);return {contains:n=>names.includes(n),[Symbol.iterator]:()=>names[Symbol.iterator]()};}
 get textContent(){return this.value+this.children.map(c=>c.textContent).join('');}
 set textContent(text){this.value=text;this.children=[];}
 append(...nodes){for(const node of nodes){if(node.tag==='fragment'){this.append(...node.children.slice());continue;}if(node.parent){node.parent.children=node.parent.children.filter(c=>c!==node);}node.parent=this;this.children.push(node);}}
 before(node){const parent=this.parent;assert.ok(parent);node.parent=parent;parent.children.splice(parent.children.indexOf(this),0,node);}
 closest(sel){for(let node=this;node;node=node.parent){if(sel.startsWith('.')?node.classList.contains(sel.slice(1)):node.tag===sel)return node;}return null;}
 querySelector(sel){for(const node of this.children){if(sel.startsWith('.')?node.classList.contains(sel.slice(1)):node.tag===sel)return node;const found=node.querySelector(sel);if(found)return found;}return null;}
 replaceChildren(...nodes){this.value='';this.children=[];this.append(...nodes);}
 addEventListener(){}
}
const article=new Element('article');
const blocks=[];
function block(text,mode,signature=false){const pre=new Element('pre'),code=new Element('code',text);if(mode)code.className='language-'+mode;if(signature)pre.className='signature';pre.append(code);article.append(pre);blocks.push({pre,code,text,signature});}
block('import tripol.discord\nshow discord.button_row()', 'tripol');
block('func discord.button_row() ->Buttons', null,true);
block('tripc build main.tri --profile fast','sh');
block('show "Hello", 42 // note','tripol');
block('Hello 42','output');
const doc={createElement:t=>new Element(t),createTextNode:t=>new Element('#text',t),createDocumentFragment:()=>new Element('fragment'),querySelectorAll:sel=>sel==='.docs-article pre'?blocks.map(b=>b.pre):blocks.map(b=>b.code)};
const ctx={document:doc,$:sel=>doc.querySelectorAll(sel)[0]||null,$$:sel=>[...doc.querySelectorAll(sel)],translate:(en,es)=>en,toast:()=>{}};
const high=source.slice(source.indexOf('function docsTokens('),source.indexOf('// DOCS LIVE R1'));
const wrap=source.slice(source.indexOf('function wrapCodeBlocks('),source.indexOf('function buildToc('));
assert.ok(high.includes('function highlightDocs()'));assert.ok(wrap.includes('wrapCodeBlocks();'));
vm.runInNewContext(high+'\n'+wrap+'\nhighlightDocs();',ctx);
for(const b of blocks){assert.equal(b.code.textContent,b.text);assert.equal(!!b.pre.closest('.code-shell'),!b.signature);}
assert.ok(blocks[0].code.querySelector('.doc-tok-keyword'));
assert.ok(blocks[0].code.querySelector('.doc-tok-namespace'));
assert.ok(blocks[1].code.querySelector('.doc-tok-keyword'));
assert.ok(blocks[2].code.querySelector('.doc-tok-function'));
assert.ok(blocks[2].code.querySelector('.doc-tok-option'));
assert.ok(blocks[3].code.querySelector('.doc-tok-string'));
assert.ok(blocks[3].code.querySelector('.doc-tok-number'));
assert.ok(blocks[3].code.querySelector('.doc-tok-comment'));
assert.equal(blocks[4].code.querySelector('.doc-tok'),null);
vm.runInNewContext('wrapCodeBlocks(); highlightDocs();',ctx);
assert.equal(article.children.length,5);
for(const b of blocks)assert.equal(b.code.textContent,b.text);
console.log('Documentation code rendering: 5 blocks passed, source preserved, idempotent initialization');
