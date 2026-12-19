"""Offline checks. Run after main.py --demo or pass the publication folder."""
from pathlib import Path
import sys,json,re
from xml.etree import ElementTree as ET
from art import tile,sprites
out=Path(sys.argv[1] if len(sys.argv)>1 else 'demo')
files='attributes support armory levels hero ranking badges tree quests stats months journey pattern evolution cobrinha'.split()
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
print('OK: 15 images, 190 equipment stages, 19 quest chains, 50 badges.')
