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
        return (f'<picture>\n  <source media="(max-width: 620px)" srcset="{raw}hero-mobile.svg">\n'
                f'  <img src="{raw}hero.svg" alt="DevQuest · XP">\n</picture>\n\n'
                f'[{text}]({root}/raw/refs/heads/output/Guilda.html)')
    def img(n,caption):return f'![{caption}]({raw}{n}.svg)'
    def fold(title,*contents):
        return '<details>\n<summary>'+title+'</summary>\n\n'+'\n\n'.join(contents)+'\n\n</details>'
    words=[
    ('','Selected work','Skills in practice','My learning journey','Attributes and current abilities','Quest log · all 190 milestones','Level progression and equipment','Achievements and unlock criteria','Activity and statistics','Open quest book','Reveal individual requirements','Practice XP counts code, files and activity. The second chart counts commits by weekday and local hour, not time spent. Each radar axis uses the highest level in that group.','These personal goals combine practice and recorded milestones. They do not indicate professional seniority.','About this project'),
    ('-PT','Projetos em destaque','Tecnologias em uso','Minha jornada','Atributos e capacidades atuais','Missões · veja as 190 etapas','Níveis e equipamentos','Conquistas e critérios','Atividade e estatísticas','Abrir o diário por tecnologia','Revelar os requisitos de cada medalha','O XP de prática considera código, arquivos e atividade. O segundo gráfico conta commits por dia da semana e hora local. Cada eixo do radar usa o maior nível do grupo.','As metas pessoais combinam prática e marcos registrados. Os títulos não indicam senioridade profissional.','Sobre o projeto'),
    ('-ES','Proyectos destacados','Tecnologías en uso','Mi aprendizaje','Atributos y habilidades actuales','Misiones · 190 hitos','Niveles y equipo','Logros y requisitos','Actividad y estadísticas','Abrir misiones por tecnología','Ver los requisitos de cada medalla','El XP de práctica incluye código, archivos y actividad. El segundo gráfico cuenta commits por día y hora local. Cada eje usa el nivel más alto del grupo.','Los objetivos personales combinan práctica e hitos registrados. Los títulos no indican antigüedad profesional.','Sobre el proyecto')]
    for i,(suffix,proj,skill,story,attr,quest,levels,medals,stats,book,reveal,explain,disclaimer,about) in enumerate(words):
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
            img('ranking','Technology ranking · 365 days'),img('attributes',attr),
            fold(attr+' · +',img('support',attr)), '## '+story,guild_card(i),disclaimer,
            fold(quest,img('quests',quest),'['+book+']('+root+'/blob/output/quests.md)',img('journey','Learning journey')),
            fold(levels,img('tree','Skills'),img('levels','100 levels'),img('armory','Equipment gallery'),img('evolution','Character evolution')),
            fold(medals,'['+reveal+']('+root+'/blob/output/achievements.md)',img('badges',medals)),
            fold(stats,explain,img('months','XP'),img('pattern','Commits'),img('stats','Radar')),
            img('cobrinha','GitHub · Snake'),f'[{about} · DevQuest](devquest/README.md) · [MIT](devquest/LICENSE)']
        path=folder/('README'+suffix+'.md')
        if path.exists():raise FileExistsError(path)
        path.write_text('\n\n'.join(content)+'\n',encoding='utf8')
if __name__=='__main__':
    make(sys.argv[1],Path('profile-preview'))
