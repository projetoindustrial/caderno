const {JSDOM}=require('jsdom'),fs=require('fs');
const base=(process.argv[2]||'.')+'/';
let html=fs.readFileSync(base+'index.html','utf8');
const dom=new JSDOM(html,{url:process.argv[3]||'http://localhost:8123/',runScripts:'dangerously',resources:'usable',pretendToBeVisual:true,
 beforeParse(w){w.matchMedia=w.matchMedia||(()=>({matches:false,addEventListener(){},addListener(){}}));w.scrollTo=()=>{};w.fetch=()=>Promise.reject(new Error('x'));w.HTMLCanvasElement.prototype.getContext=()=>null;}});
const w=dom.window,d=w.document;const errs=[];w.addEventListener('error',e=>errs.push(e.message));
setTimeout(()=>{
 const t=s=>[...d.querySelectorAll(s)].map(e=>e.textContent.trim().replace(/\s+/g,' '));
 console.log('hub:',!!d.querySelector('#hub'),'| contagem:',t('#ncount'),'| chips:',t('.nchip').length,'| cards:',d.querySelectorAll('.ncard').length);
 console.log('card 1:',t('.ncard')[0]);
 const q=d.querySelector('.nq'); q.value='pressao'; q.dispatchEvent(new w.Event('input',{bubbles:true}));
 console.log('busca "pressao":',t('#ncount'),'| cards:',d.querySelectorAll('.ncard').length);
 q.value='zzzzz'; q.dispatchEvent(new w.Event('input',{bubbles:true})); console.log('busca vazia:',t('.nempty'));
 q.value=''; q.dispatchEvent(new w.Event('input',{bubbles:true}));
 d.querySelector('.nchip[data-c="cat-util"]').click(); console.log('chip Utilidades:',t('#ncount'));
 console.log('erros JS:',errs.slice(0,3));process.exit(0)},2500);
