"""Run with python devquest/test_reference.py. No network or user source execution."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from discovery import scan, parse_html, Journal, INDEX
from scoring import changes


def keys(path,src):
    seen=set()
    scan(path,src,lambda t,k,line:seen.add(t+'|'+k))
    return seen & INDEX.keys()


assert 'CSS|gap' not in keys('test.css','/*gap:2px*/.box{content:"gap: 8px"}')
assert 'CSS|display: grid' not in keys('a.css','/* display:grid */div{display:inline-grid}')
assert 'HTML|<a>' not in keys('a.htm','<!-- <a href="/"> -->')
assert {'HTML|<button>','HTML|aria-expanded','CSS|gap'}<=keys('a.html','<button style="gap:1px" aria-expanded="true">OK</button>')
assert {'title','description','lang'}==parse_html('<html lang="pt"><title>A</title><meta name=description content="B">').meta
assert len(parse_html('<html lang="pt"><title> </title><meta name=description content="">').meta)<3
assert 'Python|print()' not in keys('x.py','print = len\nprint("x")')
assert 'Python|len()' not in keys('x.py','# len(a)\nx = "len(a)"')
assert {'Python|list.append()','Python|math.sqrt()'}<=keys('x.py','import math as m\nx=[]\nx.append(m.sqrt(4))')
assert 'JavaScript|fetch()' not in keys('test.js','// fetch(x)\nconst s = "fetch(x)"')
assert 'JavaScript|Array.map()' in keys('test.js','const a=[1]; a.map(x=>x*2)')
assert 'SQL|SELECT' not in keys('x.sql',"-- SELECT\n' SELECT '")
with TemporaryDirectory() as tmp:
    p=Path(tmp)
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=p).decode().strip()
    git('init','-q')
    git('config','user.name','Tester')
    git('config','user.email','test@example.com')
    j=Journal()
    for i,code in enumerate(['print(2)\n','print(2)\nx = len([])\n','x = 0\n']):
        (p/'a.py').write_text(code)
        git('add','a.py')
        git('commit','-qm',str(i))
        sha=git('rev-parse','HEAD')
        if i:
            j.history(tmp,'test/sample','test',sha,'2026-01-02',list(changes(tmp,sha)))
    assert 'Python|print()' not in j.evidence
    record=j.evidence['Python|len()']
    assert record['count']==1 and record['links'][0][1].endswith('a.py#L2')
print('OK: syntax, metadata, public authorship and removed lines.')

import ast, json
book=json.loads(Path(__file__).with_name('volumes.json').read_text(encoding='utf8'))
assert {r['t'] for r in INDEX.values()}==set(book)
assert len(book)==len(set(x['slug'] for x in book.values()))==19
for t,v in book.items():
    assert t+'|'+v['first'] in INDEX and len(v['quests'])==10
for k,r in INDEX.items():
    assert r['e'].strip() and '…' not in r['e'] and r['d'].strip(),k
    assert r.get('sig')!=r['e'], k
    if r['t']=='Python':ast.parse(r['e'])
assert {'Python|import','Python|elif','Logic|Comparação'}<=keys('x.py','import math\nif 1 < 2: pass\nelif x: pass')
assert {'Testing|Playwright','Testing|keyboard.press()'}<=keys('test.js','import {test} from "playwright";\nawait page.keyboard.press("Tab");')
assert 'TypeScript|interface' in keys('foo.ts','interface User { id: number }')
assert 'PostgreSQL|ILIKE' in keys('sample.sql',"SELECT 'a' ILIKE 'A'")
assert 'CSS|gap' not in keys('x.py','print("gap: 1px")')
print('OK: volumes, examples, Python syntax and technology-specific detectors.')
