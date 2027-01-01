// Read-only RPG views. Use the same gates, counters and proof as the generator.
function questBoard({L,F,E,label,path,go,volumes}){
 const root=$('questView'),log=notebook.log;
 let selected=profile.focus,part='log',filter='all';
 const slug=i=>volumes[stats[i].key].slug;
 const route=i=>'#quests/'+slug(i);
 const url=p=>p==='log'?route(selected):'#quests/'+p;
 const task=(s,j)=>E(L(volumes[s.key].quests[j],s.tasks[j]));
 const done=stats.reduce((n,s)=>n+s.lv,0);
 const subtitle=()=>L(`${done} of ${stats.length*10} quests completed across ${stats.length} technologies.`,`${done} de ${stats.length*10} missões concluídas em ${stats.length} tecnologias.`);
 const meter=(a,b)=>`<span class="gauge"><i style="width:${Math.min(100,100*a/b)}%"></i></span>`;
 const panel=(id,title)=>`<details class="qChart"><summary>${title}</summary><div tabindex="0" role="region" aria-label="${title}"><img loading="lazy" src="${art[id]}" alt="${title}"></div></details>`;
 const evidence=ok=>ok?L('Evidence recorded','Evidência registrada'):L('Evidence pending','Falta evidência');
 const left=n=>n>0?F(n)+L(' XP to go',' XP restantes'):L('XP ready','XP suficiente');
 function note(s,j){
  const tips={
   'HTML7':L('Use Tab and Shift+Tab to navigate. Open the menu with Enter, close it with Escape and check where focus returns.','Navegue com Tab e Shift+Tab. Abra o menu com Enter, feche com Esc e confira para onde o foco voltou.'),
   'HTML8':L('Set the page language with lang, write a descriptive title and add a meta description to the published page.','Defina o idioma com lang, escreva um título descritivo e inclua uma meta description na página publicada.'),
   'CSS7':L('Use display: grid with two columns and check the layout on a narrow screen.','Use display: grid com duas colunas e confira o resultado em uma tela estreita.'),
   'Python5':L('Publish a working tool of your own. Include an example input, the command and the expected output in the README.','Publique uma ferramenta sua que funcione. Mostre no README uma entrada, o comando e a saída esperada.')
  };
  if(j===10)return L('All ten stages unlocked.','As dez etapas estão liberadas.');
  if(s.proof.includes(j+1))return L('This milestone is recorded. Keep practicing to reach the XP target.','Este marco já foi registrado. Continue praticando para atingir a meta de XP.');
  return tips[s.key+(j+1)]||L('Practice this skill in a project. Some milestones also need a recorded project or course.','Pratique em um projeto. Alguns marcos também dependem do registro de um projeto ou curso.');
 }
 function trail(){
  const s=stats[selected],j=s.lv;
  const header=`<div class="qHero" style="--ink:${s.color}"><div class="qArt" aria-hidden="true">${weapon(selected)}</div>
   <div class="qLead"><strong>${E(label(s.key))} · ${j}/10 · ${F(s.xp)} XP</strong>
   <h2>${j===10?L('Track complete','Trilha concluída'):L('Next','Próxima')+' · '+roman[j]+' · '+task(s,j)}</h2>
   <p>${note(s,j)}</p>${j===10?'':`<b>${left(xp[j]-s.xp)} · ${evidence(s.proof.includes(j+1))}</b>`}</div>
   <div class="qTools"><a href="${path(s.key)}">${L('Open library','Abrir biblioteca')}</a><button data-gear="${selected}">${L('View equipment','Ver equipamento')}</button></div></div>`;
  const options=stats.map((v,i)=>`<option value="${i}" ${i===selected?'selected':''}>${E(label(v.key))} · ${v.lv}/10</option>`).join('');
  const rows=roman.map((r,k)=>{
   const ok=k<j,next=k===j,proof=s.proof.includes(k+1);
   return `<li class="qLine ${ok?'won':next?'now':''}" ${next?'aria-current="step"':''}><b>${r}</b><strong>${task(s,k)}</strong><span>${F(xp[k])} XP</span><em>${ok?L('✓ Completed','✓ Concluída'):next?L('Next','Próxima'):L('Locked','Bloqueada')}</em>${ok?'':`<small>${left(xp[k]-s.xp)} · ${evidence(proof)}</small>`}</li>`
  }).join('');
  return `<div class="qHeading"><h2>${L('Technology track','Trilha por tecnologia')}</h2><label>${L('Technology','Tecnologia')} <select id="qTech">${options}</select></label></div>${header}
  <p class="qNote">${L('Complete each stage in order. You need both the XP target and evidence of the task. Library coverage is tracked separately.','Conclua as etapas em ordem. Cada uma exige XP suficiente e evidência da tarefa. A cobertura da biblioteca é contada à parte.')}</p>
  <ol class="qList">${rows}</ol>`+panel('quests',L('Overview of active quests','Visão geral das missões ativas'));
 }
 function attributes(){
  const ordered=[...stats].sort((a,b)=>log.ranked.includes(a.key)?(log.ranked.includes(b.key)?log.ranked.indexOf(a.key)-log.ranked.indexOf(b.key):-1):log.ranked.includes(b.key)?1:b.lv-a.lv||b.xp-a.xp);
  return `<h2>${L('Attributes','Atributos')}</h2><div class="qGrid">${ordered.map(s=>{
   const j=s.lv,i=stats.indexOf(s);
   return `<a class="qSkill" style="--ink:${s.color}" href="${route(i)}"><span class="qIcon" aria-hidden="true">${weapon(i)}</span>
   <span><strong>${E(label(s.key))} · ${j}/10</strong><small>${F(s.xp)} XP ${j<10?' / '+F(xp[j])+' XP':''}</small></span>
   ${meter(j,10)}<span>${j?L('Last','Última')+' · '+task(s,j-1):L('No milestone yet','Sem marcos ainda')}</span>
   <b>${j<10?L('Next','Próxima')+' · '+task(s,j):L('All stages complete','Trilha concluída')}</b></a>`
  }).join('')}</div>`+panel('attributes',L('Ranked technologies','Tecnologias no ranking'))+panel('support',L('Additional skills','Outras habilidades'))+panel('tree',L('Skill constellations','Constelações de habilidades'));
 }
 const gatesPT=['Conclua um curso e publique um repositório','Publique um projeto original','Publique um projeto interativo e responsivo','Use uma API em um projeto','Use um banco de dados','Publique um aplicativo full stack','Publique um projeto em equipe','Tenha uma contribuição externa aceita','Mantenha um aplicativo com usuários reais','Mantenha um aplicativo público com testes, documentação e usuários'];
 function gate(n,en){
  const pt=n%10===0?gatesPT[n/10-1]:n%3===1?'Some '+Math.floor(n/2)+' níveis nas habilidades':n%3===2?'Alcance '+n+' dias ativos':'Conquiste '+Math.floor(n/3)+' medalhas';
  return E(L(en,pt));
 }
 function levels(){
  const n=profile.level+1,row=log.levels[n-2];
  const status=ok=>ok?L('Goal met','Meta cumprida'):L('Goal pending','Meta pendente');
  const summary=row?`<p>${L('Next level','Próximo nível')} · ${n} · ${F(row[0])} XP · ${left(row[0]-profile.points)}</p><strong>${gate(n,row[2])} · ${status(row[1])}</strong>`:`<p>${L('Maximum level','Nível máximo')}</p>`;
  let ranges='';
  for(let a=1;a<=100;a+=10){
   const items=Array.from({length:10},(_,i)=>{
    const lv=a+i,[cost,ok,text]=log.levels[lv-2]||[0,true,''];
    return `<li class="${lv===n?'now':''}"><b>${lv}</b><span>${lv===1?L('Starting level','Nível inicial'):gate(lv,text)}</span><small>${F(cost)} XP · ${lv<=profile.level?L('Reached','Alcançado'):status(ok)}</small></li>`
   });
   ranges+=`<details class="qRange" ${n>=a&&n<a+10?'open':''}><summary>${L('Levels','Níveis')} ${a}–${a+9}</summary><ol>${items.join('')}</ol></details>`;
  }
  return `<div class="qHero" style="--ink:var(--gold)"><div class="qLead"><h2>${L('Level','Nível')} ${profile.level} · ${F(profile.points)} XP</h2>${summary}</div>
  <div class="qTools"><button data-gear="${selected}">${L('Explore gear in Guild','Ver itens na Guilda')}</button></div></div>`+
   panel('armory',L('Equipment by technology','Equipamentos por tecnologia'))+panel('evolution',L('Character and companion evolution','Evolução do personagem e do companheiro'))+panel('levels',L('Level progression chart','Gráfico de progressão de nível'))+`<h2 class="qBlock">${L('Level requirements','Requisitos por nível')}</h2>${ranges}`;
 }
 const badgePT='Altere um arquivo de código monitorado|Commits públicos|Projetos publicados|Cursos ou módulos concluídos|Nível em Python|Nível em CSS|Nível em JavaScript|Nível em HTML|Nível em SQL|Nível em Java|Nível em GitHub|Commits públicos|Linhas de texto adicionadas|Projetos registrados como publicados|Tecnologias no ranking|Habilidades com nível|Blocos de sete dias seguidos|Melhor sequência de dias ativos|Total de dias ativos|Melhor sequência de semanas ativas|Cursos ou módulos concluídos|Contribuições externas aceitas|Inicie uma graduação|Documente um projeto|Conclua um miniprojeto|Finalize um exercício|Resolva um desafio|Publique testes de um projeto|Crie um layout responsivo|Crie um projeto multilíngue|Use uma API|Conecte um banco de dados|Conclua um projeto em equipe|Entregue um projeto a um cliente|Obtenha uma certificação|Conclua um semestre|Publique um projeto full stack|Consiga seu primeiro emprego em tecnologia|Trabalhe remotamente em tecnologia|Mantenha um projeto|Oriente outro desenvolvedor|Conclua uma graduação|Trabalhe com outros países|Publique para usuários reais|Aplicativo público original com usuários, documentação, testes e manutenção|Documente uma correção difícil|Refatore preservando o comportamento|Crie sem tutorial|Automatize uma tarefa manual|Volte após uma pausa de 30 dias'.split('|');
 function medals(){
  const groups=L(['Common','Uncommon','Rare','Epic','Legendary','Mythic','Secret'],['Comum','Incomum','Rara','Épica','Lendária','Mítica','Secreta']);
  const items=log.badges.map(([category,desc,title,count,targets,tier,r],i)=>{
   if((filter==='won'&&!tier)||(filter==='locked'&&tier))return '';
   const secret=r===6&&!tier, full=tier===targets.length;
   const progress=full?L('Complete','Completa'):F(count)+' / '+F(targets[tier]);
   return `<details class="qMedal ${tier?'won':''}"><summary><span>${secret?'???':E(title)}</span><small>${groups[r]} · ${secret?L('Reveal','Revelar'):progress}</small></summary><p>${secret?E(title)+' · ':''}${E(L(desc,badgePT[i]||desc))}</p><small>${L('Tier','Etapa')} ${tier}/${targets.length} · ${L('Targets','Metas')} ${targets.map(F).join(' / ')}</small></details>`
  }).join('');
  return `<div class="qHeading"><h2>${L('Achievements','Conquistas')} · ${profile.badges}/${log.badges.length}</h2>
   <select id="qStatus" aria-label="${L('Filter achievements','Filtrar conquistas')}">${[['all',L('All','Todas')],['won',L('Unlocked','Desbloqueadas')],['locked',L('Locked','Bloqueadas')]].map(([k,label])=>`<option value="${k}" ${k===filter?'selected':''}>${label}</option>`).join('')}</select></div>
   <p>${L('Open a medal to see its requirements. Opening a secret medal reveals its name.','Abra uma medalha para ver os requisitos. Abrir uma medalha secreta revela o nome dela.')}</p>
   <div class="qGrid">${items||L('No medals in this filter.','Nenhuma medalha neste filtro.')}</div>`+panel('badges',L('All medals by rarity','Medalhas por raridade'));
 }
 function render(){
  const [,key]=location.hash.split('/');
  const i=stats.findIndex((s,i)=>slug(i)===key);
  if(i>=0)selected=i;
  const pages=[['log',L('Quest log','Diário'),trail],['attributes',L('Attributes','Atributos'),attributes],['levels',L('Levels & gear','Níveis e itens'),levels],['achievements',L('Achievements','Conquistas'),medals]];
  const page=pages.find(([k])=>k===key)||pages[0];part=page[0];
  root.innerHTML=`<nav class="qNav" aria-label="${L('Quest sections','Seções de missões')}">${pages.map(([p,t])=>`<a href="${url(p)}" ${p===part?'aria-current="page"':''}>${t}</a>`).join('')}</nav>`+page[2]();
 }
 root.addEventListener('change',e=>{
  if(e.target.id==='qTech'){go(route(+e.target.value));$('qTech').focus({preventScroll:true})}
  if(e.target.id==='qStatus'){filter=e.target.value;render();$('qStatus').focus({preventScroll:true})}
 });
 root.addEventListener('click',e=>{
  const a=e.target.closest('a[href^="#quests"]'),gear=e.target.closest('button[data-gear]');
  if(a&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey){e.preventDefault();go(a.hash)}
  if(gear){switchTech(+gear.dataset.gear);go('#guilda');focusAt('journey','start')}
 });
 return {render,subtitle,panel,last:()=>url(part)};
}
