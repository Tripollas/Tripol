'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { declarations, publicSignatures } = require('../cmd/tripol-web/api-signatures.cjs');
const root = path.resolve(__dirname, '..');
const site = process.argv[2] && path.resolve(process.argv[2]);
const read = filename => fs.readFileSync(path.join(root, filename), 'utf8');
const modules = JSON.parse(read('docs/development-api.json')).modules;
const quote = String.fromCharCode(96);
const inventory = '<!-- Generated development signatures -->';
const escape = value => value.replace(/[&<>"']/g, x => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[x]);
const code = value => escape(value).replace(/&lt;code&gt;(.+?)&lt;\/code&gt;|`([^`]+)`/g, (_, html, plain) => '<code>' + (html || plain) + '</code>');
const completions = {};
const stats = {};

function preparedSource(name, candidate) {
  const base = read('stdlib/' + name + '.tri');
  if (!candidate.source) return base;
  const overlay = read(candidate.source);
  return candidate.extends_published ? base + '\n' + overlay : overlay;
}

function bilingual(value, heading = false) {
  const parts = value.split(' / ');
  if (parts.length !== 2) return code(value);
  let [es, en] = parts;
  if (!heading && /^[A-Za-z]/.test(es) && /[áéíóúñ¿]/i.test(en)) [en, es] = parts;
  return '<span data-es="' + escape(es.replaceAll('<code>', '').replaceAll('</code>', '').replaceAll(quote, '')) + '">' + code(en) + '</span>';
}

function prose(markdown) {
  const out = [];
  let fenced;
  for (const line of markdown.trim().split('\n').slice(1)) {
    if (line.startsWith(quote.repeat(3))) {
      if (fenced) { out.push('<pre><code>' + escape(fenced.join('\n')) + '</code></pre>'); fenced = undefined; }
      else fenced = [];
    } else if (fenced) fenced.push(line);
    else if (line.startsWith('## ')) out.push('<h2>' + bilingual(line.slice(3), true) + '</h2>');
    else if (line.trim()) out.push('<p>' + bilingual(line.replace(/^- /, '')) + '</p>');
  }
  return out.join('\n');
}

function preview(name, candidate, markdown, groups, count) {
  const title = name === 'discord' ? 'DISCORD · SYNTAX R4' : name.toUpperCase() + (name === 'web' ? ' R3' : ' R2');
  const version = name === 'discord' ? '0.33' : '0.32';
  const nav = Object.keys(modules).map(module => (
    '<a href="' + path.basename(modules[module].preview) + '">' + escape(module) + '</a>'
  )).join('');
  const categories = [...groups.entries()].map(([group, members]) => {
    const label = group === 'Functions' ? '<span data-es="Funciones">Functions</span>' : escape(group);
    return '<details open class="development-group"><summary>' + label + ' · ' + members.size + '</summary>' +
      [...members.entries()].map(([entry, variants]) =>
        '<section class="function-card development-card" id="' + entry + '" data-name="' + entry.toLowerCase() +
        '"><h3>' + escape(entry) + '</h3><pre class="signature"><code>' + escape(variants.join('\n')) + '</code></pre>' +
        variants.map(sig => '<button class="doc-action" type="button" data-copy="' + escape(sig) +
          '"><span data-es="Copiar firma">Copy signature</span></button>').join(' ') + '</section>'
      ).join('\n') + '</details>';
  }).join('\n');
  const workshop = '<a href="../docs/libraries/' + name + '.html"><span data-es="API publicada">Published API</span></a>';
  return '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' +
    '<title>' + title + ' — TRIPOL development preview</title><link rel="icon" href="../assets/tripol-emblem.png">' +
    '<link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="../docs/docs.css?v=library-categories-r6">' +
    '<link rel="stylesheet" href="reference.css"><script defer src="reference.js"></script></head>' +
    '<body class="docs-page"><header class="docs-header"><nav class="docs-top"><a class="brand" href="../index.html">' +
    '<img src="../assets/tripol-emblem.png" width="36" height="36" alt="">TRIPOL <small>PREVIEW</small></a>' +
    '<div class="docs-top-right">' + workshop + '<button type="button" class="doc-action" id="development-language">ES</button></div>' +
    '</nav></header><main class="development-reference docs-article"><div class="crumb">' +
    '<a href="../docs/index.html"><span data-es="Documentación">Documentation</span></a> / <span data-es="Desarrollo">Development</span></div>' +
    '<h1>' + title + '</h1><p class="development-intro"><span data-es="API de desarrollo de TRIPOL v' + version + '.">' +
    'TRIPOL v' + version + ' development API.</span></p><nav class="development-links">' + nav + '</nav>' + prose(markdown) +
    '<p><a href="https://github.com/tripollang/Tripol/blob/main/' + candidate.reference +
    '"><span data-es="Referencia y código en GitHub">Reference and code on GitHub</span></a></p>' +
    '<h2><span data-es="Referencia de firmas">Signature reference</span> <small>' + count + '</small></h2>' +
    '<input id="development-search" type="search" placeholder="Filter functions or methods" aria-label="Filter functions or methods">' +
    categories + '</main></body></html>\n';
}

for (const [name, entry] of Object.entries(modules)) {
  const source = preparedSource(name, entry);
  const api = publicSignatures(source, name);
  if (entry.source) {
    const groups = new Map();
    const inventoryLines = [];
    for (const item of declarations(source)) {
      const [owner, method] = item.name.split('.');
      if ((method || owner).startsWith('__')) continue;
      const group = method ? owner : 'Functions';
      const members = groups.get(group) || new Map();
      groups.set(group, members);
      const list = members.get(item.name) || [];
      const raw = ('func ' + item.name + '(' + item.parameters + ') ' + item.returns).trimEnd();
      list.push(raw);
      members.set(item.name, list);
      inventoryLines.push('- ' + quote + raw + quote);
    }
    const markdown = read(entry.reference).split(inventory)[0].trimEnd() + '\n';
    fs.writeFileSync(path.join(root, entry.reference), markdown + '\n' + inventory +
      '\n\n## Firmas públicas / Public signatures\n\n' + inventoryLines.join('\n') + '\n');
    if (site) fs.writeFileSync(path.join(site, entry.preview), preview(name, entry, markdown, groups, api.size));
  }
  for (const [key, variants] of api) {
    const parts = key.split('.');
    const leaf = parts.pop();
    const namespace = parts.join('.');
    const group = completions[namespace] ??= {};
    group[leaf] = variants.map(sig => parts.length === 1 ? sig : sig.slice(('func ' + name + '.').length)).join('\n');
  }
  stats[name] = { entries: api.size, signatures: [...api.values()].reduce((sum, values) => sum + values.length, 0) };
}
fs.writeFileSync(path.join(root, 'vscode/development-catalog.json'), JSON.stringify(completions, null, 2) + '\n');
console.log(JSON.stringify(stats));
