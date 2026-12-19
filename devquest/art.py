"""Original pixel equipment. Each cell is one pixel in a 21 × 21 tile."""
import math
# a = deep shade, b = body, c = highlight, w = bright, g = trim
sprites={
'HTML':'....ggg..../..ggcccgg../ggccbbbccgg/gbbbbbbbbbg/gbcbbgbbcbg/gbcbbgbbcbg/gbcbgggbcbg/gbabbgbbabg/gbabbgbbabg/.gbaabaabg./..gbaaaag../...gbaag.../....ggg....',
'CSS':'...ggggg.../..gabbbaag./..bcccccb../..bcbbbab../.bcbbbbaab./.bcbcbbaab./bcbbbcbbaab/bcbabcbbaab/bababbbbaab/gagagagagag',
'Python':'....bbbb.../...bcwwwb../...bcwawb../...bbbbbb../....gggg.../.....bc..../.....bc..../.bb..bc..../..cbbbc..../...gga.....',
'JavaScript':'.....w...../....cwc..../....cwb..../....cwb..../....cwb..../....cwb..../....cwb..../....cwb..../..g.cwb.g../..ggggggg../.....a...../.....g...../.....a...../....ggg....',
'TypeScript':'....ccw..../...ccwwb.../..cbcwabb../.cbbcwaabb./.cbbcwaabb./..bbcwaab../...bcwaa.../....bwa..../.....a.....',
'React':'..bb...bb../.b..b.b..b./.b...b...b./..b.ggg.b../bbbbgwgbbbb/..b.ggg.b../.b...b...b./.b..b.b..b./..bb...bb..',
'Node.js':'.....g...../...bbbcb.../.bb..b..bb./b..b.b....b/b...bb....b/b....bb...b/b....b.b..b/.bb..b..bb./...bcbcb.../.....g.....',
'SQL':'ggggg.ggggg/gcccbgbcccg/gbbbbg bbbbg/gbwwbg bwwbg/gbbbbg bbbbg/gbwbbg bbwbg/gbbbbg bbbbg/gaaaag aaaag/ggggggggggg/....ggg....',
'Java':'....ggg..../..ccgggbb../.ccbbgbbab./bcbbbgbbaab/bgggggggggb/baaaagaaaab/bba..g..abb/bba..g..abb/.ba..g..ab./.ba.....ab.',
'Git':'...gggggg../...bcccab../...bbbabb../...bcbaab../...gbgggg../...bbbaab../..bcbbbab../.ccbbbaab../bbbbbaaaaab/ggggggggggg',
'GitHub':'....ggg..../..gcwwwcg../.gbcwwwcbg./.gbcwwwcbg./..gbbbabg../....ggg..../...bcbab.../..bcbbaab../.ggggggggg.',
'Logic':'....ggg..../..gcbbbgg../.gbbcwbbbg./gbbccwcaabg/.gbbcwbbbg./..ggbbbgg../....ggg....',
'PostgreSQL':'..gggg...../.gccccg..../.gc..bg..../.gbbbbg..../..gggg...../....gg...../.....gg..../......gg.g./.......ggg./........ggg',
'Docker':'...g.g.g.g./...bcbcbcb./...bcbcbcb./.b.bbbbbbb./.cbgbbgaba./..bbggbbaa./...baaaaaa./...ggggggg./...bcbbaaa.',
'Linux':'....ggg..../..ggbbbgg../.gbbbbwcag./gbbbbwcaaag/gbbbwcbaaag/gbbwccbaaag/.gaacbaaag./..ggbaagg../....ggg....',
'REST':'...ccccc.../..cbbbbbb../.cbbaaabbc./.cba...abc./.cba...abc./.cba...abc./.cba...abc./.bba...abb./.gba...abg./ggggggggggg',
'Testing':'...gggg..../..gccbbg.../.gcwwbbbg../.gcwbbbbg../.gcbbbabb../..gbbaag.../...ggggg.../.......gg../........gg./.........gg',
'Cloud':'c.........c/cc.......cc/bbc.....cbb/cbbc...cbbc/.cbbc.cbbc./..bbc.cbb../..acb.bca../...ab.ba...',
'Accessibility':'...ggggg.../.ggccwccgg./gc.......cg/.ggbbbbbgg./...ggggg.../.....w...../....www..../.....w.....'}
stages=['Dormant','Copper','Jade','Azure','Ivory','Amethyst','Crimson','Frost','Solar','Astral','Celestial']
inks=['#65728c','#f99662','#51dab0','#58a6fc','#dbdbff','#c794ff','#ff7283','#51e4f7','#ffc35c','#da88fb','#ffd769']
def tile(t,n,x,y,size,compact=False):
    def shade(hexcode,m):
        return '#'+''.join(f'{int(int(hexcode[i:i+2],16)*m):02x}' for i in (1,3,5))
    c=inks[n]
    pal={'a':shade(c,.48),'b':c,'c':'#c9eeff','w':'#fffcef','g':'#ffcf76' if n>=4 else shade(c,.72),'v':'#a390fc'}
    cells={}
    def put(u,v,k):
        if 0<=u<=20 and 0<=v<=20: cells[u,v]=k
    rows=sprites[t].replace(' ','').split('/')
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k!='.':put(5+i,(21-len(rows))//2+j,k)
    for side in (-1,1):
        def mirror(d,j,k): put(10+side*d,j,k)
        if n>=2: mirror(4,6,'w')
        if n>=3:
            for j in range(3):mirror(6,j+8,'g')
        if n>=4:
            mirror(5,5,'b');mirror(6,4,'c')
        if n>=5:
            for j in range(3):mirror(4-j,16+j,'g')
        if n>=6:
            for j in range(3):mirror(5+j,10-j,'w')
        if n>=7:
            for j in range(3):
                for i in range(3-j):mirror(6+i,13-j-i,'c' if i==2 else 'b')
        if n>=8:
            for j in range(3):mirror(j,3,'g')
            mirror(2,2,'g');mirror(0,1,'w');mirror(0,2,'g')
        if n>=9:
            for j in range(4):mirror(6+j,8-j,'v');mirror(6+j,7-j,'c')
        if n>=10:
            for j in range(3):
                mirror(8,13+j,'w');mirror(7+j,14,'w')
                mirror(6+j,2+j,'g')
            mirror(0,19,'w')
    if t=='Python':
        for j in range(n): put(6-j%3,12-j//3,'g' if j%3==0 else 'b')
    if t=='JavaScript':
        for j in range(n//2):put(8,10-j,'b');put(12,10-j,'b')
    if t=='CSS':
        for j in range(n):put(5+j,14-j%3,'g')
    if t=='HTML':
        for j in range(n):put(6+j,7,'c' if j%2 else 'w')
    if compact:
        for u,v in list(cells):
            if u<5 or u>15 or v>17 or v<3:
                del cells[u,v]
        if n>=8:
            for u in range(8,13):put(u,3,'g')
            for u in [8,10,12]:put(u,2,'g')
    paths={}
    for (u,v),k in cells.items():
        paths.setdefault(k,[]).append(f'M{u} {v}h1v1h-1Z')
    body=''.join(f'<path fill="{pal[k] if n else inks[0]}" d="{"".join(seq)}"/>' for k,seq in paths.items())
    return f'<g transform="translate({x} {y}) scale({size/21})" shape-rendering="crispEdges"><title>{t} · {stages[n]}</title>{body}</g>'
