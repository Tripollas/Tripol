"use strict";
const vscode = require("vscode");
const cp = require("child_process");
const path = require("path");
const { startLanguageServer } = require("./lsp-client");
const catalog = require("./catalog.json");
catalog.json.decode = "json.decode(YourStruct, jsonText) -> YourStruct";
catalog.json.encode = "json.encode(YourStruct, value) -> string";
const developmentCatalog = { ...catalog, ...require("./development-catalog.json") };
developmentCatalog.json = { ...catalog.json, ...developmentCatalog.json };
const gatewayChoices = require("./discord-gateway.json");
function activate(context) {
 const output = vscode.window.createOutputChannel("TRIPOL");
 const diagnostics = vscode.languages.createDiagnosticCollection("tripol");
 const selector = {language:"tripol",scheme:"file"};
 const serverDiagnostics = vscode.languages.createDiagnosticCollection("tripol-native");
 let server;
 let serverKey;
 const sent = new Map();
 const eligible = doc => doc?.languageId === "tripol" && doc.uri.scheme === "file" && vscode.workspace.isTrusted;
 const configuration = doc => vscode.workspace.getConfiguration("tripol", doc.uri);
 const developmentRoot = doc => {
  const root = configuration(doc).get("developmentStdlib", "");
  return path.isAbsolute(root) ? root : "";
 };
 const packagedDevelopment = doc => configuration(doc).get("developmentMode", false) && !developmentRoot(doc);
 const nativeEnabled = doc => configuration(doc).get("nativeLanguageServer", false) || !!developmentRoot(doc) || packagedDevelopment(doc);
 const compilerPrefix = doc => packagedDevelopment(doc) ? ["--tripc"] : [];
 const compilerEnvironment = doc => {
  const env = { ...process.env, TRIPOL_NO_UPDATE: "1" };
  const root = developmentRoot(doc);
  if (root) env.TRIPOL_STDLIB = root;
  return env;
 };
 const compilerFor = doc => {
  const config = vscode.workspace.getConfiguration("tripol", doc.uri);
  if (packagedDevelopment(doc)) return config.get("nativeLauncherPath", "tripol-net-run");
  return nativeEnabled(doc) ? config.get("nativeCompilerPath", "tripc") : config.get("compilerPath", "tripol");
 };
 const positionOf = value => new vscode.Position(value.line, value.character);
 const rangeOf = value => new vscode.Range(positionOf(value.start), positionOf(value.end));
 function nativeServer(doc) {
  if (!eligible(doc) || !nativeEnabled(doc)) return;
  const executable = compilerFor(doc);
  const key = JSON.stringify([executable, compilerPrefix(doc), developmentRoot(doc)]);
  if (server && serverKey !== key) resetServer();
  if (!server) {
   serverKey = key;
   server = startLanguageServer(executable, (method, params) => {
    if (method !== "textDocument/publishDiagnostics" || !params?.uri) return;
    const uri = vscode.Uri.parse(params.uri);
    const latest = vscode.workspace.textDocuments.find(doc => doc.uri.toString() === params.uri);
    if (!latest || (params.version != null && latest.version !== params.version)) return;
    serverDiagnostics.set(uri, params.diagnostics.map(d =>
     new vscode.Diagnostic(rangeOf(d.range), d.message, vscode.DiagnosticSeverity.Error)));
   }, message => output.appendLine(message), compilerEnvironment(doc), compilerPrefix(doc));
  }
  return server;
 }
 async function sync(doc) {
  const client = nativeServer(doc);
  if (!client || !(await client.ready) || client !== server) return;
  const uri = doc.uri.toString();
  const version = doc.version;
  const previous = sent.get(uri);
  const textDocument = { uri, version };
  if (previous === undefined) client.notify("textDocument/didOpen", {
   textDocument: { ...textDocument, text: doc.getText(), languageId: "tripol" },
  });
  else if (previous < version) client.notify("textDocument/didChange", {
   textDocument, contentChanges: [{ text: doc.getText() }],
  });
  sent.set(uri, version);
  return client;
 }
 async function nativeRequest(doc, method, params, token) {
  const client = await sync(doc);
  return client?.request("textDocument/" + method, { textDocument: { uri: doc.uri.toString() }, ...params }, token);
 }
 const timers = new Map();
 function refresh(doc) {
  if (!eligible(doc)) return;
  const uri = doc.uri.toString();
  clearTimeout(timers.get(uri));
  timers.set(uri, setTimeout(() => {
   timers.delete(uri);
   if (!doc.isClosed) void sync(doc);
  }, 140));
 }
 function resetServer() {
  server?.dispose();
  server = undefined;
  serverKey = undefined;
  sent.clear();
  serverDiagnostics.clear();
 }
 context.subscriptions.push(serverDiagnostics, { dispose() {
  resetServer();
  for (const timer of timers.values()) clearTimeout(timer);
 }}, vscode.workspace.onDidOpenTextDocument(refresh),
 vscode.workspace.onDidChangeTextDocument(event => refresh(event.document)),
 vscode.workspace.onDidCloseTextDocument(doc => {
  const uri = doc.uri.toString();
  clearTimeout(timers.get(uri));
  timers.delete(uri);
  if (sent.delete(uri)) server?.notify("textDocument/didClose", { textDocument: { uri } });
  serverDiagnostics.delete(doc.uri);
 }),
 vscode.workspace.onDidChangeConfiguration(event => {
  if (!["nativeLanguageServer", "nativeCompilerPath", "developmentStdlib", "developmentMode", "nativeLauncherPath"]
   .some(setting => event.affectsConfiguration("tripol." + setting))) return;
  resetServer();
  vscode.workspace.textDocuments.forEach(refresh);
 }));
 vscode.workspace.textDocuments.forEach(refresh);
 const keyword = "import if else while repeat for in break continue return show assert try catch finally throw scratch func struct let const int bool string float ints list dict task true false null some async await task_step task_limit and or not".split(" ");
 const catalogFor=doc=>developmentRoot(doc)||packagedDevelopment(doc)?developmentCatalog:catalog;
 const recordType=(catalog,source,name)=>{
  const annotated=[...source.matchAll(/\b([A-Za-z_]\w*)\s*:\s*(\w+\.\w+)\b/g)].reverse().find(m=>m[1]===name);
  if(annotated&&catalog[annotated[2]])return annotated[2];
  for(const binding of [...source.matchAll(/^\s*(?:let\s+)?([A-Za-z_]\w*)\s*=\s*(\w+)\.(\w+)\s*\(/gm)].reverse()){
   if(binding[1]!==name)continue;
   const [, , receiver, factory]=binding;
   const owner=catalog[receiver]?receiver:recordType(catalog,source.slice(0,binding.index),receiver);
   const result=catalog[owner]?.[factory]?.match(/->\s*([\w.]+)$/)?.[1];
   if(result)return result.includes(".")?result:owner.split(".")[0]+"."+result;
  }
 };
 const listMembers = {
  map: "map(transform: func(T)->U) -> list[U]",
  filter: "filter(predicate: func(T)->bool) -> list[T]"
 };
 const dictMembers = {
  get: "get(key: string) -> T?",
  set: "set(key: string, value: T) -> bool",
  has: "has(key: string) -> bool",
  remove: "remove(key: string) -> bool",
  size: "size() -> int",
  keys: "keys() -> string_list"
 };
 const members=(doc,pos,name)=>{
  const entries=catalogFor(doc);
  const source=doc.getText(new vscode.Range(0,0,pos.line,pos.character));
  const catalogType=entries[name]||entries[recordType(entries,source,name)];
  if(catalogType)return catalogType;
  const binding=[...source.matchAll(/^\s*(?:let\s+|const\s+)?(\w+)\s*(?::\s*(\w+)[^=\n]*)?=\s*(\[|\w+\s*\()/gm)]
   .reverse().find(match=>match[1]===name);
  if(binding?.[2]==="dict" || binding?.[3]?.startsWith("dict("))return dictMembers;
  if(binding?.[2]==="list" || binding?.[3]==="[" || /^(list|ints|string_list|bool_list|float_list)\s*\($/.test(binding?.[3]||""))return listMembers;
 };
 const localNames = doc => [...new Set([...doc.getText().matchAll(/\b(?:func\s+)?([A-Za-z_]\w*)\s*(?:\(|=(?!=))/g)].map(x=>x[1]))];
 context.subscriptions.push(output,diagnostics,vscode.languages.registerCompletionItemProvider(selector,{
  async provideCompletionItems(doc,pos,token){
   const line=doc.lineAt(pos.line).text.slice(0,pos.character);
   const gatewayArgument=line.match(/^\s*(\w+)\.(on|intent)\(\s*"(\w*)$/);
   if(gatewayArgument){
    const [,receiver,method,prefix]=gatewayArgument;
    if(members(doc,pos,receiver)?.[method]?.startsWith("GatewayEvents.")){
     const range=new vscode.Range(pos.line,pos.character-prefix.length,pos.line,pos.character);
     return gatewayChoices[method].filter(value=>value.startsWith(prefix)).map(value=>{
      const item=new vscode.CompletionItem(value,vscode.CompletionItemKind.EnumMember);
      item.range=range;
      return item;
     });
    }
   }
   const remote = await nativeRequest(doc, "completion", { position: { line: pos.line, character: pos.character } }, token);
   if (remote?.length) return remote.map(item => {
    const completion = new vscode.CompletionItem(item.label, item.kind - 1);
    completion.detail = item.detail;
    return completion;
   });
   const moduleMatch=line.match(/\bimport\s+tripol\.[\w]*$/);
   const member=line.match(/\b(\w+)\??\.\w*$/);
   if(moduleMatch)return Object.keys(catalogFor(doc)).filter(n=>!n.includes(".")).map(n=>new vscode.CompletionItem(n,vscode.CompletionItemKind.Module));
   const entries=member&&members(doc,pos,member[1]);
   if(entries)return Object.entries(entries).map(([name,detail])=>{const item=new vscode.CompletionItem(name,vscode.CompletionItemKind.Function);item.detail=detail;return item;});
   return [...keyword.map(n=>new vscode.CompletionItem(n,vscode.CompletionItemKind.Keyword)),...localNames(doc).map(n=>new vscode.CompletionItem(n,vscode.CompletionItemKind.Variable))];
  }
 },".","\""),vscode.languages.registerHoverProvider(selector,{
  async provideHover(doc,pos,token){
   const remote = await nativeRequest(doc, "hover", { position: { line: pos.line, character: pos.character } }, token);
   if (remote?.contents?.value) {
    const markdown = new vscode.MarkdownString();
    markdown.appendCodeblock(remote.contents.value, "tripol");
    return new vscode.Hover(markdown);
   }
   const range=doc.getWordRangeAtPosition(pos,/\w+\.\w+/);if(!range)return;const [m,n]=doc.getText(range).split(".");const signature=members(doc,pos,m)?.[n];if(signature){const md=new vscode.MarkdownString();md.appendCodeblock(signature,"tripol");return new vscode.Hover(md,range);}}
 }),vscode.languages.registerDefinitionProvider(selector,{
  async provideDefinition(doc,pos,token){
   const remote = await nativeRequest(doc, "definition", { position: { line: pos.line, character: pos.character } }, token);
   if (remote) return [remote].flat().map(item => new vscode.Location(vscode.Uri.parse(item.uri), rangeOf(item.range)));
   const r=doc.getWordRangeAtPosition(pos);if(!r)return;const name=doc.getText(r);for(let i=0;i<doc.lineCount;i++){const m=doc.lineAt(i).text.match(/^\s*func\s+(\w+)\s*\(/);if(m&&m[1]===name)return new vscode.Location(doc.uri,new vscode.Position(i,0));}}
 }),vscode.languages.registerSignatureHelpProvider(selector,{
  async provideSignatureHelp(doc,pos,token){
   const remote = await nativeRequest(doc, "signatureHelp", { position: { line: pos.line, character: pos.character } }, token);
   if (!remote?.signatures?.length) return;
   const help = new vscode.SignatureHelp();
   help.activeSignature = remote.activeSignature;
   help.activeParameter = remote.activeParameter;
   help.signatures = remote.signatures.map(entry => {
    const signature = new vscode.SignatureInformation(entry.label);
    signature.parameters = entry.parameters.map(parameter => new vscode.ParameterInformation(parameter.label));
    return signature;
   });
   return help;
  }
 },"(",","));
 context.subscriptions.push(vscode.languages.registerDocumentFormattingEditProvider(selector,{
  async provideDocumentFormattingEdits(doc,options,token){
   if(!vscode.workspace.isTrusted)return [];
   const remote = await nativeRequest(doc, "formatting", { options }, token);
   if (remote) return remote.map(edit => vscode.TextEdit.replace(rangeOf(edit.range), edit.newText));
   const exe=compilerFor(doc);
   return new Promise((resolve,reject)=>{
    const child=cp.execFile(exe,[...compilerPrefix(doc),"fmt","--stdin"],{cwd:path.dirname(doc.uri.fsPath),timeout:30000,maxBuffer:4*1024*1024,windowsHide:true,env:compilerEnvironment(doc)},(err,stdout,stderr)=>{
     if(err){reject(new Error(stderr||err.message));return;}
     const end=doc.lineAt(doc.lineCount-1).range.end;
     resolve(stdout===doc.getText()?[]:[vscode.TextEdit.replace(new vscode.Range(new vscode.Position(0,0),end),stdout)]);
    });
    child.stdin.on("error",()=>{});
    child.stdin.end(doc.getText(),"utf8");
   });
  }
 }));
 const invoke=(doc,mode)=>{
  if(!vscode.workspace.isTrusted){vscode.window.showWarningMessage("TRIPOL requires a trusted workspace for compiler commands.");return;}
  if(!doc||doc.languageId!=="tripol"||doc.uri.scheme!=="file")return;
  if(doc.isDirty){vscode.window.showWarningMessage("Save the TRIPOL file first.");return;}
  const exe=compilerFor(doc);
  const args=[...compilerPrefix(doc),mode,doc.uri.fsPath];
  const native = nativeEnabled(doc);
  if(mode==="check"&&!native)args.push("--diagnostics=json");
  // execFile uses an argument vector, not shell interpolation.
  cp.execFile(exe,args,{cwd:path.dirname(doc.uri.fsPath),timeout:30000,maxBuffer:1024*1024,windowsHide:true,env:compilerEnvironment(doc)},(err,stdout,stderr)=>{
   output.appendLine("TRIPOL "+mode+" "+doc.uri.fsPath);output.append(stdout||"");output.append(stderr||"");
   if(mode==="check"){
    const list=[];
    if (err && native) {
     const diagnostic = /^.*?:(\d+):(\d+): (.+)$/m.exec(stdout || stderr || "");
     if (diagnostic) {
      const line = Math.min(doc.lineCount - 1, Math.max(0, Number(diagnostic[1]) - 1));
      const source = doc.lineAt(line).text;
      const column = Math.min(source.length, Buffer.from(source).subarray(0, Number(diagnostic[2]) - 1).toString().length);
      list.push(new vscode.Diagnostic(new vscode.Range(line, column, line, Math.min(source.length, column + 1)),
       diagnostic[3], vscode.DiagnosticSeverity.Error));
     }
    } else if (err) {
     for (const line of (stderr || "").split(/\r?\n/)) {
      try {
       const d = JSON.parse(line);
       if (!d.message) continue;
       const i = Math.min(doc.lineCount - 1, Math.max(0, (d.line || 1) - 1));
       const column = Math.min(doc.lineAt(i).text.length, Math.max(0, (d.column || 1) - 1));
       const item = new vscode.Diagnostic(new vscode.Range(i, column, i, Math.min(doc.lineAt(i).text.length, column + 1)),
        [d.message, d.hint, d.suggestion && "Did you mean " + d.suggestion + "?"].filter(Boolean).join("\n"),
        vscode.DiagnosticSeverity.Error);
       item.code = d.code;
       list.push(item);
      } catch {}
     }
    }
    if (err && !list.length) list.push(new vscode.Diagnostic(new vscode.Range(0,0,0,1),err.message,vscode.DiagnosticSeverity.Error));
    diagnostics.set(doc.uri,list);
   }else{output.show(true);if(err)vscode.window.showErrorMessage("TRIPOL "+mode+" failed; see output.");}
  });
 };
 for(const mode of ["check","build","run"])context.subscriptions.push(vscode.commands.registerCommand("tripol."+mode,()=>invoke(vscode.window.activeTextEditor?.document,mode)));
 context.subscriptions.push(vscode.workspace.onDidSaveTextDocument(doc=>{if(vscode.workspace.getConfiguration("tripol",doc.uri).get("checkOnSave",false))invoke(doc,"check");}),vscode.workspace.onDidCloseTextDocument(doc=>diagnostics.delete(doc.uri)));
}
module.exports={activate,deactivate(){}};
