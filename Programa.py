from flask import Flask, render_template_string
from pyngrok import ngrok

app = Flask(__name__)

# ==============================================================================
# 1. CONFIGURACIÓN DE ACCESO Y USUARIOS (COMENTADA PARA TU REFERENCIA)
# ==============================================================================
# Los usuarios, contraseñas y lógica de sesión viven dentro de la variable
# HTML_COMPLETO (más abajo), específicamente en el bloque <script> inicial.
#
# Si buscas en este código la línea que dice: const USERS=[
# Encontrarás los 3 usuarios configurados por defecto:
#   - Administrador -> Usuario: 'admin'    | Contraseña: 'admin123'
#   - Técnico       -> Usuario: 'tecnico'  | Contraseña: 'tecnico123'
#   - Operario      -> Usuario: 'operario' | Contraseña: 'operario123'
#
# ¿Dónde se guardan los datos?
#   - En la constante: store.get('pl_db_v1') dentro del HTML. Esto utiliza
#     el almacenamiento local del navegador (localStorage) de cada dispositivo.
# ==============================================================================

# ==============================================================================
# 2. CÓDIGO COMPLETO DE TU PÁGINA WEB (HTML + CSS + JAVASCRIPT)
# ==============================================================================
HTML_COMPLETO = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reportes de línea de llenado</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Public+Sans:wght@400;500;600&display=swap">
<style>
:root{--bg:#ECEFF2;--panel:#fff;--ink:#14202B;--ink2:#536170;--line:#D6DCE2;--navy:#0E2233;--navy2:#16324A;--amber:#E5A02D;--amber-ink:#7A4B00;--bar:#1F6FA8;--bar2:#A7B4C0;--cum:#D9822B;--s1:#2B7BB9;--s2:#D9822B;--ok:#2E7D4F;--bad:#B3392F;--warn:#9A6A00;--soft:#F5F7F9;--radius:8px}
@media (prefers-color-scheme:dark){:root{--bg:#0C141D;--panel:#142030;--ink:#E7EDF3;--ink2:#9DAAB7;--line:#27384A;--soft:#1A2A3C;--bar:#5AA9E6;--bar2:#51657A;--cum:#F0A04B;--s1:#5AA9E6;--s2:#F0A04B;--amber-ink:#F5C46B;--ok:#6CC38E;--bad:#F08178;--warn:#E6B45A}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Public Sans",system-ui,sans-serif}
h1,h2,h3{font-family:"Barlow Condensed",sans-serif;font-weight:600;margin:0;letter-spacing:.2px}
button,input,select,textarea{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--amber);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
.btn{background:var(--navy);color:#fff;border:0;border-radius:var(--radius);padding:9px 16px;cursor:pointer;font-weight:500}
.btn:hover{background:var(--navy2)}
.btn.alt{background:transparent;color:var(--ink);border:1px solid var(--line)}
.btn.alt:hover{background:var(--soft)}
.btn.amb{background:var(--amber);color:#2A1A00}
.btn.sm{padding:5px 10px;font-size:13px}
.muted{color:var(--ink2)}
.hide{display:none!important}
</style>
</head>
<body>
<div id="app"></div>
<div id="tip" role="tooltip"></div>
<div id="toast" role="status" aria-live="polite"></div>
<div id="modal" class="hide" role="dialog" aria-modal="true"></div>

<style>
#tip{position:fixed;z-index:60;display:none;background:var(--navy);color:#fff;padding:7px 10px;border-radius:6px;font-size:13px;white-space:pre-line;pointer-events:none;max-width:260px;line-height:1.4}
#toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:var(--navy);color:#fff;padding:10px 18px;border-radius:8px;z-index:70;opacity:0;pointer-events:none;transition:opacity .2s}
#toast.on{opacity:1}
#modal{position:fixed;inset:0;background:rgba(8,16,24,.6);z-index:50;display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:32px 14px}
#modal .box{background:var(--panel);border-radius:12px;max-width:680px;width:100%;padding:22px 24px}
#modal.hide{display:none}
</style>

<style>
.login{min-height:100vh;display:grid;grid-template-columns:1.1fr 1fr}
.login .hero{background:var(--navy);color:#fff;padding:56px 48px;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden}
.login .hero h1{font-size:clamp(34px,5vw,56px);line-height:1.02;max-width:12ch;font-weight:700}
.login .hero p{max-width:38ch;color:#B9C7D4;margin:18px 0 0}
.drops{display:flex;gap:10px;align-items:flex-end}
.drops i{display:block;width:26px;background:var(--amber);border-radius:2px 2px 0 0;opacity:.95}
.login .formside{display:grid;place-items:center;padding:32px}
.login form{width:100%;max-width:340px}
.login label{display:block;font-weight:500;margin:14px 0 4px}
.field{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:var(--radius);background:var(--panel)}
.demo{margin-top:22px;padding:12px 14px;background:var(--soft);border-radius:var(--radius);font-size:13px;color:var(--ink2)}
.demo b{color:var(--ink)}
@media(max-width:760px){.login{grid-template-columns:1fr}.login .hero{padding:32px 24px;min-height:260px}}
.top{background:var(--navy);color:#fff;display:flex;align-items:center;gap:18px;padding:0 22px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:12px;padding:12px 0}
.brand .mark{width:16px;height:16px;background:var(--amber);border-radius:0 50% 50% 50%;transform:rotate(45deg)}
.brand b{display:block;font:600 19px/1 "Barlow Condensed";letter-spacing:.3px}
.brand small{color:#9FB3C5;font-size:12px}
.top nav{display:flex;gap:2px;flex:1;flex-wrap:wrap}
.top nav button{background:none;border:0;color:#B9C7D4;padding:18px 10px 15px;white-space:nowrap;cursor:pointer;border-bottom:3px solid transparent;font-weight:500}
.top nav button:hover{color:#fff}
.top nav button[aria-current=page]{color:#fff;border-bottom-color:var(--amber)}
.who{display:flex;align-items:center;gap:12px;font-size:13px;color:#B9C7D4}
.who .role{background:var(--amber);color:#2A1A00;border-radius:20px;padding:2px 10px;font-weight:600;font-size:12px}
.who .btn{background:transparent;border:1px solid #38546d;color:#fff;padding:5px 12px}
main{max-width:1180px;margin:0 auto;padding:24px 20px 60px}
.head{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:16px}
.head h2{font-size:30px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px}
.card h3{font-size:21px;margin-bottom:2px}
.card .sub{color:var(--ink2);font-size:13px;margin:0 0 12px}
.grid{display:grid;gap:16px}
.g2{grid-template-columns:1fr 1fr}
@media(max-width:900px){.g2{grid-template-columns:1fr}}
.banner{background:#FFF4DC;color:#6B4300;border:1px solid #F0D9A4;border-radius:var(--radius);padding:10px 14px;margin-bottom:16px;display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;font-size:14px}
@media (prefers-color-scheme:dark){.banner{background:#33290F;color:#F0D79A;border-color:#5A4718}}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px;align-items:center}
.filters select,.filters input{padding:7px 10px;border:1px solid var(--line);border-radius:var(--radius);background:var(--panel)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px}
@media(max-width:800px){.kpis{grid-template-columns:repeat(2,1fr)}}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 16px}
.kpi span{display:block;font-size:13px;color:var(--ink2)}
.kpi b{font:600 34px/1.1 "Barlow Condensed"}
.kpi small{display:block;color:var(--ink2);font-size:12px}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--ink2);margin:6px 0 4px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.legend i.ln{height:3px;border-radius:2px;vertical-align:3px}
svg.ch{width:100%;height:auto;display:block}
svg .gr{stroke:var(--line);stroke-width:1}
svg .tl{fill:var(--ink2);font-size:11.5px;font-family:"Public Sans"}
svg .b1{fill:var(--bar)}svg .b2{fill:var(--bar2)}svg .bs1{fill:var(--s1)}svg .bs2{fill:var(--s2)}
svg .cl{stroke:var(--cum);fill:none;stroke-width:2}
svg .cd{fill:var(--cum);stroke:var(--panel);stroke-width:2}
svg .l1{stroke:var(--s1);fill:none;stroke-width:2}svg .l2{stroke:var(--s2);fill:none;stroke-width:2}
svg .d1{fill:var(--s1);stroke:var(--panel);stroke-width:2}svg .d2{fill:var(--s2);stroke:var(--panel);stroke-width:2}
svg .ref{stroke:var(--ink2);stroke-dasharray:4 4;stroke-width:1}
svg .hit{fill:transparent}
svg .col .xh{stroke:var(--ink2);stroke-width:1;opacity:0}
svg .col:hover .xh{opacity:.5}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden}
.seg button{background:var(--panel);border:0;padding:6px 12px;cursor:pointer;font-size:13px;border-right:1px solid var(--line)}
.seg button:last-child{border-right:0}
.seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.tools{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:8px}
.empty{padding:36px 12px;text-align:center;color:var(--ink2)}
</style>

<style>
table{border-collapse:collapse;width:100%;font-size:14px}
th{text-align:left;font-weight:600;color:var(--ink2);font-size:12.5px;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
tbody tr.click{cursor:pointer}
tbody tr.click:hover{background:var(--soft)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.wrap{overflow-x:auto}
.tag{display:inline-block;padding:1px 9px;border-radius:20px;font-size:12px;font-weight:500;border:1px solid var(--line);white-space:nowrap}
.tag.Crítica,.tag.Alta{color:var(--bad);border-color:var(--bad)}
.tag.Media{color:var(--warn);border-color:var(--warn)}
.tag.Cerrado{color:var(--ok);border-color:var(--ok)}
.tag.Abierto{color:var(--bad);border-color:var(--bad)}
.tag.llenado{background:color-mix(in srgb,var(--s1) 14%,transparent);border-color:transparent}
.tag.falla{background:color-mix(in srgb,var(--s2) 18%,transparent);border-color:transparent}
form.rep{display:grid;gap:14px}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.fg label{display:block;font-weight:500;font-size:14px;margin-bottom:3px}
.fg .hint{font-size:12px;color:var(--ink2);margin-top:2px}
.fg .err{color:var(--bad);font-size:12.5px;min-height:0}
.fg textarea{min-height:76px;resize:vertical}
fieldset{border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:0}
legend{font:600 18px "Barlow Condensed";padding:0 6px}
.auto{display:flex;gap:18px;flex-wrap:wrap;background:var(--soft);padding:10px 14px;border-radius:var(--radius);font-size:13px;color:var(--ink2)}
.auto b{color:var(--ink)}
.choice{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.choice label{border:1.5px solid var(--line);border-radius:10px;padding:12px 14px;cursor:pointer;display:block;margin:0}
.choice input{position:absolute;opacity:0}
.choice label:has(input:checked){border-color:var(--amber);background:color-mix(in srgb,var(--amber) 12%,transparent)}
.choice label:has(input:focus-visible){outline:3px solid var(--amber)}
.choice b{display:block;font:600 19px "Barlow Condensed"}
.choice span{font-size:13px;color:var(--ink2)}
.tl-list{list-style:none;margin:0;padding:0}
.tl-list li{display:grid;grid-template-columns:110px 1fr;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}
.tl-list time{font-size:13px;color:var(--ink2)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.chip{display:inline-flex;gap:6px;align-items:center;background:var(--soft);border:1px solid var(--line);border-radius:20px;padding:3px 6px 3px 12px;font-size:13px}
.chip button{border:0;background:none;cursor:pointer;color:var(--ink2);font-size:16px;line-height:1;padding:0 4px}
.eff{font-weight:600}
.eff.good{color:var(--ok)}.eff.bad{color:var(--bad)}
</style>

<style>
.shell{display:grid;grid-template-columns:268px minmax(0,1fr);min-height:100vh}
.side{background:var(--navy);color:#fff;position:sticky;top:0;height:100vh;overflow:auto;display:flex;flex-direction:column;padding:16px 12px}
.side .brand{padding:6px 8px 12px}
.side nav{flex:1}
.sg{font-size:12px;color:#7F97AC;margin:18px 8px 6px;font-weight:500}
.side nav button{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:none;border:0;border-left:3px solid transparent;color:#B9C7D4;padding:8px 10px;border-radius:8px;cursor:pointer}
.side nav button:hover{background:#13293D;color:#fff}
.side nav button[aria-current=page]{background:#16324A;color:#fff;border-left-color:var(--amber)}
.lt{flex:none;width:28px;height:28px;border-radius:50%;background:#1D3C57;display:grid;place-items:center;font:700 16px "Barlow Condensed",sans-serif;color:#fff}
.side nav button[aria-current=page] .lt{background:var(--amber);color:#2A1A00}
.tx b{display:block;font-weight:500;font-size:14px}
.tx small{display:block;color:#7F97AC;font-size:12px;line-height:1.3}
.bd{margin-left:auto;background:var(--amber);color:#2A1A00;border-radius:10px;padding:0 7px;font-size:12px;font-weight:600}
.side .who{flex-direction:column;align-items:flex-start;border-top:1px solid #1E3A52;padding-top:12px;margin-top:12px}
.side .brand .mark{animation:pulse 3.2s ease-in-out infinite}
@keyframes pulse{0%,100%{transform:rotate(45deg) scale(1)}50%{transform:rotate(45deg) scale(1.2)}}
@media(max-width:900px){.shell{grid-template-columns:1fr}.side{position:static;height:auto}.side nav{display:flex;flex-wrap:wrap;gap:4px}.sg{width:100%;margin:10px 8px 2px}.side nav button{width:auto}.tx small{display:none}.side .who{flex-direction:row;align-items:center}}
.hero2{background:var(--navy);color:#fff;border-radius:14px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);align-items:center;gap:8px;padding:10px 12px 0 26px;overflow:hidden;margin-bottom:18px}
.hero2 .ht{padding:14px 0 18px}
.hero2 h2{font-size:clamp(26px,3.4vw,38px);line-height:1.05}
.hero2 p{margin:8px 0 0;color:#B9C7D4;max-width:34ch}
.hero2 .btn{margin-top:14px}
.ph{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--amber);color:#2A1A00;font:700 18px "Barlow Condensed",sans-serif;margin-bottom:8px}
.scn{width:100%;height:auto;display:block}
@media(max-width:760px){.hero2{grid-template-columns:1fr;padding-left:18px}}
.login .hero .scn{margin-top:20px}
.mv{animation:belt 3.2s linear infinite}
@keyframes belt{from{transform:translateX(-80px)}to{transform:translateX(0)}}
.stream{transform-box:fill-box;transform-origin:top;animation:stream 3.2s ease-in-out infinite}
@keyframes stream{0%,30%{transform:scaleY(0)}38%,62%{transform:scaleY(1)}70%,100%{transform:scaleY(0)}}
.press{animation:press 3.2s ease-in-out infinite}
@keyframes press{0%,36%{transform:translateY(0)}50%{transform:translateY(14px)}64%,100%{transform:translateY(0)}}
.pad{animation:pad 3.2s ease-in-out infinite}
@keyframes pad{0%,36%{opacity:.25}50%{opacity:1}64%,100%{opacity:.25}}
.beam{animation:beam 3.2s linear infinite}
@keyframes beam{0%,30%{transform:translateY(0);opacity:0}38%{opacity:1}62%{transform:translateY(56px);opacity:1}70%,100%{transform:translateY(56px);opacity:0}}
.okm{animation:okm 3.2s ease-in-out infinite}
@keyframes okm{0%,56%{opacity:0}64%,90%{opacity:1}100%{opacity:0}}
body.noanim *,body.noanim *::before,body.noanim *::after{animation:none!important}
svg .thr{stroke:var(--cum);stroke-dasharray:2 4;stroke-width:1.5}
svg .gr2{stroke:var(--ink2);stroke-width:1.5}
svg .dbad{fill:var(--bad);stroke:var(--panel);stroke-width:2}
.al{display:grid;grid-template-columns:auto 1fr;gap:10px;padding:10px 0;border-bottom:1px solid var(--line)}
.al .tag{align-self:start;color:var(--warn);border-color:var(--warn)}
.pill{display:inline-block;padding:2px 10px;border-radius:20px;font-weight:600;font-size:13px}
.pill.ok{background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}
.pill.no{background:color-mix(in srgb,var(--warn) 16%,transparent);color:var(--warn)}
.chk{display:flex;gap:10px;align-items:center;margin-top:6px}
.chk input{width:18px;height:18px}
</style>
<script>
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const DAY=864e5;
const mem={};
const store={get(k){try{const v=localStorage.getItem(k);if(v)return JSON.parse(v)}catch(e){}return mem[k]||null},set(k,v){mem[k]=v;try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};

// =========================================================================
// AQUÍ ESTÁN LOS USUARIOS Y CONTRASEÑAS POR DEFECTO (u = usuario, p = clave)
// =========================================================================
const USERS=[
  {u:'admin',p:'admin123',rol:'admin',nombre:'Administrador'},
  {u:'tecnico',p:'tecnico123',rol:'usuario',nombre:'Técnico de turno'},
  {u:'operario',p:'operario123',rol:'usuario',nombre:'Operario de línea'}
];

const BASES=['Llenadora','Tapadora','Etiquetadora','Codificadora','Encajonadora'];
const clone=o=>JSON.parse(JSON.stringify(o));
const CFG0={planta:'Planta de aceite comestible',periodoDefecto:30,anim:true,metaReduccion:30,metaDias:90,umbralSemanal:10,alertaMaq:3,maxParada:60,turnos:{m:6,t:14,n:22}};
const DM0={problema:'Los errores de llenado y las fallas de máquina detienen las líneas de envasado y generan producto fuera de especificación.',alcance:'Líneas de llenado 1, 2 y 3: llenado, tapado, etiquetado y encajonado.',equipo:'Jefatura de planta, mantenimiento y calidad.',ini:'',fin:''};
let CUR_CFG=CFG0;
const CAT0={lineas:['Línea 1','Línea 2','Línea 3'],maquinas:[],
 erroresLlenado:['Menos contenido (bajo volumen)','Sobrellenado','Derrame','Botella mal posicionada','Tapa mal colocada','Etiqueta defectuosa','Lote o fecha ilegible','Otro'],
 fallas:['Mecánica','Eléctrica','Neumática','Sensor','Software o PLC','Atasco','Otro'],
 causas:['Calibración','Boquilla obstruida','Sensor','Materia prima','Operación','Desgaste','Falta de mantenimiento','Otro'],
 presentaciones:['900 ml','1 L','3 L','5 L'],
 tiposCambio:['Ajuste','Repuesto','Mantenimiento','Cambio de proceso','Capacitación']};
CAT0.lineas.forEach((l,i)=>BASES.forEach(b=>CAT0.maquinas.push({n:b+' L'+(i+1),linea:l})));
const COMP={'Mecánica':'Rodamiento o banda','Eléctrica':'Motor o contactor','Neumática':'Válvula o cilindro','Sensor':'Sensor de nivel','Software o PLC':'Programa de control','Atasco':'Guía de botellas','Otro':'Otro componente'};
function parseMl(s){const m=String(s).match(/([\d.,]+)\s*(ml|l)/i);if(!m)return 1000;const v=parseFloat(m[1].replace(',','.'));return /l/i.test(m[2])&&!/ml/i.test(m[2])?v*1000:v}
function rng(s){return()=>{s=(s*1664525+1013904223)%4294967296;return s/4294967296}}
function pick(r,a,w){const t=w.reduce((x,y)=>x+y,0);let x=r()*t;for(let i=0;i<a.length;i++){x-=w[i];if(x<0)return a[i]}return a[a.length-1]}
function turnoDe(d){const h=d.getHours(),t=CUR_CFG.turnos;return h>=t.m&&h<t.t?'Mañana':h>=t.t&&h<t.n?'Tarde':'Noche'}
function seedReports(){
 const r=rng(20260615),now=Date.now(),out=[],C=CAT0;
 for(let i=0;i<84;i++){
  const d=Math.floor(Math.pow(r(),1.15)*78);const dt=new Date(now-d*DAY);dt.setHours(Math.floor(r()*24),Math.floor(r()*60),0,0);if(dt.getTime()>now)dt.setTime(now-3600e3);
  const tipo=r()<.56?'llenado':'falla';const li=pick(r,[0,1,2],[4,3,2]);
  const b=tipo==='llenado'?pick(r,[0,1,2,3],[6,3,2,2]):pick(r,[0,1,2,3,4],[4,2,2,1,3]);
  const maquina=BASES[b]+' L'+(li+1);let cat,unidades=0,medido='',esperado='',pres='',componente='',ini='',fin='',min=0,paro=false;
  const causa=pick(r,C.causas,[5,4,3,1,3,2,2,1]);
  if(tipo==='llenado'){
   cat=b===0?pick(r,C.erroresLlenado.slice(0,4),[6,3,3,2]):b===1?'Tapa mal colocada':b===2?'Etiqueta defectuosa':'Lote o fecha ilegible';
   unidades=8+Math.floor(r()*180);pres=pick(r,C.presentaciones,[2,5,2,1]);esperado=parseMl(pres);
   const dev=cat.startsWith('Menos')?-(8+r()*25):cat==='Sobrellenado'?(8+r()*25):(r()*8-4);medido=Math.round(esperado+dev);
  }else{
   cat=pick(r,C.fallas,[8,3,5,6,2,4,1]);componente=COMP[cat];paro=r()<.8;min=paro?5+Math.floor(Math.pow(r(),1.6)*100):0;
   if(paro){ini=dt.toISOString();fin=new Date(dt.getTime()+min*60000).toISOString()}
  }
  const grav=tipo==='llenado'?(unidades>120?'Alta':unidades>50?'Media':'Baja'):(min>60?'Crítica':min>30?'Alta':min>10?'Media':'Baja');
  const estado=d<4?'Abierto':d<9?'En revisión':(r()<.9?'Cerrado':'En revisión');
  out.push({fecha:dt.toISOString(),usuario:pick(r,['tecnico','operario'],[3,2]),turno:turnoDe(dt),linea:'Línea '+(li+1),maquina,tipo,categoria:cat,causa,unidades,presentacion:pres,lote:'L'+(24100+Math.floor(r()*900)),medido,esperado,componente,paro,inicio:ini,fin,paradaMin:min,reparado:estado==='Cerrado',gravedad:grav,descripcion:cat+' detectado en '+maquina+'.',accion:estado==='Cerrado'?'Ajuste y reinicio de la línea.':'',estado,causaRaiz:estado==='Cerrado'?causa:'',cierre:'',demo:true});
 }
 out.sort((a,b)=>a.fecha<b.fecha?-1:1);out.forEach((x,i)=>x.id='R-'+String(i+1).padStart(4,'0'));return out;
}
function seedChanges(){const now=Date.now();return[[42,'Llenadora L1','Ajuste','Recalibración de boquillas de llenado'],[35,'Tapadora L2','Repuesto','Cambio de cabezal de tapado'],[28,'Llenadora L2','Mantenimiento','Limpieza y cambio de empaques'],[20,'Encajonadora L1','Repuesto','Cambio de sensor de presencia'],[14,'Llenadora L1','Cambio de proceso','Nueva frecuencia de verificación de volumen']].map((c,i)=>({id:'C-'+String(i+1).padStart(3,'0'),fecha:new Date(now-c[0]*DAY).toISOString(),maquina:c[1],tipo:c[2],descripcion:c[3],responsable:'Administrador',reporte:'',demo:true}))}
function loadDb(){let d=store.get('pl_db_v1');if(!(d&&d.reports))d={reports:seedReports(),changes:seedChanges(),cat:clone(CAT0)};d.users=d.users||clone(USERS);d.cfg=Object.assign(clone(CFG0),d.cfg||{});d.dmaic=d.dmaic||clone(DM0);d.cat.tiposCambio=d.cat.tiposCambio||clone(CAT0.tiposCambio);store.set('pl_db_v1',d);return d}
let db=loadDb();const save=()=>store.set('pl_db_v1',db);
const S={user:null,view:'',f:{dias:30,linea:'',tipo:''},dim:'llenado',met:'n',tabla:false,rf:{estado:'',tipo:'',q:''},maq:'',formTipo:'llenado'};
const fmtF=iso=>new Date(iso).toLocaleString('es-PE',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
const fmtD=iso=>new Date(iso).toLocaleDateString('es-PE',{day:'2-digit',month:'short'});
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove('on'),2600)}
function nextId(p,list,pad){let m=0;list.forEach(x=>{const n=parseInt(String(x.id).replace(/\D/g,''),10);if(n>m)m=n});return p+String(m+1).padStart(pad,'0')}
const opts=(arr,sel,blank)=>(blank!=null?'<option value="">'+esc(blank)+'</option>':'')+arr.map(x=>{const v=typeof x==='object'?x.v:x,l=typeof x==='object'?x.l:x;return'<option value="'+esc(v)+'"'+(v===sel?' selected':'')+'>'+esc(l)+'</option>'}).join('');
</script>

<script>
/* ---------- gráficos (SVG propio) ---------- */
function niceStep(x){const e=Math.pow(10,Math.floor(Math.log10(x||1)));const f=x/e;return(f<=1?1:f<=2?2:f<=5?5:10)*e}
function axis(v,n){n=n||4;const st=Math.max(1,niceStep(v/n));return{st,mx:st*Math.max(1,Math.ceil(v/st))}}
function wrap(s,n){s=String(s);if(s.length<=n)return[s];let i=s.lastIndexOf(' ',n);if(i<4)i=n;let a=s.slice(0,i),b=s.slice(i).trim();if(b.length>n)b=b.slice(0,n-1)+'…';return[a,b]}
function chartPareto(rows,unit){
 const W=720,H=330,l=54,r=48,t=18,b=62,pw=W-l-r,ph=H-t-b;const tot=rows.reduce((a,x)=>a+x.v,0),slot=pw/rows.length;let cum=0,g='',bars='',pts=[],hits='',labs='';
 for(let p=0;p<=4;p++){const y=t+ph-ph*p/4;g+='<line class="gr" x1="'+l+'" x2="'+(W-r)+'" y1="'+y+'" y2="'+y+'"/><text class="tl" x="'+(l-8)+'" y="'+(y+4)+'" text-anchor="end">'+Math.round(tot*p/4)+'</text><text class="tl" x="'+(W-r+8)+'" y="'+(y+4)+'">'+p*25+'%</text>'}
 const y80=t+ph-ph*.8;g+='<line class="ref" x1="'+l+'" x2="'+(W-r)+'" y1="'+y80+'" y2="'+y80+'"/>';
 rows.forEach((x,i)=>{const before=cum/tot;cum+=x.v;const c=cum/tot,vital=before<.8,h=Math.max(2,x.v/tot*ph),bx=l+i*slot+slot*.17,bw=slot*.66,by=t+ph-h,rr=Math.min(4,h);
  bars+='<path class="'+(vital?'b1':'b2')+'" d="M'+bx+' '+(t+ph)+'V'+(by+rr)+'Q'+bx+' '+by+' '+(bx+rr)+' '+by+'H'+(bx+bw-rr)+'Q'+(bx+bw)+' '+by+' '+(bx+bw)+' '+(by+rr)+'V'+(t+ph)+'Z"/>';
  pts.push([bx+bw/2,t+ph-c*ph]);const ls=wrap(x.k,13);ls.forEach((s,j)=>labs+='<text class="tl" x="'+(bx+bw/2)+'" y="'+(t+ph+17+j*13)+'" text-anchor="middle">'+esc(s)+'</text>');
  hits+='<rect class="hit" x="'+(l+i*slot)+'" y="'+t+'" width="'+slot+'" height="'+(ph+b)+'" data-tip="'+esc(x.k+'\n'+x.v+' '+unit+' · '+Math.round(x.v/tot*100)+' % del total\nAcumulado: '+Math.round(c*100)+' %')+'"/>'});
 const line='<polyline class="cl" points="'+pts.map(p=>p.join(',')).join(' ')+'"/>'+pts.map(p=>'<circle class="cd" cx="'+p[0]+'" cy="'+p[1]+'" r="4"/>').join('');
 return'<svg class="ch" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Diagrama de Pareto, '+rows.length+' categorías, total '+tot+' '+unit+'">'+g+bars+line+'<text class="tl" x="'+(W-r)+'" y="'+(y80-5)+'" text-anchor="end">80 %</text>'+labs+hits+'</svg>'}
function buckets(data,dias){
 const now=Date.now();let span=dias;if(!span){const mn=data.reduce((m,x)=>Math.min(m,new Date(x.fecha).getTime()),now);span=Math.max(7,Math.ceil((now-mn)/DAY))}
 const bd=span<=7?1:span<=35?5:span<=100?7:14,n=Math.ceil(span/bd),out=[];
 for(let i=0;i<n;i++){const e=now-(n-i-1)*bd*DAY,s=e-bd*DAY;out.push({end:e,a:0,b:0,s,e})}
 data.forEach(x=>{const t=new Date(x.fecha).getTime();const k=out.find(o=>t>o.s&&t<=o.e);if(k){if(x.tipo==='llenado')k.a++;else k.b++}});return{out,bd}}
function chartLine(data,dias){
 const {out,bd}=buckets(data,dias),W=560,H=250,l=40,r=18,t=14,b=34,pw=W-l-r,ph=H-t-b,mxv=Math.max(1,...out.map(o=>Math.max(o.a,o.b))),ax=axis(mxv,4),n=out.length,sx=i=>l+(n===1?pw/2:pw*i/(n-1)),sy=v=>t+ph-v/ax.mx*ph;let g='',xl='',hits='';
 for(let v=0;v<=ax.mx;v+=ax.st)g+='<line class="gr" x1="'+l+'" x2="'+(W-r)+'" y1="'+sy(v)+'" y2="'+sy(v)+'"/><text class="tl" x="'+(l-8)+'" y="'+(sy(v)+4)+'" text-anchor="end">'+v+'</text>';
 const k=Math.ceil(n/8);out.forEach((o,i)=>{if((n-1-i)%k===0)xl+='<text class="tl" x="'+sx(i)+'" y="'+(H-10)+'" text-anchor="middle">'+fmtD(o.end)+'</text>';
  const w=pw/Math.max(1,n-1);hits+='<g class="col"><line class="xh" x1="'+sx(i)+'" x2="'+sx(i)+'" y1="'+t+'" y2="'+(t+ph)+'"/><rect class="hit" x="'+(sx(i)-w/2)+'" y="'+t+'" width="'+w+'" height="'+(ph+b)+'" data-tip="'+esc((bd===1?fmtD(o.end):fmtD(o.s)+' – '+fmtD(o.end))+'\nErrores de llenado: '+o.a+'\nFallas de máquina: '+o.b)+'"/></g>'});
 const pl=(key,c)=>'<polyline class="l'+c+'" points="'+out.map((o,i)=>sx(i)+','+sy(o[key])).join(' ')+'"/>'+out.map((o,i)=>'<circle class="d'+c+'" cx="'+sx(i)+'" cy="'+sy(o[key])+'" r="3.5"/>').join('');
 return'<svg class="ch" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Reportes por período, errores de llenado y fallas de máquina">'+g+xl+pl('a',1)+pl('b',2)+hits+'</svg>'}
function chartStack(data){
 const m={};data.forEach(x=>{(m[x.maquina]=m[x.maquina]||{a:0,b:0})[x.tipo==='llenado'?'a':'b']++});
 const rows=Object.entries(m).map(([k,v])=>({k,a:v.a,b:v.b,t:v.a+v.b})).sort((x,y)=>y.t-x.t).slice(0,8);if(!rows.length)return'';
 const W=560,rh=30,l=140,r=36,H=rows.length*rh+16,mx=axis(rows[0].t,4).mx,pw=W-l-r;let s='';
 rows.forEach((x,i)=>{const y=8+i*rh,wa=x.a/mx*pw,wb=x.b/mx*pw;s+='<text class="tl" x="'+(l-8)+'" y="'+(y+15)+'" text-anchor="end">'+esc(x.k.length>22?x.k.slice(0,21)+'…':x.k)+'</text>';
  if(x.a)s+='<rect class="bs1" x="'+l+'" y="'+y+'" width="'+Math.max(2,wa)+'" height="20" rx="3"/>';
  if(x.b)s+='<rect class="bs2" x="'+(l+(x.a?wa+2:0))+'" y="'+y+'" width="'+Math.max(2,wb)+'" height="20" rx="3"/>';
  s+='<text class="tl" x="'+(l+wa+wb+(x.a&&x.b?2:0)+8)+'" y="'+(y+15)+'">'+x.t+'</text><rect class="hit" x="0" y="'+y+'" width="'+W+'" height="'+rh+'" data-tip="'+esc(x.k+'\nErrores de llenado: '+x.a+'\nFallas de máquina: '+x.b)+'"/>'});
 return'<svg class="ch" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Máquinas con más reportes">'+s+'</svg>'}
document.addEventListener('mousemove',e=>{const tip=$('#tip'),t=e.target.closest&&e.target.closest('[data-tip]');if(!t){tip.style.display='none';return}tip.textContent=t.dataset.tip;tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY+16)+'px'});
</script>

<script>
/* ---------- vistas ---------- */
const DIMS={llenado:{t:'Tipo de error de llenado',f:r=>r.tipo==='llenado'?r.categoria:null},falla:{t:'Tipo de falla de máquina',f:r=>r.tipo==='falla'?r.categoria:null},maquina:{t:'Máquina',f:r=>r.maquina},linea:{t:'Línea',f:r=>r.linea},turno:{t:'Turno',f:r=>r.turno},causa:{t:'Causa probable',f:r=>r.causa||'Sin causa'}};
const METS={n:{t:'Cantidad de reportes',u:'reportes',v:r=>1},u:{t:'Unidades afectadas',u:'unidades',v:r=>r.unidades||0},min:{t:'Minutos de parada',u:'min de parada',v:r=>r.paradaMin||0}};
const NAV={usuario:[['nuevo','Nuevo reporte'],['mis','Mis reportes']],admin:[['panel','Panel'],['reportes','Reportes'],['maquinas','Antecedentes por máquina'],['cambios','Cambios'],['catalogos','Catálogos']]};
const tagG=g=>'<span class="tag '+esc(g)+'">'+esc(g)+'</span>';
const tagT=t=>'<span class="tag '+t+'">'+(t==='llenado'?'Llenado':'Falla')+'</span>';

function viewLogin(){return'<div class="login"><section class="hero"><div class="brand"><span class="mark"></span><div><b>Reportes de línea de llenado</b><small>Planta de aceite comestible</small></div></div><div><h1>Cada falla reportada es una línea más estable.</h1><p>Registra errores de llenado y fallas de máquina. El administrador los convierte en gráficos de Pareto y decisiones.</p></div>'+scene('all')+'</section><section class="formside"><form id="frm-login" novalidate><h2 style="font-size:30px">Iniciar sesión</h2><label for="lu">Usuario</label><input class="field" id="lu" autocomplete="username"><label for="lp">Contraseña</label><input class="field" id="lp" type="password" autocomplete="current-password"><div class="fg"><div class="err" id="lerr" role="alert"></div></div><button class="btn" style="width:100%;margin-top:12px">Entrar</button>'+demoHint()+'</form></section></div>'}

function viewHeader(){const u=S.user;return'<header class="top"><div class="brand"><span class="mark"></span><div><b>Reportes de línea de llenado</b><small>Planta de aceite comestible</small></div></div><nav aria-label="Secciones">'+NAV[u.rol].map(n=>'<button data-act="nav" data-v="'+n[0]+'"'+(S.view===n[0]?' aria-current="page"':'')+'>'+n[1]+'</button>').join('')+'</nav><div class="who"><span class="role">'+(u.rol==='admin'?'Administrador':'Usuario')+'</span><span>'+esc(u.nombre)+'</span><button class="btn" data-act="logout">Salir</button></div></header>'}

function viewNuevo(){const c=db.cat;
 const f=(id,l,inner,h)=>'<div class="fg"><label for="'+id+'">'+l+'</label>'+inner+(h?'<div class="hint">'+h+'</div>':'')+'<div class="err" data-e="'+id+'"></div></div>';
 return'<form class="rep" id="frm-rep" novalidate>'+
 '<div class="auto"><span>Reporta: <b>'+esc(S.user.nombre)+'</b></span><span>La fecha, la hora y el turno se registran al guardar.</span></div>'+
 '<fieldset><legend>Dónde ocurrió</legend><div class="row">'+f('linea','Línea de producción','<select class="field" id="linea" name="linea">'+opts(c.lineas,'','Selecciona…')+'</select>')+
 f('maquina','Máquina o equipo','<select class="field" id="maquina" name="maquina" disabled><option value="">Primero elige la línea</option></select>')+
 f('presentacion','Presentación','<select class="field" id="presentacion" name="presentacion">'+opts(c.presentaciones,'','Selecciona…')+'</select>')+
 f('lote','Lote en producción','<input class="field" id="lote" name="lote" placeholder="Ej. L24560">')+'</div></fieldset>'+
 '<fieldset><legend>Qué ocurrió</legend><div class="choice" role="radiogroup" aria-label="Tipo de reporte"><label><input type="radio" name="tipo" value="llenado" checked><b>Error de llenado</b><span>El producto salió mal envasado</span></label><label><input type="radio" name="tipo" value="falla"><b>Falla de máquina</b><span>Un equipo se detuvo o falló</span></label></div>'+
 '<div id="blk-llenado" class="row" style="margin-top:14px">'+f('catLlenado','Tipo de error','<select class="field" id="catLlenado" name="catLlenado">'+opts(c.erroresLlenado,'','Selecciona…')+'</select>')+
 f('unidades','Unidades afectadas','<input class="field" id="unidades" name="unidades" type="number" min="0" inputmode="numeric">')+
 f('medido','Volumen medido (ml)','<input class="field" id="medido" name="medido" type="number" min="0" step="any">')+
 f('esperado','Volumen esperado (ml)','<input class="field" id="esperado" name="esperado" type="number" min="0" step="any">','Se completa al elegir la presentación.')+'</div>'+
 '<div id="blk-falla" class="hide" style="margin-top:14px"><div class="row">'+f('catFalla','Tipo de falla','<select class="field" id="catFalla" name="catFalla">'+opts(c.fallas,'','Selecciona…')+'</select>')+
 f('componente','Componente afectado','<input class="field" id="componente" name="componente" placeholder="Ej. Sensor de nivel">')+
 f('paro','¿Se detuvo la línea?','<select class="field" id="paro" name="paro"><option value="si">Sí</option><option value="no">No</option></select>')+'</div>'+
 '<div class="row" id="blk-paro" style="margin-top:12px">'+f('inicio','Inicio de la parada','<input class="field" id="inicio" name="inicio" type="datetime-local">')+f('fin','Fin de la parada','<input class="field" id="fin" name="fin" type="datetime-local">','Déjalo vacío si la parada sigue en curso.')+'</div></div></fieldset>'+
 '<fieldset><legend>Detalle</legend><div class="row">'+f('causa','Causa probable','<select class="field" id="causa" name="causa">'+opts(c.causas,'','Selecciona…')+'</select>')+
 f('gravedad','Gravedad','<select class="field" id="gravedad" name="gravedad">'+opts(['Baja','Media','Alta','Crítica'],'','Selecciona…')+'</select>')+'</div>'+
 '<div style="display:grid;gap:12px;margin-top:12px">'+f('descripcion','Descripción de lo ocurrido','<textarea class="field" id="descripcion" name="descripcion"></textarea>')+f('accion','Acción correctiva realizada','<textarea class="field" id="accion" name="accion"></textarea>','Opcional.')+'</div></fieldset>'+
 '<div><button class="btn amb" type="submit">Guardar reporte</button></div></form>'}

function misReportes(){return db.reports.filter(r=>r.usuario===S.user.u).sort((a,b)=>a.fecha<b.fecha?1:-1)}
function tablaRep(list,empty){if(!list.length)return'<div class="empty">'+empty+'</div>';return'<div class="wrap"><table><thead><tr><th>ID</th><th>Fecha</th><th>Máquina</th><th>Tipo</th><th>Categoría</th><th>Gravedad</th><th>Estado</th></tr></thead><tbody>'+list.map(r=>'<tr class="click" tabindex="0" data-act="ver" data-id="'+r.id+'"><td>'+r.id+'</td><td>'+fmtF(r.fecha)+'</td><td>'+esc(r.maquina)+'</td><td>'+tagT(r.tipo)+'</td><td>'+esc(r.categoria)+'</td><td>'+tagG(r.gravedad)+'</td><td><span class="tag '+(r.estado==='Cerrado'?'Cerrado':r.estado==='Abierto'?'Abierto':'')+'">'+esc(r.estado)+'</span></td></tr>').join('')+'</tbody></table></div>'}
function viewMis(){return'<div class="card">'+tablaRep(misReportes(),'Todavía no has enviado reportes. Cuando registres uno, lo verás aquí con su estado.')+'</div>'}

function filtered(){const f=S.f,lim=f.dias?Date.now()-f.dias*DAY:0;return db.reports.filter(r=>(!lim||new Date(r.fecha).getTime()>=lim)&&(!f.linea||r.linea===f.linea)&&(!f.tipo||r.tipo===f.tipo))}
function paretoRows(data){const D=DIMS[S.dim],M=METS[S.met],m={};data.forEach(r=>{const k=D.f(r);if(k==null)return;m[k]=(m[k]||0)+M.v(r)});let rows=Object.entries(m).map(([k,v])=>({k,v})).filter(x=>x.v>0).sort((a,b)=>b.v-a.v);if(rows.length>8){const rest=rows.slice(7).reduce((a,x)=>a+x.v,0);rows=rows.slice(0,7).concat([{k:'Otros',v:rest}])}return rows}
function paretoCard(data){const rows=paretoRows(data),M=METS[S.met];let body='',note='';
 if(!rows.length)body='<div class="empty">No hay datos para esta combinación. Cambia la medida, el tipo de dato o el período.</div>';
 else{const tot=rows.reduce((a,x)=>a+x.v,0);let c=0,n=0;for(const x of rows){c+=x.v;n++;if(c/tot>=.8)break}
  note='<p class="sub" style="margin:8px 0 0"><b style="color:var(--ink)">'+n+' de '+rows.length+' categorías</b> concentran '+Math.round(c/tot*100)+' % del total ('+tot+' '+M.u+').</p>';
  if(S.tabla){let a=0;body='<div class="wrap"><table><thead><tr><th>'+DIMS[S.dim].t+'</th><th class="num">'+M.t+'</th><th class="num">%</th><th class="num">% acumulado</th></tr></thead><tbody>'+rows.map(x=>{a+=x.v;return'<tr><td>'+esc(x.k)+'</td><td class="num">'+x.v+'</td><td class="num">'+Math.round(x.v/tot*100)+'</td><td class="num">'+Math.round(a/tot*100)+'</td></tr>'}).join('')+'</tbody></table></div>'}
  else body='<div class="legend"><span><i style="background:var(--bar)"></i>Hasta 80 % acumulado</span><span><i style="background:var(--bar2)"></i>Resto</span><span><i class="ln" style="background:var(--cum)"></i>% acumulado</span></div>'+chartPareto(rows,M.u)}
 return'<div class="card"><h3>Diagrama de Pareto</h3><p class="sub">Qué pocas causas explican la mayor parte de los problemas. Se recalcula con cada reporte nuevo.</p><div class="tools"><label class="muted" for="dim">Analizar por</label><select id="dim" data-f="dim" class="field" style="width:auto">'+opts(Object.keys(DIMS).map(k=>({v:k,l:DIMS[k].t})),S.dim)+'</select><label class="muted" for="met">Medida</label><select id="met" data-f="met" class="field" style="width:auto">'+opts(Object.keys(METS).map(k=>({v:k,l:METS[k].t})),S.met)+'</select><button class="btn alt sm" data-act="tabla" aria-pressed="'+S.tabla+'">'+(S.tabla?'Ver gráfico':'Ver tabla')+'</button></div>'+body+note+'</div>'}
function hayDemo(){return db.reports.some(r=>r.demo)||db.changes.some(c=>c.demo)}
function viewPanel(){const data=filtered(),ll=data.filter(r=>r.tipo==='llenado'),fa=data.filter(r=>r.tipo==='falla');
 const kp=(l,v,s)=>'<div class="kpi"><span>'+l+'</span><b>'+v+'</b><small>'+s+'</small></div>';
 const un=ll.reduce((a,r)=>a+(r.unidades||0),0),mn=fa.reduce((a,r)=>a+(r.paradaMin||0),0),ab=data.filter(r=>r.estado!=='Cerrado').length;
 return''+
 (hayDemo()?'<div class="banner"><span>Estás viendo datos de ejemplo para probar el panel. Se mezclan con los reportes reales.</span><button class="btn alt sm" data-act="quitar-demo">Quitar datos de ejemplo</button></div>':'')+
 '<div class="filters"><label class="muted" for="fd">Período</label><select id="fd" data-f="dias">'+opts([{v:'7',l:'Últimos 7 días'},{v:'30',l:'Últimos 30 días'},{v:'90',l:'Últimos 90 días'},{v:'0',l:'Todo el historial'}],String(S.f.dias))+'</select><select data-f="linea" aria-label="Línea">'+opts(db.cat.lineas,S.f.linea,'Todas las líneas')+'</select><select data-f="tipo" aria-label="Tipo de reporte">'+opts([{v:'llenado',l:'Errores de llenado'},{v:'falla',l:'Fallas de máquina'}],S.f.tipo,'Todos los tipos')+'</select></div>'+
 (data.length?'<div class="kpis">'+kp('Reportes',data.length,'en el período')+kp('Errores de llenado',ll.length,un+' unidades afectadas')+kp('Fallas de máquina',fa.length,mn+' min de parada')+kp('Sin cerrar',ab,'abiertos o en revisión')+'</div>':'')+
 (data.length?'<div class="grid"><div class="grid g2"><div class="card"><h3>Frecuencia en el tiempo</h3><p class="sub">Reportes por período.</p><div class="legend"><span><i style="background:var(--s1)"></i>Errores de llenado</span><span><i style="background:var(--s2)"></i>Fallas de máquina</span></div>'+chartLine(data,S.f.dias)+'</div><div class="card"><h3>Máquinas con más reportes</h3><p class="sub">Las 8 con mayor frecuencia.</p><div class="legend"><span><i style="background:var(--s1)"></i>Errores de llenado</span><span><i style="background:var(--s2)"></i>Fallas de máquina</span></div>'+chartStack(data)+'</div></div></div>':'<div class="card"><div class="empty">No hay reportes en este período. Cuando los técnicos registren uno, aparecerá aquí.</div></div>')}

function listaRep(){const q=S.rf.q.toLowerCase();return db.reports.filter(r=>(!S.rf.estado||r.estado===S.rf.estado)&&(!S.rf.tipo||r.tipo===S.rf.tipo)&&(!q||[r.id,r.maquina,r.categoria,r.descripcion,r.linea].join(' ').toLowerCase().includes(q))).sort((a,b)=>a.fecha<b.fecha?1:-1)}
function viewReportes(){return'<div class="filters"><input id="q" placeholder="Buscar por máquina, error o ID" value="'+esc(S.rf.q)+'" style="min-width:240px"><select data-f="rf.estado" aria-label="Estado">'+opts(['Abierto','En revisión','Cerrado'],S.rf.estado,'Todos los estados')+'</select><select data-f="rf.tipo" aria-label="Tipo">'+opts([{v:'llenado',l:'Errores de llenado'},{v:'falla',l:'Fallas de máquina'}],S.rf.tipo,'Todos los tipos')+'</select></div><div class="card" id="tbl">'+tablaRep(listaRep(),'Ningún reporte coincide con los filtros.')+'</div>'}

function viewMaquinas(){const names=db.cat.maquinas.map(m=>m.n);if(!S.maq||!names.includes(S.maq)){const c={};db.reports.forEach(r=>c[r.maquina]=(c[r.maquina]||0)+1);S.maq=Object.keys(c).sort((a,b)=>c[b]-c[a])[0]||names[0]||''}
 const rs=db.reports.filter(r=>r.maquina===S.maq),cs=db.changes.filter(c=>c.maquina===S.maq),ll=rs.filter(r=>r.tipo==='llenado'),fa=rs.filter(r=>r.tipo==='falla'),mn=fa.reduce((a,r)=>a+(r.paradaMin||0),0);
 const cc={};rs.forEach(r=>{if(r.causa)cc[r.causa]=(cc[r.causa]||0)+1});const top=Object.entries(cc).sort((a,b)=>b[1]-a[1]).slice(0,3);
 const ev=rs.map(r=>({t:r.fecha,k:'r',o:r})).concat(cs.map(c=>({t:c.fecha,k:'c',o:c}))).sort((a,b)=>a.t<b.t?1:-1).slice(0,40);
 const kp=(l,v)=>'<div class="kpi"><span>'+l+'</span><b>'+v+'</b></div>';
 return'<div class="filters"><label class="muted" for="mq">Máquina</label><select id="mq" data-f="maq">'+opts(names,S.maq)+'</select></div>'+
 '<div class="kpis">'+kp('Reportes en total',rs.length)+kp('Errores de llenado',ll.length)+kp('Fallas',fa.length)+kp('Minutos de parada',mn)+'</div>'+
 '<div class="grid g2"><div class="card"><h3>Causas más frecuentes</h3><p class="sub">Según los reportes de esta máquina.</p>'+(top.length?'<ol style="margin:0;padding-left:20px">'+top.map(t=>'<li>'+esc(t[0])+' <span class="muted">· '+t[1]+' reportes</span></li>').join('')+'</ol>':'<div class="empty">Sin causas registradas.</div>')+'<div style="margin-top:14px"><button class="btn alt sm" data-act="nuevo-cambio" data-m="'+esc(S.maq)+'">Registrar un cambio en esta máquina</button></div></div>'+
 '<div class="card"><h3>Historial</h3><p class="sub">Reportes y cambios, del más reciente al más antiguo.</p>'+(ev.length?'<ul class="tl-list">'+ev.map(e=>e.k==='r'?'<li><time>'+fmtF(e.t)+'</time><div>'+tagT(e.o.tipo)+' <b>'+esc(e.o.categoria)+'</b> '+tagG(e.o.gravedad)+'<div class="muted">'+esc(e.o.id)+' · '+esc(e.o.estado)+(e.o.paradaMin?' · '+e.o.paradaMin+' min de parada':'')+'</div></div></li>':'<li><time>'+fmtF(e.t)+'</time><div><span class="tag">Cambio</span> <b>'+esc(e.o.descripcion)+'</b><div class="muted">'+esc(e.o.tipo)+' · '+esc(e.o.responsable)+'</div></div></li>').join('')+'</ul>':'<div class="empty">Esta máquina no tiene reportes ni cambios.</div>')+'</div></div>'}

function efecto(c){const t=new Date(c.fecha).getTime(),now=Date.now(),dias=Math.floor((now-t)/DAY);if(dias<7)return'<span class="muted">Aún hay pocos datos (menos de 7 días)</span>';const w=Math.min(30,dias);const n=(a,b)=>db.reports.filter(r=>r.maquina===c.maquina&&new Date(r.fecha).getTime()>a&&new Date(r.fecha).getTime()<=b).length;const an=n(t-w*DAY,t),de=n(t,t+w*DAY);
 const d=an?Math.round((de-an)/an*100):null;return'Antes '+an+' · Después '+de+(d!==null?' <span class="eff '+(d<=0?'good':'bad')+'">('+(d>0?'+':'')+d+' %)</span>':'')+'<div class="muted" style="font-size:12px">Ventana de '+w+' días</div>'}
function viewCambios(){const l=db.changes.slice().sort((a,b)=>a.fecha<b.fecha?1:-1);return'<div class="card">'+(l.length?'<div class="wrap"><table><thead><tr><th>Fecha</th><th>Máquina</th><th>Tipo</th><th>Cambio</th><th>Responsable</th><th>Efecto en los reportes</th></tr></thead><tbody>'+l.map(c=>'<tr><td>'+fmtD(c.fecha)+'</td><td>'+esc(c.maquina)+'</td><td>'+esc(c.tipo)+'</td><td>'+esc(c.descripcion)+(c.reporte?'<div class="muted" style="font-size:12px">Reporte '+esc(c.reporte)+'</div>':'')+'</td><td>'+esc(c.responsable)+'</td><td>'+efecto(c)+'</td></tr>').join('')+'</tbody></table></div>':'<div class="empty">Aún no hay cambios registrados. Registra el primero cuando ajustes o repares una máquina.</div>')+'</div>'}

const CATS=[['lineas','Líneas de producción'],['maquinas','Máquinas'],['erroresLlenado','Tipos de error de llenado'],['fallas','Tipos de falla de máquina'],['causas','Causas probables'],['presentaciones','Presentaciones'],['tiposCambio','Tipos de cambio']];
function viewCatalogos(){return'<div class="grid">'+CATS.map(([k,t])=>{const list=db.cat[k];return'<div class="card"><h3>'+t+'</h3><div class="chips">'+list.map((x,i)=>'<span class="chip">'+esc(k==='maquinas'?x.n+' · '+x.linea:x)+'<button data-act="cat-del" data-c="'+k+'" data-i="'+i+'" aria-label="Quitar '+esc(k==='maquinas'?x.n:x)+'">×</button></span>').join('')+'</div><form class="catf filters" data-c="'+k+'" style="margin:0"><input name="v" class="field" style="width:220px" placeholder="'+(k==='maquinas'?'Nombre de la máquina':'Nuevo elemento')+'" aria-label="Nuevo elemento en '+t+'">'+(k==='maquinas'?'<select name="l" aria-label="Línea">'+opts(db.cat.lineas,'')+'</select>':'')+'<button class="btn sm">Agregar</button></form></div>'}).join('')+'</div>'}

</script>

<script>
/* ---------- escenas animadas de la línea de producción ---------- */
let _sc=0;
function scene(st){
 const id='sc'+(++_sc),T=3.2,N=[];for(let k=-2;k<=7;k++)N.push(40+80*k);
 const M={fill:{oil:240,cap:null,label:null,s:[['fill',240]]},cap:{oil:'a',cap:240,label:null,s:[['cap',240]]},label:{oil:'a',cap:'a',label:240,s:[['label',240]]},scan:{oil:'a',cap:'a',label:'a',s:[['scan',240]]},all:{oil:150,cap:240,label:330,s:[['fill',150],['cap',240],['label',330]]}}[st]||{oil:'a',cap:'a',label:'a',s:[]};
 const G='fill="#fff" fill-opacity=".14" stroke="#9FC3DE" stroke-opacity=".6"';
 const B={glass:x=>'<g transform="translate('+x+',116)"><rect x="-15" y="-62" width="30" height="60" rx="7" '+G+'/><rect x="-6" y="-76" width="12" height="16" rx="3" '+G+'/></g>',
  oil:x=>'<g transform="translate('+x+',116)"><rect x="-13" y="-52" width="26" height="48" rx="5" fill="#E5A02D"/><rect x="-10" y="-47" width="4" height="34" rx="2" fill="#fff" fill-opacity=".4"/></g>',
  label:x=>'<g transform="translate('+x+',116)"><rect x="-15" y="-42" width="30" height="20" fill="#F2F5F7"/><rect x="-10" y="-37" width="20" height="3" fill="#0E2233" opacity=".75"/><rect x="-10" y="-31" width="13" height="3" fill="#E5A02D"/></g>',
  cap:x=>'<g transform="translate('+x+',116)"><rect x="-8" y="-84" width="16" height="9" rx="2" fill="#E8EEF3"/></g>'};
 let defs='';
 const layer=(n,mode)=>{if(mode==null)return'';const mv='<g class="mv">'+N.map(B[n]).join('')+'</g>';if(mode==='a')return mv;defs+='<clipPath id="'+id+n+'"><rect x="'+mode+'" y="0" width="600" height="160"/></clipPath>';return'<g clip-path="url(#'+id+n+')">'+mv+'</g>'};
 const dl=x=>'animation-delay:'+((((x-40)%80+80)%80/80-.5)*T).toFixed(2)+'s';
 let back='',front='';
 M.s.forEach(([k,x])=>{
  if(k==='fill')front+='<rect x="'+(x-3)+'" y="0" width="6" height="16" fill="#2C4A63"/><rect x="'+(x-22)+'" y="14" width="44" height="14" rx="4" fill="#2C4A63"/><rect x="'+(x-5)+'" y="28" width="10" height="12" rx="2" fill="#9FB3C5"/><rect class="stream" x="'+(x-2)+'" y="40" width="4" height="26" fill="#E5A02D" style="'+dl(x)+'"/>';
  if(k==='cap')front+='<g class="press" style="'+dl(x)+'"><rect x="'+(x-3)+'" y="0" width="6" height="8" fill="#2C4A63"/><rect x="'+(x-13)+'" y="8" width="26" height="14" rx="3" fill="#2C4A63"/></g>';
  if(k==='label')back+='<rect x="'+(x-20)+'" y="56" width="40" height="46" rx="5" fill="#16324A"/><rect class="pad" x="'+(x-4)+'" y="68" width="8" height="22" rx="2" fill="#E5A02D" style="'+dl(x)+'"/>';
  if(k==='scan')front+='<path d="M'+(x-38)+' 116V38Q'+(x-38)+' 22 '+(x-22)+' 22H'+(x+22)+'Q'+(x+38)+' 22 '+(x+38)+' 38V116" fill="none" stroke="#2C4A63" stroke-width="6"/><rect x="'+(x-14)+'" y="14" width="28" height="12" rx="3" fill="#9FB3C5"/><rect class="beam" x="'+(x-30)+'" y="48" width="60" height="2" rx="1" fill="#34D3A0" style="'+dl(x)+'"/><path class="okm" d="M'+(x-7)+' 6l5 5l10-11" fill="none" stroke="#34D3A0" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="'+dl(x)+'"/>'});
 const ticks='<g class="mv">'+N.map(x=>'<rect x="'+(x-20)+'" y="119" width="14" height="4" rx="2" fill="#2F5A7C"/>').join('')+'</g>';
 const body=back+layer('glass','a')+layer('oil',M.oil)+layer('label',M.label)+layer('cap',M.cap)+front;
 return'<svg class="scn" viewBox="0 0 480 150" aria-hidden="true" focusable="false"><defs>'+defs+'</defs><rect x="0" y="116" width="480" height="10" rx="3" fill="#22435F"/>'+ticks+[20,120,220,320,420].map(x=>'<circle cx="'+x+'" cy="136" r="5" fill="#1D3C57"/>').join('')+body+'</svg>'}

const HEROS={nuevo:{t:'Nuevo reporte',s:'Registra un error de llenado o una falla de máquina.',st:'fill'},mis:{t:'Mis reportes',s:'Sigue el estado de lo que has reportado.',st:'label'},
 definir:{ph:'D',t:'Definir',s:'Qué problema se resuelve, con qué meta y en qué alcance.',st:'all'},panel:{ph:'M',t:'Medir',s:'Línea base de errores y fallas. Los gráficos cambian con cada reporte nuevo.',st:'fill'},
 analizar:{ph:'A',t:'Analizar',s:'Qué pocas causas explican la mayor parte de los problemas.',st:'cap'},cambios:{ph:'I',t:'Mejorar',s:'Los cambios hechos en las máquinas y su efecto en los reportes.',st:'label'},
 controlar:{ph:'C',t:'Controlar',s:'Comprueba que la mejora se mantiene y recibe alertas cuando algo se sale de lo normal.',st:'scan'},
 reportes:{t:'Reportes',s:'Abre uno para revisarlo, cerrarlo o registrar el cambio que hiciste.',st:'cap'},maquinas:{t:'Antecedentes por máquina',s:'Todo lo que ha pasado en cada equipo.',st:'scan'},
 catalogos:{t:'Catálogos',s:'Las listas del formulario. Quitar un elemento no borra los reportes anteriores.',st:'all'},ajustes:{t:'Ajustes',s:'Metas, alertas, turnos y datos del sistema.',st:'all'},usuarios:{t:'Usuarios',s:'Quién puede entrar y con qué rol.',st:'all'}};
function hero(){const h=HEROS[S.view];if(!h)return'';let b='';if(S.view==='mis')b='<button class="btn amb" data-act="nav" data-v="nuevo">Nuevo reporte</button>';if(S.view==='cambios')b='<button class="btn amb" data-act="nuevo-cambio" data-m="">Registrar cambio</button>';
 return'<section class="hero2"><div class="ht">'+(h.ph?'<span class="ph" aria-hidden="true">'+h.ph+'</span>':'')+'<h2>'+h.t+'</h2><p>'+h.s+'</p>'+b+'</div>'+scene(h.st)+'</section>'}

/* ---------- datos para Controlar y Definir ---------- */
function semanal(n){const now=Date.now(),o=[];for(let i=0;i<n;i++){const e=now-(n-1-i)*7*DAY,s=e-7*DAY;o.push({s,e,c:db.reports.filter(r=>{const t=new Date(r.fecha).getTime();return t>s&&t<=e}).length})}return o}
const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0;
const f1=x=>(Math.round(x*10)/10).toString().replace('.',',');
function objetivo(){const s=semanal(12).map(x=>x.c),b=s.slice(0,8),base=avg(b),act=avg(s.slice(8)),meta=base*(1-db.cfg.metaReduccion/100);return{ok:b.some(x=>x>0),base,act,meta,hit:act<=meta,red:base?Math.round((1-act/base)*100):0}}
function alertas(){const out=[],now=Date.now(),c=db.cfg,w=db.reports.filter(r=>now-new Date(r.fecha).getTime()<=7*DAY),sem=semanal(1)[0].c;
 if(sem>c.umbralSemanal)out.push({t:'Semana sobre el umbral',d:sem+' reportes en los últimos 7 días (umbral: '+c.umbralSemanal+').'});
 const m={};w.forEach(r=>m[r.maquina]=(m[r.maquina]||0)+1);Object.entries(m).filter(x=>x[1]>=c.alertaMaq).sort((a,b)=>b[1]-a[1]).forEach(([k,v])=>out.push({t:'Máquina repetida',d:k+': '+v+' reportes en 7 días (alerta desde '+c.alertaMaq+').'}));
 w.filter(r=>r.paradaMin>c.maxParada).forEach(r=>out.push({t:'Parada larga',d:r.id+' · '+r.maquina+': '+r.paradaMin+' min (máximo '+c.maxParada+').'}));return out}

function chartControl(sem,mean,ucl,lcl,um){const W=720,H=270,l=44,r=96,t=16,b=34,pw=W-l-r,ph=H-t-b,n=sem.length,ax=axis(Math.max(ucl,um||0,...sem.map(x=>x.c))*1.05,4),sx=i=>l+pw*i/(n-1),sy=v=>t+ph-v/ax.mx*ph;let g='',lab='',hits='';
 for(let v=0;v<=ax.mx;v+=ax.st)g+='<line class="gr" x1="'+l+'" x2="'+(W-r)+'" y1="'+sy(v)+'" y2="'+sy(v)+'"/><text class="tl" x="'+(l-8)+'" y="'+(sy(v)+4)+'" text-anchor="end">'+v+'</text>';
 sem.forEach((o,i)=>{if((n-1-i)%2===0)lab+='<text class="tl" x="'+sx(i)+'" y="'+(H-10)+'" text-anchor="middle">'+fmtD(o.e)+'</text>'});
 const hl=(v,c,tx,dy)=>'<line class="'+c+'" x1="'+l+'" x2="'+(W-r)+'" y1="'+sy(v)+'" y2="'+sy(v)+'"/><text class="tl" x="'+(W-r+8)+'" y="'+(sy(v)+4+(dy||0))+'">'+tx+'</text>';
 let ref=hl(ucl,'ref','Límite sup. '+f1(ucl))+hl(mean,'gr2','Media '+f1(mean))+hl(lcl,'ref','Límite inf. '+f1(lcl));
 if(um)ref+=hl(um,'thr','Umbral '+um,Math.abs(sy(um)-sy(ucl))<13?13:0);
 const pts=sem.map((o,i)=>{const out=o.c>ucl||o.c<lcl,x=sx(i),y=sy(o.c);hits+='<rect class="hit" x="'+(x-pw/(n-1)/2)+'" y="'+t+'" width="'+pw/(n-1)+'" height="'+(ph+b)+'" data-tip="'+esc('Semana al '+fmtD(o.e)+'\n'+o.c+' reportes'+(out?'\nFuera de los límites de control':''))+'"/>';return out?'<path class="dbad" d="M'+x+' '+(y-7)+'L'+(x+7)+' '+y+'L'+x+' '+(y+7)+'L'+(x-7)+' '+y+'Z"/>':'<circle class="d1" cx="'+x+'" cy="'+y+'" r="3.5"/>'}).join('');
 return'<svg class="ch" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Gráfico de control de reportes por semana">'+g+lab+ref+'<polyline class="l1" points="'+sem.map((o,i)=>sx(i)+','+sy(o.c)).join(' ')+'"/>'+pts+hits+'</svg>'}

/* ---------- vistas nuevas ---------- */
function viewSide(){const u=S.user,adm=u.rol==='admin',al=adm?alertas().length:0;
 const it=(v,t,c,l)=>'<button data-act="nav" data-v="'+v+'"'+(S.view===v?' aria-current="page"':'')+'>'+(l?'<span class="lt" aria-hidden="true">'+l+'</span>':'')+'<span class="tx"><b>'+t+'</b>'+(c?'<small>'+c+'</small>':'')+'</span>'+(v==='controlar'&&al?'<span class="bd" title="Alertas activas">'+al+'</span>':'')+'</button>';
 const nav=adm?'<div class="sg">Ciclo DMAIC</div>'+it('definir','Definir','Problema y meta','D')+it('panel','Medir','Línea base','M')+it('analizar','Analizar','Pareto y causas','A')+it('cambios','Mejorar','Cambios realizados','I')+it('controlar','Controlar','Seguimiento y alertas','C')+'<div class="sg">Operación</div>'+it('reportes','Reportes')+it('maquinas','Antecedentes por máquina')+'<div class="sg">Configuración</div>'+it('catalogos','Catálogos')+it('ajustes','Ajustes')+it('usuarios','Usuarios'):'<div class="sg">Operación</div>'+it('nuevo','Nuevo reporte')+it('mis','Mis reportes');
 return'<aside class="side"><div class="brand"><span class="mark"></span><div><b>Reportes de línea de llenado</b><small>'+esc(db.cfg.planta)+'</small></div></div><nav aria-label="Secciones">'+nav+'</nav><div class="who"><span class="role">'+(adm?'Administrador':'Usuario')+'</span><span>'+esc(u.nombre)+'</span><button class="btn" data-act="logout">Salir</button></div></aside>'}

function demoHint(){return db.users.some(x=>x.u==='admin'&&x.p==='admin123')?'<div class="demo"><b>Cuentas de demostración</b><br>Administrador: admin / admin123<br>Técnico: tecnico / tecnico123</div>':''}
function filtrosHtml(){return'<div class="filters"><label class="muted" for="fd">Período</label><select id="fd" data-f="dias">'+opts([{v:'7',l:'Últimos 7 días'},{v:'30',l:'Últimos 30 días'},{v:'90',l:'Últimos 90 días'},{v:'0',l:'Todo el historial'}],String(S.f.dias))+'</select><select data-f="linea" aria-label="Línea">'+opts(db.cat.lineas,S.f.linea,'Todas las líneas')+'</select><select data-f="tipo" aria-label="Tipo de reporte">'+opts([{v:'llenado',l:'Errores de llenado'},{v:'falla',l:'Fallas de máquina'}],S.f.tipo,'Todos los tipos')+'</select></div>'}
const kpiH=(l,v,s)=>'<div class="kpi"><span>'+l+'</span><b>'+v+'</b>'+(s?'<small>'+s+'</small>':'')+'</div>';

function viewDefinir(){const d=db.dmaic,o=objetivo(),c=db.cfg;
 const fld=(id,l,v,k)=>'<div class="fg"><label for="'+id+'">'+l+'</label>'+(k==='ta'?'<textarea class="field" id="'+id+'" name="'+id+'">'+esc(v)+'</textarea>':'<input class="field" id="'+id+'" name="'+id+'" type="'+(k||'text')+'" value="'+esc(v)+'">')+'<div class="err" data-e="'+id+'"></div></div>';
 return'<div class="grid g2"><form class="card" id="frm-charter" novalidate style="display:grid;gap:12px"><h3>Acta del proyecto</h3>'+fld('problema','Problema',d.problema,'ta')+fld('alcance','Alcance',d.alcance,'ta')+fld('equipo','Equipo responsable',d.equipo)+'<div class="row">'+fld('dini','Inicio',d.ini,'date')+fld('dfin','Fecha objetivo',d.fin,'date')+'</div><div><button class="btn" type="submit">Guardar acta</button></div></form>'+
 '<div class="card"><h3>Línea base y meta</h3><p class="sub">Reportes por semana. La meta se cambia en Ajustes.</p>'+(o.ok?'<div class="kpis" style="grid-template-columns:repeat(3,1fr);margin:0 0 12px">'+kpiH('Línea base',f1(o.base),'8 semanas previas')+kpiH('Meta',f1(o.meta),'−'+c.metaReduccion+' % en '+c.metaDias+' días')+kpiH('Actual',f1(o.act),'últimas 4 semanas')+'</div><p style="margin:0">'+(o.hit?'<span class="pill ok">Meta alcanzada</span>':'<span class="pill no">Aún por encima de la meta</span>')+' <span class="muted">Reducción actual: '+o.red+' %.</span></p>':'<div class="empty">Se necesitan al menos 8 semanas de reportes para calcular la línea base.</div>')+'<div style="margin-top:14px"><button class="btn alt sm" data-act="nav" data-v="ajustes">Cambiar la meta</button></div></div></div>'}

function viewAnalizar(){const data=filtered(),rc={};data.forEach(r=>{if(r.causaRaiz)rc[r.causaRaiz]=(rc[r.causaRaiz]||0)+1});const rr=Object.entries(rc).sort((a,b)=>b[1]-a[1]);
 return filtrosHtml()+(data.length?'<div class="grid">'+paretoCard(data)+'<div class="card"><h3>Causas raíz confirmadas</h3><p class="sub">Las que confirmaste al cerrar reportes.</p>'+(rr.length?'<table><thead><tr><th>Causa raíz</th><th class="num">Reportes</th></tr></thead><tbody>'+rr.map(x=>'<tr><td>'+esc(x[0])+'</td><td class="num">'+x[1]+'</td></tr>').join('')+'</tbody></table>':'<div class="empty">Aún no hay causas raíz confirmadas. Se registran al revisar un reporte.</div>')+'</div></div>':'<div class="card"><div class="empty">No hay reportes en este período.</div></div>')}

function viewControlar(){const sem=semanal(12),cs=sem.map(x=>x.c),mean=avg(cs),ucl=mean+3*Math.sqrt(mean),lcl=Math.max(0,mean-3*Math.sqrt(mean)),fuera=cs.filter(c=>c>ucl||c<lcl).length,al=alertas(),o=objetivo();
 return'<div class="kpis">'+kpiH('Promedio semanal',f1(mean),'últimas 12 semanas')+kpiH('Límite superior',f1(ucl),'media + 3σ')+kpiH('Fuera de control',fuera,'de 12 semanas')+kpiH('Alertas activas',al.length,'últimos 7 días')+'</div>'+
 '<div class="card"><h3>Gráfico de control</h3><p class="sub">Reportes por semana. Un punto fuera de los límites indica un cambio que no es azar.</p><div class="legend"><span><i style="background:var(--s1)"></i>Reportes por semana</span><span><i style="background:var(--bad);transform:rotate(45deg) scale(.8)"></i>Fuera de control</span><span><i class="ln" style="background:var(--ink2)"></i>Media y límites 3σ</span></div>'+chartControl(sem,mean,ucl,lcl,db.cfg.umbralSemanal)+'</div>'+
 '<div class="grid g2" style="margin-top:16px"><div class="card"><h3>Estado del objetivo</h3><p class="sub">Comparado con la línea base.</p>'+(o.ok?'<p style="margin:0 0 8px">'+(o.hit?'<span class="pill ok">Meta alcanzada</span>':'<span class="pill no">Aún por encima de la meta</span>')+'</p><p class="muted" style="margin:0">Actual: '+f1(o.act)+' reportes por semana. Meta: '+f1(o.meta)+'. Línea base: '+f1(o.base)+'.</p>':'<div class="empty">Se necesitan al menos 8 semanas de reportes.</div>')+'</div>'+
 '<div class="card"><h3>Alertas</h3><p class="sub">Reglas definidas en Ajustes.</p>'+(al.length?al.map(a=>'<div class="al"><span class="tag">'+esc(a.t)+'</span><span>'+esc(a.d)+'</span></div>').join(''):'<div class="empty">Sin alertas en los últimos 7 días.</div>')+'</div></div>'}

function viewAjustes(){const c=db.cfg,t=c.turnos,anyDemo=hayDemo();
 const n=(id,l,v,h,min,max)=>'<div class="fg"><label for="'+id+'">'+l+'</label><input class="field" type="number" id="'+id+'" name="'+id+'" value="'+v+'" min="'+min+'" max="'+max+'">'+(h?'<div class="hint">'+h+'</div>':'')+'<div class="err" data-e="'+id+'"></div></div>';
 return'<form id="frm-ajustes" novalidate class="grid"><div class="card"><h3>Planta y pantalla</h3><div class="row" style="margin-top:8px"><div class="fg"><label for="planta">Nombre que se muestra</label><input class="field" id="planta" name="planta" value="'+esc(c.planta)+'"><div class="err" data-e="planta"></div></div><div class="fg"><label for="periodoDefecto">Período inicial del panel</label><select class="field" id="periodoDefecto" name="periodoDefecto">'+opts([{v:'7',l:'Últimos 7 días'},{v:'30',l:'Últimos 30 días'},{v:'90',l:'Últimos 90 días'},{v:'0',l:'Todo el historial'}],String(c.periodoDefecto))+'</select></div></div><label class="chk"><input type="checkbox" name="anim"'+(c.anim!==false?' checked':'')+'> Mostrar las animaciones de la línea de producción</label></div>'+
 '<div class="card"><h3>Meta de mejora</h3><div class="row" style="margin-top:8px">'+n('metaReduccion','Reducción buscada (%)',c.metaReduccion,'Respecto a la línea base de reportes por semana.',1,90)+n('metaDias','Plazo (días)',c.metaDias,'',7,365)+'</div></div>'+
 '<div class="card"><h3>Alertas</h3><div class="row" style="margin-top:8px">'+n('umbralSemanal','Reportes por semana (umbral)',c.umbralSemanal,'Se alerta si se supera en los últimos 7 días.',1,500)+n('alertaMaq','Reportes por máquina en 7 días',c.alertaMaq,'Se alerta desde este número.',1,100)+n('maxParada','Parada máxima por evento (min)',c.maxParada,'',1,1440)+'</div></div>'+
 '<div class="card"><h3>Turnos</h3><p class="sub">Hora de inicio de cada turno (0 a 23). El turno se asigna al guardar un reporte.</p><div class="row">'+n('tM','Mañana desde',t.m,'',0,23)+n('tT','Tarde desde',t.t,'',0,23)+n('tN','Noche desde',t.n,'',0,23)+'</div></div><div><button class="btn amb" type="submit">Guardar ajustes</button></div></form>'+
 '<div class="card" style="margin-top:16px"><h3>Datos</h3><p class="sub">'+db.reports.length+' reportes y '+db.changes.length+' cambios guardados en este navegador.</p><div style="display:flex;gap:10px;flex-wrap:wrap">'+(anyDemo?'<button class="btn alt" data-act="quitar-demo">Quitar datos de ejemplo</button>':'')+'<button class="btn alt" data-act="pedir" data-do="reset-demo">Restablecer con datos de ejemplo</button><button class="btn alt" data-act="pedir" data-do="borrar-todo">Borrar todos los reportes y cambios</button></div></div>'}

function viewUsuarios(){return'<div class="grid g2"><div class="card"><h3>Cuentas</h3><div class="wrap"><table><thead><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th></th></tr></thead><tbody>'+db.users.map(u=>'<tr><td>'+esc(u.u)+'</td><td>'+esc(u.nombre)+'</td><td>'+(u.rol==='admin'?'Administrador':'Usuario')+'</td><td style="white-space:nowrap"><button class="btn alt sm" data-act="pass" data-u="'+esc(u.u)+'">Cambiar contraseña</button> '+(u.u!==S.user.u?'<button class="btn alt sm" data-act="del-user" data-u="'+esc(u.u)+'">Quitar</button>':'')+'</td></tr>').join('')+'</tbody></table></div></div>'+
 '<form class="card" id="frm-user" novalidate style="display:grid;gap:12px;align-content:start"><h3>Nueva cuenta</h3><div class="fg"><label for="nu">Usuario</label><input class="field" id="nu" autocomplete="off"><div class="err" data-e="nu"></div></div><div class="fg"><label for="nn">Nombre</label><input class="field" id="nn"><div class="err" data-e="nn"></div></div><div class="fg"><label for="np">Contraseña</label><input class="field" id="np" type="password" autocomplete="new-password"><div class="err" data-e="np"></div></div><div class="fg"><label for="nr">Rol</label><select class="field" id="nr"><option value="usuario">Usuario (reporta)</option><option value="admin">Administrador</option></select></div><div><button class="btn" type="submit">Crear cuenta</button></div></form></div>'}

function viewMain(){switch(S.view){case'nuevo':return viewNuevo();case'mis':return viewMis();case'definir':return viewDefinir();case'panel':return viewPanel();case'analizar':return viewAnalizar();case'controlar':return viewControlar();case'reportes':return viewReportes();case'maquinas':return viewMaquinas();case'cambios':return viewCambios();case'catalogos':return viewCatalogos();case'ajustes':return viewAjustes();case'usuarios':return viewUsuarios()}return''}
function render(){const a=$('#app');document.body.classList.toggle('noanim',db.cfg.anim===false);if(!S.user){a.innerHTML=viewLogin();return}a.innerHTML='<div class="shell">'+viewSide()+'<main>'+hero()+viewMain()+'</main></div>'}

/* ---------- acciones nuevas ---------- */
function openConfirm(msg,doo){modal('<h2 style="font-size:26px">¿Seguro?</h2><p>'+esc(msg)+'</p><div style="display:flex;gap:10px"><button class="btn" data-act="confirmar" data-do="'+doo+'">Sí, continuar</button><button class="btn alt" data-act="cerrar">Cancelar</button></div>')}
function openPass(u){modal('<h2 style="font-size:26px">Cambiar contraseña de '+esc(u)+'</h2><form id="frm-pass" novalidate style="display:grid;gap:12px;margin-top:10px"><div class="fg"><label for="pw">Contraseña nueva</label><input class="field" id="pw" type="password" autocomplete="new-password"><div class="err" data-e="pw"></div></div><input type="hidden" id="pu" value="'+esc(u)+'"><div style="display:flex;gap:10px"><button class="btn" type="submit">Guardar</button><button class="btn alt" type="button" data-act="cerrar">Cancelar</button></div></form>')}
function submitAjustes(f){const fd=new FormData(f),v=k=>fd.get(k),errs={},num=(k,a,b,m)=>{const x=parseFloat(v(k));if(!(x>=a&&x<=b)){errs[k]=m;return null}return x};
 const meta=num('metaReduccion',1,90,'Entre 1 y 90.'),dias=num('metaDias',7,365,'Entre 7 y 365.'),um=num('umbralSemanal',1,500,'Entre 1 y 500.'),am=num('alertaMaq',1,100,'Entre 1 y 100.'),mp=num('maxParada',1,1440,'Entre 1 y 1440.'),tm=num('tM',0,23,'De 0 a 23.'),tt=num('tT',0,23,'De 0 a 23.'),tn=num('tN',0,23,'De 0 a 23.');
 if(!(v('planta')||'').trim())errs.planta='Escribe un nombre.';if(tm!=null&&tt!=null&&tn!=null&&!(tm<tt&&tt<tn))errs.tT='Deben ir en orden: mañana, tarde, noche.';
 if(Object.keys(errs).length){setErrs(f,errs);return}
 db.cfg={planta:v('planta').trim(),periodoDefecto:parseInt(v('periodoDefecto'),10),anim:fd.has('anim'),metaReduccion:meta,metaDias:dias,umbralSemanal:um,alertaMaq:am,maxParada:mp,turnos:{m:tm,t:tt,n:tn}};CUR_CFG=db.cfg;S.f.dias=db.cfg.periodoDefecto;save();toast('Ajustes guardados');render()}
document.addEventListener('submit',e=>{const f=e.target;
 if(f.id==='frm-ajustes')submitAjustes(f);
 else if(f.id==='frm-charter'){const errs={};const p=$('#problema').value.trim(),a=$('#alcance').value.trim(),q=$('#equipo').value.trim(),i=$('#dini').value,d=$('#dfin').value;if(!p)errs.problema='Describe el problema.';if(i&&d&&d<i)errs.dfin='La fecha objetivo no puede ser anterior al inicio.';if(Object.keys(errs).length){setErrs(f,errs);return}db.dmaic={problema:p,alcance:a,equipo:q,ini:i,fin:d};save();toast('Acta guardada')}
 else if(f.id==='frm-user'){const u=$('#nu').value.trim().toLowerCase(),n=$('#nn').value.trim(),p=$('#np').value,errs={};if(!/^[a-z0-9._-]{3,20}$/.test(u))errs.nu='Usa de 3 a 20 letras minúsculas, números, punto o guion.';else if(db.users.some(x=>x.u===u))errs.nu='Ese usuario ya existe.';if(!n)errs.nn='Escribe el nombre.';if(p.length<6)errs.np='Mínimo 6 caracteres.';if(Object.keys(errs).length){setErrs(f,errs);return}db.users.push({u,p,rol:$('#nr').value,nombre:n});save();toast('Cuenta creada');render()}
 else if(f.id==='frm-pass'){const p=$('#pw').value;if(p.length<6){setErrs(f,{pw:'Mínimo 6 caracteres.'});return}const x=db.users.find(y=>y.u===$('#pu').value);if(x){x.p=p;save()}closeModal();toast('Contraseña actualizada')}});
document.addEventListener('click',e=>{const t=e.target.closest('[data-act]');if(!t)return;const a=t.dataset.act;
 if(a==='pedir')openConfirm(t.dataset.do==='borrar-todo'?'Se borrarán todos los reportes y cambios de este navegador. No se puede deshacer.':'Se reemplazarán los reportes y cambios actuales por los datos de ejemplo.',t.dataset.do);
 else if(a==='confirmar'){if(t.dataset.do==='borrar-todo'){db.reports=[];db.changes=[]}else{db.reports=seedReports();db.changes=seedChanges()}save();closeModal();toast('Listo');render()}
 else if(a==='pass')openPass(t.dataset.u);
 else if(a==='del-user'){const x=db.users.find(y=>y.u===t.dataset.u);if(!x)return;if(x.rol==='admin'&&db.users.filter(y=>y.rol==='admin').length<2){toast('Debe quedar al menos un administrador');return}db.users=db.users.filter(y=>y.u!==x.u);save();toast('Cuenta quitada');render()}});
CUR_CFG=db.cfg;S.f.dias=db.cfg.periodoDefecto;
</script>
<script>
/* ---------- ventanas y acciones ---------- */
function modal(html){const m=$('#modal');m.innerHTML='<div class="box">'+html+'</div>';m.classList.remove('hide');const f=m.querySelector('input,select,textarea,button');if(f)f.focus()}
function closeModal(){$('#modal').classList.add('hide');$('#modal').innerHTML=''}
function dl(rows){return'<dl style="display:grid;grid-template-columns:150px 1fr;gap:6px 14px;margin:12px 0">'+rows.filter(r=>r[1]!==''&&r[1]!=null).map(r=>'<dt class="muted">'+r[0]+'</dt><dd style="margin:0">'+esc(r[1])+'</dd>').join('')+'</dl>'}
function openReporte(id){const r=db.reports.find(x=>x.id===id);if(!r)return;const adm=S.user.rol==='admin';
 const info=[['Fecha',fmtF(r.fecha)+' · turno '+r.turno],['Reportó',r.usuario],['Línea y máquina',r.linea+' · '+r.maquina],['Presentación',r.presentacion],['Lote',r.lote],['Tipo',r.tipo==='llenado'?'Error de llenado':'Falla de máquina'],['Categoría',r.categoria],['Causa probable',r.causa],
  ['Unidades afectadas',r.tipo==='llenado'?r.unidades:''],['Volumen medido / esperado',r.medido!==''?r.medido+' ml / '+r.esperado+' ml':''],['Componente',r.componente],['Parada',r.tipo==='falla'?(r.paro?r.paradaMin+' min'+(r.inicio?' ('+fmtF(r.inicio)+')':''):'Sin parada'):''],['Gravedad',r.gravedad],['Descripción',r.descripcion],['Acción realizada',r.accion]];
 const ed=adm?'<hr style="border:0;border-top:1px solid var(--line);margin:14px 0"><h3 style="font-size:19px">Revisión del administrador</h3><div class="row" style="margin-top:8px"><div class="fg"><label for="e-estado">Estado</label><select class="field" id="e-estado">'+opts(['Abierto','En revisión','Cerrado'],r.estado)+'</select></div><div class="fg"><label for="e-grav">Gravedad</label><select class="field" id="e-grav">'+opts(['Baja','Media','Alta','Crítica'],r.gravedad)+'</select></div></div><div class="fg" style="margin-top:10px"><label for="e-raiz">Causa raíz confirmada</label><input class="field" id="e-raiz" value="'+esc(r.causaRaiz)+'"></div><div class="fg" style="margin-top:10px"><label for="e-cierre">Comentario de cierre</label><textarea class="field" id="e-cierre">'+esc(r.cierre)+'</textarea></div><div style="display:flex;gap:10px;margin-top:14px;flex-wrap:wrap"><button class="btn" data-act="guardar-rep" data-id="'+r.id+'">Guardar revisión</button><button class="btn alt" data-act="nuevo-cambio" data-m="'+esc(r.maquina)+'" data-r="'+r.id+'">Registrar cambio realizado</button><button class="btn alt" data-act="cerrar">Cerrar</button></div>'
  :(r.causaRaiz||r.cierre?'<h3 style="font-size:19px">Revisión</h3>'+dl([['Estado',r.estado],['Causa raíz',r.causaRaiz],['Cierre',r.cierre]]):'')+'<div style="margin-top:12px"><button class="btn alt" data-act="cerrar">Cerrar</button></div>';
 modal('<h2 style="font-size:28px">'+r.id+' '+tagT(r.tipo)+'</h2>'+dl(info)+ed)}
function openCambio(m,rid){const names=db.cat.maquinas.map(x=>x.n);
 modal('<h2 style="font-size:28px">Registrar cambio</h2><form id="frm-cambio" novalidate style="display:grid;gap:12px;margin-top:10px"><div class="row"><div class="fg"><label for="c-m">Máquina</label><select class="field" id="c-m">'+opts(names,m,'Selecciona…')+'</select><div class="err" data-e="c-m"></div></div><div class="fg"><label for="c-t">Tipo de cambio</label><select class="field" id="c-t">'+opts(db.cat.tiposCambio,'')+'</select></div></div><div class="fg"><label for="c-d">Qué se cambió</label><textarea class="field" id="c-d"></textarea><div class="err" data-e="c-d"></div></div><div class="row"><div class="fg"><label for="c-r">Responsable</label><input class="field" id="c-r" value="'+esc(S.user.nombre)+'"></div><div class="fg"><label for="c-f">Fecha del cambio</label><input class="field" id="c-f" type="datetime-local"><div class="hint">Si lo dejas vacío, se usa la fecha y hora al guardar.</div></div></div><input type="hidden" id="c-rep" value="'+esc(rid||'')+'"><div style="display:flex;gap:10px"><button class="btn" type="submit">Guardar cambio</button><button class="btn alt" type="button" data-act="cerrar">Cancelar</button></div></form>')}
function setErrs(root,errs){$$('[data-e]',root).forEach(e=>e.textContent=errs[e.dataset.e]||'');const k=Object.keys(errs)[0];if(k){const el=root.querySelector('#'+k);if(el)el.focus()}}

function submitReporte(form){const fd=new FormData(form),v=k=>(fd.get(k)||'').toString().trim(),errs={},tipo=v('tipo'),ll=tipo==='llenado';
 if(!v('linea'))errs.linea='Elige la línea.';if(!v('maquina'))errs.maquina='Elige la máquina.';
 const cat=ll?v('catLlenado'):v('catFalla');if(!cat)errs[ll?'catLlenado':'catFalla']='Elige el tipo.';
 if(ll&&(v('unidades')===''||+v('unidades')<0))errs.unidades='Indica cuántas unidades se afectaron.';
 const paro=!ll&&v('paro')==='si';let ini='',fin='',min=0;
 if(paro){if(!v('inicio'))errs.inicio='Indica cuándo empezó la parada.';else{ini=new Date(v('inicio')).toISOString();if(v('fin')){fin=new Date(v('fin')).toISOString();if(fin<ini)errs.fin='El fin no puede ser anterior al inicio.';else min=Math.round((new Date(fin)-new Date(ini))/60000)}}}
 if(!v('gravedad'))errs.gravedad='Elige la gravedad.';if(!v('descripcion'))errs.descripcion='Describe brevemente lo ocurrido.';
 if(Object.keys(errs).length){setErrs(form,errs);return}
 const now=new Date(),r={id:nextId('R-',db.reports,4),fecha:now.toISOString(),usuario:S.user.u,turno:turnoDe(now),linea:v('linea'),maquina:v('maquina'),tipo,categoria:cat,causa:v('causa'),unidades:ll?+v('unidades'):0,presentacion:v('presentacion'),lote:v('lote'),medido:ll&&v('medido')!==''?+v('medido'):'',esperado:ll&&v('esperado')!==''?+v('esperado'):'',componente:ll?'':v('componente'),paro,inicio:ini,fin,paradaMin:min,reparado:false,gravedad:v('gravedad'),descripcion:v('descripcion'),accion:v('accion'),estado:'Abierto',causaRaiz:'',cierre:''};
 db.reports.push(r);save();toast('Reporte '+r.id+' guardado');S.view='mis';render();scrollTo(0,0)}

document.addEventListener('submit',e=>{const f=e.target;e.preventDefault();
 if(f.id==='frm-login'){const u=db.users.find(x=>x.u===$('#lu').value.trim().toLowerCase()&&x.p===$('#lp').value);if(!u){$('#lerr').textContent='Usuario o contraseña incorrectos.';return}S.user=u;S.view=u.rol==='admin'?'panel':'nuevo';render()}
 else if(f.id==='frm-rep')submitReporte(f);
 else if(f.id==='frm-cambio'){const errs={};if(!$('#c-m').value)errs['c-m']='Elige la máquina.';if(!$('#c-d').value.trim())errs['c-d']='Describe qué se cambió.';if(Object.keys(errs).length){setErrs(f,errs);return}
  const fv=$('#c-f').value;db.changes.push({id:nextId('C-',db.changes,3),fecha:fv?new Date(fv).toISOString():new Date().toISOString(),maquina:$('#c-m').value,tipo:$('#c-t').value,descripcion:$('#c-d').value.trim(),responsable:$('#c-r').value.trim()||S.user.nombre,reporte:$('#c-rep').value});save();closeModal();toast('Cambio registrado');render()}
 else if(f.classList.contains('catf')){const k=f.dataset.c,v=f.elements.v.value.trim();if(!v)return;const list=db.cat[k];if(k==='maquinas'){if(list.some(x=>x.n===v)){toast('Esa máquina ya existe');return}list.push({n:v,linea:f.elements.l.value})}else{if(list.includes(v)){toast('Ese elemento ya existe');return}list.push(v)}save();render()}});

document.addEventListener('click',e=>{const t=e.target.closest('[data-act]');if(e.target.id==='modal'){closeModal();return}if(!t)return;const a=t.dataset.act;
 if(a==='logout'){S.user=null;render()}
 else if(a==='nav'){S.view=t.dataset.v;render();scrollTo(0,0)}
 else if(a==='ver')openReporte(t.dataset.id);
 else if(a==='cerrar')closeModal();
 else if(a==='tabla'){S.tabla=!S.tabla;render()}
 else if(a==='quitar-demo'){db.reports=db.reports.filter(r=>!r.demo);db.changes=db.changes.filter(c=>!c.demo);save();toast('Datos de ejemplo quitados');render()}
 else if(a==='guardar-rep'){const r=db.reports.find(x=>x.id===t.dataset.id);r.estado=$('#e-estado').value;r.gravedad=$('#e-grav').value;r.causaRaiz=$('#e-raiz').value.trim();r.cierre=$('#e-cierre').value.trim();r.reparado=r.estado==='Cerrado';save();closeModal();toast('Revisión guardada');render()}
 else if(a==='nuevo-cambio'){closeModal();openCambio(t.dataset.m,t.dataset.r)}
 else if(a==='cat-del'){db.cat[t.dataset.c].splice(+t.dataset.i,1);save();render()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal();if((e.key==='Enter'||e.key===' ')&&e.target.matches('tr[data-act]')){e.preventDefault();e.target.click()}});

document.addEventListener('change',e=>{const t=e.target;
 if(t.id==='linea'){const s=$('#maquina');if(!t.value){s.disabled=true;s.innerHTML='<option value="">Primero elige la línea</option>'}else{s.disabled=false;s.innerHTML=opts(db.cat.maquinas.filter(m=>m.linea===t.value).map(m=>m.n),'','Selecciona…')}}
 else if(t.id==='presentacion'){if(t.value)$('#esperado').value=parseMl(t.value)}
 else if(t.name==='tipo'&&t.closest('#frm-rep')){const ll=t.value==='llenado';$('#blk-llenado').classList.toggle('hide',!ll);$('#blk-falla').classList.toggle('hide',ll)}
 else if(t.id==='paro'){$('#blk-paro').classList.toggle('hide',t.value!=='si')}
 else if(t.dataset.f){const k=t.dataset.f,v=t.value;if(k==='dias')S.f.dias=parseInt(v,10);else if(k==='linea')S.f.linea=v;else if(k==='tipo')S.f.tipo=v;else if(k==='dim')S.dim=v;else if(k==='met')S.met=v;else if(k==='maq')S.maq=v;else if(k==='rf.estado')S.rf.estado=v;else if(k==='rf.tipo')S.rf.tipo=v;render()}});
document.addEventListener('input',e=>{if(e.target.id==='q'){S.rf.q=e.target.value;$('#tbl').innerHTML=tablaRep(listaRep(),'Ningún reporte coincide con los filtros.')}});
render();
</script>
</body>
</html>
"""

# ==============================================================================
# 3. SERVIDOR WEB Y ENLACE PÚBLICO
# ==============================================================================
@app.route("/")
def index():
    return render_template_string(HTML_COMPLETO)

if __name__ == "__main__":
    puerto = 5000

    # --- PASO OBLIGATORIO PARA EL ENLACE PÚBLICO ---
    # 1. Entra gratis a: https://dashboard.ngrok.com/signup
    # 2. Copia tu "Authtoken" y pégalo debajo reemplazando TU_TOKEN_AQUI:
    # ngrok.set_auth_token("3NCAuw20ZpIjZWN8aoR16MXNdzR_39AR9cvs3wopMu7yUXuUu")

    try:
        # Crea la URL pública para compartir con cualquier persona
        tunel = ngrok.connect(puerto)
        print("\n" + "="*65)
        print("SISTEMA ACTIVO - COMPARTE ESTE ENLACE CON CUALQUIER PERSONA:")
        print(f"Enlace Público: {tunel.public_url}")
        print(f"Enlace Local:   http://127.0.0.1:{puerto}")
        print("="*65 + "\n")
    except Exception as e:
        print("\n[!] Error al generar el enlace público. Verifica tu token de ngrok.")
        print(f"Detalle: {e}\n")

    app.run(port=puerto)