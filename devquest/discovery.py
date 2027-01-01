"""Public Git evidence only. No import or execution of the inspected projects."""
import ast
from collections import defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.parse import quote
from zipfile import ZipFile

from scoring import excluded

with ZipFile(Path(__file__).with_name('reference.zip')) as package:
    INDEX=json.loads(package.read('index.json'))
    LICENSES='\n\n'.join(package.read(n).decode('utf8') for n in package.namelist() if n.endswith('.txt'))

CSS_NAMES={v['k'].lower():v['k'] for v in INDEX.values() if v['t']=='CSS'}
TYPES={'html','htm','css','js','jsx','ts','tsx','mjs','cjs','py','java','sql','sh','bash','tf','yml','yaml','md'}
def ext_of(path):
    p=PurePosixPath(path)
    return 'docker' if p.name.lower().startswith('dockerfile') else p.suffix.lower()[1:]


def mask(text,pattern):
    return re.sub(pattern,lambda m: re.sub('[^\n]',' ',m[0]),text,flags=re.S)


def css(text, emit, base=1):
    code=mask(text,r"""/\*.*?(?:\*/|$)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""")
    for number,line in enumerate(code.splitlines(),base):
        for m in re.finditer(r'(?<![\w-])(?P<prop>[a-zA-Z][\w-]*)\s*:\s*(?P<value>[^;{}]*)',line):
            name=m['prop'].lower()
            if re.match(r'\s*\{',line[m.end():]):
                continue
            emit('CSS',name,number)
            if name=='display':
                for v in re.findall(r'(?<![-\w])(grid|flex)\b',m['value'].lower()):
                    emit('CSS','display: '+v,number)
        for m in re.finditer(r'(?<![\w-])([a-zA-Z][\w-]*)\(|(@[\w-]+|::?[\w-]+)(\()?',line):
            k=m[1]+'()' if m[1] else m[2]+('()' if m[3] else '')
            if k.startswith(':') and m.start() and line[m.start()-1]==':':
                continue
            emit('CSS',CSS_NAMES.get(k.lower(),k),number)
            if k==':focus-visible':
                emit('Accessibility','Foco visível',number)
        if re.search(r'prefers-reduced-motion\s*:\s*reduce',line,re.I):
            emit('Accessibility','Movimento reduzido',number)


class Markup(HTMLParser):
    def __init__(self,emit):
        super().__init__()
        self.emit=emit
        self.inline=None
        self.title=False
        self.meta=set()
        self.tags=set()

    def handle_starttag(self,tag,attrs):
        line=self.getpos()[0]
        self.emit('HTML','<'+tag+'>',line)
        self.tags.add(tag)
        data=dict(attrs)
        for key,topic in [('aria-expanded','Estado expandido'),('aria-label','Nome acessível'),('aria-controls','Relação de controle')]:
            if key in data:self.emit('Accessibility',topic,line)
        if tag=='main':self.emit('Accessibility','Região principal',line)
        if tag=='html' and data.get('lang'):self.emit('Accessibility','Idioma do documento',line)
        if tag in ('h1','h2','h3','h4','h5','h6'):self.emit('Accessibility','Hierarquia de títulos',line)
        if tag=='a' and (data.get('href') or '').startswith('#') and ('skip' in (data.get('class') or '')):self.emit('Accessibility','Link de salto',line)
        if data.get('role')=='status':self.emit('Accessibility','Aviso de estado',line)
        if data.get('tabindex')=='0':self.emit('Accessibility','Ordem de tabulação',line)
        for name,value in attrs:
            self.emit('HTML','data-*' if name.startswith('data-') else name,line)
            if name=='style' and value:
                css(value,self.emit,line)
        if tag=='html' and (data.get('lang') or '').strip():
            self.meta.add('lang')
        if tag=='meta' and (data.get('name') or '').lower()=='description' and (data.get('content') or '').strip():
            self.meta.add('description')
        if tag=='title':
            self.title=True
        if tag=='img' and 'alt' in data:
            self.emit('Accessibility','Texto alternativo',line)
        if tag=='label':
            self.emit('Accessibility','Rótulo',line)
        if tag=='style' or tag=='script' and data.get('type','') in ('','module','text/javascript','application/javascript'):
            self.inline=tag

    def handle_endtag(self,tag):
        if tag==self.inline:
            self.inline=None
        if tag=='title':
            self.title=False

    def handle_data(self,text):
        if self.title and text.strip():
            self.meta.add('title')
        if self.inline:
            (css if self.inline=='style' else javascript)(text,self.emit,self.getpos()[0])


def parse_html(text,emit=lambda *args:None):
    p=Markup(emit)
    try:
        p.feed(text)
        p.close()
    except (AssertionError,ValueError,RecursionError):
        return Markup(emit)
    return p


def python(text,emit):
    try:
        tree=ast.parse(text.lstrip('\ufeff'))
    except (SyntaxError,ValueError,RecursionError,OverflowError):
        return
    aliases={}
    shadow={a.id for a in ast.walk(tree) if isinstance(a,ast.Name) and isinstance(a.ctx,ast.Store)}
    shadow.update(a.arg for a in ast.walk(tree) if isinstance(a,ast.arg))
    shadow.update(a.name for a in ast.walk(tree) if isinstance(a,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)))
    def type_of(obj):
        if isinstance(obj,ast.Constant):
            return type(obj.value).__name__
        if isinstance(obj,(ast.List,ast.Dict,ast.Set,ast.Tuple,ast.ListComp,ast.SetComp,ast.DictComp)):
            return type(obj).__name__.lower().removesuffix('comp')
        if isinstance(obj,ast.Call) and isinstance(obj.func,ast.Name) and obj.func.id in ('str','int','list','dict','set','float','tuple','range','bytes','input'):
            return 'str' if obj.func.id=='input' else obj.func.id
        if isinstance(obj,ast.Name):
            return aliases.get(obj.id,obj.id)
        if isinstance(obj,ast.Attribute):
            return type_of(obj.value)+'.'+obj.attr
        return ''
    nodes=sorted(ast.walk(tree),key=lambda n:getattr(n,'lineno',0))
    if len(tree.body)>1:
        emit('Logic','Sequência',tree.body[1].lineno)
    original_lines=text.splitlines()
    for n in nodes:
        line=getattr(n,'lineno',1)
        if type(n) in (ast.Assign,ast.Compare,ast.FunctionDef):
            emit('Logic',{ast.Assign:'Atribuição',ast.Compare:'Comparação',ast.FunctionDef:'Função'}[type(n)],line)
        if isinstance(n,ast.BinOp):
            if type(n.op) in (ast.Mod,ast.Mult,ast.Add):
                emit('Logic',{ast.Mod:'Resto',ast.Mult:'Produto',ast.Add:'Soma'}[type(n.op)],line)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):emit('Logic','Negação',line)
        if isinstance(n,ast.AugAssign) and isinstance(n.op,ast.Add):emit('Logic','Acumulador',line)
        if isinstance(n,ast.BoolOp):emit('Logic','E lógico' if isinstance(n.op,ast.And) else 'OU lógico',line)
        if isinstance(n,ast.If) and original_lines[line-1].lstrip().startswith('elif '):emit('Python','elif',line)
        if isinstance(n,(ast.Break,ast.Continue)):emit('Python',type(n).__name__.lower(),line)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='pytest':
            emit('Testing','pytest.'+n.func.attr+'()',line)
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            emit('Python','import' if isinstance(n,ast.Import) else 'from … import',line)
            for a in n.names:
                known=a.asname or a.name.split('.')[0]
                aliases[known]=(n.module+'.' if getattr(n,'module',None) else '')+a.name
                if 'pytest' in (getattr(n,'module',None),a.name):
                    emit('Testing','pytest',line)
        if isinstance(n,ast.Assign):
            for target in n.targets:
                if isinstance(target,ast.Name):
                    aliases[target.id]=type_of(n.value)
        if isinstance(n,ast.Call):
            if isinstance(n.func,ast.Name) and n.func.id in shadow:
                continue
            emit('Python',type_of(n.func)+'()',line)
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            emit('Python','def',line)
        if isinstance(n,(ast.For,ast.While,ast.AsyncFor)):
            emit('Logic','Repetição',line)
            emit('Python','while' if isinstance(n,ast.While) else 'for',line)
        if isinstance(n,ast.If):
            emit('Logic','Decisão',line)
            emit('Python','if',line)
        if isinstance(n,ast.Assert):
            emit('Testing','assert',line)


def javascript(text,emit,base=1):
    code=mask(text,r"""//[^\n]*|/\*.*?(?:\*/|$)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`""")
    types={}
    raw_lines=text.splitlines()
    for n,line in enumerate(code.splitlines(),base):
        for name,value in re.findall(r'\b(?:const|let|var)\s+(\w+)\s*=\s*(\[|new\s+\w+)',line):
            types[name]='Array' if value=='[' else value.split()[-1]
        for k in re.findall(r'\b(const|let)\s+[\w{$\[]',line):
            emit('JavaScript',k,n)
        for obj,method in re.findall(r'(?:(\b\w+|\])\s*\.\s*)?\b(\w+)\s*\(',line):
            kind=types.get(obj,'Array' if obj==']' else obj)
            if 'playwright' in text:
                if method in ('getByRole','getByLabel','setViewportSize','toBeVisible','toBeFocused','toHaveAttribute','toHaveTitle'):emit('Testing',method+'()',n)
                if (obj,method) in (('page','goto'),('keyboard','press')):emit('Testing',obj+'.'+method+'()',n)
            if method=='focus' and 'Escape' in text:emit('Accessibility','Retorno do foco',n)
            if method in ('querySelectorAll','closest','createElement','preventDefault'):emit('JavaScript',method+'()',n)
            if ('node:' in text or 'require(' in code) and method in ('readFile','readdir','stat','resolve','basename','extname','createServer','join') and (method!='join' or obj=='path'):
                emit('Node.js',method+'()',n)
            if method in ('useState','useEffect','useMemo','useCallback','useRef','useId','useContext','useReducer','createContext','memo'):
                emit('React',method+'()',n)
            if method=='require':
                emit('Node.js','require()',n)
            if method=='fetch':
                raw=raw_lines[n-base]
                explicit=re.search(r'''method\s*:\s*['"](\w+)''',raw,re.I)
                if explicit or re.search(r'''fetch\s*\(\s*['"][^'"]+['"]\s*\)''',raw):
                    emit('REST',explicit[1].upper() if explicit else 'GET',n)
            if method in ('getAttribute','setAttribute','focus','querySelector','getElementById','addEventListener','matchMedia','fetch'):
                emit('JavaScript',method+'()',n)
            if kind:
                emit('JavaScript',kind+'.'+method+'()',n)
        for key in ('process.env','process.argv'):
            if key in line:emit('Node.js',key,n)
        for name in re.findall(r'<(Fragment|Suspense)\b',line):emit('React',name,n)
        if 'module.exports' in line:
            emit('Node.js','module.exports',n)
        if re.search(r'\bif\s*\(',line):
            emit('Logic','Decisão',n)
        if re.search(r'\b(?:for|while)\s*\(',line):
            emit('Logic','Repetição',n)
        if re.search(r'\bpage\.(?:keyboard|locator|getByRole|goto)\b',line) and 'playwright' in text:
            emit('Testing','Playwright',n)


def scan(path,text,emit):
    ext=ext_of(path)
    if path.lower() in ('contributing.md','.github/contributing.md') and text.strip():
        emit('GitHub','CONTRIBUTING.md',1)
    if path.lower()=='readme.md' and text.strip():
        emit('GitHub','README.md',1)
    if ext in ('html','htm'):
        parse_html(text,emit)
    if ext=='css':
        css(text,emit)
    if ext=='py':
        python(text,emit)
    if ext in ('js','mjs','cjs','ts','jsx','tsx'):
        javascript(text,emit)
    if ext in ('ts','tsx','java'):
        clean=mask(text,r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""")
        for i,line in enumerate(clean.splitlines(),1):
            choices='public|private|static|final|new|ArrayList|HashMap|HashSet|String|int' if ext=='java' else 'string|number|boolean|unknown|readonly|void|never|Partial|Pick|Record'
            for word in re.findall(r'\b('+choices+r')\b',line):
                emit('Java' if ext=='java' else 'TypeScript',word,i)
            for name in re.findall(r'\b(interface|type|class)\s+[A-Za-z_$]',line):
                emit('Java' if ext=='java' else 'TypeScript',name,i)
    if ext=='sql':
        text=mask(text,r"--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'")
        for i,line in enumerate(text.splitlines(),1):
            for item in re.findall(r'\b(DISTINCT ON|OFFSET|EXPLAIN|FILTER|JSONB|SERIAL|UUID)\b',line.upper()):emit('PostgreSQL',item,i)
            for fn in re.findall(r'\b(COUNT|SUM|NOW|DATE_TRUNC)\s*\(',line.upper()):emit('SQL' if fn in ('COUNT','SUM') else 'PostgreSQL',fn+'()',i)
            for name in re.findall(r'\b(SELECT|WHERE|GROUP BY|JOIN|HAVING|LIMIT|ORDER BY|DISTINCT|LIKE|BETWEEN|IN|AS|RETURNING|ILIKE)\b',line.upper()):
                emit('PostgreSQL' if name in ('RETURNING','ILIKE') else 'SQL',name,i)
    if ext in ('sh','bash','docker','tf','yaml','yml'):
        for i,line in enumerate(text.splitlines(),1):
            words=line.strip().split()
            if not words or words[0].startswith('#'):
                continue
            if ext in ('sh','bash'):
                emit('Linux',words[0],i)
            if ext=='docker':
                emit('Docker',words[0].upper(),i)
            if ext=='tf' and words[0] in ('provider','locals','variable','data','output','module','resource'):emit('Cloud',words[0],i)
            if ext=='tf' and words[0]=='terraform':
                emit('Cloud','Terraform',i)
            if ext in ('yaml','yml') and line.startswith('AWSTemplateFormatVersion:'):
                emit('Cloud','CloudFormation',i)
            if ext in ('yaml','yml') and 'AWSTemplateFormatVersion:' in text:emit('Cloud',words[0].rstrip(':'),i)
            if path.startswith('.github/workflows/'):emit('GitHub',words[0].rstrip(':'),i)
            if path.startswith('.github/workflows/') and line.startswith('jobs:'):
                emit('GitHub','Actions',i)


class Journal:
    """Inspect changed lines in context. Keep counts and links, never source text."""
    def __init__(self):
        self.evidence={}
        self.files=set()

    def add(self,t,k,url='',day=''):
        key=t+'|'+k
        if key not in INDEX:
            return
        data=self.evidence.setdefault(key,dict(count=0,links=[]))
        data['count']+=1
        if url:
            data['links']=sorted(set(map(tuple,data['links']))|{(str(day),url)},reverse=True)[:3]

    def history(self,folder,repo,user,sha,day,rows):
        if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo) or not re.fullmatch('[0-9a-f]{40}',sha):
            return
        commit='https://github.com/'+repo+'/commit/'+sha
        self.add('Git','commit',commit,day)
        valid={p for _,p,a,_ in rows if a and ext_of(p) in TYPES|{'docker'} and
               (not excluded(repo,p,user) or p.lower()=='readme.md' or p.startswith('.github/workflows/'))}
        if not valid:
            return
        diff=subprocess.check_output(['git','-c','core.quotePath=false','diff-tree','--root','--no-commit-id',
             '--find-renames','--no-ext-diff','--no-textconv','-r','-U0',sha,'--'],cwd=folder)
        paths=defaultdict(set)
        current=None
        for raw in diff.splitlines():
            if raw.startswith(b'+++ b/'):
                current=raw[6:].rstrip(b'\t').decode('utf8','replace')
            if current in valid and raw.startswith(b'@@ '):
                m=re.search(rb' \+(\d+)(?:,(\d+))? @@',raw)
                if m:
                    start=int(m[1])
                    paths[current].update(range(start,start+min(int(m[2] or 1),350000)))
        if not paths:
            return
        with subprocess.Popen(['git','cat-file','--batch'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as reader:
            for path,lines in paths.items():
                if '\n' in path or '\r' in path or not lines:
                    continue
                reader.stdin.write((sha+':'+path+'\n').encode())
                reader.stdin.flush()
                header=reader.stdout.readline().split()
                if len(header)!=3 or header[1]!=b'blob':
                    continue
                size=int(header[-1])
                if size>350000:
                    while size:
                        block=reader.stdout.read(min(65536,size))
                        if not block:
                            raise EOFError('Truncated git blob')
                        size-=len(block)
                    reader.stdout.read(1)
                    continue
                text=reader.stdout.read(size+1)[:-1].decode('utf8','replace')
                if '\x00' in text:
                    continue
                link='https://github.com/'+repo+'/blob/'+sha+'/'+quote(path)+'#L'
                self.files.add((repo,path))
                seen=set()
                def record(t,k,line):
                    if line in lines and (t,k,line) not in seen:
                        self.add(t,k,link+str(line),day)
                        seen.add((t,k,line))
                scan(path,text,record)
            reader.stdin.close()
            if reader.wait():
                raise RuntimeError('Could not read public history')
