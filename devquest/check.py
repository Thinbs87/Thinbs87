"""Offline checks. Run after main.py --demo or pass the publication folder."""
from pathlib import Path
import sys,json,re
from xml.etree import ElementTree as ET
from art import tile,sprites
out=Path(sys.argv[1] if len(sys.argv)>1 else 'demo')
files='attributes support armory levels hero hero-mobile ranking badges tree quests stats months journey pattern evolution cobrinha'.split()
for name in files:
    root=ET.parse(out/(name+'.svg')).getroot()
    assert root.tag.endswith('svg')
    for node in root.iter():
        assert not node.tag.endswith('script')
        if 'keyTimes' in node.attrib:
            times=list(map(float,node.get('keyTimes').split(';')))
            assert times==sorted(set(times)) and len(times)==len(node.get('values').split(';')),name
for t in sprites:
    shapes={tuple(re.findall(r'd="([^"]+)"',tile(t,n,0,0,84))) for n in range(1,11)}
    assert len(shapes)==10,t
assert (out/'achievements.md').read_text(encoding='utf8').count('<summary>')==50
assert (out/'quests.md').read_text(encoding='utf8').count('<summary>')==20
assert 1<=json.loads((out/'record.json').read_text())['level']<=100
from guild_view import assets, ATLAS
art = assets()
assert list(ATLAS["trails"]) == sprites
assert all(len(t["tasks"]) == 10 for t in ATLAS["trails"].values())
for i in range(20):
    assert all(f"{body}-{i:02}" in art for body in ("man","woman"))
    assert len({art[f"arm-{i:02}-{k:02}"] for k in range(19)}) == 19
page = (out/"Guilda.html").read_text(encoding="utf8")
assert "{{DATA}}" not in page and "const profile=" in page and "function weapon(" in page
from discovery import INDEX
assert 'const notebook=' in page and 'id="libraryView"' in page
assert {v["t"] for v in INDEX.values()} == set(sprites)
assert all(k==v['t']+'|'+v['k'] and v['u'].startswith('https://') for k,v in INDEX.items())
print(f"Catalog: {len(INDEX)} resources across {len(sprites)} trails")
print('OK: 16 images, 40 characters, 380 weapons, 19 quest chains, 50 badges.')

live=json.loads((out/"devquest-live.json").read_text(encoding="utf8"))
assert live["version"]==1 and live["profile"]["level"]==json.loads((out/'record.json').read_text())['level']
assert [s["key"] for s in live["stats"]]==sprites and all(0<=s["lv"]<=10 for s in live["stats"])
assert set(live["notebook"]["seen"])<=INDEX.keys()
assert all(item["count"]>0 and len(item["links"])<=3 for item in live["notebook"]["seen"].values())
# The profile ranks activity only. RPG status belongs in the interactive journal.
ranking=' '.join(ET.parse(out/'ranking.svg').getroot().itertext())
assert not re.search(r'\b(XP|LV|quests?|levels?|grimoire)\b',ranking,re.I)
assert 'data-screen="quests"' in page and 'id="questView"' in page
log=live['notebook']['log']
assert len(log['badges'])==50 and len(log['levels'])==99
assert sum(bool(b[5]) for b in log['badges'])==live['profile']['badges']
assert all(len(item)==3 and type(item[1]) is bool for item in log['levels'])
assert set(log['ranked'])<=set(sprites)
print('OK: activity-only ranking, quest log, level gates and achievements.')
