const fs=require('fs'),{JSDOM}=require('jsdom');
const html=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8');
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'http://localhost/'});
const w=dom.window;
const R=[]; const ck=(n,p,d)=>{R.push(p);console.log(`${p?'PASS':'FAIL'}  ${n}${d?'  → '+d:''}`)};
setTimeout(()=>{
 try{
  w.eval('window.__M=()=>M;');
  const M=w.__M();
  ck('catalog loads',Array.isArray(M)&&M.length===175,'entries='+M.length);
  const byId=i=>M.find(m=>m.id===i);
  ['claude-fable-52','claude-opus-55','claude-sonnet-55','claude-haiku-55','gpt-63-astra','gpt-62-sol','gpt-61-terra','gpt-6-luna','gemini-4-carbon','gemini-4-neon','gemini-4-hydrogen','grok-47','amazon-ergo','deepseek-v41-flash','qwen4-max','falcon-h1-arabic','jais-2-70b','sarvam-105b','allam-34b','fanar-2-27b','sea-lion-v48','k-exaone-2','apertus-70b']
    .forEach(i=>ck('present: '+i,!!byId(i)));
  ['claude37','claude35sonnet','claude3opus','gpt35turbo','grok3','bloom176b','claude-fable-5','claude-mythos-5','o3','o4-mini','gpt41-nano','gemini25','gemini20-flash','deepseek-v3','deepseek-r1']
    .forEach(i=>ck('removed: '+i,!byId(i)));
  ck('all entries have sovereignty',M.every(m=>m.sovereignty&&m.sovereignty.uae));
  ck('all entries have numeric pricing',M.every(m=>typeof m.pIn==='number'&&typeof m.pOut==='number'));
  ck('all scores in range',M.every(m=>['q','s','c','l'].every(k=>typeof m.scores[k]==='number'&&m.scores[k]>=0&&m.scores[k]<=100)));
  ck('Opus 5.5 priced $4/$20',byId('claude-opus-55').pIn===4&&byId('claude-opus-55').pOut===20);
  ck('Fable 5.2 priced $8/$40',byId('claude-fable-52').pIn===8&&byId('claude-fable-52').pOut===40);
  ck('GPT-6.3 Astra priced $8/$40',byId('gpt-63-astra').pIn===8&&byId('gpt-63-astra').pOut===40);
  ck('Gemini 4 Carbon priced $4/$20 (post-intro)',byId('gemini-4-carbon').pIn===4&&byId('gemini-4-carbon').pOut===20);
  ck('every Dec 2026 addition carries a verification stamp',M.filter(m=>m.added).every(m=>/2026-12-21/.test(m.verified||'')));
  ck('GPT-4o flagged for 14 Jan 2027 shutdown',byId('gpt4o').cons.some(c=>/14 Jan 2027/.test(c)));
  ck('Sonnet 5.5 priced $2/$10',byId('claude-sonnet-55').pIn===2&&byId('claude-sonnet-55').pOut===10);
  ck('Grok 4.6 priced $2/$6',byId('grok-46').pIn===2&&byId('grok-46').pOut===6);
  ck('GPT-6 Luna priced $0.10/$0.50',byId('gpt-6-luna').pIn===0.1&&byId('gpt-6-luna').pOut===0.5);
  // hero counters derived
  const t=w.document.getElementById('hs-total');
  ck('hero total counter updated',t&&t.textContent==='175','shows '+(t&&t.textContent));
  const sb=w.document.getElementById('sbMeta');
  ck('sidebar meta shows updated count',sb&&/17\d/.test(sb.textContent),sb&&sb.textContent);
  // no stale May 2026 copy left in visible text
  const body=w.document.body.textContent;
  // The only remaining "May 2026" is the ranked-8 infographic, which is a dated
  // snapshot and must stay labelled as one rather than be silently re-dated.
  const mays=(body.match(/May 2026/g)||[]).length;
  ck('stale May 2026 copy removed except the labelled snapshot',mays<=2,'occurrences='+mays);
  ck('ranked-8 snapshot is flagged as not refreshed',/Not refreshed in the Aug or Dec 2026 updates/.test(body));
  ck('upcoming list no longer calls Claude 5 "expected"',!/Claude 5[\s\S]{0,40}Expected H2 2026/.test(body));
  ck('upcoming list shows GPT-6.3 Astra shipped',/GPT-6\.3 Astra/.test(body));
  ck('deprecation warnings surfaced',/14 Jan 2027/.test(body));
  ck('regional models list their languages',M.filter(m=>m.regional).every(m=>Array.isArray(m.langs)&&m.langs.length>=2));
  ck('Claude no longer claimed in-region in the UAE',['claude-opus-5','claude-sonnet-5','claude-haiku-45'].every(i=>byId(i).sovereignty.uae==='partial'&&/global cross-Region/.test(byId(i).sovereignty.note)));
  ck('Qwen hosted API not claimed in Dubai',!/DashScope UAE|Alibaba Cloud UAE \(Dubai\)'/.test(JSON.stringify(byId('qwen25-72b').sovereignty.regions)));
  ck('new pages exist',['whatsnew','cyber','outlook','regions','about'].every(p=>w.document.getElementById('page-'+p)));
  w.eval("goPage('whatsnew')");
  ck('what\'s new grid lists every addition',w.document.querySelectorAll('#wnGrid .wn-card').length===M.filter(m=>m.added).length);
 }catch(e){ck('suite ran',false,e.stack.split('\n').slice(0,3).join(' | '));}
 const f=R.filter(x=>!x).length;
 console.log('\n'+'='.repeat(60));console.log(`${R.length-f}/${R.length} passed`);
 process.exit(f?1:0);
},2500);
