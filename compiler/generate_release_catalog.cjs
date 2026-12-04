"use strict";

// Keep the public v0.30 catalog and examples intact and derive the release
// candidate inventory from the source signatures and their documented probes.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const { publicSignatures } = require("../cmd/tripol-web/api-signatures.cjs");

const root = path.resolve(__dirname, "..");
const site = path.resolve(process.argv[2]);
const playground = path.join(site, "playground");
const old = vm.createContext({});
for (const file of ["examples-r3.js", "library-catalog-r6.1.js"]) {
    vm.runInContext(fs.readFileSync(path.join(playground, file), "utf8"), old);
}
const retired = new Set(["animation", "camera", "canvas", "game", "particles", "physics", "sprite"]);
const aliases = new Set(["http", "https"]);
const modules = new Map(old.TripolLibraries.map(module => [module.name, module]));

function imports(source) {
    return [...source.matchAll(/^\s*import tripol\.(\w+)\b/gm)].map(match => match[1]);
}

function migrate(source) {
    if (imports(source).includes("events")) {
        source = source.replace(/^import tripol\.game\s*$/gm, "")
            .replace(/^game\.(?:window|close)\([^\n]*\)\s*$/gm, "").trim();
    }
    let included = false;
    return source.replace(/^import tripol\.(?:http|https|web)[ \t]*(\r?\n|$)/gm, (_, eol) => {
        if (included) return "";
        included = true;
        return "import tripol.web" + eol;
    }).replace(/\bhttps\.(get|request|client)\b/g, "web.secure_$1").replace(/\bhttp\.(\w+)\b/g, "web.$1");
}

function entryKey(entry) {
    return [entry.receiver, entry.name].filter(Boolean).join(".");
}

const official = fs.readdirSync(path.join(root, "stdlib")).filter(name => name.endsWith(".tri")).sort();
const api = official.map(file => {
    const name = path.basename(file, ".tri");
    const from = name === "web" ? modules.get("http") : modules.get(name);
    assert.ok(from, name);
    const data = { ...from, name, functions: [], methods: [] };
    const entries = new Map([...from.functions, ...(from.methods || [])].map(entry => [entryKey(entry), entry]));
    if (name === "web") {
        const httpsGet = modules.get("https").functions.find(entry => entry.name === "get");
        entries.set("secure_get", httpsGet);
    }
    const declaration = publicSignatures(fs.readFileSync(path.join(root, "stdlib", file), "utf8"), name);
    for (const [qualified, signatures] of declaration) {
        const key = qualified.slice(name.length + 1);
        const entry = entries.get(key);
        assert.ok(entry, `Missing documented example for ${qualified}`);
        assert.ok(!imports(migrate(entry.source)).some(module => retired.has(module)), `Retired import in ${qualified}`);
        const [, member] = key.split(".");
        data[member ? "methods" : "functions"].push({
            ...entry, name: member || key, signature: signatures.join("\n"), source: migrate(entry.source),
        });
    }
    return data;
});

const examples = [];
const metadata = [];
const matrix = { playground: [], api: [] };
for (const [index, sample] of old.TripolExamples.entries()) {
    const meta = old.TripolExampleMeta[index];
    const original = imports(sample[2]);
    if (retired.has(meta.lib) || original.some(name => retired.has(name))) {
        matrix.playground.push({ index, name: sample[0], status: "retired", modules: original.filter(name => retired.has(name)) });
        continue;
    }
    const source = migrate(sample[2]);
    const name = aliases.has(meta.lib) ? "web" : meta.lib;
    const current = examples.length;
    const status = source === sample[2] && name === meta.lib ? "conserved" : "migrated";
    matrix.playground.push({ index, name: sample[0], status, current, native: Boolean(meta.native) });
    examples.push([sample[0], sample[1], source, ...sample.slice(3)]);
    metadata.push({ ...meta, lib: name });
}
for (const module of old.TripolLibraries) {
    for (const entry of [...module.functions, ...(module.methods || [])]) {
        const from = module.name + "." + entryKey(entry);
        if (retired.has(module.name)) {
            matrix.api.push({ from, status: "retired" });
            continue;
        }
        let to = from.replace(/^http\./, "web.").replace(/^https\./, "web.secure_");
        const target = api.find(item => item.name === to.split(".")[0]);
        assert.ok([...target.functions, ...target.methods].some(item => target.name + "." + entryKey(item) === to), to);
        const changed = from !== to || migrate(entry.source) !== entry.source ||
            entry.signature.includes("http.") || entry.signature.includes("https.");
        matrix.api.push({ from, to, status: changed ? "migrated" : "conserved" });
    }
}
const catalog = `(function(root){root.TripolCandidateLibraries=${JSON.stringify(api)};})(globalThis);\n`;
const samples = `(function(root){root.TripolCandidateExamples=${JSON.stringify(examples)};root.TripolCandidateExampleMeta=${JSON.stringify(metadata)};})(globalThis);\n`;
fs.writeFileSync(path.join(playground, "library-catalog-v031.js"), catalog);
fs.writeFileSync(path.join(playground, "examples-v031.js"), samples);
fs.writeFileSync(path.join(root, "docs/phase6-equivalence.json"), JSON.stringify(matrix, null, 2) + "\n");
const aiPath = path.join(root, "TRIPOL-AI.md");
const ai = fs.readFileSync(aiPath, "utf8");
const section = "# Complete standard library reference / Biblioteca estándar completa";
const start = ai.indexOf(section);
const end = ai.indexOf("# Additional official guides", start);
assert.ok(start >= 0 && end > start);
const reference = [section, "", "TRIPOL v0.31 release candidate / Candidato de lanzamiento TRIPOL v0.31.", ""];
for (const item of api) {
    reference.push(`## tripol.${item.name} — ${item.functions.length} functions, ${item.methods.length} methods`, "");
    for (const entry of [...item.functions, ...item.methods]) {
        reference.push(`### ${item.name}.${entryKey(entry)}`, "", "```tripol", entry.signature, "```", "",
            `EN · ${entry.en}`, `ES · ${entry.es}`, "", "```tripol", entry.source, "```", "");
        if (entry.expected != null) reference.push("```output", entry.expected.trimEnd(), "```", "");
    }
}
fs.writeFileSync(aiPath, ai.slice(0, start) + reference.join("\n") + "\n" + ai.slice(end));

const statistics = {
    libraries: api.length,
    functions: api.reduce((n, item) => n + item.functions.length, 0),
    methods: api.reduce((n, item) => n + item.methods.length, 0),
    signatures: api.flatMap(item => [...item.functions, ...item.methods])
        .reduce((n, entry) => n + entry.signature.split("\n").length, 0),
    previous: {
        playground: Object.groupBy(matrix.playground, row => row.status),
        api: Object.groupBy(matrix.api, row => row.status),
    },
    examples: examples.length,
    nativeExamples: metadata.filter(meta => meta.native).length,
};
for (const key of ["playground", "api"]) {
    statistics.previous[key] = Object.fromEntries(Object.entries(statistics.previous[key]).map(([status, rows]) => [status, rows.length]));
}
console.log(JSON.stringify(statistics, null, 2));

const siteDocs = path.join(site, "docs");
const docs = path.join(siteDocs, "libraries");
const esc = text => String(text).replace(/[&<>"']/g, char =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
const article = /(<article\b[^>]*>)[\s\S]*?(<\/article>)/;
const links = api.map(({ name, functions, methods }) => {
    const doc = name === "discord" ? "discord-v031" : name;
    return `<li><a href="libraries/${doc}.html">tripol.${name}</a> · ${functions.length} + ${methods.length}</li>`;
}).join("\n");
const shell = fs.readFileSync(path.join(siteDocs, "genesis.html"), "utf8");
fs.writeFileSync(path.join(siteDocs, "libraries-v031.html"), shell.replace("<title>self", "<title>TRIPOL v0.31 libraries")
    .replace(article, (_, startTag, endTag) => `${startTag}
<h1><span data-es="Bibliotecas de TRIPOL v0.31">TRIPOL v0.31 libraries</span></h1>
<p><span data-es="El candidato incluye ${statistics.libraries} bibliotecas, ${statistics.functions} funciones y ${statistics.methods} métodos.">The candidate includes ${statistics.libraries} libraries, ${statistics.functions} functions and ${statistics.methods} methods.</span></p>
<p><a href="libraries.html"><span data-es="Catálogo público de v0.30">Public v0.30 catalog</span></a></p>
<ul>${links}</ul>${endTag}`));

for (const name of ["web", "discord"]) {
    const item = api.find(lib => lib.name === name);
    const template = fs.readFileSync(path.join(docs, name === "web" ? "http.html" : "discord.html"), "utf8");
    const cards = [...item.functions, ...item.methods].map((entry) => {
        const id = entryKey(entry);
        return `<section class="function-card" id="${id}"><h3>${name}.${id}</h3><p><span data-es="${esc(entry.es)}">${esc(entry.en)}</span></p>
<pre class="signature"><code>${esc(entry.signature)}</code></pre>
<pre><code class="language-tripol">${esc(entry.source)}</code></pre></section>`;
    }).join("\n");
    const intro = name === "web" ? `<p><span data-es="API unificada de HTTP y HTTPS. La construcción de peticiones y el procesamiento de respuestas funcionan en el Playground cuando el ejemplo no abre una conexión. El transporte nativo verifica TLS y negocia HTTP/2.">Unified HTTP and HTTPS API. Build requests and process responses in the Playground with examples that work offline. The native transport verifies TLS and negotiates HTTP/2.</span></p>
<pre data-native-only><code class="language-tripol">import tripol.web

response = web.get("https://example.com")
show response.status
show response.text</code></pre>` : "";
    fs.writeFileSync(path.join(docs, name === "discord" ? "discord-v031.html" : "web.html"), template
        .replace(/<title>[^<]+/, `<title>tripol.${name} — TRIPOL v0.31`)
        .replace(article, (_, startTag, endTag) => `${startTag}<h1>tripol.${name}</h1>
<p><a href="../libraries-v031.html"><span data-es="Catálogo v0.31">v0.31 catalog</span></a></p>
${intro}\n${cards}${endTag}`));
}
