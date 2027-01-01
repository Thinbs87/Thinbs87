// Private by default. No source code or user history is sent to translation services.
(()=>{
const {index,seen,volumes,checks}=notebook, rows=Object.keys(index);
const groups=Object.fromEntries(stats.map(s=>[s.key,rows.filter(k=>index[k].t===s.key)]));
const map=Object.fromEntries(stats.map(s=>[volumes[s.key].slug,s.key]));
const E=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const storage='dq.v1.'+profile.user+'.saved',memory=new Map();
let saved=new Set(),pt=false,active='',screen='',scope='all',current='',selection='all',result=[],limit=60;
try{pt=localStorage.getItem('dq.locale')==='pt';saved=new Set(JSON.parse(localStorage.getItem(storage)||'[]').filter(k=>Object.hasOwn(index,k)))}catch{}
const L=(en,br)=>pt?br:en, F=n=>n.toLocaleString(L('en-US','pt-BR'));
const label=t=>pt?stats.find(s=>s.key===t).label:t;
const title=r=>pt?r.k:r.name;
const topicsBR={'Text':'Texto','Structure':'Estrutura','Media':'Mídia','Metadata':'Metadados','Forms':'Formulários','Lists and tables':'Listas e tabelas','Interaction':'Interação','Attributes':'Atributos','Selectors':'Seletores','Accessibility':'Acessibilidade','Rules':'Regras','Responsive design':'Responsividade','Functions':'Funções','Values':'Valores','Spacing':'Espaçamento','Sizing':'Dimensões','Built-in functions':'Funções nativas','Built-in types':'Tipos nativos','Control flow':'Controle de fluxo','Events':'Eventos','Variables':'Variáveis','Network':'Rede','Browser':'Navegador','Types':'Tipos','Components':'Componentes','Utilities':'Utilitários','Queries':'Consultas','Aggregation':'Agregação','Collections':'Coleções','History':'Histórico','Files':'Arquivos','Collaboration':'Colaboração','Expressions':'Expressões','Methods':'Métodos','Modules':'Módulos','Responses':'Respostas','Keyboard':'Teclado','Semantics':'Semântica','Box Alignment':'Alinhamento','Colors':'Cores','Color':'Cor','Backgrounds and Borders':'Fundos e bordas','Box Model':'Modelo de caixa','Fonts':'Fontes','Animations':'Animações'};
const sub=r=>pt?(topicsBR[r.g]||r.g.replace('Methods · ','Métodos de ').replace('Module · ','Módulo ')):r.g;
const count=a=>a.filter(k=>seen[k]).length, ratio=a=>a.length?100*count(a)/a.length:0;
const percent=a=>ratio(a).toLocaleString(L('en-US','pt-BR'),{maximumFractionDigits:1})+'%';
const progress=a=>F(count(a))+L(' of ',' de ')+F(a.length)+L(' used',' usados');
const gauge=a=>'<span class="gauge"><i style="width:'+ratio(a)+'%"></i></span>';
const path=(t,id)=>'#biblioteca/'+volumes[t].slug+(id?'/'+encodeURIComponent(index[id].k):'');
const q=$('term'),tech=$('language'),group=$('subject'),sheet=$('sheet'),hits=$('hits');
const set=(id,s)=>$(id).textContent=s,press=(b,t)=>b.setAttribute('aria-pressed',String(t));
const click=(id,f)=>$(id).onclick=f;
// Localize the existing RPG views without changing the identifiers used in profile JSON.
const guildStrings=new Map(),originals=new WeakMap();
function translations(a,b){a.split('|').forEach((s,i)=>guildStrings.set(s,b.split('|')[i]))}
translations('Trocar personagem|Trocar classe|Escolha seu personagem|Comparar classes|Usar na prévia|Escolha uma tecnologia|Masculino|Feminino|Ampliar|Classe anterior|Próxima classe|Ver as 19|Arma por tecnologia|Ver evolução|Conjunto e companhia|Prévia do estágio I|Prévia bloqueada|Estágio atual|Estágio|por tecnologia|Liberadas|As 19 trilhas|Ver outras trilhas|Diário de missões|Vínculo com o companheiro|Evolução em|Evolução|de 10 estágios conquistados|Trocar no GitHub|Nível|Guia de|Guilda de|Como trocar no GitHub|Bloqueada|Bloqueado|Conquistado|Manter |Armas de |Armas por tecnologia|Armas das 20 classes|Seleção|Comparar no README|Publicado|Ambos|Celular|Computador|Nuvem|Testes|Lógica|Acessibilidade|Fechar|Trajes|Chapéus|Acessório|Parceiro|Companheiro|Grimórios|Arma|Traje|Classe|Auxiliar de IA|conquistas|XP para o nível |Próxima missão de |Missão concluída.|XP em |Sua escolha|Copiar linha|Abrir no GitHub|Trocar pelo navegador|Preparar o arquivo sem editar código|Escolher progresso.json|Escolha uma arma para ver a peça em destaque e o que falta para evoluir. O selo do personagem acompanha a tecnologia selecionada.|A capa identifica a tecnologia. Abaixo, os dez modelos de livro mostram o estágio de evolução.|Experimente outras classes aqui. Para publicar sua escolha, use “Como trocar no GitHub”.|A prévia não envia arquivos nem altera o GitHub.|O DevQuest já registrou a missão.|A missão ainda precisa de evidência.|XP suficiente.|É necessário completar também as etapas anteriores.|Faltam |dias ativos nos últimos 28|Acabamento|Constelação','Change character|Change class|Choose your character|Compare classes|Use in preview|Choose a technology|Male|Female|Enlarge|Previous class|Next class|View all 19|Weapon by technology|View progression|Equipment and companions|Stage I preview|Locked preview|Current stage|Stage|by technology|Unlocked|All 19 tracks|Explore other tracks|Quest log|Companion bond|Progress in|Progression|of 10 stages earned|Change on GitHub|Level|Guide for|Guild of|How to change on GitHub|Locked|Locked|Earned|Keep |Weapons for |Weapons by technology|Weapons across 20 classes|Selection|Compare README|Published|Both|Phone|Desktop|Cloud|Testing|Logic|Accessibility|Close|Outfits|Hats|Accessory|Partner|Companion|Grimoires|Weapon|Outfit|Class|AI assistant|achievements|XP to level |Next quest in |Quest complete.|XP in |Your choice|Copy line|Open on GitHub|Change in browser|Prepare the file without editing code|Select progresso.json|Select a weapon to see its technology and the next requirements. The emblem on your character follows your selection.|Each cover represents a technology. The ten books below show its stages.|Try another class here. Use “How to change on GitHub” to apply your choice.|The preview does not upload files or change GitHub.|DevQuest has recorded this quest.|This quest still needs evidence.|Enough XP.|Complete the earlier stages first.|Remaining |active days in the last 28|Finish|Constellation');
const enClasses='Warrior Dwarf Elf Mage Halfling Orc Paladin Cleric Bard Druid Monk Gnome Necromancer Warlock Sorcerer Knight Alchemist Samurai Ninja Hunter'.split(' ');
const arms='Sword Axe Bow Grimoire Dagger Hammer Spear Mace Lute Staff Wraps Wrench Skull Cauldron Orb Greatsword Flask Katana Shuriken Crossbow'.split(' ');
const pets='Lion|Badger|Falcon|Owl|Shadow cat|Wolf|Griffin|Dove|Nightingale|Deer|Monkey|Clockwork beetle|Raven|Moon cat|Salamander|Horse|Automaton|Fox|Panther|Hound'.split('|');
const homes='Crimson Citadel|Basalt Forges|Arrow Grove|Zenith Tower|Moon Alleys|Storm Peaks|Dawn Guard|Temple of Dawn|Song Road|Root Clearing|Wind Monastery|Gear Workshop|Salt Crypts|Moon Marsh|Spark Islands|Sunset Walls|Crystal Workshop|Maple Valley|Moon Rooftops|Pine Trail'.split('|');
const mageGear=['Spell notebook|Leather notebook|Bound tome|Clasped tome|Rune grimoire|Silver grimoire|Living ink tome|Floating pages|Star chart|Atlas of constellations','Travel tunic|Apprentice tunic|Velvet robe|Hooded robe|Embroidered cloak|Silk cloak|Moon cloak|Celestial cloak|Dawn robes|Milky Way robes','Felt hat|Ribbon hat|Buckled hat|Feathered hat|Star band|Moon hat|Star hat|Orbital hat|Moon diadem|Zenith crown','Hatching owl|Owlet|First flight|Banded owl|Scarf owl|Medallion owl|Crescent owl|Astral owl|Constellation owl|Queen of the Zenith'];
Object.values(guild.classes).forEach((c,i)=>{
 c.names.forEach(n=>guildStrings.set(n,enClasses[i]));guildStrings.set(c.pet,pets[i]);guildStrings.set(c.home,homes[i]);
 guildStrings.set(plural[i]+' por tecnologia',(i===6?'Spears':i===19?'Crossbows':i===10?'Wraps':arms[i]+'s')+' by technology');
 if(i===3)c.gear.forEach((names,j)=>names.forEach((v,n)=>guildStrings.set(v,mageGear[j].split('|')[n])));
 stats.forEach(s=>guildStrings.set(types[i]+' '+s.suffix,s.key+' '+arms[i]));
});
stats.forEach(s=>{
 s.tasks.forEach((x,n)=>guildStrings.set(x,volumes[s.key].quests[n]));
 guildStrings.set(s.hint,s.key==='HTML'?'The copper corners echo the angle brackets around HTML tags.':volumes[s.key].en+'.')
});
const words=[...guildStrings.keys()].filter(k=>k&&guildStrings.get(k)).sort((a,b)=>b.length-a.length);
function localize(node){
 if(node.nodeType===1&&node.closest('pre,code,script,style'))return;
 if(node.nodeType===3){
   if(node.parentElement?.closest('pre,code,script,style'))return;
   let saved=originals.get(node),raw=saved&&node.data===saved.value?saved.raw:node.data;
   let value=raw;
   if(!pt)for(const key of words)if(value.includes(key))value=value.replaceAll(key,guildStrings.get(key));
   if(!pt&&/\d\.\d{3} XP/.test(value))value=value.replace(/(\d)\.(\d{3} XP)/g,'$1,$2');
   originals.set(node,{raw,value});if(value!==node.data)node.data=value
 }else node.childNodes.forEach(localize)
}
const observeGuild=new MutationObserver(records=>{for(const m of records)for(const node of m.addedNodes)localize(node)});
for(const root of [$('guildPage'),$('dialog')])observeGuild.observe(root,{childList:true,subtree:true});


function ui(){
 localize($('guildPage'));localize($('dialog'));
 document.documentElement.lang=L('en','pt-BR');
 document.querySelectorAll('[data-lang]').forEach(b=>press(b,b.dataset.lang===L('en','pt')));
 const buttons={'[data-screen]':L(['Guild','Library','Journey','Quests'],['Guilda','Biblioteca','Jornada','Missões']),'[data-scope]':L(['All','Used','Explore','Favorites'],['Todos','Já usei','A explorar','Favoritos']),'[data-kind]':L(['All','Started','With favorites'],['Todos','Com uso','Com favoritos'])};
 for(let key in buttons)document.querySelectorAll(key).forEach((b,i)=>b.textContent=buttons[key][i]);
 $('compare').querySelector('span').textContent=L('Compare README','Comparar README');
 $('crumb').firstChild.textContent=L('← Library','← Biblioteca');
 $('findBook').placeholder=L('Search technologies…','Buscar uma tecnologia…');
 $('findBook').setAttribute('aria-label',$('findBook').placeholder);
 tech.setAttribute('aria-label',L('Switch technology','Trocar tecnologia'));group.setAttribute('aria-label',L('Topic','Assunto'));
 tech.replaceChildren(...stats.map(s=>new Option(label(s.key),s.key)));
 set('creditsData',notebook.licenses);
 set('aboutTitle',L('Counting, sources and licenses','Contagem, fontes e licenças'));
 set('aboutData',L('Each resource appears once in the coverage. Eligible added lines may generate multiple records over time. We show up to three links to public commits per entry. A missing match does not mean you have never used a feature. Catalog coverage is independent of XP. Examples illustrate usage and may need project context, imports or a particular version. Favorites and language stay in this browser.','Cada recurso conta uma vez na cobertura. Linhas adicionadas podem gerar novos registros ao longo do tempo. Exibimos até três links públicos por recurso. A ausência de registro não prova que você nunca usou um recurso. A cobertura é independente do XP. Os exemplos podem exigir contexto, importações ou uma versão específica. Idioma e favoritos ficam neste navegador.'));
 set('licenseTitle',L('Licenses','Licenças'));
 $('sources').innerHTML='MDN Data · Browser Compat Data (CC0) · <a href="https://github.com/microsoft/vscode-custom-data">VS Code Web Custom Data</a> · MDN (<a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a> / <a href="https://creativecommons.org/licenses/by-sa/4.0/">4.0</a>) · TypeScript (Apache 2.0) · CPython 3.15.2 (PSF). '+L('Technical summaries have been edited and shortened.','Resumos técnicos adaptados e abreviados.');
 if(document.body.dataset.start==='books'){
   const date=document.body.dataset.snapshot;
   $('previewNote').innerHTML='<p>'+L('Public activity through ','Histórico público até ')+E(date)+(document.body.dataset.source==='backup'?L(' · Saved copy. Live data unavailable.',' · Cópia salva. Dados ao vivo indisponíveis.'):'')+' · <a href="https://github.com/Thinbs87/Thinbs87/raw/refs/heads/output/Guilda.html">'+L('Download the offline version','Baixar versão offline')+'</a> · <a href="https://github.com/Thinbs87/DevQuest">'+L('Source and setup','Código e instalação')+'</a></p>';
 }
}
function shelf(){
 const word=fold($('findBook').value.trim());
 const filtered=stats.filter(({key:t,label:l})=>fold([t,l,volumes[t].pt,volumes[t].en].join(' ')).includes(word)&&(selection==='all'||selection==='started'&&count(groups[t])||selection==='saved'&&groups[t].some(k=>saved.has(k))));
 document.querySelectorAll('[data-kind]').forEach(b=>press(b,selection===b.dataset.kind));
 set('bookTotal',filtered.length+(filtered.length===1?L(' grimoire',' grimório'):L(' grimoires',' grimórios')));
 $('bookGrid').innerHTML=filtered.map(s=>{
  const t=s.key,a=groups[t],stars=a.filter(k=>saved.has(k)).length;
  return '<a class="volume" style="--ink:'+s.color+'" data-volume="'+t+'" href="'+path(t)+'"><div class="spine"><div aria-hidden="true">'+weapon(stats.indexOf(s),'mago')+'</div><div><h2>'+label(t)+'</h2><p>'+L(volumes[t].en,volumes[t].pt)+'</p></div></div><div class="bookRow"><small>'+progress(a)+'</small><b>'+(stars?'★ '+stars+' · ':'')+percent(a)+'</b></div>'+gauge(a)+'</a>'
 }).join('')||'<button id="clearBooks" class="paperBtn">'+L('No matches · Reset','Sem resultados · Limpar')+'</button>';
 if($('clearBooks'))click('clearBooks',()=>{$('findBook').value='';selection='all';shelf()});
}
function remember(){if(active)memory.set(active,{q:q.value,g:group.value,s:scope,id:current})}
function topics(){
 const topics=new Map();
 for(const k of groups[active]){const r=index[k];if(!topics.has(r.g))topics.set(r.g,[]);topics.get(r.g).push(k)}
 const ordered=[...topics].sort(([a],[b])=>a.localeCompare(b));
 group.replaceChildren(new Option(L('All topics','Todos os assuntos'),''));
 $('topicIndex').innerHTML=ordered.map(([g,a],i)=>{
   const text=sub(index[a[0]]),n=count(a)+' / '+a.length;
   group.add(new Option(text+' · '+n,g));
   return '<button class="chapter" data-chapter="'+(i+1)+'"><small>'+n+'</small>'+E(text)+gauge(a)+'</button>'
 }).join('');
 set('topicCount',L('Contents · ','Índice · ')+topics.size+L(' topics',' assuntos'));
}
const questUI=questBoard({L,F,E,label,path,go,volumes});
function view(page,t='',id=''){
 remember();screen=page;active=t;const home=page==='books'&&!t;
 $('guildPage').hidden=page!=='guild';$('libraryView').hidden=page==='guild';
 $('bookcase').hidden=!home;$('reading').hidden=!t;$('trailView').hidden=page!=='progress';$('questView').hidden=page!=='quests';
 $('crumb').hidden=!t;$('shelfWho').hidden=!!t;$('shelfBook').hidden=!t;
 document.querySelectorAll('[data-screen]').forEach(b=>press(b,b.dataset.screen===page));
 set('shelfWho',(notebook.sample?'Demo · ':'')+'@'+profile.user+' · '+L(['Warrior','Dwarf','Elf','Mage','Halfling','Orc','Paladin','Cleric','Bard','Druid','Monk','Gnome','Necromancer','Warlock','Sorcerer','Knight','Alchemist','Samurai','Ninja','Hunter'][data().image],nameOf())+L(' · Level ',' · Nível ')+profile.level);
 let h=page==='quests'?L('Quests','Missões'):t?label(t):home?L('Library','Biblioteca'):L('My journey','Minha jornada');
 set('shelfTitle',h);document.title='DevQuest · '+(page==='guild'?L('Guild','Guilda'):h);
 set('shelfNote',page==='quests'?questUI.subtitle():t?L(volumes[t].en,volumes[t].pt):home?L('Choose a technology to open its grimoire.','Escolha uma tecnologia para abrir seu grimório.'):L('Your public projects, practice and browser checks.','Seus projetos públicos, prática e testes de navegador.'));
 if(home)shelf();
 if(page==='progress')journey();
 if(page==='quests')questUI.render();
 if(t){
   let i=stats.findIndex(s=>s.key===t),a=groups[t];
   $('libraryView').style.setProperty('--ink',stats[i].color);
   $('shelfBook').innerHTML=weapon(i,'mago');
   set('volumeInfo',progress(a)+' · '+percent(a));$('volumeDocs').href=volumes[t].docs;
   set('volumeDocs',label(t)+L(' reference ↗',' · Referência ↗'));
   q.placeholder=L('Search ','Buscar em ')+label(t)+'…';q.setAttribute('aria-label',q.placeholder);
   tech.value=t;topics();const state=id?null:memory.get(t);
   group.value=state?.g||'';scope=state?.s||'all';q.value=state?.q||'';current=id||state?.id||t+'|'+volumes[t].first;
   $('chapters').open=false;update()
 }
 window.scrollTo(0,0)
}
function route(){
 let [page,slug,k]=location.hash.split('/');
 if(page==='#menu')return view('books','HTML','HTML|aria-expanded');
 if(page==='#python')return view('books','Python','Python|len()');
 if(page==='#quests')return view('quests');
 if(page==='#jornada')return view('progress');
 if(page==='#guilda')return view('guild');
 if(page==='#biblioteca'||page==='#library'){
    let t=Object.hasOwn(map,slug)?map[slug]:'',id='';
    try{id=t+'|'+decodeURIComponent(k||'')}catch{}
    return view('books',t,Object.hasOwn(index,id)?id:'')
 }
 view(document.body.dataset.start==='books'?'books':'guild')
}
function go(hash){
 if(location.hash!==hash)history.pushState(null,'',hash);
 route();if(screen!=='guild')$('shelfTitle').focus({preventScroll:true})
}
function sync(){history.replaceState(null,'',path(active,current))}
function update(){
 const words=fold(q.value.trim()).split(/\s+/).filter(Boolean);
 const exact=s=>fold(s).replace(/[<>()]/g,'');
 const score=k=>(words.length&&exact(title(index[k]))===exact(q.value.trim())?50:0)+(seen[k]?4:0)+(saved.has(k)?2:0);
 result=groups[active].filter(k=>{
   const r=index[k];if(group.value&&r.g!==group.value)return false;
   if(scope==='saved'&&!saved.has(k)||scope==='new'&&(seen[k]||r.manual)||scope==='used'&&!seen[k])return false;
   const str=fold([r.k,r.name,r.g,r.pg,r.d,r.pt].join(' '));return words.every(w=>str.includes(w))
 }).sort((a,b)=>score(b)-score(a)||title(index[a]).localeCompare(title(index[b])));
 if(!result.includes(current))current=result[0];
 if(current&&result[0]!==current)result=[current,...result.filter(i=>i!==current)];
 set('matches',F(result.length)+(result.length===1?L(' entry',' ficha'):L(' entries',' fichas')));
 document.querySelectorAll('[data-scope]').forEach(b=>press(b,b.dataset.scope===scope));
 limit=60;hits.scrollTop=0;draw();card()
}
function draw(){
 hits.innerHTML=result.slice(0,limit).map((k,i)=>{
 const r=index[k];
 return '<button data-result="'+i+'" aria-pressed="'+(current===k)+'"><span>'+E(title(r))+'<small>'+E(sub(r))+'</small></span><span class="bookMark" aria-label="'+status(k)+'">'+(saved.has(k)?'★ ':'')+(seen[k]?'✓':r.manual?'·':'○')+'</span></button>'
 }).join('')+(result.length>limit?'<button id="moreResults">'+L('Show more','Mostrar mais')+'</button>':'');
 if(!result.length)hits.textContent=L('No entries found.','Nenhuma ficha encontrada.')
}
function status(k){return seen[k]?L('Used','Já usei'):index[k].manual?L('Reference only','Só consulta'):L('To explore','A explorar')}
function card(){
 const r=index[current],proof=seen[current];
 if(!r){sheet.innerHTML='<h2>'+L('No matches','Sem resultados')+'</h2><button id="resetShelf" class="paperBtn">'+L('Reset filters','Limpar filtros')+'</button>';click('resetShelf',()=>{group.value='';scope='all';q.value='';update();sync()});return}
 const urls=(proof?.links||[]).map(([day,url])=>{
 if(!/^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/(blob|commit)\/[0-9a-f]{40}/.test(url))return '';
 const parts=url.split('/');let file=parts.slice(7).join('/').replace(/#L(\d+)$/,L(' · line ',' · linha ')+'$1');
 try{file=decodeURIComponent(file)}catch{}
 return '<a href="'+E(url)+'" target="_blank" rel="noopener noreferrer">'+E(parts[4]+' / '+(file||'Commit')+' · '+day)+'</a>'
 }).join('');
 const info=pt&&r.pt?r.pt:r.d,tip=pt&&r.pc?r.pc:pt&&r.pt?'':r.c;
 sheet.innerHTML='<div class="bookRow"><span class="entryTitle">'+E(sub(r))+'</span><button id="saveCard" class="paperBtn" aria-pressed="'+saved.has(current)+'">'+(saved.has(current)?L('★ Saved','★ Salvo'):L('☆ Favorite','☆ Favoritar'))+'</button></div><h2 translate="no">'+E(title(r))+'</h2><div class="usage '+(proof?'':'fresh')+'">'+status(current)+(proof?.count?' · '+F(proof.count)+(proof.count===1?L(' match',' registro'):L(' matches',' registros')):'')+' '+E(r.s)+'</div>'+
 '<h3>'+L('What it does','O que faz')+'</h3><p id="description">'+E(info)+'</p>'+(tip?'<p>'+E(tip)+'</p>':'')+
 (pt&&!r.pt?'<a id="translate" translate="no" target="_blank" rel="noopener noreferrer" href="https://translate.google.com/?sl=en&amp;tl=pt&amp;op=translate&amp;text='+encodeURIComponent(info+' '+tip)+'">Traduzir este texto no Google Tradutor ↗</a>':'')+
 '<div class="scriptBox"><div class="bookRow"><small>'+ (r.inspect?L('Example · inspect the API','Exemplo · consultar a API'):L('Usage example','Exemplo de uso'))+'</small><button class="paperBtn" id="copySyntax">'+L('Copy','Copiar')+'</button></div><pre translate="no"><code>'+E(r.e)+'</code></pre></div>'+
 '<div id="tryCode"></div>'+(r.sig?'<details><summary>'+L('Syntax','Sintaxe')+'</summary><pre translate="no">'+E(r.sig)+'</pre></details>':'')+
 '<p><a href="'+E(r.u)+'" target="_blank" rel="noopener noreferrer">'+L('Read the full reference','Consultar a referência completa')+' ↗</a></p>'+
 '<h3>'+L('In your projects','Nos seus projetos')+'</h3><div class="examples">'+(urls||'<p>'+(proof?L('Detected in your public history.','Detectado no histórico público.'):r.manual?L('Git history does not reliably capture this activity.','O Git não registra essa atividade de forma confiável.'):L('No match in the commits analyzed so far.','Sem registro nos commits analisados até agora.'))+'</p>')+'</div>'+
 '<div class="bookRow" style="margin-top:18px"><button class="paperBtn" id="copyPage">'+L('Copy link','Copiar link')+'</button><button class="paperBtn" id="seeMore">'+L('Next entry →','Próxima ficha →')+'</button></div>';
 $('copyPage').hidden=location.protocol==='file:';
 for(const [id,v] of [['copySyntax',r.e],['copyPage',new URL(path(active,current),location.href).href]])click(id,async e=>{
  try{await navigator.clipboard.writeText(v);e.target.textContent=L('Copied','Copiado')}catch{const a=document.createElement('textarea');a.value=v;e.target.after(a);a.select();e.target.hidden=true}
 });
 click('saveCard',()=>{if(saved.has(current))saved.delete(current);else saved.add(current);let ok=true;try{localStorage.setItem(storage,JSON.stringify([...saved]))}catch{ok=false}update();sync();if($('saveCard')){$('saveCard').focus({preventScroll:true});if(!ok)set('saveCard',L('Session only','Só nesta sessão'))}});
 $('seeMore').disabled=result.length<2;click('seeMore',()=>choose((result.indexOf(current)+1)%result.length,true));
 demo()
}
function choose(i,jump=false){
 current=result[i];limit=Math.max(limit,i+1);draw();card();sync();
 const item=hits.children[i];hits.scrollTop=item.offsetTop-hits.children[0].offsetTop;
 if(jump||innerWidth<=820){sheet.focus({preventScroll:true});sheet.scrollIntoView({block:'start'})}else item.focus({preventScroll:true})
}
function demo(){
 const box=$('tryCode');
 function play(v){box.innerHTML='<div class="playroom">'+v+'</div>'}
 if(['CSS|max-width','CSS|gap','CSS|padding','CSS|width'].includes(current)){
  const k=index[current].k,wide=k.includes('width');
  play('<label for="amount">'+L('Try it','Experimente')+' · <span id="amountText"></span></label><input id="amount" type="range" min="'+(wide?40:0)+'" max="'+(wide?100:34)+'" value="'+(wide?70:12)+'"><div class="stageBox" id="surface"><span>A</span><span>B</span><span>C</span></div>');
  $('amount').oninput=()=>{let v=$('amount').value+(wide?'%':'px');$('surface').style.setProperty(k,v);set('amountText',k+': '+v)};$('amount').oninput()
 }else if(current==='HTML|aria-expanded'||['Testing|Playwright','Testing|keyboard.press()','Testing|toBeFocused()'].includes(current)){
  play('<p>'+L('Try Enter, Tab, then Escape. Watch the focus return.','Use Enter, Tab e Escape. Observe a volta do foco.')+'</p><button class="paperBtn" id="pwMenu" aria-expanded="false" aria-controls="pwPanel">Menu</button><div id="pwPanel" hidden><a href="#biblioteca/html">HTML</a></div><output id="state" aria-live="polite">aria-expanded="false"</output>');
  function toggle(on){$('pwMenu').setAttribute('aria-expanded',String(on));$('pwPanel').hidden=!on;set('state','aria-expanded="'+on+'"');if(!on)$('pwMenu').focus()}
  click('pwMenu',()=>toggle($('pwPanel').hidden));box.onkeydown=e=>{if(e.key==='Escape')toggle(false)}
 }else if(current==='Python|len()'){
   play('<label>'+L('Edit the text','Edite o texto')+'<input id="word" maxlength="100" value="Python"></label><output id="wordSize"></output>');
   $('word').oninput=()=>set('wordSize','len('+JSON.stringify($('word').value)+') = '+Array.from($('word').value).length);$('word').oninput()
 }else if(current==='Python|range()'){
   play('<label>'+L('Change the step','Altere o passo')+'<input id="stepSize" type="range" min="1" max="5" value="2"></label><output id="rangeResult"></output>');
   $('stepSize').oninput=()=>{let a=[],s=+$('stepSize').value;for(let n=1;n<11;n+=s)a.push(n);set('rangeResult','list(range(1, 11, '+s+')) = ['+a.join(', ')+']')};$('stepSize').oninput()
 }else if(current==='CSS|justify-content'){
   play('<select id="justify" aria-label="justify-content"><option>space-between</option><option>center</option><option>space-around</option><option>flex-end</option></select><div id="flexDemo" class="stageBox"><span>A</span><span>B</span><span>C</span></div>');
   $('justify').onchange=()=>$('flexDemo').style.justifyContent=$('justify').value;$('justify').onchange()
 }
}
function journey(){
 const metrics=[['XP',F(profile.points)],[L('Resources used','Recursos usados'),F(count(rows))],[L('Browser checks','Testes'),checks.filter(c=>c.ok).length+' / '+checks.length],[L('Active days · 28 days','Dias ativos · 28 dias'),profile.active],[L('Level','Nível'),profile.level]];
 $('trailView').innerHTML='<div class="metrics">'+metrics.map(([k,v])=>'<div class="metric">'+k+'<strong>'+v+'</strong></div>').join('')+'</div><div class="journalPanel"><h2>'+L('Browser checks','Testes no navegador')+'</h2>'+checks.map(c=>'<p>'+E((c.ok?'✓ ':'○ ')+c.name+' · '+L(c.test.replace('Teclado','Keyboard').replace('Metadados','Metadata'),c.test)+' · '+L(c.test==='Teclado'?'Tab, Enter, Shift+Tab, Escape and focus return':c.test==='Metadados'?'Title, language and description':(c.ok?'No horizontal overflow':'Check horizontal overflow'),c.note))+'</p>').join('')+'</div><div class="journalPanel"><h2>'+L('Explore by technology','Exploração por tecnologia')+'</h2><div class="catalogGrid">'+[...stats].sort((a,b)=>ratio(groups[b.key])-ratio(groups[a.key])).map(s=>'<div><button data-browse="'+s.key+'" class="trailBtn"><div class="bookRow"><b>'+label(s.key)+'</b>'+percent(groups[s.key])+'</div><span style="--ink:'+s.color+'">'+gauge(groups[s.key])+'</span><small>'+progress(groups[s.key])+' · '+F(s.xp)+' XP</small></button><p>'+ (s.lv===10?L('Complete','Concluída'):L('Quest ','Missão ')+roman[s.lv]+' · '+E(pt?s.tasks[s.lv]:volumes[s.key].quests?.[s.lv]||label(s.key)))+'</p><small>'+(s.lv===10?'':Math.max(0,xp[s.lv]-s.xp)+' XP · '+(s.proof.includes(s.lv+1)?L('Evidence found','Evidência encontrada'):L('Pending','Pendente')))+'</small></div>').join('')+'</div></div>';
 $('trailView').insertAdjacentHTML('beforeend',questUI.panel('journey',L('Courses and milestones','Cursos e marcos')));
 document.querySelectorAll('[data-browse]').forEach(button=>{
   const a=document.createElement('a');
   a.href='#quests/'+volumes[button.dataset.browse].slug;
   a.textContent=L('View quests','Ver missões');a.style.display='block';
   button.parentElement.append(a);
 });
 document.querySelectorAll('[data-browse]').forEach(b=>b.onclick=()=>go(path(b.dataset.browse)))
}
document.querySelectorAll('[data-screen]').forEach(b=>b.onclick=()=>go({books:'#biblioteca',guild:'#guilda',progress:'#jornada',quests:questUI.last()}[b.dataset.screen]));
document.querySelectorAll('[data-lang]').forEach(b=>b.onclick=()=>{
 pt=b.dataset.lang==='pt';try{localStorage.setItem('dq.locale',pt?'pt':'en')}catch{}
 const y=window.scrollY;ui();view(screen,active);window.scrollTo(0,y)
});
$('findBook').oninput=shelf;$('findBook').onkeydown=e=>{if(e.key==='Enter')$('bookGrid').querySelector('a')?.click()};
click('kinds',e=>{if(e.target.dataset.kind){selection=e.target.dataset.kind;shelf()}});
click('topicIndex',e=>{const b=e.target.closest('button');if(!b)return;group.selectedIndex=+b.dataset.chapter;q.value='';scope='all';current='';$('chapters').open=false;update();sync();q.focus()});
click('scopes',e=>{if(e.target.dataset.scope){scope=e.target.dataset.scope;update();sync()}});
click('hits',e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='moreResults'){let k=limit;limit+=60;draw();hits.children[k].focus()}else choose(+b.dataset.result)});
tech.onchange=()=>go(path(tech.value));group.onchange=q.oninput=()=>{current='';update();sync()};q.onkeydown=e=>{if(e.key==='Enter'&&result.length)choose(0,true)};
$('libraryView').addEventListener('click',e=>{const a=e.target.closest('a[href^="#biblioteca"]');if(a&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey&&e.button===0){e.preventDefault();go(a.hash)}});
window.addEventListener('hashchange',route);ui();route();
})();

