"""Create profile Markdown with local configuration. Never overwrite an existing README."""
import json,sys,re
from pathlib import Path
from html import escape
base=Path(__file__).resolve().parent

def make(user,folder,personal=False):
    if not re.fullmatch('[a-zA-Z0-9-]{1,39}',user):raise ValueError('Use a GitHub username')
    folder.mkdir(exist_ok=True,parents=True)
    cfg=json.loads((base/'progresso.json').read_text(encoding='utf-8-sig'))
    root=f'https://github.com/{user}/{user}'
    raw=f'https://raw.githubusercontent.com/{user}/{user}/output/'
    def guild_card(index):
        text = ("Download the interactive guild · Open the HTML file in your browser",
                "Baixar a guilda interativa · Abra o arquivo HTML no navegador",
                "Descargar el gremio interactivo · Abre el archivo HTML en el navegador")[index]
        action=f'[{text}]({root}/raw/refs/heads/output/Guilda.html)'
        if user.lower()=='thinbs87':
            label=["Explore DevQuest","Explorar o DevQuest","Explorar DevQuest"][index]
            action=f'**[{label}](https://devquest-guilda-thinbs87.brawnysunbird128.chatgpt.site/#biblioteca)**'
        return (f'<picture>\n  <source media="(max-width: 620px)" srcset="{raw}hero-mobile.svg">\n'
                f'  <img src="{raw}hero.svg" alt="DevQuest · XP">\n</picture>\n\n'
                f'{action}')
    def img(n,caption):return f'![{caption}]({raw}{n}.svg)'
    words=[["","Selected work","Technology ranking","My learning journey","Activity and statistics","Practice XP counts code, files and activity. The second chart counts commits by weekday and local hour, not time spent. Each radar axis uses the highest level in that group.","About this project"],
           ["-PT","Projetos em destaque","Ranking de tecnologias","Minha jornada","Atividade e estatísticas","O XP de prática considera código, arquivos e atividade. O segundo gráfico conta commits por dia da semana e hora local. Cada eixo do radar usa o maior nível do grupo.","Sobre o projeto"],
           ["-ES","Proyectos destacados","Ranking de tecnologías","Mi aprendizaje","Actividad y estadísticas","El XP de práctica incluye código, archivos y actividad. El segundo gráfico cuenta commits por día y hora local. Cada eje usa el nivel más alto del grupo.","Sobre el proyecto"]]
    introduction=["I use DevQuest to connect programming concepts with examples in my public projects and choose what to practice next.",
                  "Uso o DevQuest para encontrar exemplos nos meus projetos públicos e escolher o que praticar em seguida.",
                  "Uso DevQuest para encontrar ejemplos en mis proyectos públicos y elegir qué practicar después."]
    for i,(suffix,proj,skill,story,stats,explain,about) in enumerate(words):
        nav='[English](README.md) · [Português](README-PT.md) · [Español](README-ES.md)'
        if cfg.get('linkedin'):nav+=' · [LinkedIn]('+cfg['linkedin']+')'
        intro,work=cfg.get('intro',['']*3)[i],[]
        for p in cfg['projetos']:
            if p.get('planejado'):continue
            label=p['nome']
            if p['url']:label=f"[{label}]({p['url']})"
            if p.get('codigo'):label+=' · [GitHub]('+p['codigo']+')'
            work.append('- **'+label+'** · '+', '.join(p['tecnologias'])+'  \n  '+p.get('descricao',['']*3)[i])
        if not work:work=['- [DevQuest]('+root+'/tree/main/devquest) · Python, SVG, GitHub Actions']
        content=['# '+cfg.get('nome',user),nav,intro,'## '+proj,'\n'.join(work),'## '+skill,
            img('ranking',skill+' · 365 days'),'## '+story,introduction[i],guild_card(i),
            '## '+stats,explain,img('months','XP'),img('pattern','Commits'),img('stats','Radar'),
            img('cobrinha','GitHub · Snake'),f'[{about} · DevQuest](devquest/README.md) · [MIT](devquest/LICENSE)']
        path=folder/('README'+suffix+'.md')
        if path.exists():raise FileExistsError(path)
        path.write_text('\n\n'.join(content)+'\n',encoding='utf8')
if __name__=='__main__':
    make(sys.argv[1],Path('profile-preview'))
