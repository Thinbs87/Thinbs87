const $=id=>document.getElementById(id), keys=Object.keys(guild.classes);
const roman=["I","II","III","IV","V","VI","VII","VIII","IX","X"];
const {xp,bonds}=profile;
const labels=["Arma","Traje","Acessório","Companheiro"], slots=["weapon","outfit","relic","pet"];
const icon=id=>'<svg aria-hidden="true" class="ico"><use href="#'+id+'"/></svg>';
const img=(s,n)=>art[s+"-"+String(n).padStart(2,"0")], fmt=n=>n.toLocaleString("pt-BR");
let cls=profile.cls,sex=profile.sex,tab=0,stage=Math.max(0,stats[profile.focus].lv-1);

const data=()=>guild.classes[cls], nameOf=()=>data().names[sex],mage=()=>cls==="mago";
const pct=Math.min(100,Math.max(0,100*(profile.points-profile.floor)/Math.max(1,profile.target-profile.floor)));
const track='<div class="track" role="progressbar" aria-label="Progresso no nível" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+Math.floor(pct)+'"><span style="width:'+pct+'%"></span></div>';
const nextLevel=profile.level===100?'Nível máximo':Math.max(0,profile.target-profile.points)?fmt(profile.target-profile.points)+' XP para o nível '+(profile.level+1):'XP suficiente';
const tracks=stats.map(t=>[t.label,t.suffix,t.color,t.hint,t.path]);
const {aides,bond}=profile;
const aideTitle=a=>a.name+' · '+roman[a.rank-1];
const partyInfo=fmt(profile.commits)+' commits · '+profile.active+' dias ativos nos últimos 28 · Acabamento '+profile.finish;

const point=[
 [[196,205],[184,210]],[[695,142],[699,143]],[[1094,153],[1096,159]],[[1441,192],[1442,198]],
 [[237,211],[244,225]],[[683,150],[688,164]],[[1050,104],[1052,100]],[[1430,148],[1431,151]],
 [[196,239],[209,226]],[[678,119],[696,126]],[[1055,203],[1057,210]],[[1478,138],[1495,144]],
 [[276,133],[260,150]],[[646,236],[657,240]],[[1042,138],[1061,156]],[[1378,235],[1375,238]],
 [[268,150],[267,152]],[[627,200],[627,199]],[[1068,126],[1053,145]],[[1410,185],[1414,184]]
];
let tech=profile.focus,onlyEarned=false,chosenTech=profile.focus;
const rankText=i=>stats[i].lv?roman[stats[i].lv-1]:'Bloqueada';
const titleArm=(k=tech,c=cls)=>types[guild.classes[c].image]+' '+tracks[k][1];
const active=()=>stats[tech];
const activeStage=()=>Math.max(0,active().lv-1);
const cssAtlas=document.createElement("style");
cssAtlas.textContent=Object.keys(art).filter(n=>/^(books|garments)/.test(n)).map(n=>'.atlas-'+n+'{background-image:url('+art[n]+')}').join('\n');
document.head.appendChild(cssAtlas);
function mini(c,s){
 const id=guild.classes[c].image;
 return '<span class="figure" role="img" aria-label="'+guild.classes[c].names[s]+' de corpo inteiro com '+guild.classes[c].pet.toLowerCase()+'" style="background-size:contain;background-position:center;background-image:url('+img(s?'woman':'man',id)+')"></span>';
}
const glyph=i=>'<svg aria-hidden="true" viewBox="0 0 22 18" stroke="currentColor" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="'+tracks[i][4]+'"/></svg>';
function full(){
 const id=data().image,[x,y]=point[id][sex],pos=[(x-(id%4)*396.5)/396.5*100,y/496*100];
 return '<span class="art" style="--tech:'+tracks[tech][2]+'">'+mini(cls,sex)+'<span class="sigil" style="left:'+pos[0]+'%;top:'+pos[1]+'%">'+glyph(tech)+'</span></span>'
}
function weapon(k=tech,c=cls){
 const id=guild.classes[c].image, src=img('arm-'+String(id).padStart(2,'0'),k);

 return '<span class="tile unique" role="img" aria-label="'+titleArm(k,c)+'" data-sprite="'+id+'-'+k+'" style="background-image:url('+src+');background-size:contain;background-repeat:no-repeat;background-position:center"></span>';
}
function tile(i,j=i===3?bond-1:activeStage()){
 if(i===0)return weapon();
 let style;
 if(mage()&&i<=2){
  const pos=j+(i===2?10:0);
  style='background-size:500% 400%;background-position:'+(pos%5)*25+'% '+Math.floor(pos/5)*100/3+'%';
 }else{
  let src=i>=4?img("aid",aides[i-4].image):i===3&&mage()?img("owl",j):img(slots[i],data().image);
  style='background-image:url('+src+')';
 }
 return '<span aria-hidden="true" class="tile '+(mage()&&i<=2?"atlas-garments":"")+'" style="'+style+'"></span>'
}

function select(c,s=sex){
 cls=c;sex=s;stage=activeStage();tab=0;render();
 $('status').textContent=nameOf()+' com '+titleArm()+' em '+tracks[tech][0]+'.';
}
function switchTech(n){
 tech=n;tab=0;stage=activeStage();render();
 $('status').textContent=tracks[n][0]+' · '+titleArm()+' · '+rankText(n);
}
const focusAt=(id,block='center')=>{
 const el=$(id);el.focus({preventScroll:true});el.scrollIntoView({block,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'})
};
function render(){
 let c=data(),l=active(),n=activeStage(),g=c.gear.map(a=>a[n]),earned=l.lv>0;
 document.documentElement.style.setProperty('--current',tracks[tech][2]);
 let quick=[0,1,2,...(tech>2?[tech]:[])];
 $('character').innerHTML=`
 <div class="name">
 <div class="kicker">${icon("star")}${c.home}</div>
 <div class="row"><h1 class="${nameOf().length>9?'long':nameOf().length>6?'sized':''}">${nameOf()}</h1><button class="cta" id="swapBtn">${icon("swap")}Trocar personagem</button></div>
 <small>@${profile.user} &nbsp;·&nbsp; Nível ${profile.level} &nbsp;·&nbsp; ${fmt(profile.points)} XP</small></div>
 <div class="artside">
 <button class="splash" id="zoom" aria-label="Ampliar ${nameOf()}">${full()}<span class="zoom">${icon('expand')}</span></button>
 <div class="controlRow">
 <button class="step prev" id="prev" aria-label="Classe anterior">${icon('next')}</button>
 <div class="seg" id="sexMain"><button aria-pressed="${!sex}">Masculino</button><button aria-pressed="${!!sex}">Feminino</button></div>
 <button class="step" id="nextClass" aria-label="Próxima classe">${icon('next')}</button></div></div>
 <div class="chooser"><div class="headline"><h2>Arma por tecnologia</h2><button id="extras">Ver as 19 ${icon('next')}</button></div>
 <div class="quick" role="group" aria-label="Escolha uma tecnologia">${quick.map(k=>quickItem(k)).join('')}</div></div>
 <div class="feature" id="feature" tabindex="-1">
  <button class="big" id="lightbox" aria-label="Ampliar ${titleArm()}">${weapon()}<span class="open">${icon('expand')}</span></button>
  <div class="affinity">
   <div class="tag">${tracks[tech][0]} &nbsp;·&nbsp; ${earned?'Estágio '+rankText(tech):'Prévia bloqueada'}</div>
   <h2>${titleArm()}</h2>
   <p>${tracks[tech][3]}</p>
   <button class="toLvl" data-vault="0">${fmt(l.xp)} XP · Ver evolução ${icon("next")}</button>
  </div>
 </div>
 <div class="companions"><div class="headline"><h2>Conjunto e companhia</h2><small>${earned?'Estágio '+rankText(tech):'Prévia do estágio I'}</small></div>
 <div class="minis">${[1,2,3,...aides.map((_,k)=>k+4)].map(i=>`<button class="gearpart" data-vault="${i}">${tile(i)}<span>${i>=4?aideTitle(aides[i-4]):i===3?c.pet+' · '+roman[bond-1]:g[i]}</span></button>`).join('')}</div></div>`;
 $('prev').onclick=()=>{select(keys[(c.image+19)%20]);$('prev').focus({preventScroll:true})};
 $('nextClass').onclick=()=>{select(keys[(c.image+1)%20]);$('nextClass').focus({preventScroll:true})};
 [...$('sexMain').children].forEach((b,i)=>b.onclick=()=>{select(cls,i);$('sexMain').children[i].focus({preventScroll:true})});
 $('swapBtn').onclick=picker;
 $('zoom').onclick=showFigure;
 $('lightbox').onclick=()=>modal('small','Arma de '+tracks[tech][0],`<div class="weaponLarge">${weapon()}<h2>${titleArm()}</h2><p class="copyText">${tracks[tech][0]} · ${earned?'Estágio '+rankText(tech):'Bloqueada'} · ${fmt(l.xp)} XP</p><p class="copyText">${tracks[tech][3]}</p></div>`);
 $('extras').onclick=()=>{onlyEarned=false;bag();focusAt('weaponHead','start')};
 document.querySelectorAll('[data-fast]').forEach(b=>b.onclick=()=>{let k=+b.dataset.fast;switchTech(k);document.querySelector('[data-fast="'+k+'"]').focus({preventScroll:true})});
 document.querySelectorAll('[data-vault]').forEach(b=>b.onclick=()=>{let n=+b.dataset.vault;
 if(n>=4){
  const a=aides[n-4],limit=guild.milestones[a.rank];
  const hint=limit?'Faltam '+(limit-a.count)+' coautoria(s) para liberar '+a.items[a.rank]+'.':'Último estágio alcançado.';
  modal('small','Auxiliar de IA',`<div class="highlight">${tile(n)}<div><div class="tag">${a.tool} · ${roman[a.rank-1]}</div><h3>${a.name}</h3><p class="copyText">${a.items[a.rank-1]} · ${a.count} coautoria(s)</p></div></div><p class="copyText">${hint} O vínculo com o companheiro depende dos seus commits e dias de atividade.</p>`);
  return
 }
 tab=n;stage=tab===3?bond-1:activeStage();collection();focusAt('vault')});
 bag();collection()
}
function quickItem(k){
 return `<button class="tech" data-fast="${k}" aria-pressed="${k===tech}" style="--t:${tracks[k][2]}">${weapon(k)}<span>${tracks[k][0]} <small>${stats[k].lv?roman[stats[k].lv-1]:icon('lock')}</small></span></button>`
}
function showFigure(){
 modal('artwork',nameOf()+' · '+tracks[tech][0],`<div class="xl">${full()}</div><div class="under">${weapon()}<span>${titleArm()} · ${rankText(tech)}</span></div>${mage()?'<button id="alt" class="lineBtn">Ver ilustração de perto</button>':''}`);
 if(mage()){let close=false;$('alt').onclick=()=>{close=!close;document.querySelector('.xl').innerHTML=close?'<img src="'+art[sex?'maga':'mage']+'" alt="'+nameOf()+' com a coruja e o livro aberto">':full();$('alt').innerText=close?'Voltar à classe':'Ver ilustração de perto'}}
}
function bag(){
 $('weaponHead').tabIndex=-1;$('vault').tabIndex=-1;
 $('weaponHead').textContent=plural[data().image]+' por tecnologia';
 let n=stats.filter(t=>t.lv).length;
 [...$('filter').children].forEach((b,i)=>{b.setAttribute('aria-pressed',!!i===onlyEarned);b.onclick=()=>{onlyEarned=!!i;bag()}});
 $('filter').lastElementChild.textContent='Liberadas ('+n+')';
 $('allArms').innerHTML=`<p class="exp">Escolha uma arma para ver a peça em destaque e o que falta para evoluir. O selo do personagem acompanha a tecnologia selecionada.</p>
  <div class="weapons">${tracks.map(([name,tag,col],i)=>onlyEarned&&!stats[i].lv?'':`<button class="armCard" style="--t:${col}" data-arm="${i}" aria-pressed="${i===tech}">
   <span class="armTop">${name} <small>${stats[i].lv?rankText(i):icon('lock')}</small></span>${weapon(i)}
   <span class="armName">${titleArm(i)}</span><span class="count">${stats[i].lv?fmt(stats[i].xp)+' XP':'Bloqueada'}</span></button>`).join('')}
   <button class="armCard path" id="allClasses">${icon('swap')}<b>Trocar classe</b><span>Manter ${tracks[tech][0]}</span></button>
  </div>`;
 $('allClasses').onclick=picker;
 document.querySelectorAll('[data-arm]').forEach(el=>el.onclick=()=>{switchTech(+el.dataset.arm);focusAt('feature')})
}
function picker(){
 let c=cls,s=sex;
 modal("picker","Escolha seu personagem",`<div class="picktop"><div class="seg" id="sex"><button>Masculino</button><button>Feminino</button></div><p>20 classes · Armas de ${tracks[tech][0]}</p></div><div id="choices" class="candidates"></div><div class="pickbottom"><div id="selected" aria-live="polite"></div><button class="cta" id="use">Usar na prévia</button></div>`);
 function mark(){
  let cl=guild.classes[c];$('selected').innerHTML='<strong>'+cl.names[s]+'</strong><span class="note">'+cl.pet+' · '+titleArm(tech,c)+'</span>';
  [...$('choices').children].forEach((b,i)=>b.setAttribute('aria-pressed',c===keys[i]))
 }
 function fill(){
  [...$('sex').children].forEach((b,i)=>{b.setAttribute('aria-pressed',i===s);b.onclick=()=>{s=i;fill()}});
  let y=$('choices').scrollTop;
  $('choices').innerHTML=keys.map(k=>`<button class="candidate" data-class="${k}">${mini(k,s)}<span class="candidateName">${guild.classes[k].names[s]}</span><span class="candidateWep">${weapon(tech,k)}</span><span class="tick">${icon('check')}</span></button>`).join('');
  [...$('choices').children].forEach((b,i)=>b.onclick=()=>{c=keys[i];mark()});mark();$('choices').scrollTop=y;
 }
 fill();$('choices').querySelector('[aria-pressed=true]').scrollIntoView({block:'nearest'});
 $('use').onclick=()=>{dlg.close();select(c,s);window.scrollTo(0,0);$('swapBtn').focus({preventScroll:true})}
}
function baseBook(j){
 return '<span class="tile bookOld atlas-books" style="background-size:500% 200%;background-position:'+(j%5)*25+'% '+Math.floor(j/5)*100+'%"></span>'
}
function craft(j){
 const frame=['#bca991','#c7ad88','#d2dceb','#81cced','#74ddcb','#b9aaf9','#f894bc','#ffb85c','#fff18f','#ffdb75'][j];
 const rings=Array.from({length:10},(_,i)=>'<circle cx="50" cy="5" r="'+(i<=j?2.9:1.5)+'" fill="'+(i<=j?frame:'#767583')+'" transform="rotate('+36*i+' 50 50)"/>').join('');
 const diamond=j>=4?'<path d="M50 1 99 50 50 99 1 50Z" stroke="'+frame+'" stroke-width="1" opacity=".6"/>':'';
 let overlay='<svg class="rim" viewBox="0 0 100 100" fill="none" aria-hidden="true">'+diamond+'<circle cx="50" cy="50" r="45" stroke="'+frame+'" opacity=".4"/><circle cx="50" cy="50" r="41" stroke="'+frame+'" stroke-width="2.5" stroke-dasharray="'+(j+1)*25.76+' 265" transform="rotate(-90 50 50)"/>'+rings+'</svg>';
 return '<span class="stageFrame" style="--frame:'+frame+'">'+overlay+(tab===0&&mage()?baseBook(j):tile(tab,j))+'</span>';
}
function collection(){
 let tabs=mage()?['Grimórios','Trajes','Chapéus','Coruja']:['Arma','Traje','Acessório','Parceiro'];
 $('slots').innerHTML=tabs.map((v,i)=>`<button aria-pressed="${tab===i}">${v}</button>`).join('');
 [...$('slots').children].forEach((b,i)=>b.onclick=()=>{stage=i===3?bond-1:activeStage();tab=i;collection();$('slots').children[i].focus({preventScroll:true})});
 let names=data().gear[tab], lv=tab===3?bond:active().lv;
 $('journey').textContent=tab===3?'Vínculo com o companheiro':'Evolução em '+tracks[tech][0];
 $('inventory').innerHTML=`<p class="exp">${tab===3?partyInfo:(tab===0?titleArm()+' · ':'')+fmt(active().xp)+' XP · '+lv+' de 10 estágios conquistados'}</p>
 ${tab===0&&mage()?'<span class="note">A capa identifica a tecnologia. Abaixo, os dez modelos de livro mostram o estágio de evolução.</span>':''}
 <div class="items">${names.map((s,i)=>`<button class="cell ${i>=lv?'locked':''}" aria-label="${roman[i]} · ${s} · ${i<lv?'conquistado':'bloqueado'}" aria-pressed="${i===stage}" title="${s}">${craft(i)}<span class="label">${roman[i]}${icon(i>=lv?'lock':i+1===lv?'star':'check')}</span></button>`).join('')}</div>
 <div class="details" id="details" aria-live="polite"></div>
 <div class="trailLinks">${tab!==3?'<button class="lineBtn" id="switchAgain">Ver outras trilhas '+icon('swap')+'</button>':''}<a href="https://github.com/${profile.user}/${profile.user}/blob/output/quests.md" target="_blank" rel="noopener noreferrer" class="lineBtn">Diário de missões ${icon('arrow')}</a></div>`;
 document.querySelectorAll('.cell').forEach((el,i)=>el.onclick=()=>{stage=i;detail()});
 if($('switchAgain'))$('switchAgain').onclick=()=>focusAt('weaponHead','start');detail()
}
function requirement(j){
 let a=active(),n=j+1,missing=Math.max(0,xp[j]-a.xp),pending=!a.proof.includes(n);
 let lines=[];
 if(missing)lines.push('Faltam '+fmt(missing)+' XP em '+tracks[tech][0]+'.');else lines.push('XP suficiente.');
 if(!pending)lines.push('O DevQuest já registrou a missão.');
 else if(tech===0&&n===7)lines.push('Percorra a página com Tab e Shift+Tab. Abra o menu com Enter ou Espaço e confira se o foco continua visível ao fechá-lo. O Playwright verifica menus compatíveis. Se o seu for diferente, pode confirmar o teste manualmente.');
 else if(tech===0&&n===8)lines.push('Defina o idioma da página em html lang, escreva um título descritivo e inclua uma meta description. Confira a página publicada.');
 else if(tech===2&&n===5)lines.push('Publique uma ferramenta em Python escrita por você. No README, mostre como executar, uma entrada de exemplo e a saída esperada.');
 else if(tech===1&&n===7)lines.push('Crie um contêiner com display: grid, defina duas colunas e confira o layout em telas estreitas.');
 else lines.push('A missão ainda precisa de evidência.');
 if(n>a.lv+1)lines.push('É necessário completar também as etapas anteriores.');
 return '<strong>'+tracks[tech][0]+' '+roman[j]+' · '+a.tasks[j]+'</strong> ('+fmt(xp[j])+' XP). '+lines.join(' ')
}
function detail(){
 const j=stage,p=tab===3,lv=p?bond:active().lv,cur=j+1===lv,owned=j<lv;
 let desc='';
 if(p){
  desc=(j===0?'O vínculo começa no primeiro encontro.':owned?'Desbloqueado aos '+bonds[j]+' commits.':'Faltam '+fmt(bonds[j]-profile.commits)+' commits para atingir a meta de '+fmt(bonds[j])+'.');
  if(cur&&lv<bonds.length)desc+=' Mais '+fmt(Math.max(0,bonds[lv]-profile.commits))+' commits para alcançar o estágio '+roman[lv]+'.';
 }else if(cur&&lv<10){
  desc='Próxima missão de '+requirement(lv);
 }else if(owned)desc=active().tasks[j]+' · '+fmt(xp[j])+' XP em '+tracks[tech][0]+'. Missão concluída.';
 else desc=requirement(j);
 document.querySelectorAll('.cell').forEach((el,i)=>el.setAttribute('aria-pressed',i===j));
 let base=tab===0&&mage()?baseBook(j):'';
 $('details').innerHTML=(base||craft(j))+'<div><div class="tag">'+roman[j]+' · '+(cur?'Estágio atual':owned?'Conquistado':'Bloqueado')+'</div><h3>'+data().gear[tab][j]+'</h3><p>'+desc+'</p></div>';
}
function matrix(){
 let s=sex;
 const sexBtns='<div id="matrixSex" class="seg"><button>Masculino</button><button>Feminino</button></div>';
 modal('matrix','Armas das 20 classes','<div class="matrixControls"><p>Escolha uma arma para ver a classe e a tecnologia na ficha.</p>'+sexBtns+'</div><div id="gridScroll" tabindex="0" aria-label="Tabela rolável com as 19 tecnologias"></div>');
 function build(){
  let el=$('gridScroll'),pos=el.scrollTop,off=el.scrollLeft;
  [...$('matrixSex').children].forEach((b,i)=>{b.setAttribute('aria-pressed',i===s);b.onclick=()=>{s=i;build()}});
  el.innerHTML=`<table aria-label="Armas por tecnologia e classe"><thead><tr><th scope="col">Classe</th>${tracks.map(([n,_,col],i)=>`<th scope="col" style="--t:${col}" class="${i===tech?'on':''}">${n}</th>`).join('')}</tr></thead>
    <tbody>${keys.map((k,j)=>`<tr><th scope="row" class="${k===cls?'on':''}">${guild.classes[k].names[s]}</th>${tracks.map(([n,_,col],i)=>`<td><button class="gridItem" aria-label="${guild.classes[k].names[s]} · ${n} · ${titleArm(i,k)}" data-id="${j}" data-key="${i}" style="--t:${col}" aria-pressed="${k===cls&&tech===i}" title="${guild.classes[k].names[s]} · ${n} · ${titleArm(i,k)}">${weapon(i,k)}</button></td>`).join('')}</tr>`).join('')}</tbody></table>`;
  el.scrollTop=pos;el.scrollLeft=off;
  el.onclick=e=>{let b=e.target.closest('button');if(!b)return;tech=+b.dataset.key;dlg.close();select(keys[+b.dataset.id],s);window.scrollTo(0,0);$('feature').focus({preventScroll:true})}
 }
 build();
 if(tech>2)$('gridScroll').scrollLeft=Math.max(0,$('gridScroll').querySelector('button[aria-pressed=true]').offsetLeft-200);
 if(data().image>5)$('gridScroll').scrollTop=Math.max(0,$('gridScroll').querySelector('button[aria-pressed=true]').offsetTop-175);
}
$('matrixOpen').onclick=matrix;

const dlg=$('dialog');
function modal(kind,title,body){
 dlg.className=kind;$('dialogTitle').textContent=title;$('modalBody').innerHTML=body;
 dlg.showModal();dlg.scrollTop=0;
}
$('closeBtn').onclick=()=>dlg.close();
dlg.addEventListener("click",e=>{if(e.target===dlg){let r=dlg.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dlg.close()}});
function compare(){
 let mobile=window.innerWidth<710,old=false,pair=false;
 modal("comparison","Comparar no README",`<div class="choiceBar"><div class="seg" id="style"><button>Publicado</button><button>Seleção</button><button>Ambos</button></div><div class="seg tight" id="size"><button>${icon('phone')} Celular</button><button>${icon('laptop')} Computador</button></div></div><div id="proof" class="proof"></div><p class="note" id="caption"></p>`);
 function draw(){
  let p=$('proof'),g=data().gear;
  [...$('style').children].forEach((b,i)=>{b.setAttribute("aria-pressed",i===(pair?2:old?0:1));b.onclick=()=>{old=i===0;pair=i===2;draw()}});
  [...$('size').children].forEach((b,i)=>{b.setAttribute("aria-pressed",mobile===(i===0));b.onclick=()=>{mobile=i===0;draw()}});
  p.className='proof '+(mobile?'narrow ':'')+(old?'old':'');
  p.innerHTML=old?'<img alt="Ficha gerada pelo DevQuest" src="'+(mobile?art.mobile:art.original)+'">':`
  <div class="mock ${mobile?'mobile':''}">${full()}
   <div class="bio"><div class="kicker">DevQuest · @${profile.user}</div><h3>${nameOf()} · Nível ${profile.level}</h3>
    <div class="row"><strong class="level">${fmt(profile.points)} XP</strong><span class="goal">${nextLevel}</span></div>${track}
    <div class="row"><span>${profile.badges} conquistas</span><span>Armas por tecnologia</span></div>
    <div class="rack">${[tech,...[0,1,2].filter(k=>k!==tech)].slice(0,3).map(k=>'<div class="piece">'+weapon(k)+tracks[k][0]+' · '+rankText(k)+'</div>').join('')}</div>
    <div class="partyline">${tile(3)}<span>${g[3][bond-1]} · ${roman[bond-1]}</span>${aides.map((a,i)=>tile(i+4)+'<span>'+aideTitle(a)+'</span>').join('')}</div>
   </div>
  </div>`;
  if(pair){
    p.classList.add("pair");
    let proposed=p.firstElementChild;
    p.innerHTML='<div><div class="tag">Publicado</div><img class="original" alt="Cartão atual do GitHub" src="'+(mobile?art.mobile:art.original)+'"></div><div><div class="tag">Seleção</div></div>';
    p.lastElementChild.append(proposed);
  }
  $('caption').textContent=(old?"Ficha gerada nesta atualização.":"Prévia da ficha. A primeira arma é a trilha em destaque.")+(mobile?" Formato de celular.":" Formato de computador ajustado à janela.");
 }
 draw()
}
$('compare').onclick=compare;
function configure(){
 const chosen={classe:cls,sexo:sex?'feminino':'masculino'};
 let row='"personagem": {"classe": "'+cls+'", "sexo": "'+chosen.sexo+'"},';
 modal("small","Trocar no GitHub",`
  <div class="highlight"><div style="width:69px;overflow:hidden;border-radius:11px">${mini(cls,sex)}</div>
  <div><div class="tag">Sua escolha</div><h3>${nameOf()} · ${chosen.sexo}</h3></div></div>
  <p class="copyText">A classe e o sexo alteram apenas a aparência. Seu progresso é preservado. A trilha com maior estágio e XP aparece em destaque no GitHub.</p>
  <details open><summary>Trocar pelo navegador</summary>
  <p class="copyText">Copie a linha e abra o arquivo do seu perfil. Substitua apenas a linha de <strong>personagem</strong>, incluindo a vírgula final.</p>
  <pre class="chip" id="line"></pre>
  <div class="flow"><button class="cta" id="copy">${icon('copy')} Copiar linha</button><a href="https://github.com/${profile.user}/${profile.user}/edit/main/devquest/progresso.json" class="lineBtn" target="_blank" rel="noopener noreferrer">Abrir no GitHub ${icon("arrow")}</a></div><span role="status" id="feedback" class="note"></span>
  <p class="copyText">Confira a alteração e use <strong>Commit changes</strong> na branch principal para atualizar o perfil.</p></details>
  <details id="local"><summary>Preparar o arquivo sem editar código</summary>
  <p class="copyText">Escolha o <strong>progresso.json</strong> atualizado da pasta <strong>devquest</strong> do seu repositório. O arquivo é lido apenas neste dispositivo. A prévia cria uma cópia com a nova classe e o sexo escolhido.</p>
  <input type="file" aria-label="Escolher progresso.json" id="configFile" class="fileChoice" accept=".json,application/json">
  <div id="copyResult" role="status"></div>
  <p class="copyText">Se decidir aplicar, substitua o arquivo <strong>devquest/progresso.json</strong> pela cópia. No GitHub Desktop, revise a mudança, faça o commit e use <strong>Push origin</strong>. O GitHub Actions gera o cartão automaticamente.</p></details>
  <p class="note">A prévia não envia arquivos nem altera o GitHub.</p>`);
 $('line').textContent=row;
 $('copy').onclick=async()=>{
   let ok=false;
   try{await navigator.clipboard.writeText(row);ok=true}catch{
     let r=document.createRange();r.selectNodeContents($('line'));let a=window.getSelection();a.removeAllRanges();a.addRange(r);try{ok=document.execCommand('copy')}catch{}
   }
   $('feedback').textContent=ok?'Linha copiada.':'Selecione a linha e use a opção Copiar do dispositivo.';
 };
 let a=null;
 function revoke(){if(a)URL.revokeObjectURL(a);a=null}
 dlg.addEventListener('close',revoke,{once:true});
 const input=$('configFile'),out=$('copyResult');
 $('local').ontoggle=()=>{if($('local')?.open)$('local').scrollIntoView({block:'nearest'})};
 input.onchange=async()=>{
   revoke();out.replaceChildren();
   let f=input.files[0];if(!f)return;
   try{
    if(f.size>1024*1024||!f.name.toLowerCase().endsWith('.json'))throw 0;
    const raw=await f.text(),data=JSON.parse(raw),p=data.personagem;
    if(!p||typeof p!=='object'||Array.isArray(p)||typeof p.classe!=='string'||typeof p.sexo!=='string'||!Array.isArray(data.cursos_concluidos)||!data.missoes_comprovadas)throw 0;
    if(p.classe===chosen.classe&&p.sexo===chosen.sexo){out.innerHTML='<p class="act">Essa escolha já consta no arquivo. Não é preciso alterá-lo.</p>';return}
    let found=0;
    let update=raw.replace(/"personagem"\s*:\s*\{[^{}]*\}/g,part=>{found++;return part.replace(/("classe"\s*:\s*)"[^"]*"/g,'$1"'+chosen.classe+'"').replace(/("sexo"\s*:\s*)"[^"]*"/g,'$1"'+chosen.sexo+'"')});
    Object.assign(p,chosen);
    if(found!==1||JSON.stringify(data)!==JSON.stringify(JSON.parse(update)))throw 0;
    if(!dlg.open||!out.isConnected||f!==input.files[0])return;
    a=URL.createObjectURL(new Blob([update],{type:"application/json"}));
    let link=document.createElement('a');link.href=a;link.className="cta download";link.download='progresso.json';link.textContent="Baixar progresso.json";out.append(link);
   }catch{out.innerHTML='<p class="fileError">Não consegui validar esse arquivo. Escolha o progresso.json do DevQuest com o campo personagem.</p>'}
 };
}
$('configure').onclick=configure;
render();
