import sys,os,subprocess,runpy,tempfile,shutil,json
from pathlib import Path
import xml.etree.ElementTree as ET
root=Path.cwd()
sys.path.insert(0,str(root/'devquest'))
import snake as s
with tempfile.TemporaryDirectory() as tmp:
 os.chdir(tmp)
 repo=Path('repo')
 repo.mkdir()
 def git(*a):return subprocess.check_output(['git',*a],cwd=repo).decode().strip()
 git('init','-q')
 git('config','user.email','dev@example.com')
 git('config','user.name','Dev')
 commits=[]
 for i in range(2):
    (repo/'home.html').write_text('<html><main><form><input></form></main><ul><img alt=""><a href=""></a></ul></html>\n'+'<!-- test -->\n'*i)
    (repo/'style.css').write_text('body{background:black;position:relative;font-size:16px;color:red;margin:0;display:grid}')
    (repo/'dist').mkdir(exist_ok=True)
    (repo/'dist'/'app.js').write_text('console.log(42)')
    git('add','.')
    git('commit','-qm','test')
    commits.append(dict(sha=git('rev-parse','HEAD'),parents=[],commit={'author':{'date':str(s.today-s.timedelta(days=1-i))+'T15:00:00Z'}}))
 s.pages=lambda url: commits if '/commits?' in url else [dict(private=False,fork=False,name='test',full_name='test/test')]
 real=subprocess.run
 def run(args,**kw):
    if args[1]=='clone':return shutil.copytree(repo/'.git',args[-1],dirs_exist_ok=True)
    return real(args,**kw)
 subprocess.run=run
 for i in range(2):
    s.days.clear();s.activity.clear();s.removed.clear()
    m=runpy.run_path(str(root/'devquest/main.py'))
    assert m['adds']=={'HTML':2,'CSS':1},m['adds']
    assert len(m['paths']['HTML'])==1
    assert m['proof']['HTML']>={1,2,3,4}
    assert m['proof']['CSS']>={1,2,3,4,7}
    if i:assert pts==m['points']
    pts=m['points']
    for f in Path('public').glob('*.svg'):ET.parse(f)
    print(m['points'],m['levels'])
 os.chdir(root)
