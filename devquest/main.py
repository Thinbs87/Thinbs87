"""DevQuest. Run from the repository root with --demo or GH_TOKEN."""
from pathlib import Path
import json, sys, math, subprocess, re, os
from collections import Counter,defaultdict
from html import escape
from datetime import timedelta
import snake as s
import guild
import art
import guild_view
from discovery import Journal, parse_html, scan, INDEX
journal=Journal()
from scoring import python_proof, scored_projects
from art import tile,stages,inks
from snake import today, first, activity, days, user

base=Path(__file__).parent
cfg=json.loads((base/'progresso.json').read_text(encoding='utf-8-sig'))
player=guild.choose(cfg)
trails={}
gear={}
for row in (base/'trilhas.txt').read_text(encoding='utf-8-sig').splitlines():
    tech,item,*quests=row.split('|')
    assert len(quests)==10,tech
    trails[tech]=quests
    gear[tech]=guild_view.weapon(player,tech)
exts=dict(zip('html htm css py js mjs cjs jsx ts tsx sql java'.split(),
    'HTML HTML CSS Python JavaScript JavaScript JavaScript JavaScript TypeScript TypeScript SQL Java'.split()))
proof=defaultdict(set)
for t,ids in cfg['missoes_comprovadas'].items():
    assert t in trails and all(1<=n<=10 for n in ids)
    proof[t].update(ids)
signals={
'HTML':[r'<html\b|<!doctype html',r'<a\b.+<img\b.+<[uo]l\b',r'<main\b.+</main>',r'<form\b.+<input\b.+</form>'],
'CSS':[r'\{[^}]*:',r'color\s*:.+font-',r'(margin|padding)\s*:',r'position\s*:.+background',None,r'display\s*:\s*flex',r'display\s*:\s*grid',r'@media\s*[^(]*\('],
'JavaScript':[r'console\.|document\.',r'\b(const|let|var) ',r'\b(for|while) .+if\b',r'addeventlistener\(',None,r'(function|=>).+\[',r'fetch\(',r'await .+catch'],
'Java':[r'class ',r'\bint ',r'\bif\s*\(',r'void '],
'SQL':[r'select ',r'where ',r'group by',r'join '],
'TypeScript':[r':\s*(string|number|boolean)',r'interface '],
'React':[r'react.+return',r'\bprops\b',r'useState\(',r'onClick='],
'Node.js':[r'node:|require\(',r'module.exports|exports\.'],
'Testing':[r'\b(test_|describe\(|it\()',r'\bassert'],
'Accessibility':[r'<img[^>]+alt=',r'<label[^>]+for=',r'<main\b']}
has_readme=False
def inspect(folder,path,name):
    global has_readme
    if path.lower()=='readme.md':has_readme=True
    ext=Path(path).suffix.lower()[1:]
    if ext not in exts: return
    obj='HEAD:'+path
    size=subprocess.run(['git','cat-file','-s',obj],cwd=folder,capture_output=True)
    if size.returncode or int(size.stdout)>350000: return
    body=subprocess.run(['git','cat-file','blob',obj],cwd=folder,capture_output=True).stdout.decode('utf8','ignore')
    if ext=='py':
        proof['Python'].update(python_proof(body))
    if ext in ('html','htm'):
        page=parse_html(body)
        if len(page.meta)==3:
            proof['HTML'].add(8)
    if ext=='css':
        clean=re.sub(r'/\*.*?\*/','',body,flags=re.S)
        if '@keyframes' in clean and 'prefers-reduced-motion' in clean:
            proof['CSS'].add(9)
    body=body.lower()
    for t in [exts[ext]]+({'html':['Accessibility'],'js':['Node.js','React','Testing'],'jsx':['React'],'tsx':['React'],'py':['Testing']}.get(ext,[])):
        for i,p in enumerate(signals.get(t,[]),1):
            if not p:continue
            # Allow required elements in any order, even in separate files.
            parts_rx = p.split('.+') if t in ('HTML','CSS') else [p]
            for part in parts_rx:
                if re.search(part.replace('.+', '.{1,3000}'),body,re.I|re.S): found[t,i].add(part)
            if set(parts_rx)<=found[t,i]:
                proof[t].add(i)
inspect.history=journal.history
found=defaultdict(set)
hours=Counter()
sample='--demo' in sys.argv
out=Path('demo' if sample else 'public')
out.mkdir(exist_ok=True)
statefile=out/'record.json'
old=json.loads(statefile.read_text()) if statefile.exists() and not sample else {}
revision=cfg.get('revisao_pontuacao',0)
if not isinstance(revision,int) or revision<old.get('revision',0):
    raise ValueError('revisao_pontuacao deve ser um inteiro e não pode diminuir')
# The previous output commit stays in Git. Rebuild once, then resume high-water marks.
if revision>old.get('revision',0):
    print('Recalculating from eligible history, revision', revision)
    old={}
if sample:
    has_readme=True
    s.demo()
    for t,n in [('Python',3),('HTML',4),('CSS',4),('JavaScript',2),('Accessibility',2)]:
        proof[t].update(range(1,n+1))
    import random
    hours.update(random.Random(42).choices(range(8,23),weights=[2,3,3,6,4,2,1,3,4,2,5,4,2,2,1],k=activity.total()))
else:
    s.guild_only = {n.lower() for n in cfg.get('repos_da_guilda', [])}
    s.collect({n.lower() for n in cfg['ignorar_repos']},inspect,hours)
checks=[]
if not sample and os.getenv("DQ_CHECKS"):
    checks=json.loads(Path(os.environ["DQ_CHECKS"]).read_text(encoding="utf8"))
    checks=[r for r in checks if isinstance(r,dict) and type(r.get("ok")) is bool and
            all(isinstance(r.get(k),str) for k in ("name","note","test"))][:30]
    for row in checks:
        if row["ok"] and row["test"]=="Teclado":
            proof["HTML"].add(7)
            proof["Accessibility"].add(6)
        if row["ok"] and row["test"]=="Metadados":
            proof["HTML"].add(8)
if sample:
    for path,code in [('demo.html','<main><nav><button aria-expanded="false">Menu</button></nav></main>'),
                      ('demo.css','main { width:100%; max-width:960px; display:flex; gap:12px; }'),
                      ('demo.py','trilhas = ["HTML"]\nprint(len(trilhas))')]:
        scan(path,code,lambda t,k,n:journal.add(t,k))
        journal.files.add(('demo',path))
if any(c[0]=='Python Mundo 1' for c in cfg['cursos_concluidos']):proof['Python'].add(1)
if any(c[0]=='Lógica de Programação' for c in cfg['cursos_concluidos']):proof['Logic'].update([1,2,3])
if activity:
    proof['Git'].add(1)
    proof['GitHub'].add(1)
    if has_readme:proof['GitHub'].add(2)
for t,ids in old.get('proof',{}).items(): proof[t].update(ids)
for repo in sorted(s.published_repos):
    journal.add('GitHub','Pages')
team=0
if not sample and os.getenv('GH_TOKEN') and os.getenv('GITHUB_ACTIONS')=='true':
    from urllib.error import URLError
    from itertools import islice
    try:
        for event in islice(s.pages('users/'+user+'/events/public?'),300):
            if event.get('type')=='PullRequestEvent' and event.get('payload',{}).get('action')=='opened':
                team+=1
            if event.get('type')=='CreateEvent':
                kind=event.get('payload',{}).get('ref_type')
                if kind=='branch':
                    proof['Git'].add(3)
                if kind=='tag':
                    proof['Git'].add(7)
                    journal.add('Git','tag')
            if event.get('type')=='IssuesEvent' and event.get('payload',{}).get('action')=='opened':
                proof['GitHub'].add(3)
            if event.get('type')=='PullRequestReviewEvent':
                proof['GitHub'].add(7)
            if event.get('type')=='ReleaseEvent' and event.get('payload',{}).get('action')=='published':
                proof['GitHub'].add(5)
    except (URLError,TimeoutError,OSError):
        team=None
    if team:
        proof['GitHub'].add(4)
        journal.add('GitHub','Pull request')
elif not sample:
    team=None
rules={
 ('CSS','display: flex'):[('CSS',6)], ('CSS','display: grid'):[('CSS',7)],
 ('CSS','@media'):[('CSS',8)], ('JavaScript','addEventListener()'):[('JavaScript',4)],
 ('JavaScript','fetch()'):[('JavaScript',7)], ('Accessibility','Movimento reduzido'):[('Accessibility',8)],
 ('GitHub','Actions'):[('GitHub',6)], ('GitHub','Pages'):[('GitHub',8)],
 ('SQL','JOIN'):[('SQL',4)],
 ('React','useState()'):[('React',3)], ('Java','interface'):[('Java',6)],
 ('Logic','Decisão'):[('Logic',3)], ('Logic','Repetição'):[('Logic',4)],
 ('Logic','Sequência'):[('Logic',1)], ('Testing','assert'):[('Testing',2)],
 ('REST','GET'):[('REST',1)], ('REST','POST'):[('REST',1)],
}
for (t,k),steps_found in rules.items():
    if t+'|'+k in journal.evidence:
        for trail,step in steps_found:
            proof[trail].add(step)
courses=cfg['cursos_concluidos']
projects=list(scored_projects(cfg['projetos'], user, set() if sample else s.published_repos))
events=cfg['eventos']
bonus=dict(exercise=10,challenge=30,certificate=1500,semester=2000,degree=10000,pr=100,external=500,
           mini=150,published=500,docs=150,responsive=200,api=300,database=400,fullstack=1000,
           client=1500,team=750,users=2000,tests=150,maintained=250,original=100,
           interactive=100,multilingual=100,job=0,international=0,remote=0,mentor=0,started=0,
           bug=0,refactor=0,automation=0,independent=0)
flags=Counter()
xp=Counter()
general_projects=Counter()
def credit(points,tech,project=None):
    for i,t in enumerate(tech or ['Logic']):
        assert t in trails,t
        share=points//len(tech or ['Logic'])+int(i<points%len(tech or ['Logic']))
        if project is not None and t not in project['praticadas']:
            general_projects[project['nome']]+=share
        else:
            xp[t]+=share
for title,pts,tech,h,url in courses: credit(pts,tech)
course_xp=xp.copy()
for p in projects:
    marks=set(p['marcos'])
    if 'published' in marks: assert p['url']
    for mark in marks:
        credit(bonus[mark],p['tecnologias'],p)
        flags[mark]+=1
    if {'published','original'}<=marks:
        flags['launch']+=1
        if 'HTML' in p['praticadas'] and p.get('navegacao_verificada') is True:
            proof['HTML'].add(6)
        for t in p['praticadas']:
            if t in ('HTML','CSS','Python','JavaScript'):proof[t].add(5)
        if {'docs','tests','maintained','users'}<=marks: flags['capstone']+=1
        if {'responsive','interactive'}<=marks:flags['web']+=1
project_xp=xp-course_xp
for mark,tech,count in events:
    flags[mark]+=count
    credit(bonus[mark]*count,tech)
before_practice=xp.copy()
seen=set()
paths=defaultdict(set)
repos=defaultdict(set)
adds=Counter()
daily=Counter()
weeks=set()
best=run=chains=weekly=maxweek=0
prev=None
for d in sorted(activity):
    run=run+1 if prev and (d-prev).days==1 else 1
    prev=d
    best=max(best,run)
    chains+=int(run%7==0)
    weeks.add(d-timedelta(days=d.weekday()))
    mult=next((m for lim,m in [(100,150),(60,135),(30,125),(15,115),(7,110),(3,105)] if run>=lim),100)
    counts=Counter()
    new=Counter()
    for ext,key,n in days.get(d,[]):
        if ext not in exts: continue
        t=exts[ext]
        counts[t]+=n
        if key not in seen:new[t]+=1
        seen.add(key)
        if d>=first:
            paths[t].add(key)
            repos[t].add(key[0])
            adds[t]+=n
    if not counts:continue
    before=xp.total()
    xp['Git']+=(10+min(activity[d],5)*5)*mult//100
    xp['GitHub']+=15*mult//100
    for t,n in counts.items():
        xp[t]+=(min(50,n//10)+3*min(new[t],10))*mult//100
    daily[d]=xp.total()-before
practice_xp=xp-before_practice
prev=None
for w in sorted(weeks):
    weekly=weekly+1 if prev and (w-prev).days==7 else 1
    maxweek=max(weekly,maxweek)
    prev=w
for t in trails:
    ids=proof[t]
    if ids and not xp[t] and t in ['Testing','React','Accessibility','Node.js']:xp[t]=10
    xp[t]+=sum(15*i for i in set(cfg['missoes_comprovadas'].get(t,[])))
for t,value in old.get('xp',{}).items():xp[t]=max(xp[t],value)
steps=[0,10,40,110,220,400,700,1100,1700,2500,3600]
levels={}
for t in trails:
    lv=0
    while lv<10 and lv+1 in proof[t] and xp[t]>=steps[lv+1]:lv+=1
    levels[t]=lv
ranking=sorted(adds,key=lambda t:(-adds[t],-len(paths[t]),t))
total_lines=sum(n for entries in days.values() for _,_,n in entries)
prs=flags['external']
badges=[]
def badge(title,count,limits=(1,),rarity=0):
    qty=max(count,old.get('badges',{}).get(title,0))
    tier=sum(qty>=x for x in limits)
    badges.append((title,qty,limits,tier,min(6,rarity+max(0,tier-1))))
badge('Hello World',int(bool(seen)))
badge('First commit',activity.total(),(1,100,500,1000,5000))
badge('Going online',flags['published'],(1,5,10,25),1)
badge('Knowledge seeker',len(courses),(1,5,15,30),1)
for t,name in zip(['Python','CSS','JavaScript','HTML','SQL','Java','GitHub'],['Snake charmer','First design','It’s alive','Page maker','Data keeper','First class','Welcome']):
    badge(name,levels[t],(1,3,5,8,10))
badge('Keyboard warrior',activity.total(),(100,500,1000,5000))
badge('Code collector',total_lines,(10000,50000,100000,500000),1)
badge('Repository keeper',sum('published' in p['marcos'] for p in projects),(10,),2)
badge('Polyglot',len({t for t in ranking if len(repos[t])}),(5,),2)
badge('Skill collector',sum(v>0 for v in levels.values()),(10,),2)
badge('On fire',chains,(1,5,15,30),1)
badge('Unstoppable',best,(30,100),3)
badge('Discipline',len(activity),(100,250,365),2)
badge('Consistency',maxweek,(12,26,52),2)
badge('Bookworm',len(courses),(5,10,25))
badge('Open source',prs,(1,10,25,100),2)
for i,line in enumerate(['started:Academic journey|docs:Storyteller|mini:Tinkerer|exercise:Practice|challenge:Challenger','tests:Quality guardian|responsive:All screens|multilingual:Global developer|api:Connected|database:Data architect','team:Team player|client:Real world|certificate:Certified|semester:Campus|fullstack:Full stack','job:First contract|remote:Remote life|maintained:Maintainer|mentor:Mentor','degree:Graduate|international:International|users:Live audience','capstone:Final quest']):
    for item in line.split('|'):
        key,title=item.split(':')
        badge(title,flags[key],(1,),i)
for key,name in [('bug','Bug slayer'),('refactor','Clean code'),('independent','From scratch'),('automation','Automator')]:
    badge(name,flags[key],(1,),6)
badge('Welcome back',sum((b-a).days>=30 for a,b in zip(sorted(activity),sorted(activity)[1:])),(1,),6)
unlocked=[b for b in badges if b[3]]
points=xp.total()+general_projects.total()+sum([25,50,100,250,500,1000,125][b[4]] for b in unlocked)
titles=['Novice / Hello World','Apprentice / Code Apprentice','Explorer / Bug Hunter','Adventurer / Code Builder','Warrior / Problem Solver','Expert / System Creator','Master / Code Architect','Grandmaster / System Master','Legendary / Code Legend','Mythic / Digital Creator','Immortal / The Compiler']
gates=[(len(courses)>0 and bool(activity),'Complete a course and publish a repository'),(flags['launch'],'Publish an original project'),(flags['web'],'Ship a responsive interactive project'),(flags['api'],'Use an API in a project'),(flags['database'],'Build with a database'),(flags['fullstack'],'Release a full-stack app'),(flags['team'],'Ship a team project'),(prs,'Get an external contribution merged'),(any({'users','maintained'}<=set(p['marcos']) for p in projects),'Maintain an app for real users'),(flags['capstone'],'Maintain a tested, documented public app with users')]
def need(n):return 25*(n-1)*(n+2)//2
def gate(n):
    if n%10==0:return gates[n//10-1]
    if n%3==1:return sum(levels.values())>=n//2,'Reach '+str(n//2)+' combined skill levels'
    if n%3==2:return len(activity)>=n,'Reach '+str(n)+' active days'
    return len(unlocked)>=n//3,'Earn '+str(n//3)+' badges'
level=old.get('level',1)
while level<100 and points>=need(level+1) and gate(level+1)[0]:level+=1
rank=(level-1)//10 if level<100 else 10
goal=gate(level+1) if level<100 else (True,'All quests complete')
fresh=[b[0] for b in unlocked if not old.get('badges',{}).get(b[0])]
latest=(fresh[-1] if fresh else old.get('latest','—'))
state=dict(revision=revision,general_projects=dict(general_projects),level=level,xp=dict(xp),proof={t:sorted(v) for t,v in proof.items()},latest=latest,badges={b[0]:b[1] for b in badges})
party=s.party.summary(today, old.get('guild'))
if sample:
    # Only the local demo uses a generated activity history.
    total=activity.total()
    party=dict(commits=total,active=sum(today-timedelta(days=27)<=d<=today for d in activity),
               bond=guild.stage(total,guild.BONDS),aides={})
state['guild']=party
statefile.write_text(json.dumps(state,sort_keys=True,indent=2))
# Drawing primitives and guild panels
ink='#f3f6ff'
muted='#a8b6d1'
gold='#ffd57c'
violet='#bd9bff'
mint='#63e5bf'
blue='#73c8ff'
bg='#0b1020'
panel='#151e33'
colors=['#65728d',blue,blue,mint,mint,violet,violet,'#ff95ab','#ff95ab',gold,gold]
paint={'HTML':'#ff916e','CSS':violet,'Python':blue,'JavaScript':gold,'TypeScript':'#68a0ff','SQL':mint,'Java':'#ff728b'}
def box(x,y,w,h,c,r=7):
    if w>0: draw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def txt(x,y,v,n=16,c=ink,b=500,a='start'):
    draw(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{n}" font-weight="{b}" fill="{c}" text-anchor="{a}">{escape(str(v))}</text>')
def line(x,y,X,Y,c,w=2):
    draw(f'<path d="M{x} {y} L{X} {Y}" stroke="{c}" stroke-width="{w}"/>')
def bar(x,y,w,p,c):
    box(x,y,w,8,'#303e5b',4)
    box(x,y,int(w*min(1,max(0,p))),8,c,4)
def begin(h,title,sub):
    global parts,draw
    parts=[]
    draw=parts.append
    draw(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}"><title>{escape(title)}</title>')
    box(0,0,1000,h,bg,20)
    txt(30,42,title,24,ink,700)
    txt(970,41,('DEMO    /    ' if sample else '')+sub,13 if len(sub)>43 else 15,muted,600,'end')
def end(name):
    draw('</svg>')
    (out/(name+'.svg')).write_text(art.pack(''.join(parts)),encoding='utf8')
note=('DEMO   /   ' if sample else '') + f'@{user}     ·     {today}'
art.hero(out,player,party,name=cfg.get('nome',user)[:36],note=note,
         level=level,title=titles[rank],points=points,floor=need(level),target=need(level+1),
         goal=goal,levels=levels,xp=xp,badges=len(unlocked),days=len(activity),
         courses=len(courses),latest=latest)
names=['Locked','Initiate','Novice','Apprentice','Explorer','Builder','Developer','Specialist','Expert','Master','Legendary']
active=[t for t in trails if levels[t] or xp[t] or proof[t]]
begin(91+89*len(ranking) if ranking else 124,'Technology ranking','365 DAYS  /  SHARE OF ADDED LINES')
for i,t in enumerate(ranking):
    y=67+i*89
    c=paint.get(t,mint)
    box(22,y,956,81,panel,12)
    txt(43,y+49,f'{i+1:02}',21,c,700)
    txt(104,y+35,t,22,ink,700)
    files,projects_count=len(paths[t]),len(repos[t])
    txt(104,y+60,f'{files} file'+('s' if files!=1 else '')+f'  ·  {projects_count} repo'+('s' if projects_count!=1 else ''),16,muted)
    share=adds[t]/max(1,adds.total())
    txt(349,y+34,f'+{adds[t]:,} lines',18,ink,600)
    txt(950,y+34,f'{share:.1%}',19,c,700,'end')
    bar(349,y+50,601,share,c)
if not ranking:txt(30,94,'No tracked code in this period.',16,muted)
end('ranking')

def attributes(items,name,title):
    begin(91+len(items)*134,title,'LAST MILESTONE   /   NEXT QUEST')
    for i,t in enumerate(items):
        y=66+i*134
        n=levels[t]
        c=inks[n] if n else muted
        box(22,y,956,125,panel,12)
        draw(tile(t,n,27,y+12,100))
        txt(138,y+33,t,21,ink,700)
        txt(138,y+60,f'LV {n:02}   {names[n]}',17,c,700)
        txt(138,y+84,f'{xp[t]:,} XP   ·   '+(f'Goal {steps[n+1]:,}' if n<10 else 'MAX'),15,muted)
        bar(138,y+98,225,1 if n==10 else (xp[t]-steps[n])/(steps[n+1]-steps[n]),c)
        txt(402,y+32,'Last',16,mint,700)
        txt(501,y+32,trails[t][n-1] if n else 'No milestone yet',17)
        txt(402,y+67,'Next',16,gold,700)
        txt(501,y+67,trails[t][n] if n<10 else 'Complete',17)
        missing=max(0,steps[n+1]-xp[t]) if n<10 else 0
        msg=('XP ready' if not missing else f'{missing:,} XP left')+'   /   '+('Evidence recorded' if n+1 in proof[t] else 'Quest pending')
        txt(501,y+101,msg if n<10 else 'All ten quests complete',15,muted)
    end(name)
attributes(ranking,'attributes','Attributes')
attributes([t for t in trails if t not in ranking],'support','Additional skills')
begin(218+len(gear)*85,'Armory · '+guild_view.ATLAS['plural'][player['image']],'10 STAGES PER ITEM    /    CURRENT GEAR HIGHLIGHTED')
for n in range(1,11):
    x=191+78*(n-1)
    txt(x+37,84,f'{n:02}',17,inks[n],700,'middle')
    txt(x+37,105,stages[n],13,muted,500,'middle')
for i,t in enumerate(gear):
    y=118+i*85
    box(22,y,955,81,panel,9)
    txt(37,y+34,t,17,ink,700)
    txt(37,y+58,guild_view.ATLAS["trails"][t]["suffix"],14,muted)
    for n in range(1,11):
        x=191+78*(n-1)
        if n==levels[t]:
            box(x,y+3,74,74,inks[n]);box(x+2,y+5,70,70,bg)
        draw(art.seal("arm-%02d" % player["image"],art.sprites.index(t),n,x,y+3,74))
txt(30,y+126,'Each skill has its own weapon and unlocks a class set at the same tier. The outline marks your current tier.',16,muted)
end('armory')
art.evolution(out,player,party,levels,xp,note)

axes={'Front-end':['HTML','CSS','JavaScript','React','TypeScript'],'Back-end':['Python','Node.js','Java','REST'],'Data':['SQL','PostgreSQL'],'DevOps':['Linux','Docker','Cloud'],'Quality':['Testing'],'Collaboration':['Git','GitHub'],'Accessibility':['Accessibility'],'Logic':['Logic']}
begin(930,'Skill constellations','19 SKILLS   /   8 PATHS')
import random
rng=random.Random(112)
draw('<defs><radialGradient id="nebula"><stop stop-color="#473378"/><stop offset="1" stop-color="#0b1020"/></radialGradient></defs>')
draw('<circle cx="500" cy="451" r="400" fill="url(#nebula)"/>')
for i in range(550):
    a=rng.randrange(1,4)
    box(rng.randrange(22,978),rng.randrange(64,852),a,a,rng.choice(['#48446a','#7283ac','#343256']),1)
for r in [127,231,356]:
    draw(f'<circle cx="500" cy="452" r="{r}" stroke="#3d4267" stroke-dasharray="4 10" fill="none"/>')
coords={'HTML':(350,306),'CSS':(228,237),'JavaScript':(386,157),'React':(255,92),'TypeScript':(518,90),
'Python':(657,313),'Java':(828,240),'Node.js':(659,155),'REST':(869,91),
'SQL':(730,458),'PostgreSQL':(912,468),'Linux':(660,610),'Docker':(824,660),'Cloud':(709,774),
'Git':(337,600),'GitHub':(194,733),'Logic':(502,706),'Testing':(249,450),'Accessibility':(78,359)}
for a,b in [('','HTML'),('HTML','CSS'),('HTML','JavaScript'),('JavaScript','React'),('JavaScript','TypeScript'),('','Python'),('Python','Node.js'),('Python','Java'),('Node.js','REST'),('','SQL'),('SQL','PostgreSQL'),('','Linux'),('Linux','Docker'),('Docker','Cloud'),('','Git'),('Git','GitHub'),('','Logic'),('','Testing'),('Testing','Accessibility')]:
    x,y=coords.get(a,(500,452));u,v=coords[b]
    for width,c in [(9,'#191d37'),(3,inks[levels[b]] if levels[b] else '#45547b')]:
        draw(f'<path d="M{x} {y} Q{x} {v} {u} {v}" fill="none" stroke="{c}" stroke-width="{width}"/>')
for t,(x,y) in coords.items():
    n=levels[t]
    c=inks[n] if n else '#647291'
    for r,color in [(43,'#0c1121'),(39,c),(36,'#1b2340')]:
        draw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    draw(tile(t,n,x-35,y-35,70))
    box(x-72,y+33,144,27,bg)
    txt(x,y+52,f'{t}  {n:02}',15,c if n else muted,700,'middle')
for r,c in [(116,'#211d42'),(112,gold),(109,bg),(102,'#241f46')]:
    draw(f'<circle cx="500" cy="452" r="{r}" fill="{c}"/>')
draw(art.picture(player['portrait'],player['image'],420,362,160,True))
txt(500,533,f'LV {level:02}',17,gold,700,'middle')
txt(30,861,'LEVEL',15,muted,700)
for n in range(11):
    x=120+76*n
    box(x,847,15,15,inks[n],4)
    txt(x+23,861,f'{n:02}',15)
txt(30,901,'Paths show related skills. Gray nodes are locked. Numbers indicate the current level.',16,muted)
end('tree')
begin(746,'Level progression','TARGET XP AND QUEST AT EACH MILESTONE')
for i,title in enumerate(titles):
    y=72+59*i
    box(22,y,956,52,'#332753' if i==rank else panel)
    txt(36,y+32,['01–10','11–20','21–30','31–40','41–50','51–60','61–70','71–80','81–90','91–99','100'][i],16,gold,700)
    txt(118,y+32,title,16,ink,700)
    if i<10:
        txt(412,y+32,f'{need(min(99,10*(i+1))):,} XP',15,violet,700)
        txt(526,y+32,gates[i][1] if i<9 else gate(99)[1],15,muted)
    else:txt(412,y+32,f'{need(100):,} XP',15,violet,700);txt(526,y+32,gates[9][1],15,mint)
end('levels')

begin(484,'Developer stats','LIFETIME    /    PUBLIC REPOSITORIES')
def polygon(vals,c,fill):
    coords=[]
    for i,n in enumerate(vals):
        a=i*math.pi/4
        coords.append(f'{253+n*math.sin(a):.1f},{268-n*math.cos(a):.1f}')
    draw(f'<polygon points="{" ".join(coords)}" stroke="{c}" fill="{fill}" fill-opacity=".3" stroke-width="2"/>')
for n in range(25,126,25):polygon([n]*8,'#33405c','none')
scores=[]
for i,(name,li) in enumerate(axes.items()):
    a=i*math.pi/4
    line(253,268,253+125*math.sin(a),268-125*math.cos(a),'#33405c')
    score=max(levels[t] for t in li)
    scores.append(score*12.5)
    txt(253+168*math.sin(a),273-161*math.cos(a),name+' '+str(score),14,muted,600,'middle')
polygon(scores,violet,'#9865fe')
for i,(v,k) in enumerate([(activity.total(),'commits'),(len(activity),'active days'),(best,'best streak'),(maxweek,'weeks in a row'),(total_lines,'lines added'),(s.removed.total(),'lines removed'),(len(seen),'code files'),(sum(c[3] for c in courses),'hours logged'),(flags['published'],'releases'),(len(weeks),'active weeks'),(len(unlocked),'badges'),(str(hours.most_common(1)[0][0]).zfill(2)+'h' if hours else '—','peak · UTC−3')]):
    X=511+i%3*154;Y=80+i//3*94
    box(X,Y,144,81,panel)
    txt(X+12,Y+35,f'{v:,}' if isinstance(v,int) else v,21,ink,700)
    txt(X+12,Y+60,k,14,muted)
end('stats')
begin(302,'Monthly practice XP','12 MONTHS   /   CURRENT MONTH PARTIAL')
months=[(today.year*12+today.month-1-i) for i in reversed(range(12))]
values=[sum(n for d,n in daily.items() if d.year*12+d.month-1==m) for m in months]
for i,(m,v) in enumerate(zip(months,values)):
    X=32+i*79;h=120*v/max(1,max(values))
    box(X,214-h,64,h+2,mint if i==11 else '#8462e4',4)
    txt(X+32,204-h,v,15,ink,600,'middle')
    txt(X+32,247,str(m%12+1).zfill(2)+'/'+str(m//12)[-2:],15,muted,500,'middle')
txt(35,278,'XP earned through code changes, commits and active days. Course, project and medal bonuses are excluded.',15,muted)
end('months')
rare=['Common','Uncommon','Rare','Epic','Legendary','Mythic','Secret']
dyes=['#ced8e8',mint,blue,violet,gold,'#ff8287','#f2a9ff']
groups={
    'Foundations': ['Touch a tracked code file','Public commits','Projects published','Courses or modules completed'],
    'Skills': [t+' level' for t in ['Python','CSS','JavaScript','HTML','SQL','Java','GitHub']],
    'Practice': ['Public commits','Text lines added','Projects marked published','Technologies in the ranking','Skills with a level'],
    'Consistency': ['Full seven-day streak blocks','Best active streak in days','Total active days','Best streak of active weeks'],
    'Learning': ['Courses or modules completed','External contributions merged','Start a degree','Document a project','Complete a mini project','Finish an exercise','Solve a challenge'],
    'Delivery': ['Publish tests for a project','Build a responsive layout','Create a multilingual project','Use an API','Connect a database','Complete a team project','Deliver a client project','Earn a certification','Complete a semester','Ship a full-stack project'],
    'Career': ['Get a first tech job','Work remotely in tech','Maintain a project','Mentor a developer','Complete a degree','Work internationally','Ship to real users','Public original app with users, docs, tests and maintenance'],
    'Secrets': ['Document a difficult fix','Refactor without losing behavior','Build without a tutorial','Automate a manual task','Return after a 30-day gap']}
catalog=[]
for category,items in groups.items():
    for description in items:
        catalog.append((category,description,*badges[len(catalog)]))
assert len(catalog)==len(badges)
begin(185+math.ceil(len(badges)/3)*86,'Achievements',f'{len(unlocked)} / {len(badges)} UNLOCKED')
for j,label in enumerate(rare):
    x=32+j*136
    box(x,71,13,13,dyes[j],3)
    txt(x+20,83,label,15,dyes[j],700)
legend=['# Achievements','', 'Open a title for its category, requirement and thresholds. Stages raise rarity. Secret criteria contain spoilers.','']
for i,(category,desc,title,num,limits,tier,r) in enumerate(catalog):
    x=24+i%3*320;y=112+i//3*86
    hidden=r==6 and not tier
    color=dyes[r]
    box(x,y,312,79,panel)
    box(x+10,y+14,4,51,color,2)
    label='???' if hidden else title
    txt(x+24,y+24,label,17,ink if tier else muted,700)
    txt(x+295,y+23,rare[r],14,color,700,'end')
    txt(x+24,y+46,category+'  /  '+(f'Tier {tier}' if tier else 'Locked'),14,muted)
    status='Secret' if hidden else f'{num} / {limits[tier]}' if tier<len(limits) else f'Complete  × {num}'
    txt(x+24,y+66,status,14,color)
    bar(x+158,y+57,136,1 if tier==len(limits) else num/limits[tier],color)
    legend+=['<details>',f'<summary>{label} · {rare[r]} · {category} · {status}</summary>','',
             ('Spoiler — '+title+' · ' if hidden else '')+desc+' · '+' / '.join(map(str,limits)),
             '',f'Tier {tier} of {len(limits)}. Recorded maximum {num}.','','</details>','']
txt(30,y+116,'Open the achievement guide for the requirements of each medal.',15,muted)
end('badges')
(out/'achievements.md').write_text('\n'.join(legend),encoding='utf8')

active=[t for t in trails if levels[t] or xp[t] or proof[t]]
begin(116+len(active)*48,'Quest log','PROGRESS    /    CURRENT    /    NEXT')
for i,t in enumerate(active):
    y=91+i*48
    l=levels[t]
    txt(30,y,t,17,ink,700)
    txt(190,y,f'{l} / 10',15,mint)
    txt(280,y,(trails[t][l] if l+1 not in proof[t] else f'Earn {steps[l+1]-xp[t]} more XP') if l<10 else 'Complete',15,gold)
    txt(645,y,trails[t][l+1] if l<9 else '—',15,muted)
    line(30,y+16,970,y+16,panel)
end('quests')
def compact(value,n):
    return value if len(value)<=n else value[:n-1]+'…'
sections=[('NOW',cfg['estudando']),('NEXT',cfg['depois']),('COMPLETED',[v[0] for v in courses]),('MILESTONES',cfg['cronologia'])]
height=90+sum(47+36*math.ceil(len(vals)/3) for _,vals in sections)
begin(height,'Learning journey','SELF-REPORTED    /    COURSES & MILESTONES')
y=92
for section,vals in sections:
    txt(30,y,section,15,gold,700)
    for i,v in enumerate(vals):
        X=31+315*(i%3);Y=y+30+36*(i//3)
        box(X,Y-12,6,12,mint if section=='COMPLETED' else violet)
        txt(X+14,Y,compact(v,32),16)
    y+=47+36*math.ceil(len(vals)/3)
end('journey')
begin(265,'Commit activity','WEEKDAY  /  HOUR OF DAY   ·   UTC−3')
for offset,counts,labels,width in [(30,Counter(d.weekday() for d in []),['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],46),(418,hours,list(range(24)),23)]:
    if offset==30:
        for d,n in activity.items():counts[d.weekday()]+=n
    for i,k in enumerate(labels):
        h=110*counts[i]/max(1,max(counts.values(),default=0))
        x=offset+i*width
        box(x,195-h,width-5,h+2,mint if offset==30 else violet,3)
        txt(x+(width-5)/2,219,k,13,muted,500,'middle')
        if h and (offset==30 or counts[i]==max(counts.values())):txt(x+(width-5)/2,185-h,counts[i],12,ink,600,'middle')
txt(30,248,'Weekday totals',14,mint);txt(418,248,'Local hour · counts commits, not hours worked',14,violet)
end('pattern')
(out/'cobrinha.svg').write_text(s.render(sample,colors[min(10,rank+1)],sum(n for d,n in daily.items() if d>=first),len(unlocked)),encoding='utf8')
report=['# DevQuest · Quest book','',f'{today} · UTC−3 · '+('DEMO' if sample else user),'','## Level requirements','','<details>','<summary>Levels 2–100 · XP and quests</summary>','']
for n in range(2,101):
    ok,what=gate(n)
    report.append(f'- {"✓" if n<=level else "○"} LV {n} · {need(n):,} XP · {what}')
report+=['','</details>','']
report+=guild.journal(player,party,levels,xp,proof,trails,steps)
report+=['## Library', '', 'Distinct resources found in public commits. Coverage in this catalog is independent of XP.', '',
         '| Track | Detected | Catalog | Coverage |','|---|---:|---:|---:|']
for t in trails:
    total=sum(k.startswith(t+'|') for k in INDEX)
    used=sum(k.startswith(t+'|') for k in journal.evidence)
    report.append(f'| {t} | {used} | {total} | {used/total:.1%} |')
report+=['','Open the Library tab in Guilda.html to explore the examples.','']
report+=['## Skills','']
for t in trails:
    report+=['','<details>',f'<summary>{t} · {gear[t]} · {levels[t]}/10 · {xp[t]} XP</summary>','']
    for i,q in enumerate(trails[t],1):
        report.append(f'- {"✓" if levels[t]>=i else "○"} {i} · {names[i]} · {steps[i]} XP · {q} · '+('evidence recorded' if i in proof[t] else 'pending'))
    report+=['','</details>','']
report+=['','## XP breakdown','','| Skill | Courses | Projects | Practice | Other credits and saved minimum | Total |',
         '|---|---:|---:|---:|---:|---:|']
for t in trails:
    if xp[t]:
        other=xp[t]-course_xp[t]-project_xp[t]-practice_xp[t]
        report.append(f'| {t} | {course_xp[t]} | {project_xp[t]} | {practice_xp[t]} | {other} | {xp[t]} |')
report+=['',f'Skills: {xp.total()} XP · General project credit: {general_projects.total()} XP · Badges: {points-xp.total()-general_projects.total()} XP · Total: {points} XP']
for name,amount in general_projects.items():
    report.append(f'- {name}: {amount} XP toward character only')
report+=['','## Courses','']
for title,pts,tech,h,url in courses:
    report.append('- '+(f'[{title}]({url})' if url else title)+f' · {h or "—"} h · {pts} XP')
report+=['','## Projects','']
for p in projects:
    report.append('- '+p['nome']+' · '+', '.join(p['marcos'] or ['—'])+' · '+p['url'])
report+=['','## Monthly change','',f'Practice XP vs previous month (partial month): {values[-1]-values[-2]:+d}']
(out/'quests.md').write_text('\n'.join(report),encoding='utf8')

# Publish the same evaluated goals and badge counters as the Markdown reports.
# Levels and evidence are calculated once above, never inferred from library coverage.
quest_data = {
    'levels': [[need(n), bool(gate(n)[0]), gate(n)[1]] for n in range(2,101)],
    'badges': catalog,
    'ranked': ranking,
}
guild_view.build(out,player,party,user,today,level,points,need(level),need(level+1),
                 len(unlocked),levels,xp,proof,steps,
                 dict(seen=journal.evidence,checks=checks,files=len(journal.files),days=len(activity),
                      team=team if team is not None else '—',sample=sample,log=quest_data))
