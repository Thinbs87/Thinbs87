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

# Regression checks for moves, actual source statements, project roles and record migration.
import scoring
import contextlib
subprocess.run=real
from unittest.mock import patch
from collections import Counter, defaultdict
assert scoring.python_proof('# for i in x:\nprint("def f(): []")') == {1}
assert scoring.python_proof('def proximo():\n    print(f"{3}")') == {1}
assert scoring.python_proof('def repeat():\n    for n in [1,2]:\n        print(n)') == {1,4,6}
assert scoring.python_proof('def broken(:') == set()
with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
    repo=Path('example')
    repo.mkdir()
    git('init','-q')
    git('config','user.email','dev@example.com')
    git('config','user.name','Dev')
    git('config','core.autocrlf','false')
    history={}
    def commit_day():
        git('add','-A')
        git('commit','-qm','test')
        history[git('rev-parse','HEAD')]=s.today
    body=''.join('print('+str(i)+')\n' for i in range(30))
    first=repo/'first.py'
    first.write_bytes(body.replace('\n','\r\n').encode())
    commit_day()
    second=repo/'new name.py'
    first.rename(second)
    second.write_bytes(body.encode())
    commit_day()
    last=repo/'final.py'
    second.rename(last)
    last.write_bytes((body+'print(42)\n').encode())
    commit_day()
    data=defaultdict(list)
    scoring.collect_history(repo,'demo/example','demo',history,lambda *args:None,data,Counter())
    assert sum(n for _,_,n in data[s.today])==31, data
    assert len({k for _,k,_ in data[s.today]})==1, data
    web=dict(nome='Personal site', tecnologias=['HTML','CSS'], url='https://demo.github.io/site/',
             marcos=['original','multilingual'], navegacao_verificada=True)
    assisted=dict(nome='Assisted', tecnologias=['Python','GitHub'], tecnologias_praticadas=['GitHub'],
                  url='https://github.com/demo/tool', marcos=['published','original','docs','api','tests','interactive','multilingual'])
    assert 'published' not in next(scoring.scored_projects([web],'demo',set()))['marcos']
    assert not scoring.pages_repo('https://demo.github.io.example.org/site/', 'demo')
    with patch.object(scoring,'pages_live',return_value=False):
        assert 'published' not in next(scoring.scored_projects([web],'demo',{'site'}))['marcos']
    try:
        list(scoring.scored_projects([web,web],'demo',set()))
    except ValueError:
        pass
    else:
        raise AssertionError('Duplicate project')
    kit=Path('kit')
    kit.mkdir()
    for f in ('main.py','trilhas.txt'):
        shutil.copy(root/'devquest'/f,kit/f)
    cfg=json.loads((root/'devquest/exemplo.json').read_text(encoding='utf-8-sig'))
    cfg.update(projetos=[web,assisted],revisao_pontuacao=1,cursos_concluidos=[['Python Mundo 1',250,['Python'],0,'']])
    (kit/'progresso.json').write_text(json.dumps(cfg),encoding='utf8')
    Path('public').mkdir()
    Path('public/record.json').write_text(json.dumps(dict(xp={'Python':1088},proof={'Python':[1,2,3,4,5,6]},badges={'Snake charmer':6},level=21)))
    def activity(ignore, observe, hour):
        s.activity.clear()
        s.days.clear()
        s.published_repos={'site'}
        s.activity[s.today]=1
        s.days[s.today]=[('py',('demo','test.py'),50)]
    with patch.object(s,'collect',activity),patch.object(s,'user','demo'),patch.object(scoring,'pages_live',return_value=True):
        for run in range(2):
            result=runpy.run_path(str(kit/'main.py'))
            assert result['xp']['Python']==258 and 5 not in result['proof']['Python']
            assert result['levels']['Python']==1 and result['level']<21
            assert result['project_xp']=={'HTML':350,'CSS':350,'GitHub':700}
            assert result['proof']['HTML']=={5,6} and result['proof']['CSS']=={5}
            assert result['general_projects']=={'Assisted':700}
            assert result['state']['badges']['Snake charmer']==1
            if run:assert result['state']==baseline, {k:(baseline[k],v) for k,v in result['state'].items() if baseline[k]!=v}
            baseline=result['state']
    os.chdir(root)
print('OK: moves, line endings, project attribution, migration and repeat runs.')

subprocess.run([sys.executable, str(root / "devquest" / "test_guild.py")], check=True)
