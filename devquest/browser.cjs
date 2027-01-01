// Run in an isolated, read-only CI job. No credentials, form submissions or external hosts.
const fs = require('node:fs'), path = require('node:path');
const { chromium } = require('playwright');
const user = process.env.GITHUB_REPOSITORY_OWNER || 'Developer';
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname,'progresso.json'),'utf8').replace(/^\uFEFF/,''));
const fixture = process.argv[2] === '--fixture' ? fs.realpathSync(process.argv[3]) : null;
const results=[];
const pages = cfg.projetos.filter(p=>p.testes_navegador!==false && !p.planejado && p.url && (p.tecnologias_praticadas||p.tecnologias).includes('HTML')
  && p.marcos.includes('original') && /^[a-z0-9-]+$/i.test(user) &&
  p.url.toLowerCase().startsWith('https://'+user.toLowerCase()+'.github.io/') &&
  /^\/(?:[a-zA-Z0-9_.-]+\/)?$/.test(new URL(p.url).pathname)).slice(0,4);

async function run(browser,project){
  const pageUrl=new URL(project.url), name=pageUrl.pathname.split('/')[1]||pageUrl.hostname;
  const note=(test,ok,detail)=>results.push({name,test,ok,note:detail});
  const context=await browser.newContext({serviceWorkers:'block',acceptDownloads:false,
    viewport:{width:360,height:800},reducedMotion:'reduce'});
  let blocked=false;
  await context.routeWebSocket('**/*',ws=>ws.close());
  await context.route('**/*',async route=>{
    const req=route.request(), u=new URL(req.url());
    if(req.method()!=='GET'||u.origin!==pageUrl.origin||!u.pathname.startsWith(pageUrl.pathname)||
       !['document','script','stylesheet','image','font'].includes(req.resourceType())){
      if(['stylesheet','script','font'].includes(req.resourceType()))blocked=true;
      return route.abort()
    }
    if(!fixture)return route.continue();
    const relative=decodeURIComponent(u.pathname.slice(pageUrl.pathname.length));
    try{
      const file=fs.realpathSync(path.join(fixture,relative||'index.html'));
      if(!file.startsWith(fixture+path.sep))return route.abort();
      return route.fulfill({path:file})
    }catch{return route.abort()}
  });
  const page=await context.newPage();
  page.setDefaultTimeout(3500);
  page.on('popup',p=>p.close());
  try{
    const res=await page.goto(pageUrl.href,{waitUntil:'load',timeout:18000});
    if(!res?.ok()||new URL(page.url()).origin!==pageUrl.origin)throw Error('page');
    const hasMeta=await page.evaluate(()=>!!(document.title.trim()&&document.documentElement.lang.trim()&&document.querySelector('meta[name="description" i]')?.content.trim()));
    note('Metadados',hasMeta,hasMeta?'Título, idioma e descrição presentes':'Confira title, lang e meta description');
    for(const width of [360,768,1280]){
      await page.setViewportSize({width,height:800});
      const extra=await page.evaluate(async()=>{
        await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())));
        return Math.max(0,document.documentElement.scrollWidth-document.documentElement.clientWidth)
      });
      note('Layout '+width+' px',extra===0,extra?'Excesso horizontal de '+extra+' px':'Sem rolagem horizontal')
    }
    await page.setViewportSize({width:360,height:800});
    const button=page.locator('header button[type=button][aria-expanded][aria-controls]:visible,nav button[type=button][aria-expanded][aria-controls]:visible').first();
    if(!await button.count()){note('Teclado',false,'Cenário não aplicável a este menu');return}
    const visibleFocus=()=>page.evaluate(()=>{
      const el=document.activeElement,cs=getComputedStyle(el);
      return el.matches(':focus-visible') && (cs.outlineStyle!=='none'&&parseFloat(cs.outlineWidth)>0&&cs.outlineColor!=='rgba(0, 0, 0, 0)' ||cs.boxShadow!=='none')
    });
    const press=k=>page.keyboard.press(k);
    const focused=()=>button.evaluate(el=>el===document.activeElement);
    const menuOpen=()=>button.evaluate(b=>{
      const menu=document.getElementById(b.getAttribute('aria-controls'));
      return b.getAttribute('aria-expanded')==='true' && menu?.getClientRects().length>0
    });
    for(let i=0;i<25&&!await focused();i++)await press('Tab');
    if(!await focused()||!await visibleFocus())throw Error('focus');
    await press('Enter');
    if(!await menuOpen())throw Error('open');
    const inPanel=()=>button.evaluate(b=>document.getElementById(b.getAttribute('aria-controls')).contains(document.activeElement));
    await press('Tab');
    if(!await inPanel()||!await visibleFocus())throw Error('link');
    await press('Shift+Tab');
    if(!await focused())throw Error('reverse');
    await press('Tab');
    if(!await inPanel())throw Error('forward');
    await press('Escape');
    if(!await focused()||!await visibleFocus()||await button.getAttribute('aria-expanded')!=='false'||!await button.evaluate(b=>!document.getElementById(b.getAttribute('aria-controls')).getClientRects().length))throw Error('close');
    note('Teclado',true,'Tab, Enter, Shift+Tab, Escape, indicador de foco e retorno ao botão')
  }catch(e){
    const reason={page:'Página indisponível',focus:'Foco no botão',open:'Abertura com Enter',link:'Foco dentro do menu',reverse:'Volta com Shift+Tab',forward:'Avanço com Tab',close:'Fechamento e retorno com Escape'};
    note('Teclado',false,reason[e.message]||'Não foi possível verificar o menu')
  }finally{
    if(blocked) for(const row of results)if(row.name===name&&row.test.startsWith('Layout'))row.note+=' (sem recursos externos)';
    await context.close();
  }
}
(async()=>{
  if(pages.length){
    const browser=await chromium.launch({headless:true,chromiumSandbox:!fixture,...(!fixture ? {channel:'chrome'} : process.env.DQ_CHROME ? {executablePath:process.env.DQ_CHROME} : {})});
    try{for(const project of pages)await run(browser,project)}finally{await browser.close()}
  }
  fs.writeFileSync('browser.json',JSON.stringify(results));
  console.log(results)
})().catch(e=>{console.error(e.message.slice(0,200));process.exitCode=1});
