import shutil
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=R+'/dev/claude-version.html'; dst=R+'/index.html'
s=open(src).read()
def rep(a,b):
    global s
    assert a in s, a[:60]
    s=s.replace(a,b,1)
rep('<meta name="viewport" content="width=device-width, initial-scale=1">',
 '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="theme-color" content="#b8323c">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-status-bar-style" content="default">\n<meta name="apple-mobile-web-app-title" content="Runā angliski">\n<link rel="manifest" href="manifest.json">\n<link rel="apple-touch-icon" href="icon-180.png">\n<link rel="icon" href="icon-192.png">')
rep('.topin{max-width:620px;margin:0 auto;display:flex;align-items:center;gap:6px;padding:10px 16px}',
 '.topin{max-width:620px;margin:0 auto;display:flex;align-items:center;gap:6px;padding:calc(10px + env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) 10px max(16px,env(safe-area-inset-left))}')
rep('margin:0 auto;display:flex;align-items:center;gap:14px;padding:16px}',
 'margin:0 auto;display:flex;align-items:center;gap:14px;padding:calc(16px + env(safe-area-inset-top)) 16px 16px}')
rep('body{margin:0;','body{margin:0;-webkit-text-size-adjust:100%;overscroll-behavior-y:none;')
rep('<main class="view" id="view"></main>',
 '<div id="inst" class="view" style="padding-bottom:0" hidden><div class="card" style="display:flex;gap:12px;align-items:center;border-color:var(--blue)"><div style="flex:1"><b>Uzliec lietotni uz telefona!</b><br><span style="color:var(--soft);font-size:16px">Safari apakšā nospied „Kopīgot” (kvadrāts ar bultiņu), tad „Pievienot sākuma ekrānam”.</span></div><button class="x" data-act="hideinst" aria-label="Aizvērt">×</button></div></div>\n<main class="view" id="view"></main>')
rep("Skolotājs strādā, kad lapa ir atvērta Claude lietotnē. Pārējās nodarbības darbojas arī bez viņa.",
 "AI skolotājs šajā testa versijā vēl nav pieslēgts. Tas būs pieejams pilnajā versijā. Visas nodarbības darbojas jau tagad.")
rep("function startMic(mode,btn){\n  if(!D)return;",
 "function startMic(mode,btn){\n  if(!D)return;\n  if(D.setLang)D.setLang(mode==='ask'?'lv-LV':'en-US');")
rep("const use=n=>(window.claude&&typeof window.claude.use==='function')?window.claude.use(n).catch(()=>null):Promise.resolve(null);",
 """function webSR(){
  const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R)return null;
  let r=null,lang='en-US';const cb={p:()=>{},f:()=>{},s:()=>{}};
  return{setLang(l){lang=l},
   start(){return new Promise((res,rej)=>{try{r=new R();r.lang=lang;r.interimResults=true;r.continuous=false;
     r.onresult=e=>{for(let i=e.resultIndex;i<e.results.length;i++){const t=e.results[i][0].transcript;if(e.results[i].isFinal)cb.f({text:t});else cb.p({text:t})}};
     r.onerror=e=>cb.s({state:'idle',reason:e.error});r.onend=()=>cb.s({state:'idle',reason:'stopped'});
     r.start();res()}catch(e){rej({code:'failed'})}})},
   stop(){try{r&&r.stop()}catch(e){}return Promise.resolve()},
   onPartial(f){cb.p=f},onFinal(f){cb.f=f},onState(f){cb.s=f}};
}
const use=n=>{
  if(window.claude&&typeof window.claude.use==='function')return window.claude.use(n).catch(()=>null).then(x=>x||(n==='dictation'?webSR():null));
  return Promise.resolve(n==='dictation'?webSR():null);
};
const standalone=window.navigator.standalone===true||matchMedia('(display-mode: standalone)').matches;
const isIOS=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
try{if(isIOS&&!standalone&&!localStorage.getItem('runa-inst'))$('#inst').hidden=false}catch(e){}
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{});""")
rep("case 'close':closeModal();break;","case 'close':closeModal();break;\n    case 'hideinst':$('#inst').hidden=true;try{localStorage.setItem('runa-inst','1')}catch(e){}break;")
open(dst,'w').write(s)
sw=open(R+'/sw.js').read()
import re
sw=re.sub(r"const CACHE='runa-v\d+';","const CACHE='runa-v3';",sw)
open(R+'/sw.js','w').write(sw)
print('pwa ok')
