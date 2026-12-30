"""Self-contained SVG panels with reusable, locally bundled 3D-style illustrations."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from zipfile import ZipFile

import guild

ROOT = Path(__file__).resolve().parent
sprites = [line.split("|")[0] for line in (ROOT/"trilhas.txt").read_text(encoding="utf-8-sig").splitlines()]
stages = ["Dormant","Copper","Jade","Azure","Ivory","Amethyst","Crimson","Frost","Solar","Astral","Celestial"]
inks = ["#65728c","#f99662","#51dab0","#58a6fc","#dbdbff","#c794ff","#ff7283","#51e4f7","#ffc35c","#da88fb","#ffd769"]
WHITE, DIM, GOLD, LILAC, MINT = "#f6f5ff", "#b7bfd9", "#ffda8f", "#caafff", "#73e7c5"
ROMAN = ("–","I","II","III","IV","V","VI","VII","VIII","IX","X")


@lru_cache(maxsize=160)
def asset(key):
    with ZipFile(ROOT / "miniatures.zip") as archive:
        return b64encode(archive.read(key+".jpg")).decode("ascii")


def pack(svg):
    """Include each referenced bitmap once, even in the 190-item armory."""
    keys = sorted(set(re.findall(r'href="#dq-([a-z]+-\d\d)"', svg)))
    if not keys:
        return svg
    defs = '<defs><clipPath id="round"><circle cx="50" cy="50" r="48"/></clipPath>'
    defs += '<clipPath id="soft"><rect width="100" height="100" rx="10"/></clipPath>'
    for key in keys:
        defs += f'<image id="dq-{key}" href="data:image/jpeg;base64,{asset(key)}" width="100" height="100"/>'
    return svg.replace("</title>", "</title>"+defs+"</defs>", 1)


def picture(group, index, x, y, size, circle=False):
    clip = "round" if circle else "soft"
    return (f'<g transform="translate({x} {y}) scale({size/100})">'
            f'<use clip-path="url(#{clip})" href="#dq-{group}-{index:02}"/></g>')


def star(x, y, size, color):
    return (f'<path transform="translate({x} {y}) scale({size/10})" fill="{color}" '
            'd="M0 -10 Q1 -1 8 0 Q1 1 0 10 Q-1 1 -8 0 Q-1 -1 0 -10"/>  ')


def seal(kind, index, n, x, y, size, color=None, finish=None):
    c = color or inks[n]
    body = [f'<g transform="translate({x} {y}) scale({size/100})" opacity="{1 if n else .34}">',
            '<circle cx="50" cy="50" r="47" fill="#080e20"/>',
            picture(kind, index, 5, 5, 90, True),
            f'<circle cx="50" cy="50" r="45" fill="none" stroke="{c}" stroke-width="2"/>']
    # The tier adds one facet to each side. The arc and crest evolve with it.
    for step in range(n):
        angle = (step-(n-1)/2)*11
        body.append(f'<path d="M48 3L50 0L52 3L50 6Z" transform="rotate({angle} 50 50)" fill="{c}"/>')
    if n >= 3:
        body.append(f'<path d="M7 60Q14 86 37 92 M93 60Q86 86 63 92" fill="none" stroke="{c}" stroke-width="4"/>')
    if n >= 5:
        body.append(star(50, 94, 6, c))
    if n >= 7:
        body.extend(star(u, 21, 6, GOLD) for u in (14,86))
    if n >= 9:
        body.append(f'<path d="M35 3L43 7L50 0L57 7L65 3L59 12H41Z" fill="{c}"/>')
    if n == 10:
        body.extend(star(u, 50, 8, WHITE) for u in (6,94))
    if finish == 0:
        body.append(f'<path d="M78 12a9 9 0 1 0 8 12Q76 24 78 12" fill="{c}"/>')
    elif finish is not None:
        for transform in ("", "translate(100 0) scale(-1 1)"):
            body.append(f'<g transform="{transform}">')
            if finish == 1:
                body.append(f'<path d="M23 86Q0 83 1 55Q17 65 19 79L9 71Z" fill="{c}"/>')
            if finish == 2:
                for k in (0,1,2):
                    body.append(f'<path transform="rotate({k*13} 50 50)" d="M21 88Q6 87 7 72Q19 73 21 88" fill="{c}"/>')
            if finish == 3:
                body.append(f'<path d="M5 41L12 67L27 88" fill="none" stroke="{c}"/>')
                body.extend(star(u,v,6,c) for u,v in ((5,41),(12,67),(27,88)))
            if finish == 4:
                body.append(f'<path d="M25 90Q-3 76 3 40L11 57L12 45L17 71L20 65Z" fill="{c}"/>')
                body.append(star(8,39,9,WHITE))
            body.append('</g>')
    return "".join(body)+"</g>"


def tile(t, n, x, y, size, compact=False):
    return (f'<g><title>{escape(t)} · {stages[n]}</title>' +
            seal("skill",sprites.index(t),n,x,y,size)+"</g>")


class Panel:
    def __init__(self, title, height, note):
        self.parts = []
        self.add = self.parts.append
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img"><title>{escape(title)}</title>')
        self.add('<defs><linearGradient id="night" x1="0" x2="1" y1=".2" y2="1">'
                 '<stop stop-color="#251e46"/><stop offset=".56" stop-color="#101731"/>'
                 '<stop offset="1" stop-color="#090f20"/></linearGradient>'
                 '<linearGradient id="charge"><stop stop-color="#a47bff"/><stop offset="1" stop-color="#77ecda"/></linearGradient></defs>')
        self.box(0,0,1000,height,"url(#night)",22)
        self.add(star(35,36,14,GOLD))
        self.text(60,43,title,22,WHITE,700,width=555)
        self.text(968,42,note,15,DIM,600,"end",340)

    def box(self,x,y,w,h,c="#1c2540",r=12):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')

    def text(self,x,y,value,size=16,color=WHITE,weight=500,anchor="start",width=None):
        value = str(value)
        if width:
            size = min(size, width / max(1, sum(.32 if a in "ij l.,·I" else .91 if a in "WM@" else .68 if a.isupper() else .56 for a in value)))
        self.add(f'<text x="{x}" y="{y}" font-size="{size:.1f}" text-anchor="{anchor}" font-family="Arial,sans-serif" font-weight="{weight}" fill="{color}">{escape(value)}</text>')

    def meter(self,x,y,w,fraction):
        self.box(x,y,w,10,"#394469",5)
        self.box(x,y,min(1,max(0,fraction))*w,10,"url(#charge)",5)

    def save(self, folder, name):
        (folder/(name+".svg")).write_text(pack("".join(self.parts)+"</svg>"),encoding="utf8")


def hero(folder, player, party, *, name, note, level, title, points, floor, target, goal,
         levels, xp, badges, days, courses, latest):
    aides = sorted(party["aides"].items(), key=lambda item: (-item[1],item[0]))
    p = Panel("DEVQUEST     /     "+name, 538+118*((len(aides)+2)//3), note)
    image, tier = player["image"], party["bond"]
    focus = guild.featured(levels, xp)
    n = levels[focus]
    p.add(picture(player["portrait"],image,26,69,248))
    p.box(26,299,248,51,"#332955",12)
    p.text(150,332,player["name"],23,GOLD,700,"middle",227)
    p.text(305,92,"LEVEL "+str(level).zfill(2)+"     /     "+title.upper(),17,LILAC,700,width=655)
    p.text(303,144,f"{points:,} XP",42,WHITE,700,width=320)
    remaining = max(0, target-points)
    p.text(960,141,("Maximum level" if level==100 else f"{remaining:,} XP to level {level+1}" if remaining else "XP ready"),18,MINT,700,"end",300)
    p.meter(305,162,655,(points-floor)/max(1,target-floor) if level<100 else 1)
    p.text(305,203,"NEXT CHALLENGE" if level<100 else "JOURNEY COMPLETE",14,GOLD,700)
    p.text(960,203,"✓ Requirement met" if goal[0] else "In progress",15,MINT if goal[0] else GOLD,600,"end")
    p.text(305,232,goal[1],21,WHITE,700,width=652)
    for i,(value,label) in enumerate(((days,"Active days"),(courses,"Courses"),(badges,"Badges"),(sum(bool(v) for v in levels.values()),"Active skills"))):
        x = 305 + 167*i
        p.box(x,251,154,67)
        p.text(x+14,281,value,24,WHITE,700)
        p.text(x+14,305,label,15,DIM)
    p.text(305,345,"Latest badge   ·   "+latest,16,DIM,500,width=620)
    idx = sum(party["active"] >= start for start,*_ in guild.FINISHES)-1
    _,finish,color = guild.FINISHES[idx]
    p.box(25,370,421,145,"#111930")
    pet = ("owl",tier-1) if image==3 else ("pet",image)
    p.add(seal(*pet,tier,35,378,127,color,idx))
    p.text(175,400,"COMPANION    /    "+ROMAN[tier],14,color,700)
    p.text(175,431,player["gear"][3][tier-1],20,WHITE,700,width=253)
    p.text(175,462,f"{party['commits']:,} commits",17,DIM,600)
    p.text(175,491,f"{finish}  ·  {party['active']}/28 days",16,color,600,width=253)
    p.box(460,370,515,145,"#111930")
    p.text(480,399,"EQUIPPED    /    "+(focus+"    ·    "+ROMAN[n] if n else "Locked"),15,GOLD,700)
    for j,kind in enumerate(("weapon","outfit","relic")):
        x = 550+j*166
        p.add(seal(kind,image,n,x-36,407,72))
        p.text(x,499,player["gear"][j][n-1] if n else "—",15,WHITE,600,"middle",154)
    for k,(tool,amount) in enumerate(aides):
        rank = guild.stage(amount,guild.GUIDE_MARKS)
        guide = guild.GUIDES[tool]
        x,y = 25+321*(k%3),531+118*(k//3)
        p.box(x,y,308,103,"#171f39")
        p.add(seal("aid",guide["image"],rank,x+8,y+9,85))
        p.text(x+101,y+29,guide["name"]+"  ·  "+ROMAN[rank],18,inks[rank],700,width=195)
        p.text(x+101,y+55,guide["items"][rank-1],16,WHITE,600,width=195)
        p.text(x+101,y+80,tool+"  ·  "+str(amount),15,DIM,width=195)
    p.save(folder,"hero")


def evolution(folder, player, party, levels, xp, note):
    focus = guild.featured(levels,xp)
    p = Panel(player["name"]+"    /    Equipment",928,note)
    p.text(35,84,"Skill tier",16,DIM,600)
    for i,kind in enumerate(("weapon","outfit","relic")):
        p.add(picture(kind,player["image"],159+279*i,63,55))
        p.text(227+279*i,97,["Weapon","Outfit","Accessory"][i],18,WHITE,700)
    for i in range(10):
        n = i+1
        y = 130+i*48
        on = levels[focus]==n
        p.box(24,y,952,44,"#403361" if on else "#18223e",8)
        p.text(39,y+28,f"{n:02}   {stages[n]}",16,inks[n],700)
        for j in range(3):
            p.text(177+274*j,y+28,player["gear"][j][i],16,WHITE if on else DIM,700 if on else 500,width=255)
    p.text(33,642,("Equipped  ·  "+focus+"  /  "+ROMAN[levels[focus]]) if levels[focus] else "Complete a first skill quest to equip a set.",18,GOLD,700)
    p.text(33,696,player["pet"]+"    /    Companion bond",22,WHITE,700)
    p.text(965,696,"PUBLIC COMMITS",14,DIM,600,"end")
    for i,minimum in enumerate(guild.BONDS):
        x=77+i*94
        current=party["bond"]==i+1
        if current:
            p.box(x-44,711,88,144,"#403361")
        pet = ("owl",i) if player["image"]==3 else ("pet",player["image"])
        p.add(seal(*pet,i+1,x-41,720,82))
        p.text(x,821,ROMAN[i+1],15,inks[i+1],700,"middle")
        p.text(x,845,minimum,15,WHITE,600,"middle")
    next_bond = "Highest bond reached" if party["bond"]==10 else f"Next bond at {guild.BONDS[party['bond']]:,} commits"
    p.text(36,895,next_bond,17,MINT,700)
    p.text(964,895,"Recent activity changes the finish only.",16,DIM,500,"end")
    p.save(folder,"evolution")
