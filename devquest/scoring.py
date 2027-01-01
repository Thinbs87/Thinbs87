"""Auditable practice and project credit. Uses Git data, never executes student code."""
import ast
from http.client import HTTPSConnection, HTTPException
import re
import subprocess
from urllib.parse import urlsplit, unquote


def changes(folder, sha):
    """Parse Git's NUL format, including the two paths of a rename."""
    data = subprocess.check_output([
        'git', 'diff-tree', '--root', '--no-commit-id', '-r', '--find-renames',
        '--ignore-cr-at-eol', '--numstat', '-z', sha, '--'], cwd=folder)
    rows = iter(data.split(bytes(1)))
    for row in rows:
        if not row:
            continue
        added, removed, dest = row.split(b'\t', 2)
        source = None
        if not dest:
            source = next(rows).decode('utf8', 'surrogateescape')
            dest = next(rows)
        if added != b'-':
            yield source, dest.decode('utf8', 'surrogateescape'), int(added), int(removed)


def excluded(repo, path, user):
    if repo.lower() == f'{user}/{user}'.lower() and path.startswith(
            ('devquest/', '.github/workflows/', 'README')):
        return True
    return bool(re.search(
        r'(^|/)(node_modules|dist|build|vendor|venv|[.]venv|coverage|target|__pycache__|[.]next|out)/'
        r'|[.]min[.]|(-lock[.]json|[.]lock|[.]map|[.]generated[.]\w+)$', path, re.I))


def collect_history(folder, repo, user, commits, observe, days, removed):
    # The API serves newest first. Follow each file forward through the Git history.
    order = subprocess.check_output(
        ['git', 'rev-list', '--reverse', '--topo-order', 'HEAD'], cwd=folder
    ).decode().splitlines()
    lineage = {}
    inspected = set()
    for sha in order:
        if sha not in commits:
            continue
        day = commits[sha]
        rows = list(changes(folder, sha))
        if hasattr(observe, 'history'):
            observe.history(folder, repo, user, sha, day, rows)
        moves = {src: lineage.pop(src, (repo, src)) for src, dest, _, _ in rows if src}
        for src, dest, adds, deletes in rows:
            if dest.lower() == 'readme.md':
                observe(folder, dest, repo)
            if excluded(repo, dest, user):
                continue
            if src and not excluded(repo, src, user):
                lineage[dest] = moves[src]
            key = lineage.setdefault(dest, (repo, dest))
            # Inspect the final name even for a pure move. No extra practice credit.
            if dest not in inspected:
                inspected.add(dest)
                observe(folder, dest, repo)
            if not adds and not deletes:
                continue
            ext = dest.rsplit('.', 1)[-1].lower() if '.' in dest.split('/')[-1] else 'sem ext.'
            removed[day] += deletes
            days[day].append((ext, key, adds))


def python_proof(body):
    try:
        nodes = list(ast.walk(ast.parse(body.lstrip('\ufeff'))))
    except (SyntaxError, ValueError, RecursionError):
        return set()
    calls = {n.func.id for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    kinds = {type(n) for n in nodes}
    proof = set()
    if calls & {'input', 'print'}:
        proof.add(1)
    if kinds & {ast.Assign, ast.AnnAssign, ast.AugAssign}:
        proof.add(2)
    if ast.If in kinds:
        proof.add(3)
    if kinds & {ast.For, ast.While, ast.AsyncFor}:
        proof.add(4)
    if kinds & {ast.FunctionDef, ast.AsyncFunctionDef} and (
            kinds & {ast.List, ast.Set, ast.Dict, ast.Tuple, ast.ListComp, ast.DictComp, ast.SetComp}
            or calls & {'list', 'dict', 'set', 'tuple'}):
        proof.add(6)
    if 'open' in calls and ast.ExceptHandler in kinds:
        proof.add(7)
    return proof


def pages_repo(url, user):
    # Only link the profile owner's normal Pages URLs. Never fetch a URL from config.
    site = urlsplit(url)
    if site.scheme != 'https' or site.netloc.lower() != f'{user}.github.io'.lower():
        return ''
    path = unquote(site.path).strip('/').lower()
    if path in ('', 'index.html'):
        return site.netloc.lower()
    if path.endswith('/index.html'):
        path = path[:-11]
    return path if '/' not in path else ''


def pages_live(url, user):
    # No tokens, external hosts, custom ports or redirect following.
    if not re.fullmatch(r'[A-Za-z0-9-]+', user) or not pages_repo(url, user):
        return False
    conn = HTTPSConnection(user.lower() + '.github.io', timeout=8)
    try:
        conn.request('HEAD', urlsplit(url).path or '/')
        return conn.getresponse().status == 200
    except (HTTPException, OSError, ValueError):
        return False
    finally:
        conn.close()


def scored_projects(projects, user, published_repos):
    seen = set()
    for project in projects:
        if project.get('planejado'):
            continue
        url = project.get('url', '').strip()
        repo = pages_repo(url, user)
        identity = (project.get('codigo') or url or project['nome']).rstrip('/').casefold()
        keys = {identity}
        if url:
            keys.add(url.rstrip('/').casefold())
        if repo:
            keys.add(f'https://github.com/{user.casefold()}/{repo}')
        if keys & seen:
            raise ValueError('Projeto duplicado em progresso.json: ' + project['nome'])
        seen.update(keys)
        marks = set(project['marcos'])
        if 'published' not in marks and repo and repo in published_repos and pages_live(url, user):
            marks.add('published')
        if 'published' in marks and not url:
            raise ValueError('Projeto publicado sem URL: ' + project['nome'])
        tech = list(dict.fromkeys(project['tecnologias']))
        used = set(project.get('tecnologias_praticadas', tech))
        if not tech or not used.issubset(tech):
            raise ValueError('Confira tecnologias e tecnologias_praticadas em ' + project['nome'])
        yield dict(project, marcos=sorted(marks), tecnologias=tech, praticadas=used)
