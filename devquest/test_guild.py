"""Offline checks for the two cosmetic choices, milestones and Git attribution."""
import datetime
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest.mock import patch
import xml.etree.ElementTree as ET

import art
import guild
import snake


def check_catalog():
    assert len(guild.CLASSES) == 20
    assert set(guild.CREDITS) == set(guild.GUIDES)
    assert len(guild.GUIDES) == 8
    for tool, info in guild.GUIDES.items():
        assert len(info["items"]) == 10
        names, addresses = guild.CREDITS[tool]
        assert guild.credits(f"Edit\n\nCo-authored-by: {names[0]} <{addresses[0]}>") == {tool}
    assert [guild.stage(x, guild.BONDS) for x in guild.BONDS] == list(range(1,11))
    assert [guild.stage(x, guild.GUIDE_MARKS) for x in guild.GUIDE_MARKS] == list(range(1,11))
    assert guild.stage(0, guild.GUIDE_MARKS) == 0
    assert guild.stage(999, guild.BONDS) == 9
    assert guild.choose({})["name"] == "Maga"
    for bad in ({"sexo":"invalid"}, {"classe":"other"}):
        try:
            guild.choose({"personagem":bad})
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid setting accepted")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        for i, slug in enumerate(guild.CLASSES):
            for j, sex in enumerate(("masculino", "feminino")):
                player = guild.choose({"personagem":{"classe":slug,"sexo":sex}})
                assert player["image"] == i and player["name"] == player["names"][j]
                assert len(player["gear"]) == 4 and all(len(g)==10 for g in player["gear"])
                n = (2*i+j) % 11
                levels, xp = {"HTML":n, "CSS":n},{"HTML":420, "CSS":430}
                state = dict(commits=1000, active=(0,1,4,9,16)[i%5], bond=i%10+1,
                             aides={k:100 for k in guild.GUIDES} if j else {})
                art.hero(path,player,state,name="A & B",note="Test",level=4,title="Novice",points=201,
                         floor=200,target=250,goal=(False,"Unlock a badge"),levels=levels,xp=xp,
                         badges=0,days=0,courses=0,latest="—")
                art.evolution(path,player,state,levels,xp,"Test")
                for file in path.glob("*.svg"):
                    root = ET.parse(file).getroot()
                    assert file.stat().st_size < 1_000_000
                    refs = {tag.get("id") for tag in root.iter() if tag.get("id")}
                    for tag in root.iter():
                        href = tag.get("href")
                        if href:
                            assert href.startswith("data:image/jpeg;base64,") or (href[0]=="#" and href[1:] in refs)
                svg = " ".join(ET.parse(path/"hero.svg").getroot().itertext())
                assert ("Códice" in svg) == bool(j)
                assert ("CSS" in svg) == bool(n)
                assert ("Locked" in svg) == (not n)


def check_history():
    credit = "Co-authored-by: Codex <noreply@openai.com>"
    assert not guild.credits("Mention Codex\n"+credit)
    assert not guild.credits("Example\n\n"+credit+"\n\nMore text")
    assert not guild.credits("Change\n\nCo-authored-by: Someone <noreply@openai.com>")
    assert not guild.credits("Change\n\nCo-authored-by: Codex <wrong@example.org>")
    note = "Update\n\n"+credit+"\n"+credit+"\nCo-authored-by: Claude <noreply@anthropic.com>"
    assert guild.credits(note) == {"Claude", "OpenAI Codex"}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        def git(*args):
            return check_output(["git",*args], cwd=root).decode().strip()
        git("init","-q","-b","main")
        git("config","user.name","Sample")
        git("config","user.email","test@example.org")
        records = []
        def commit(filename, ago, author="Sample", message=note):
            if filename:
                (root/filename).write_bytes(b"\x00\x01\x02")
                git("add",filename)
            git("commit","-qm",message,"--allow-empty")
            day = snake.today - datetime.timedelta(days=ago)
            records.append(dict(sha=git("rev-parse","HEAD"),parents=[],author={"login":author},
                                commit=dict(message=message, author=dict(date=str(day)+"T12:00:00Z"))))
        commit("old.bin",28)
        commit("recent.bin",27)
        commit("plain.bin",0,message="Mention Codex")
        commit("same-day.bin",0)
        commit("",0)
        commit("bot.bin",0,"bot[bot]")
        commit("other.bin",0,"someone")
        commit("future.bin",-1)
        commit("merge.bin",0)
        records[-1]["parents"]=[{},{}]
        repos = [dict(private=False,fork=False,name=n,full_name="Sample/"+n) for n in ("app","copy")]
        def pages(url):
            return records if "/commits?" in url else repos
        import shutil, subprocess
        real = subprocess.run
        def run(args,**kwargs):
            if args[1]=="clone":
                return shutil.copytree(root/".git",args[-1],dirs_exist_ok=True)
            return real(args,**kwargs)
        with patch.object(snake,"pages",pages), patch.object(snake,"user","Sample"), \
                patch.object(snake,"guild_only",{"app","copy"}), patch.object(subprocess,"run",run), \
                patch.object(snake,"party",guild.Party()), patch.object(snake,"activity",snake.Counter()):
            snake.collect({"app","copy"},None,snake.Counter())
            assert not snake.activity
            report = snake.party.summary(snake.today)
            assert report == dict(commits=4,active=2,bond=1,aides={"OpenAI Codex":3,"Claude":3}),report
            assert snake.party.summary(snake.today,{"bond":4})["bond"]==4
            assert "@" not in json.dumps(report)


if __name__ == "__main__":
    check_catalog()
    check_history()
    print("OK: 40 portraits, 20 sets and companions, 8 aides, unique commits, 28-day window and XP separation.")
