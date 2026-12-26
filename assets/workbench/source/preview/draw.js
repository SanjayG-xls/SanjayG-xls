const all=s=>Array.from(document.querySelectorAll(s)), one=s=>document.querySelector(s)
const sg='<svg class="logo" viewBox="0 0 80 40" fill="none" stroke="#ffb25e" stroke-width="3.4" stroke-linecap="square" stroke-linejoin="bevel"><path d="M33 5H12L5 12v4l5 5h18l5 4v4l-6 6H6M73 5H51l-8 8v15l7 7h23V21H60"/><g fill="#061224" stroke-width="3"><circle cx="33" cy="5" r="3.4"/><circle cx="5" cy="35" r="3.4"/><circle cx="73" cy="5" r="3.4"/><circle cx="59" cy="21" r="3.4"/></g></svg>'
all('.sg').forEach(el=>el.innerHTML=sg)
all('.sprite').forEach(el=>{const n=Number(el.dataset.i),z=el.dataset.s+'px';Object.assign(el.style,{width:z,height:z,backgroundPosition:([0,51,100][n%3])+'% '+[0,48,95][Math.floor(n/3)]+'%'})})
all('.board').forEach(el=>el.insertAdjacentHTML('afterbegin','<div class="ticks"></div><div class="corners"><b>+</b><b>+</b><b>+</b><b>+</b></div>'))
const icons={
board:'<rect x="3" y="4" width="26" height="24" rx="2"/><rect x="9" y="11" width="9" height="9" rx="1"/><path d="M12 11V7m3 4V7M12 24v-4m3 4v-4m-9-6h3m-3 3h3m9-3h3m-3 3h3m3-8h1m-1 5h1m-1 5h1m-1 5h1"/>',
code:'<path d="M10 9L3 16l7 7M22 9l7 7-7 7M19 5l-6 22"/>',
tool:'<path d="M7 3l6 6-4 4-6-6c-2 7 3 12 9 10l10 10c4 4 9-1 5-5L17 12C19 6 14 1 7 3zM19 9l6-6 4 4-7 7M9 19l-6 6 4 4 6-6"/>',
wave:'<path d="M1 16h6l4-11 7 22 5-17 3 6h5"/>',
case:'<rect x="3" y="9" width="26" height="18" rx="2"/><path d="M11 9V5h10v4M3 15l11 3m4 0 11-3M14 16h4v4h-4z"/>',
matrix:'<g stroke="none" fill="currentColor">'+Array.from({length:16},(_,i)=>'<rect width="4" height="4" x="'+(3+i%4*7.4)+'" y="'+(3+Math.floor(i/4)*7.4)+'" rx="1" opacity="'+(i%4==1||i%5==0?.5:1)+'"/>').join('')+'</g>',
mail:'<rect x="2" y="6" width="28" height="20" rx="3"/><path d="M3 8l13 10L29 8"/>',
linkedin:'<rect x="3" y="3" width="26" height="26" rx="3"/><path d="M10 14v9m5-9v9m0-5c0-5 8-6 8 0v5M10 9v.3" stroke-width="3"/>',
github:'<path d="M10 28C-4 24-1 3 16 3s20 21 6 25v-4c0-2-1-3-2-3 6-1 8-6 5-10l0-4-5 2q-4-1-8 0L7 7v4c-3 4-1 9 5 10-1 1-2 2-2 4z"/>',
idea:'<path d="M12 22C12 18 6 17 6 11a10 10 0 0120 0c0 6-6 7-6 11zM12 26h8m-6 4h4M16 22v-8l-3-3m3 3 3-3"/>',
sch:'<path d="M3 6h9l1-3 3 6 3-6 2 3h8v20H18m-4 0H3V16M14 22v8m4-8v8M3 12V6"/><circle cx="3" cy="14" r="2"/>',
layout:'<rect x="3" y="3" width="26" height="26" rx="1"/><path d="M3 11h7l6 6v12M29 20h-6l-6-6V3M9 24v-5m14-7V8"/><circle cx="9" cy="17" r="2"/><circle cx="23" cy="14" r="2"/>',
iron:'<path d="M9 19L24 4q4-3 6 3L15 24M8 17l9 9m-7-7-6 7 3 2 6-6M3 29l2-2M21 7l6 6"/>',
check:'<rect x="2" y="4" width="28" height="22" rx="2"/><path d="M6 15h4l3-7 5 14 3-7h5m-16 15h12"/>'
}
function ico(n,w=30,c='currentColor',st=2){return '<svg width="'+w+'" height="'+w+'" viewBox="0 0 32 32" fill="none" stroke="'+c+'" stroke-linejoin="round" stroke-linecap="round" stroke-width="'+st+'">'+icons[n]+'</svg>'}
all('h2').forEach((el,i)=>{el.insertAdjacentHTML('afterbegin','<span class="sym">'+ico(el.dataset.ico,30)+'</span>');el.insertAdjacentHTML('beforeend','<div class="line"></div>');const w=el.querySelector('.line').offsetWidth;el.querySelector('.line').innerHTML='<svg viewBox="0 0 '+w+' 24" fill="none" stroke="#945f3b" stroke-width="1.35"><path d="M6 13H'+(w-118)+'l11-10h65l11 10h21M'+(w-148)+' 19h32l10-10h59l10 10h13"/><circle cx="4" cy="13" r="2.8"/><circle cx="'+(w-6)+'" cy="13" r="3.4" fill="#f7b263" stroke="#ffb467"/><circle cx="'+(w-151)+'" cy="19" r="2.3"/><circle cx="'+(w-21)+'" cy="19" r="2"/></svg>'})
const steps=[['idea','Concept'],['sch','Schematic'],['layout','Layout'],['iron','Assembly'],['code','Firmware'],['check','Testing']]
one('.flow').innerHTML=steps.map(([i,t])=>'<div class="flowitem">'+ico(i,43,'#74e0be',1.65)+t+'</div>').join('<div class="w"><svg viewBox="0 0 80 22" stroke="#b47b47" stroke-width="1.5" fill="none"><circle cx="5" cy="7" r="3.2"/><path d="M8 7h24l9 9h31"/><circle cx="75" cy="16" r="3.2"/></svg></div>')
all('.footerlink').forEach(el=>el.insertAdjacentHTML('afterbegin',ico(el.dataset.ico,22)))
one('.tail').innerHTML='<svg viewBox="0 0 310 50" fill="none" stroke="#99633c" stroke-width="1.6"><path d="M5 26h62l14-14h68l13 13h126"/><path d="M20 33h52l14-14h59l13 13h65"/><circle cx="4" cy="26" r="3"/><circle cx="18" cy="33" r="2.5"/><circle cx="226" cy="32" r="2.5"/><circle cx="295" cy="25" r="13" fill="#cc6d2522" stroke="none"/><circle cx="295" cy="25" r="6" fill="#ffae50"/><circle cx="293" cy="23" r="2" fill="#fff2b8" stroke="none"/></svg>'
let colors=['#20323b','#1e725f','#37ae81','#67e8ad','#ffbd64']
function dot(v){return '<i class="lamp" style="background:'+colors[v]+';box-shadow:'+(v>1?'0 0 6px '+colors[v]+'75':'none')+'"></i>'}
one('.legend').innerHTML+=' '+colors.map((_,k)=>dot(k)).join('')+' More'
const mon=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
const dates=[2,6,10,15,19,24,28,32,37,41,45,50]
one('#lights').innerHTML=Array.from({length:53},(_,i)=>'<div class="month">'+(mon[dates.indexOf(i)]||'')+'</div>').join('')+activity.flat().map(dot).join('')
