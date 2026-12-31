"""Self-contained SVG panels with reusable, locally bundled 3D-style illustrations."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from zipfile import ZipFile

import guild
import guild_view

ROOT = Path(__file__).resolve().parent
sprites = [line.split("|")[0] for line in (ROOT/"trilhas.txt").read_text(encoding="utf-8-sig").splitlines()]
stages = ["Dormant","Copper","Jade","Azure","Ivory","Amethyst","Crimson","Frost","Solar","Astral","Celestial"]
inks = ["#65728c","#f99662","#51dab0","#58a6fc","#dbdbff","#c794ff","#ff7283","#51e4f7","#ffc35c","#da88fb","#ffd769"]
WHITE, DIM, GOLD, LILAC, MINT = "#f6f5ff", "#b7bfd9", "#ffda8f", "#caafff", "#73e7c5"
ROMAN = ("–","I","II","III","IV","V","VI","VII","VIII","IX","X")


@lru_cache(maxsize=160)
def asset(key):
    source = "arms" if key.startswith("arm-") else "forms" if key.startswith(("man-", "woman-")) else "miniatures"
    with ZipFile(ROOT / (source + ".zip")) as archive:
        return b64encode(archive.read(key+".jpg")).decode("ascii")


def pack(svg):
    """Include each referenced bitmap once, even in the 190-item armory."""
    keys = sorted(set(re.findall(r'href="#dq-([a-z]+-\d\d(?:-\d\d)?)"', svg)))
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
    image, tier = player["image"], party["bond"]
    focus = guild.featured(levels, xp)
    n = levels[focus]
    featured = list(dict.fromkeys(t for t in [focus, *sprites] if levels.get(t)))[:3]
    idx = sum(party["active"] >= start for start,*_ in guild.FINISHES)-1
    _,finish,color = guild.FINISHES[idx]
    pet = ("owl",tier-1) if image==3 else ("pet",image)
    body = "woman" if player["portrait"]=="female" else "man"
    remaining = max(0, target-points)
    next_level = "Maximum level" if level==100 else f"{remaining:,} XP to level {level+1}" if remaining else "XP ready"

    for mobile in (False, True):
        columns = 1 if mobile else 2
        start = 1240 if mobile else 722
        height = start + 110*((len(aides)+columns-1)//columns) + 12
        p = Panel("DEVQUEST     /     "+name, height*(2 if mobile else 1), note)
        if mobile:
            p.add('<g transform="scale(2)">')
        # Each illustration is 4:5. Keep the boots and companion inside the frame.
        h = 414 if mobile else 483
        x = 250 if mobile else 225
        top = 40 if mobile else 70
        p.box(x-.40*h,top,.8*h,h,"#0b1125",18)
        p.add(picture(body,image,x-h*.5,top,h))
        p.box(x-116,top+h-32,232,40,"#35284e",18)
        p.text(x,top+h-5,player["name"],24,GOLD,700,"middle",210)

        start_x, y, w = (20,502,460) if mobile else (445,98,525)
        p.text(start_x,y,f"LEVEL {level:02}    /    {title.upper()}",18,LILAC,700,width=w)
        p.text(start_x,y+46,f"{points:,} XP",36,WHITE,700,width=205)
        p.text(start_x+w,y+44,next_level,18,MINT,700,"end",w-215)
        p.meter(start_x,y+62,w,(points-floor)/max(1,target-floor) if level<100 else 1)
        p.text(start_x,y+104,"NEXT CHALLENGE" if level<100 else "JOURNEY COMPLETE",15,GOLD,700)
        p.text(start_x+w,y+104,"Requirement met" if goal[0] else "In progress",16,MINT if goal[0] else GOLD,600,"end")
        p.text(start_x,y+132,goal[1],20,WHITE,700,width=w)
        for i,t in enumerate(featured):
            x = start_x+i*(w+9)/3
            width = (w-18)/3
            p.box(x,y+151,width,222,"#10172d")
            cx = x+width/2
            p.text(cx,y+180,t+" · "+ROMAN[levels[t]],19,inks[levels[t]],700,"middle",width-14)
            p.add(picture(f"arm-{image:02}",sprites.index(t),cx-54,y+189,108))
            p.text(cx,y+317,guild_view.ATLAS["weapons"][image],18,WHITE,700,"middle",width-12)
            p.text(cx,y+339,guild_view.ATLAS["trails"][t]["suffix"],16,GOLD,600,"middle",width-12)
            p.text(cx,y+361,f"{xp[t]:,} XP",16,DIM,600,"middle")
        if not featured:
            p.box(start_x,y+151,w,222)
            p.text(start_x+w/2,y+249,"Locked",25,GOLD,700,"middle")
            p.text(start_x+w/2,y+285,"Finish a first skill quest to equip a weapon.",17,DIM,500,"middle",w-20)
        p.text(start_x,y+403,f"{days} active days   ·   {courses} courses   ·   {badges} badges   ·   {sum(bool(v) for v in levels.values())} skills",17,WHITE,600,width=w)
        p.text(start_x,y+433,"Latest badge   ·   "+latest,16,DIM,500,width=w)
        y = 958 if mobile else 576
        x = 18 if mobile else 24
        p.box(x,y,464 if mobile else 470,132,"#111930")
        p.add(seal(*pet,tier,x+8,y+8,114,color,idx))
        p.text(x+134,y+28,"COMPANION    /    "+ROMAN[tier],15,color,700)
        p.text(x+134,y+58,player["gear"][3][tier-1],21,WHITE,700,width=310)
        p.text(x+134,y+86,f"{party['commits']:,} commits",18,DIM,600)
        p.text(x+134,y+112,f"{finish}  ·  {party['active']}/28 days",17,color,600,width=315)
        if mobile:
            y += 141
        p.box(18 if mobile else 506,y,464 if mobile else 470,132,"#111930")
        for j,kind in enumerate(("outfit","relic"),1):
            x = (135 if mobile else 625)+230*(j-1)
            p.add(seal(kind,image,n,x-42,y+7,84))
            p.text(x,y+113,player["gear"][j][n-1] if n else "Locked",17,WHITE,600,"middle",216)
        for k,(tool,amount) in enumerate(aides):
            rank = guild.stage(amount,guild.GUIDE_MARKS)
            guide = guild.GUIDES[tool]
            x,y = (18 if mobile else 24)+482*(k%columns),start+110*(k//columns)
            p.box(x,y,464 if mobile else 470,100,"#171f39")
            p.add(seal("aid",guide["image"],rank,x+18,y+7,86))
            p.text(x+134,y+31,guide["name"]+"  ·  "+ROMAN[rank],21,inks[rank],700,width=310)
            p.text(x+134,y+57,guide["items"][rank-1],17,WHITE,600,width=310)
            p.text(x+134,y+82,tool+"  ·  "+str(amount),16,DIM,width=310)
        if mobile:
            p.add('</g>')
        p.save(folder,"hero-mobile" if mobile else "hero")



def evolution(folder, player, party, levels, xp, note):
    focus = guild.featured(levels,xp)
    p = Panel(player["name"]+"    /    Equipment",928,note)
    p.text(35,84,"Skill tier",16,DIM,600)
    for i,kind in enumerate(("weapon","outfit","relic")):
        group, icon = (kind, player["image"]) if i else ("arm-%02d" % player["image"], sprites.index(focus))
        p.add(picture(group,icon,159+279*i,63,55))
        p.text(227+279*i,97,["Weapon","Outfit","Accessory"][i],18,WHITE,700)
    for i in range(10):
        n = i+1
        y = 130+i*48
        on = levels[focus]==n
        p.box(24,y,952,44,"#403361" if on else "#18223e",8)
        p.text(39,y+28,f"{n:02}   {stages[n]}",16,inks[n],700)
        for j in range(3):
            p.text(177+274*j,y+28,player["gear"][j][i],16,WHITE if on else DIM,700 if on else 500,width=255)
    p.text(33,642,("Equipped  ·  "+guild_view.weapon(player,focus)+"  ·  "+focus+"  /  "+ROMAN[levels[focus]]) if levels[focus] else "Complete a first skill quest to equip a set.",18,GOLD,700)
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
