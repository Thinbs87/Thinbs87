import os, json, re, time, subprocess, tempfile, sys

from urllib.request import Request, urlopen

from urllib.error import HTTPError

from collections import defaultdict, Counter

from datetime import datetime, timedelta, timezone

from pathlib import Path

from html import escape



user = os.getenv('GITHUB_REPOSITORY_OWNER','Developer')

zone = timezone(timedelta(hours=-3))

today = datetime.now(zone).date()

first = today - timedelta(days=364)

start = first - timedelta(days=(first.weekday()+1)%7)

days = defaultdict(list)

activity = Counter()

removed = Counter()



def pages(path):

    for page in range(1,10000):

        url = 'https://api.github.com/'+path+f'&per_page=100&page={page}'

        req = Request(url, headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],

                                    'Accept':'application/vnd.github+json'})

        for attempt in range(4):

            try:

                with urlopen(req,timeout=40) as r:

                    data = json.load(r)

                break

            except HTTPError as e:

                if e.code < 500 or attempt == 3: raise

                time.sleep(2**attempt)

        yield from data

        if len(data)<100: break



def collect(ignore, observe, hour):

    for repo in pages(f'users/{user}/repos?type=owner'):

        if repo['private'] or repo['fork'] or repo['name'].lower() in ignore: continue

        name = repo['full_name']

        commits = {}

        try:

            for c in pages(f'repos/{name}/commits?author={user}'):

                date = datetime.fromisoformat(c['commit']['author']['date'].replace('Z','+00:00')).astimezone(zone).date()

                if date<=today and len(c['parents'])<=1:

                    commits[c['sha']]=date

                    hour[datetime.fromisoformat(c['commit']['author']['date'].replace('Z','+00:00')).astimezone(zone).hour]+=1

        except HTTPError as e:

            if e.code==409: continue

            raise

        if not commits: continue

        print(name,len(commits))

        with tempfile.TemporaryDirectory() as folder:

            subprocess.run(['git','clone','--quiet','--bare','--single-branch','--no-tags',

                            f'https://github.com/{name}.git',folder],check=True)

            seen=set()

            for sha,date in commits.items():

                activity[date]+=1

                stats=subprocess.check_output(['git','diff-tree','--root','--no-commit-id','-r',

                    '--no-renames','--numstat','-z',sha,'--'],cwd=folder)

                for row in stats.split(b'\0'):

                    if not row: continue

                    add,remove,path=row.split(b'\t',2)

                    if add==b'-' or int(add)+int(remove)==0: continue

                    path=path.decode('utf8','replace')

                    if re.search(r'(^|/)(node_modules|dist|build|vendor|venv|[.]venv|coverage|target|__pycache__|[.]next|out)/|[.]min[.]|(-lock[.]json|[.]lock|[.]map|[.]generated[.]\w+)$',path,re.I): continue

                    if path.lower()=='readme.md':observe(folder,path,name)
                    if name.lower()==f'{user}/{user}'.lower() and (path.startswith(('devquest/','.github/workflows/')) or path.startswith('README')): continue

                    if path not in seen:

                        seen.add(path)

                        observe(folder,path,name)

                    removed[date]+=int(remove)

                    ext=Path(path).suffix[1:].lower() or 'sem ext.'

                    days[date].append((ext,(name,path),int(add)))

    if not activity: print('No eligible public commits yet.')



def demo():

    import random

    rng=random.Random(87)

    for i in range(365):

        d=first+timedelta(days=i)

        if rng.random()<.24:

            activity[d]=rng.randint(1,6)

            for _ in range(activity[d]):

                ext=rng.choice(['html','html','css','py','js','md','yml'])

                days[d].append((ext,('demo',rng.randrange(36)),rng.randint(1,80)))



def render(sample=False,tint='#ab87ff',xp=0,medals=0):

    route=[(x,y) for x in range(53) for y in (range(7) if x%2==0 else range(6,-1,-1))]

    def date(x,y): return start+timedelta(days=x*7+y)

    events=defaultdict(list)

    files=defaultdict(set)

    lines=Counter()

    bites=[]

    for i,cell in enumerate(route):

        d=date(*cell)

        if d<first or d>today or not activity.get(d): continue

        bites.append(i)

        changed=set()

        for ext,key,n in days[d]:

            files[ext].add(key)

            lines[ext]+=n

            changed.add(ext)

        for ext in changed:

            events[ext].append((i+4,len(files[ext]),lines[ext]))

    order=sorted(lines,key=lambda e:(-lines[e],e))

    height=270+68*((len(order)+2)//3)

    end=len(route)+4

    total=end+96

    out=[]

    emit=out.append

    emit(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" width="1000" height="{height}" role="img">')

    emit('<title>Public commits de '+escape(user)+' por extensão</title>')

    emit('<style>text{font-family:Arial,sans-serif;fill:#eef4ff;font-weight:600}.muted{fill:#adbed5;font-weight:400}</style>')

    def rect(x,y,w,h,color,r=4,extra=''):

        emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"{extra}/>')

    def label(x,y,s,size=15,attrs=''):

        emit(f'<text x="{x}" y="{y}" font-size="{size}" {attrs}>{escape(s)}</text>')

    def anim(attr,changes):

        keys=';'.join(f'{t/total:.6f}' for t,v in changes)

        vals=';'.join(str(v) for t,v in changes)

        emit(f'<animate attributeName="{attr}" dur="25s" repeatCount="indefinite" calcMode="discrete" keyTimes="{keys}" values="{vals}"/>')

    def show(a,b):

        seq=[(0,0),(a,1)]

        if b<total: seq.append((b,0))

        anim('opacity',seq+[(total,int(b>=total))])

    rect(0,0,1000,height,'#0d1422',18)

    label(25,34,'@'+user+'   /   '+('DEMO' if sample else 'Public commits'),21)

    label(976,33,f'{first:%d/%m/%Y}  —  {today:%d/%m/%Y}',16,'text-anchor="end" class="muted"')

    for x in range(53):

        d=date(x,0)

        if d.day<=7 and x<52:

            label(25+18*x,63,'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()[d.month-1],12,'class="muted"')

    tail=-4

    departure={}

    for i in range(end):

        if i not in bites:

            departure[tail]=i

            tail+=1

    for i,(x,y) in enumerate(route):

        d=date(x,y)

        X,Y=25+18*x,75+18*y

        rect(X,Y,14,14,'#223049' if first<=d<=today else '#141e30')

        if first<=d<=today and activity.get(d):

            emit('<g>')

            rect(X,Y,14,14,['#177353','#1fa66c','#3ad991','#91f9b7'][min(3,activity[d]-1)])

            anim('opacity',[(0,1),(i+4,0),(total,0)])

            emit('</g>')

        if first<=d<=today and activity.get(d):

            emit('<g opacity="0">')

            rect(X-3,Y-3,20,20,'#ffdb80',6)

            show(i+4,i+6)

            emit('</g>')

        emit('<g opacity="0">')

        rect(X-1,Y-1,16,16,tint,5)

        show(i+4,departure.get(i,end)+4)

        emit('</g>')

    emit('<g opacity="0">')

    show(4,end+4)

    emit('<g>')

    xy=[f'{25+18*x} {75+18*y}' for x,y in route]

    vals=';'.join([xy[0]]+xy+[xy[-1]])

    times=';'.join(f'{t/total:.6f}' for t in [0,*range(4,end),total])

    emit(f'<animateTransform attributeName="transform" type="translate" dur="25s" calcMode="discrete" keyTimes="{times}" values="{vals}" repeatCount="indefinite"/>')

    rect(-2,-2,18,18,'#e1cbff',6)

    for x in (4,10): emit(f'<circle cx="{x}" cy="6" r="1.8" fill="#281448"/>')

    emit('</g></g>')

    label(25,232,f'{len(bites)} days    +{xp} practice XP    {medals} badges',18)

    label(975,231,'Files / Added lines',15,'text-anchor="end" class="muted"')

    colors={'html':'#ff7957','css':'#a78bfa','py':'#64baff','js':'#ffe16a','md':'#c1cce2'}

    def fmt(n): return f'{n:,}'.replace(',','.')

    for k,e in enumerate(order):

        x,y=25+320*(k%3),248+68*(k//3)

        rect(x,y,310,58,'#18253a',9)

        rect(x+10,y+11,4,36,colors.get(e,'#58d8bc'),2)

        title={'py':'Python (.py)','js':'JavaScript (.js)','sem ext.':'Sem extensão'}.get(e,'.'+e)

        title=re.sub(r'[^\w .()+#-]','_',title)

        label(x+25,y+22,title[:30],16)

        rows=[(0,0,0)]+events[e]

        for j,(t,f,n) in enumerate(rows):

            last=j==len(rows)-1

            emit(f'<g opacity="{int(last)}">')

            label(x+25,y+44,fmt(f)+(' file' if f==1 else ' files')+'   /   '+fmt(n)+(' line' if n==1 else ' lines'),15,'class="muted"')

            if j==0: anim('opacity',[(0,1),(rows[1][0],0),(total,0)])

            else: show(t,total if last else rows[j+1][0])

            emit('</g>')

    emit('</svg>')

    return '\n'.join(out)



