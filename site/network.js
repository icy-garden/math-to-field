const net=(()=>{
const g=data.graph, N=new Map(g.nodes.map(n=>[n.id,n]));
const ax=g.nodes.filter(n=>n.kind==='公理').map(n=>n.id);
const colors={
 公理:['#ffedbd','#825108','#dd9228'],概念:['#e4eafb','#334f8b','#748bca'],
 结论:['#ebe5fa','#62408e','#9872c2'],工具:['#d5f1e7','#005a46','#008363'],
 现实:['#e4efee','#183f42','#396c70'],构想:['#fbe5d9','#9a4125','#ef784b']
};
const palette={'定义':'#8094ba','依赖':'#8094ba','推导':'#506abc','应用研究':'#23947d','实际采用':'#105346','构想':'#a657ac','条件不符':'#d15c37'};
const lens=[
 ['信号与观测','sig_enso','f_vector_space f_inner_product f_orthogonal f_projection sig_fourier sig_wavelet prime sig_audio sig_buoy sig_alma sig_enso sig_tsunami sig_mars sig_wsq'],
 ['公理与推导','f_weighted_inner',g.nodes.filter(n=>n.id.startsWith('f_')).map(n=>n.id).join(' ')],
 ['概率与计数','case-客流统计','f_probability f_empty_prob f_finite_add f_complement f_random_variable f_expectation w_variance w_poisson w_binomial w_normal w_pgf w_quantile case-水果分选 case-客流统计 case-航空服务'],
 ['图与决策','w_walk','f_extensionality f_pairing f_singleton f_ordered_pair f_relation f_graph f_probability matrix spectral w_graph w_dp w_walk w_diffusion w_greedy w_local preference match case-物流选址 case-地质勘探 case-线上零售 case-铁路运营 case-生产排程 use_match'],
 ['几何与构想','fair','convex f_euclidean_distance fair cake hat mobius torus use_archive use_fair use_mobius use_stage use_cake use_camera use_torus use_hat sig_wavelet case-水果分选'],
 ['全网','sig_fourier','']
];
const noteKey='math-to-field-claims-v1';
let notes=[],persistent=true;
const isMath=id=>N.has(id)&&!['现实','构想'].includes(N.get(id).kind);
const custom=m=>m&&typeof m.to==='string'&&/^local-[a-z0-9-]+$/i.test(m.to)&&typeof m.scenario==='string'&&m.scenario.trim()&&m.scenario.length<=16;
const validNote=m=>m&&typeof m.text==='string'&&m.text.trim()&&Array.isArray(m.from)&&m.from.length&&m.from.every(isMath)&&((N.has(m.to)&&!isMath(m.to))||custom(m));
try{const entries=JSON.parse(localStorage.getItem(noteKey)||'[]');if(Array.isArray(entries))notes=entries.filter(validNote)}catch{persistent=false}
let edges=[],active=[],displayed=[],shown=[],selection,mode='lens',li=0,focusId='',direction='',picked=null,reason='',historyStack=[];
const members=e=>e.from.concat(e.to);
const title=id=>esc(N.get(id).name);
const tag=id=>{const k=N.get(id).kind,[bg,fg]=colors[k];return `<span class="nw-pip" style="--bg:${bg};--fg:${fg}">${k}</span>`};
const relation=e=>`<span class="nw-pill" style="--bg:${palette[e.kind]}15;--fg:${['定义','依赖'].includes(e.kind)?'#475b8b':e.kind==='应用研究'?'#006651':palette[e.kind]}">${e.local?'本机': ''}${e.kind}</span>`;
const chip=(id,attr='data-focus')=>`<button ${attr}="${esc(id)}">${title(id)}</button>`;
const joinNames=xs=>xs.map(title).join(' ＋ ');
const groupName=e=>joinNames(e.from)+'　→　'+title(e.to);
const endpoints=(nodes,es)=>[...new Set([...nodes,...es.flatMap(members)])];
const touches=(e,id)=>e.to===id||e.from.includes(id);
const real=e=>['应用研究','实际采用'].includes(e.kind);
const filter=$('nw-filter'),surface=$('nw-surface'),canvas=$('nw-svg'),panel=$('nw-panel');
let compact=false;
const smallSignal='f_orthogonal f_projection sig_fourier sig_wavelet sig_enso sig_tsunami sig_buoy sig_mars'.split(' ');
const portrait=()=>compact&&mode==='lens'&&li===0&&filter.value==='all';
function refresh(){
 for(const [id,item] of N)if(item.local)N.delete(id);
 for(const m of notes)if(custom(m))N.set(m.to,{id:m.to,name:m.scenario,kind:'构想',local:true,text:'本机添加的场景，仅用于探索。请核对实际需求与数学前提。',source:''});
 historyStack=historyStack.filter(id=>N.has(id));
 if((mode==='focus'&&!N.has(focusId))||(mode==='path'&&(!N.has(start)||!N.has(finish)))){mode='lens';li=0;selection=lens[0][1]}
 edges=[...g.edges,...notes.map((e,i)=>({from:e.from,to:e.to,text:e.text,source:'',kind:'构想',local:true,note:i}))];
 $('nw-count').textContent=`${ax.length} 个公理起点 · ${N.size} 节点 · ${edges.length} 关系 · ${edges.filter(e=>e.from.length>1).length} 条含多个输入`;
 $('nw-private').textContent='本机构想 '+notes.length;
 active=edges.filter(e=>({all:true,fact:!['构想','条件不符'].includes(e.kind),proof:e.kind==='推导',observed:real(e),idea:['构想','条件不符'].includes(e.kind)})[filter.value]);
}
function controls(){
 $('nw-lenses').innerHTML=lens.map(([label],i)=>`<button data-lens="${i}" aria-pressed="${mode==='lens'&&i===li}">${label}</button>`).join('');
 $('nw-lenses').querySelectorAll('button').forEach(b=>b.onclick=()=>choose(+b.dataset.lens));
 const discovery=document.createElement('button');
 discovery.id='nw-cross';discovery.textContent='跨行业发现';discovery.setAttribute('aria-pressed',String(mode==='cross'));
 discovery.onclick=crossCases;$('nw-lenses').append(discovery);
}
let cross=null;
function crossCases(){
 const usage=id=>new Set(g.edges.filter(e=>real(e)&&e.to===id).flatMap(e=>e.from).filter(x=>N.get(x).kind==='工具'));
 const pairs=[];let same=0,both=0;
 data.world.forEach((a,i)=>data.world.slice(i+1).forEach(b=>{
  const right=usage(b.id),common=[...usage(a.id)].filter(x=>right.has(x));
  if(a.task===b.task){same++;if(common.length)both++}
  if(common.length)pairs.push({a,b,common})
 }));
 pairs.sort((a,b)=>b.common.length-a.common.length);
 const m=data.world.length;
 openBox('行业不同，方法在哪里相遇？',
  '<p>'+m+' 份历史案例共有 '+m*(m-1)/2+' 种配对。按报告直接使用的工具比较，有 '+pairs.length+' 对共用工具。按任务标签比较，有 '+same+' 对同类。两项都符合的有 '+both+' 对。</p>'+
  '<p class="subtle">只计样本中直接登记的工具。共用方法不保证可以照搬。点一组查看双方的具体用法和限制。</p>'+
  pairs.map(({a,b,common},i)=>`<button class="nw-link" data-pair="${i}"><span class="nw-label">${esc(a.task)} × ${esc(b.task)}</span><strong>${title(a.id)} 与 ${title(b.id)}</strong><small>共用　${common.map(title).join('、')}</small></button>`).join(''));
 $('inside').querySelectorAll('[data-pair]').forEach(b=>b.onclick=()=>{
  cross=pairs[+b.dataset.pair];closeBox();mode='cross';selection=cross.common.at(-1);picked=null;filter.value='all';paint()
 })
}
function activate(){
 $('catalog').hidden=true;$('network').hidden=false;
 document.querySelectorAll('nav button').forEach(b=>{const on=b.dataset.tab==='net';b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
 if(location.hash!=='#net')history.replaceState(null,'','#net');
 window.scrollTo(0,0);
}
function show(){activate();if(!selection)choose(0);else paint()}
function choose(i){li=i;mode='lens';reason='';focusId='';filter.value='all';selection=lens[i][1];picked=null;historyStack=[];paint()}
function walk(id,reverse,pool){
 const used=new Set([id]),queue=[id],found=new Set();
 for(const key of queue)for(const e of pool){
  if(reverse?e.to!==key:!e.from.includes(key))continue;
  found.add(e);
  for(const next of reverse?e.from:[e.to])if(!used.has(next)){used.add(next);queue.push(next)}
 }
 return {used,found}
}
function focus(id,dir='near',reset=true){
 if(!N.has(id))return;
 if($('network').hidden)activate();
 if(mode==='focus'&&focusId&&focusId!==id)historyStack.push(focusId);
 if(reset)filter.value='all';
 mode='focus';direction=dir;focusId=id;selection=id;picked=null;paint()
}
function paint(){
 compact=surface.clientWidth<585;refresh();controls();
 if(mode==='lens'){
  const ids=portrait()?smallSignal:lens[li][2]?lens[li][2].split(' '):[...N.keys()];
  displayed=active.filter(e=>members(e).every(id=>ids.includes(id)));
  shown=endpoints(li===5&&filter.value==='all'?ids:[],displayed);
  reason=li===5?'总览按数学关系分层。放大查看局部，或搜索任一节点。':li===1?'五个起点来自不同的公理体系。定义会引入结构，只有标为“推导”的线附有短论证。':'';
 }else if(mode==='focus'){
  const trail=active.filter(e=>e.kind!=='条件不符');
  displayed=direction==='near'?active.filter(e=>touches(e,focusId)):[...walk(focusId,direction==='up',trail).found];
  shown=endpoints([focusId],displayed);
  reason=({near:'直接相连',up:'向上追溯',down:'向下展开'})[direction]+' · '+N.get(focusId).name+(displayed.length?'　多输入关系会保留其他参与者。':'　这个方向暂时没有符合筛选条件的连接。');
 }else if(mode==='cross'){
  const {a,b,common}=cross;
  displayed=active.filter(e=>real(e)&&[a.id,b.id].includes(e.to)&&e.from.some(id=>common.includes(id)));
  shown=endpoints([],displayed);
  reason=a.sector+' 与 '+b.sector+'　·　共同用到 '+common.map(x=>N.get(x).name).join('、')+'。其他节点是各报告中一起出现的工具。'
 }else if(mode==='path')computePath();
 if(!shown.includes(selection))selection=shown[0];
 if(picked&&!displayed.includes(picked))picked=null;
 const msg=$('nw-message');msg.hidden=!reason;
 msg.innerHTML=esc(reason)+(mode!=='lens'?'　<button class="textbtn" id="nw-back">返回主题</button>':'');
 if($('nw-back'))$('nw-back').onclick=()=>choose(li);
 $('nw-blank').hidden=shown.length>0;
 $('nw-stats').textContent=`当前视图　${shown.length} 节点 · ${displayed.length} 关系`;
 drawGraph();explainSelection()
}
function chooseNode(id){
 if(!shown.includes(id))return focus(id);
 selection=id;picked=null;drawStyle();explainSelection()
}
function chooseEdge(e){
 if(!displayed.includes(e))focus(e.to);
 if(!displayed.includes(e))return;
 selection=e.to;picked=e;drawStyle();explainSelection()
}
function drawStyle(hover){
 for(const el of canvas.querySelectorAll('.nw-node')){
  const id=el.dataset.id,hot=picked?members(picked).includes(id):selection===id,c=colors[N.get(id).kind];
  el.classList.toggle('focus',hot);
  el.classList.toggle('fade',hover?!(id===hover||displayed.some(e=>touches(e,id)&&touches(e,hover))):!!picked&&!hot);
  const face=el.querySelector('.face');
  face.setAttribute('fill',hot?c[1]:'#ffffff');face.setAttribute('stroke',hot?c[1]:c[2]);
  el.querySelectorAll('text').forEach(t=>t.setAttribute('fill',hot?'#fff':'#18342d'));
 }
 for(const el of canvas.querySelectorAll('.nw-edge')){
  const e=displayed[+el.dataset.edge],hot=picked===e||(!picked&&touches(e,selection));
  el.classList.toggle('fade',hover?!touches(e,hover):!!picked&&!hot);
  el.querySelectorAll('.ink').forEach(path=>{path.setAttribute('stroke-width',(hot?3.2:1.9)+(e.kind==='实际采用'?.7:0));path.setAttribute('opacity',hot?1:.74)});
 }
}
function explainSelection(){
 if(!selection){panel.innerHTML='<h2>换个范围看看</h2><p>筛选只作用于当前视图。选“全网”可从完整样本重新探索。</p>';return}
 const n=N.get(selection);
 const near=active.filter(e=>touches(e,n.id)),related=near.filter(e=>displayed.includes(e));
 const others=near.filter(e=>!displayed.includes(e));
 const jump='<div class="nw-chiprow">'+['near','up','down'].map((v,i)=>`<button data-direction="${v}">${['看邻居','追溯来源','展开去向'][i]}</button>`).join('')+(historyStack.length?'<button id="nw-prev">回到上一个</button>':'')+'</div>';
 const controls=es=>es.map(e=>`<button class="nw-link" data-claim="${edges.indexOf(e)}">${relation(e)}<strong>${groupName(e)}</strong><small>${esc(e.text)}</small></button>`).join('');
 if(picked){
  const e=picked;
  panel.innerHTML=`<div class="row">${relation(e)}<button id="nw-return" class="textbtn">看目标节点</button></div>
  <h3>${e.from.length>1?'这条记录同时涉及':'从这里出发'}</h3><div class="nw-chiprow">${e.from.map(x=>chip(x)).join('')}</div>
  <h3>连到</h3><div class="nw-chiprow">${chip(e.to)}</div>
  <h3>为什么相连</h3><p>${esc(e.text)}</p>
  <div class="links">${e.source?src(e.source,'核对关系出处'):e.local?'本机未核实构想':'编辑推想，未作实证'}</div>
  ${e.from.length>1?'<p class="nw-label">菱形将多个输入合为一条记录。各项在这条记录中一起出现，其他路线仍可能使用不同组合。</p>':''}
  <div class="nw-chiprow"><button id="nw-draft">写下补充或纠错</button></div>`;
  $('nw-return').onclick=()=>chooseNode(selection);
  $('nw-draft').onclick=()=>compose({name:groupName(e).replaceAll('&amp;','&'),source:e.source},1)
 }else{
  panel.innerHTML=`<div class="row">${tag(n.id)}<span class="nw-label">${near.filter(e=>e.to===n.id).length} 条来路 · ${near.filter(e=>e.from.includes(n.id)).length} 条去向</span></div>
  <h2>${esc(n.name)}</h2><p>${esc(n.text)}</p>
  <div class="links" style="margin:10px 0">${n.source?src(n.source,'查看原始材料'):'<span class="nw-label">构想，尚待验证</span>'}${n.ref?'<button class="textbtn" id="nw-entry">查看原条目</button>':''}</div>
  ${jump}
  ${n.limit?'<details><summary>适用边界</summary><p>'+esc(n.limit)+'</p></details>':''}
  ${related.length?'<h3>当前图中的联系</h3>'+controls(related):''}
  ${others.length?'<h3>视图外的联系 · '+others.length+'</h3>'+controls(others):''}`;
  if(n.ref)$('nw-entry').onclick=()=>{const math=data.math.find(m=>m.id===n.ref);detail(math||data.world.find(w=>w.id===n.ref),math?'math':'world')};
  panel.querySelectorAll('[data-direction]').forEach(b=>b.onclick=()=>focus(selection,b.dataset.direction,false));
  panel.querySelectorAll('[data-claim]').forEach(b=>b.onclick=()=>chooseEdge(edges[+b.dataset.claim]));
  if($('nw-prev'))$('nw-prev').onclick=()=>{focusId='';focus(historyStack.pop())};
 }
 panel.querySelectorAll('[data-focus]').forEach(b=>b.onclick=()=>chooseNode(b.dataset.focus));panel.scrollTop=0
}

let bounds={x:0,y:0,w:100,h:100},view={...bounds},positions=new Map(),scale=1;
const rw=154,rh=45;
function arrange(){
 const coords=new Map();
 if(portrait()){
  smallSignal.forEach((id,i)=>coords.set(id,{x:87+i%2*200,y:33+Math.floor(i/2)*103}));
  return coords
 }
 if(mode==='lens'&&li===0&&filter.value==='all'){
  const place=(id,x,y)=>coords.set(id,{x,y});
  place('f_vector_space',90,114);place('f_inner_product',90,286);
  place('f_orthogonal',303,158);place('f_projection',303,390);
  place('sig_fourier',535,171);place('sig_wavelet',535,404);
  ['prime','sig_audio','sig_buoy','sig_alma','sig_enso','sig_tsunami','sig_mars','sig_wsq'].forEach((id,i)=>place(id,804,52+63*i));
  return coords
 }
 const order=new Map(shown.map(id=>[id,0]));
 const incoming=id=>displayed.filter(e=>e.to===id).flatMap(e=>e.from);
 const outgoing=id=>displayed.filter(e=>e.from.includes(id)).map(e=>e.to);
 const items=shown.map(id=>({id,ins:incoming(id),outs:outgoing(id)}));
 for(let i=0;i<shown.length;i++){
  let changed=false;
  for(const {id,ins} of items){
   const d=Math.max(0,...ins.map(x=>order.get(x)+1));
   if(d>order.get(id)){order.set(id,d);changed=true}
  }
  if(!changed)break;
 }
 const high=Math.max(0,...order.values());
 // Minimize long stubs from shallow sources while preserving direction.
 for(const {id,ins,outs} of items)if(!ins.length&&outs.length&&N.get(id).kind!=='公理')order.set(id,Math.max(0,Math.min(...outs.map(x=>order.get(x)))-1));
 const cols=Array.from({length:high+1},()=>[]);
 for(const row of items)cols[order.get(row.id)].push(row);
 const y=new Map();
 function sortCols(reverse){
  const seq=reverse?[...cols].reverse():cols;
  for(const c of seq){
   const mean=row=>{const terms=(reverse?row.outs:row.ins).map(v=>y.get(v)).filter(v=>v!=null);return terms.length?terms.reduce((a,b)=>a+b)/terms.length:y.get(row.id)??.5};
   c.sort((a,b)=>mean(a)-mean(b));c.forEach(({id},i)=>y.set(id,(i+.5)/c.length))
  }
 }
 for(let k=0;k<5;k++){sortCols(false);sortCols(true)}
 const maximum=Math.max(...cols.map(c=>c.length));
 const height=Math.max(150,(maximum-1)*(shown.length>45?76:92));
 cols.forEach((c,i)=>c.forEach(({id},j)=>coords.set(id,{x:90+i*238,y:55+height/2+(j-(c.length-1)/2)*Math.min(142,height/Math.max(c.length-1,1))})));
 return coords
}
const round=n=>Math.round(n*10)/10;
function drawGraph(){
 positions=arrange();
 if(!positions.size){canvas.innerHTML='';return}
 const xs=[...positions.values()].map(p=>p.x),ys=[...positions.values()].map(p=>p.y);
 const minx=Math.min(...xs),miny=Math.min(...ys),maxx=Math.max(...xs),maxy=Math.max(...ys);
 bounds={x:minx-97,y:miny-44,w:maxx-minx+194,h:maxy-miny+88};
 const reserved=new Map();
 // Cross an intermediate column only through a gap. Incoming paths to
 // unrelated nodes should never look as if they pass through that node.
 function routed(aX,aY,bX,bY,i){
  let x=aX,y=aY,d='M'+x+' '+y;
  const bend=(u,v)=>{
   const delta=(u-x)*.5;
   d+=' C'+(x+delta)+' '+y+' '+(u-delta)+' '+v+' '+u+' '+v;
   x=u;y=v
  };
  for(const cx of [...new Set(xs)].sort((a,b)=>a-b)){
   if(cx<=aX||cx>=bX)continue;
   const wanted=aY+(bY-aY)*(cx-aX)/(bX-aX);
   const occupied=[...positions.values()].filter(p=>p.x===cx).map(p=>p.y);
   if(!reserved.has(cx))reserved.set(cx,[]);
   const lanes=reserved.get(cx);
   const candidates=Array.from({length:Math.ceil((maxy-miny+76)/5)},(_,k)=>miny-36+k*5)
    .filter(z=>occupied.every(h=>Math.abs(h-z)>=30));
   const score=z=>Math.abs(wanted-z)+lanes.filter(k=>Math.abs(k-z)<4).length*24;
   const level=candidates.sort((a,b)=>score(a)-score(b))[0]??miny-34;
   lanes.push(level);bend(cx-80,level);x=cx+80;d+=' H'+x;
  }
  bend(bX,bY);return d
 }
 function edgeDrawing(e,index){
  const end=positions.get(e.to),c=palette[e.kind],multi=e.from.length>1;
  const mark=e.kind==='构想'?'8 6':e.kind==='条件不符'?'3 6':'none';
  const alternatives=displayed.filter(q=>q.to===e.to);
  const dy=(alternatives.indexOf(e)-(alternatives.length-1)/2)*Math.min(13,32/alternatives.length);
  let x=end.x-rw/2,y=end.y+dy;
  const pen=(d,arrow=false)=>`<path d="${d}" fill="none" stroke="transparent" stroke-width="14"/><path class="ink" d="${d}" fill="none" stroke="${c}" stroke-dasharray="${mark}" stroke-linecap="round" ${arrow?'marker-end="url(#nwArr'+Object.keys(palette).indexOf(e.kind)+')"':''}/>`;
  let body='';
  if(portrait()){
   const tx=end.x+dy*2,ty=end.y-rh/2-(multi?23:2);
   if(multi)body+=pen('M'+tx+' '+ty+' v21',true);
   for(const input of e.from){
    const a=positions.get(input),ay=a.y+rh/2,ax=a.x+Math.sign(tx-a.x)*16;
    if(end.y-a.y>120){
     const side=a.x+(a.x<180?-56:56);
     body+=pen('M'+side+' '+ay+' C'+side+' '+(ay+28)+' '+(a.x<180?-3:377)+' '+(ay+8)+' '+(a.x<180?-3:377)+' '+(ay+65)+' S'+(a.x<180?-3:377)+' '+(ty-5)+' '+(a.x<180?6:368)+' '+(ty+25)+' L'+(a.x<180?9:365)+' '+(ty+25),true);
    }else body+=pen('M'+ax+' '+ay+' C'+ax+' '+(ay+25)+' '+tx+' '+(ty-23)+' '+tx+' '+ty,!multi);
   }
   if(multi)body+='<path d="M'+tx+' '+(ty-7)+'l7 7 -7 7 -7 -7Z" fill="'+c+'" stroke="white"/>';
  }else{
  if(multi){
   const dx=Math.min(40,23+alternatives.indexOf(e)*10);
   body+=pen(`M${x-dx} ${y} H${x-3}`,true);x-=dx;
  }
  for(const input of e.from){
   const a=positions.get(input);
   if(a.x===end.x){
    const sy=Math.sign(end.y-a.y);
    if(multi){
     const start=a.x-rw/2;
     body+=pen(`M${start} ${a.y} C${start-52} ${a.y} ${x-53} ${y} ${x} ${y}`)
    }else body+=pen(`M${a.x} ${a.y+sy*rh/2} V${end.y-sy*(rh/2+3)}`,true);
    continue
   }
   const outgoing=displayed.filter(q=>q.from.includes(input)).sort((a,b)=>positions.get(a.to).y-positions.get(b.to).y);
   const aX=a.x+rw/2,aY=a.y+(outgoing.indexOf(e)-(outgoing.length-1)/2)*Math.min(8,26/outgoing.length);
   const bX=x-(multi?0:3);
   body+=pen(routed(aX,aY,bX,y,index),!multi)
  }
  if(multi)body+=`<path d="M${x} ${y-6.5}l6.5 6.5 -6.5 6.5 -6.5 -6.5 Z" fill="${c}" stroke="white" stroke-width="1.4"/>`;
  }
  return `<g class="nw-edge" data-edge="${index}" role="button" tabindex="0" aria-label="${e.kind} ${groupName(e)}"><title>${e.kind} · ${groupName(e)}&#10;${esc(e.text)}</title>${body}</g>`
 }
 const defs='<defs>'+Object.values(palette).map((c,i)=>`<marker id="nwArr${i}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L7 3.5L0 7Z" fill="${c}"/></marker>`).join('')+'</defs>';
 function nodeDrawing(id){
  const n=N.get(id),p=positions.get(id),c=colors[n.kind];
  const length=[...n.name].length;
  const lines=length>8?[n.name.slice(0,Math.ceil(length/2)),n.name.slice(Math.ceil(length/2))]:[n.name];
  let glyph={公理:'M0 -7L7 6H-7Z',概念:'M0 -7L7 0L0 7L-7 0Z',工具:'M-7 0L-3.5 -6H3.5L7 0L3.5 6H-3.5Z',结论:'M-6 -6H6V6H-6Z',现实:'M-7 0a7 7 0 1 0 14 0a7 7 0 1 0 -14 0',构想:'M0 -9 Q1 -1 8 0Q1 1 0 9Q-1 1 -8 0Q-1 -1 0 -9'}[n.kind];
  const font=lines.length===1?Math.min(16.5,118/length):Math.min(14.8,118/lines[0].length);
  const labels=lines.map((s,i)=>`<text x="9" y="${(i-(lines.length-1)/2)*17.5+font*.35}" text-anchor="middle" font-weight="650" font-size="${font}">${esc(s)}</text>`).join('');
  return `<g data-id="${esc(id)}" tabindex="0" role="button" aria-label="${n.kind} ${esc(n.name)}" class="nw-node" transform="translate(${p.x} ${p.y})"><title>${n.kind} · ${esc(n.name)}</title>
  <rect class="face" x="-77" y="-22.5" width="154" height="45" rx="${n.kind==='现实'?22:10}" stroke-width="1.45" ${n.kind==='构想'?'stroke-dasharray="6 3"':''}/>
  <path transform="translate(-61 0)" d="${glyph}" fill="${c[2]}" stroke="white" stroke-width=".8"/>${labels}</g>`
 }
 canvas.innerHTML=defs+displayed.map(edgeDrawing).join('')+[...positions.keys()].map(nodeDrawing).join('');
 drawStyle();fit()
}
function setView(){canvas.setAttribute('viewBox',[view.x,view.y,view.w,view.h].map(round).join(' '))}
function fit(){
 const w=surface.clientWidth||900,h=surface.clientHeight||520;
 scale=Math.min((w-10)/bounds.w,(h-68)/bounds.h,1.26);
 view={x:bounds.x+bounds.w/2-w/scale/2,y:bounds.y+bounds.h/2-h/scale/2,w:w/scale,h:h/scale};setView()
}
function zoom(amount,x=.5,y=.5){
 const factor=scale/Math.max(.055,Math.min(3.6,scale*amount));
 view.x+=x*view.w*(1-factor);view.y+=y*view.h*(1-factor);view.w*=factor;view.h*=factor;scale/=factor;setView()
}
function coordinate(e){
 const r=surface.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]
}
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(Math.max(-.45,Math.min(.45,-e.deltaY*.0018))),...coordinate(e))},{passive:false});
$('nw-in').onclick=()=>zoom(1.4);$('nw-out').onclick=()=>zoom(1/1.4);$('nw-fit').onclick=fit;
new ResizeObserver(()=>{if(!$('network').hidden){if(compact!==(surface.clientWidth<585))paint();else if(positions.size)fit()}}).observe(surface);
const fingers=new Map();let drag=false,press=null;
const pinch=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a.x-b.x,a.y-b.y)};
canvas.onpointerdown=e=>{
 if(e.button!==0)return;
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(fingers.size===1){press={el:e.target.closest('.nw-node,.nw-edge'),x:e.clientX,y:e.clientY};drag=false}else drag=true;
 canvas.setPointerCapture(e.pointerId)
};
canvas.onpointermove=e=>{
 const last=fingers.get(e.pointerId);
 if(!last){const el=e.target.closest('.nw-node');if(el)drawStyle(el.dataset.id);else drawStyle();return}
 const gap=fingers.size===2?pinch():0;
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(gap>1&&fingers.size===2){const [a,b]=[...fingers.values()];zoom(pinch()/gap,...coordinate({clientX:(a.x+b.x)/2,clientY:(a.y+b.y)/2}));return}
 if(press&&Math.hypot(e.clientX-press.x,e.clientY-press.y)>4)drag=true;
 if(drag){view.x-=(e.clientX-last.x)/scale;view.y-=(e.clientY-last.y)/scale;setView()}
};
function selectElement(el){
 if(!el)return;
 if(el.dataset.id)chooseNode(el.dataset.id);else chooseEdge(displayed[+el.dataset.edge]);
 if(window.innerWidth<981)panel.scrollIntoView({block:'nearest'})
}
canvas.onpointerup=e=>{
 fingers.delete(e.pointerId);if(!fingers.size&&!drag&&press)selectElement(press.el);
 if(!fingers.size)press=null
};
canvas.onpointercancel=e=>{fingers.delete(e.pointerId);drag=true;press=null};
canvas.onpointerleave=()=>drawStyle();
canvas.onkeydown=e=>{if([' ','Enter'].includes(e.key)){e.preventDefault();selectElement(e.target.closest('.nw-edge,.nw-node'))}};

const search=$('nw-search'),matches=$('nw-results');
function searchNodes(){
 const words=search.value.trim().toLowerCase().split(/\s+/);
 const rows=[...N.values()].map(n=>({n,score:words.reduce((v,w)=>v+(n.name.toLowerCase().includes(w)?2:0),0)})).filter(({n})=>words.every(w=>([n.name,n.text,n.kind,...(n.tags||[])].join(' ')).toLowerCase().includes(w))).sort((a,b)=>b.score-a.score);
 matches.innerHTML=rows.map(({n})=>`<button data-pick="${esc(n.id)}">${tag(n.id)} ${title(n.id)}</button>`).join('')||'<p style="padding:10px">当前样本里没有找到。</p>';
 matches.hidden=false;
 matches.querySelectorAll('button').forEach(b=>b.onclick=()=>{focus(b.dataset.pick);search.value='';matches.hidden=true})
}
search.oninput=searchNodes;search.onfocus=searchNodes;
search.onkeydown=e=>{if(e.isComposing)return;if(e.key==='Escape')matches.hidden=true;if(e.key==='Enter')matches.querySelector('button')?.click();if(e.key==='ArrowDown'){e.preventDefault();matches.querySelector('button')?.focus()}};
document.addEventListener('click',e=>{if(!e.target.closest('.nw-search'))matches.hidden=true});
matches.addEventListener('focusout',e=>{if(!e.relatedTarget?.closest('.nw-search'))matches.hidden=true});
$('nw-reset').onclick=()=>{filter.value='all';paint()};
filter.onchange=()=>{picked=null;paint()};
function options(nodes,initial){
 return Object.keys(colors).map(k=>{
  const items=nodes.filter(n=>n.kind===k);
  return items.length?`<optgroup label="${k}">${items.map(n=>`<option value="${esc(n.id)}" ${initial===n.id?'selected':''}>${title(n.id)}</option>`).join('')}</optgroup>`:''
 }).join('')
}
let start='f_vector_space',finish='sig_mars';
function showRoutes(a,b){mode='path';start=a;finish=b;selection=b;picked=null;filter.value='all';paint()}
$('nw-trace').onclick=()=>{
 const a=mode==='path'?start:isMath(selection)?selection:'f_vector_space',b=mode==='path'?finish:isMath(selection)?'sig_mars':selection;
 openBox('找两点的联系',`<p>沿箭头找已收录的路线。如果两端没有直接的上下游关系，再找最近的共同来源。条件不符的线不参与寻路。</p>
 <label>第一点<select id="nw-a">${options([...N.values()],a)}</select></label>
 <label>第二点<select id="nw-b">${options([...N.values()],b)}</select></label>
 <button class="primary" id="nw-connect">查找联系</button>
 <h3>也可以从这些例子开始</h3><div class="nw-chiprow"><button data-demo="f_vector_space sig_mars">向量空间与火星照片</button>
 <button data-demo="sig_enso sig_tsunami">厄尔尼诺与海啸</button><button data-demo="case-线上零售 case-地质勘探">零售推荐与岩芯分析</button>
 <button data-demo="f_probability case-客流统计">概率公理与客流统计</button></div>`);
 $('nw-connect').onclick=()=>{const x=$('nw-a').value,y=$('nw-b').value;closeBox();showRoutes(x,y)};
 $('inside').querySelectorAll('[data-demo]').forEach(b=>b.onclick=()=>{closeBox();showRoutes(...b.dataset.demo.split(' '))})
};
function computePath(){
 const pool=active.filter(e=>e.kind!=='条件不符');
 const route=(a,b)=>{
  const forward=walk(a,false,pool),back=walk(b,true,pool);
  return [...forward.found].filter(e=>back.found.has(e))
 };
 const result=new Set();
 let label='',ids=[];
 if(start===finish)label='两次选中了同一个节点。';
 else{
  const f=route(start,finish),r=route(finish,start);
  if(f.length||r.length){
   (f.length?f:r).forEach(e=>result.add(e));
   label=(f.length?'顺向联系':'反向联系')+' · '+(f.length?[start,finish]:[finish,start]).map(id=>N.get(id).name).join(' → ');
  }else{
   const a=walk(start,true,pool).used,b=walk(finish,true,pool).used;
   const common=[...a].filter(x=>b.has(x));
   ids=common.filter(x=>!common.some(y=>x!==y&&walk(y,true,pool).used.has(x)));
   for(const c of ids)for(const dest of [start,finish])route(c,dest).forEach(e=>result.add(e));
   label=ids.length?'最近的共同上游 · '+ids.map(x=>N.get(x).name).join('、'):'当前样本和筛选下没有查到路线或共同上游。这不表示两者无关。';
  }
 }
 displayed=[...result];shown=endpoints([start,finish,...ids],displayed);
 reason=label+(displayed.length?'　图中保留各步的共同输入。沿线可读到哪些方法被用到，不能据此认定一端必然推出另一端。':'')
}
function persist(){
 try{localStorage.setItem(noteKey,JSON.stringify(notes));persistent=true}catch{persistent=false}
 refresh()
}
function writeNote(){
 const n=N.get(selection),isTarget=n&&!isMath(selection),dest=isTarget?selection:'';
 const choices=g.nodes.filter(x=>isMath(x.id)).sort((a,b)=>Number(b.id===selection)-Number(a.id===selection));
 openBox('把构想接到网上',`<p class="subtle">可同时选几项数学输入。本机新增的关系用虚线显示，不进入公开证据。</p>
 <form id="nw-form"><h3>用到了哪些数学？</h3>
 <input id="nw-filterfrom" type="search" placeholder="筛选数学节点" aria-label="筛选输入节点" style="width:100%">
 <div class="nw-many">${choices.map(x=>`<label><input type="checkbox" name="inputs" value="${esc(x.id)}" ${selection===x.id?'checked':''}>${title(x.id)}</label>`).join('')}</div>
 <div id="nw-summary" class="subtle"></div>
 <label>想用在哪个场景？<select name="dest"><option value="">自建一个新场景</option>${options([...N.values()].filter(x=>!isMath(x.id)),dest)}</select></label>
 <label id="nw-custom">新场景名称<input name="scenario" maxlength="16" placeholder="例如，多人舞台灯光同步"></label>
 <label>怎么用，哪一步可能不成立？<textarea name="note" rows="3" required maxlength="1500" placeholder="例如，分别用哪种方法处理哪个困难，如何与现有方法比较。"></textarea></label>
 <p id="nw-error" role="alert"></p><button class="primary">保存并在图上查看</button></form>`);
 const form=$('nw-form'),inputs=()=>new FormData(form).getAll('inputs');
 function selected(){const ids=inputs();$('nw-summary').innerHTML=ids.length?'已选　'+joinNames(ids):'至少选一项数学输入。';$('nw-custom').hidden=!!form.elements.dest.value}
 form.onchange=selected;selected();
 $('nw-filterfrom').oninput=e=>form.querySelectorAll('.nw-many label').forEach(l=>l.hidden=!l.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase()));
 form.onsubmit=e=>{
  e.preventDefault();const values=new FormData(form);
  const entry={from:inputs(),to:values.get('dest'),text:values.get('note').trim()};
  if(!entry.to){
   entry.scenario=values.get('scenario').trim();entry.to='local-'+crypto.randomUUID();
   if(!entry.scenario){$('nw-error').textContent='请写下新场景的名称。';return}
  }else if(N.get(entry.to).local)entry.scenario=N.get(entry.to).name;
  if(!validNote(entry)){$('nw-error').textContent='请选择至少一项数学输入，并补上具体想法。';return}
  notes.push(entry);persist();closeBox();focus(entry.to);chooseEdge(edges.at(-1));
  if(!persistent)reason='本浏览器无法保存本地数据，请在离开前导出。';
  if(!persistent){$('nw-message').textContent=reason;$('nw-message').hidden=false}
 }
}
$('nw-create').onclick=writeNote;
function myNotes(){
 openBox('本机的构想',`<p class="subtle">${persistent?'只保存在这个浏览器。清理本地数据可能导致丢失。':'本地存储不可用。关闭前请导出。'}普通文字草稿在“我的草稿”中。</p>`+
 (notes.length?notes.map((e,i)=>`<h3>${groupName(e)}</h3><p>${esc(e.text)}</p><div class="nw-chiprow"><button data-note="${i}">在图中定位</button><button data-remove="${i}">删除</button></div>`).join(''):'<p>还没有本机构想。</p>')+
 '<div class="buttons"><button class="primary" id="nw-new">添加构想</button><button class="btn" id="nw-save">导出含构想的关系数据</button></div>');
 $('nw-new').onclick=writeNote;$('nw-save').onclick=saveGraph;
 $('inside').querySelectorAll('[data-note]').forEach(b=>b.onclick=()=>{const i=+b.dataset.note;closeBox();focus(notes[i].to);chooseEdge(edges.find(e=>e.note===i))});
 $('inside').querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{if(confirm('删除这条本机构想？')){notes.splice(+b.dataset.remove,1);persist();picked=null;paint();myNotes()}})
}
$('nw-private').onclick=myNotes;
function saveGraph(){
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify({nodes:[...N.values()],edges},null,2)],{type:'application/json;charset=utf-8'}));
 a.download='数学关系网'+(notes.length?'_含本机构想':'')+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
$('nw-json').onclick=saveGraph;
$('nw-help').onclick=()=>openBox('一条线能说明什么？',
 section('从多个起点读','本图选了集合论中的配对、外延，以及概率、实向量空间、度量的公理或公理组。还有经典逻辑和代数 K 理论两处暂未向前展开。五项起点无法单独推出整张网。')+
 section('数学联系','定义说明如何构造对象。推导附有在给定背景下的短论证。依赖只记录一个工具、证明或模型用了什么，可能还需要其他条件。')+
 section('菱形表示合用','多条线在菱形汇合时，输入属于同一条记录。多条线分别到达同一节点时，它们是独立登记的用法，可能互补，也可能是替代方案。')+
 section('现实证据','应用研究来自论文或报告，实际采用来自有记录的设备、软件、机构或标准。紫色虚线是构想，橙色点线指出前提不合。图中的距离和位置只为阅读服务。')+
 section('路线与边界','每个主题只显示部分节点。找两点联系会遍历全网，保留沿途其他输入。最近共同上游按有向依赖偏序选取，排除有更近共同后继的祖先。结果只表示目录的结构联系。')+
 section('样本不能证明普遍规律','这里刻意选了有用和暂未找到用途的样本。不能据此估计一条新定理将来获用的概率。'));
return {show,focus}
})();
