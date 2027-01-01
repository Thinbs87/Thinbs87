"""Cosmetic progression. No calls into XP, quest or badge calculations."""
from collections import Counter
from datetime import timedelta
from pathlib import Path
import json
import re
import subprocess

DATA = json.loads(Path(__file__).with_name("guild.json").read_text(encoding="utf8"))
CLASSES = DATA["classes"]
GUIDES = DATA["guides"]
GUIDE_MARKS = DATA["milestones"]
BONDS = (0, 5, 15, 30, 60, 100, 200, 350, 600, 1000)
FINISHES = ((0, "Repouso", "#bcc8df"), (1, "Brisa", "#85d9ff"),
            (4, "Bosque", "#76e7b3"), (9, "Constelação", "#ffd57c"),
            (16, "Aurora", "#d5adff"))

# Explicit project conventions. These credits are declarations, not proof of AI use.
CREDITS = {
    "ChatGPT": (("chatgpt",), ("noreply@openai.com",)),
    "GitHub Copilot": (("copilot", "github copilot", "copilot[bot]"),
                       ("copilot@github.com", "198982749+copilot@users.noreply.github.com")),
    "OpenAI Codex": (("codex", "openai codex"), ("noreply@openai.com",)),
    "Google Gemini": (("gemini", "google gemini", "gemini cli"),
                      ("noreply@google.com", "gemini-code-assist[bot]@users.noreply.github.com")),
    "Claude": (("claude", "claude code"), ("noreply@anthropic.com",)),
    "Cursor": (("cursor", "cursor agent"), ("cursoragent@cursor.com", "noreply@cursor.com")),
    "Perplexity": (("perplexity",), ("noreply@perplexity.ai",)),
    "DeepSeek": (("deepseek",), ("noreply@deepseek.com",)),
}


def credits(message):
    """Read the trailing block only. Never store or publish messages or emails."""
    blocks = re.split(r"\n[ \t]*\n", message.replace("\r\n", "\n").rstrip())
    tools = set()
    if len(blocks) < 2:
        return tools
    for line in blocks[-1].splitlines():
        if not re.match(r"^[A-Za-z0-9-]+:[ \t]", line):
            return set()
        m = re.fullmatch(r"co-authored-by:[ \t]+([^<>]+?)\s+<([^<> ]+)>", line.strip(), re.I)
        if not m:
            continue
        name, mail = (s.casefold().strip() for s in m.groups())
        for tool, (names, addresses) in CREDITS.items():
            if name in names and mail in addresses:
                tools.add(tool)
    return tools


def nonempty(folder, commits):
    """Compare Git trees in one pass, including binary-only changes and root commits."""
    lines = subprocess.check_output(
        ["git", "log", "--format=%H %T %P", "HEAD"], cwd=folder
    ).decode("ascii").splitlines()
    rows = [line.split() for line in lines]
    trees = {sha: tree for sha, tree, *_ in rows}
    empty = subprocess.check_output(["git", "hash-object", "-t", "tree", "--stdin"],
                                    input=b"", cwd=folder).decode().strip()
    for sha, tree, *parents in rows:
        if sha in commits and len(parents) <= 1 and tree != (trees[parents[0]] if parents else empty):
            yield sha


def stage(count, limits):
    return sum(count >= k for k in limits)


class Party:
    def __init__(self):
        self.seen = set()
        self.days = set()
        self.tools = Counter()

    def record(self, folder, commits, messages):
        for sha in nonempty(folder, commits):
            if sha in self.seen or sha not in messages:
                continue
            self.seen.add(sha)
            self.days.add(commits[sha])
            self.tools.update(credits(messages[sha]))

    def summary(self, today, previous=None):
        count = len(self.seen)
        active = sum(today - timedelta(days=27) <= d <= today for d in self.days)
        # Preserve the companion's highest tier even if a repository becomes private.
        bond = max(stage(count, BONDS), min(10, int((previous or {}).get("bond", 1))))
        return dict(commits=count, active=active, bond=bond, aides=dict(self.tools))


def choose(config):
    hero = config.get("personagem", {})
    key, sex = hero.get("classe", "mago"), hero.get("sexo", "feminino")
    if key not in CLASSES or sex not in ("masculino", "feminino"):
        raise ValueError("Confira classe e sexo em progresso.json. Consulte GUILDA.md.")
    data = CLASSES[key]
    return dict(data, name=data["names"][int(sex == "feminino")],
                portrait="female" if sex == "feminino" else "male")


def featured(levels, xp):
    # All 19 collections progress independently. Stable ties follow trilhas.txt.
    return max(levels, key=lambda t: (levels[t], xp[t]))


HINTS = {
    ("HTML", 7): "Use Tab and Shift+Tab to visit links and controls. Check the focus indicator. Open the menu with Enter or Space, then close it and check where focus goes. An ARIA attribute alone cannot verify this test.",
    ("HTML", 8): "Write a descriptive page title, a meta description and the correct document language. Check the published page.",
    ("CSS", 6): "Build a row or column with display: flex. Try changing gap and justify-content.",
    ("CSS", 7): "Create a grid container with display: grid. Try two columns and check what happens on a narrow screen.",
    ("CSS", 8): "Use a media query and resize the viewport. Verify that the menu and cards still fit.",
    ("Python", 5): "Publish a working Python project you wrote. Add a README with a command to run it, sample input and expected output. Design credit alone does not count as Python practice.",
    ("Python", 6): "Define a function that accepts a list or dictionary and returns a result. Call it with two different inputs.",
    ("JavaScript", 3): "Use a loop and a condition together. For example, go through a list of links and check which one is active.",
}


def journal(player, party, levels, xp, proof, trails, steps):
    from guild_view import weapon
    focus = featured(levels, xp)
    lines = ["## Next challenges", ""]
    for t in trails:
        n = levels[t] + 1
        if n > 10 or not (xp[t] or proof[t]):
            continue
        missing = max(steps[n] - xp[t], 0)
        pending = n not in proof[t]
        lines += [f"### {t} · {n}/10 · {trails[t][n-1]}", ""]
        if not pending:
            lines += ["Evidence already recorded. Continue practicing to earn the remaining XP.", ""]
        elif (t, n) in HINTS:
            lines += [HINTS[t, n], ""]
        if pending and (t, n) == ("HTML", 7):
            lines += ["DevQuest checks supported menus with Playwright. If the menu follows a different pattern, you can confirm a successful manual audit with HTML 7 in missoes_comprovadas.", ""]
        lines += [(f"Still needed: {missing:,} XP." if missing else "XP requirement met.") +
                  (" Evidence pending." if pending else ""), ""]
    lines += ["## Guild", "", f"**{player['name']}** · {player['home']} · {player['pet']}",
              "", "Your highest unlocked skill level determines the displayed set. XP breaks ties.",
              "", "| Skill | Tier | Weapon | Outfit | Accessory |", "|---|---:|---|---|---|"]
    for t, lv in levels.items():
        if lv:
            gear = weapon(player, t) + " · " + " | ".join(slot[lv-1] for slot in player["gear"][:3])
            lines.append(f"| {'**'+t+'**' if t == focus else t} | {lv} | {gear} |")
    lines += ["", "### Ten stages", "", "| Tier | Weapon | Outfit | Accessory | Companion | Commits |",
              "|---:|---|---|---|---|---:|"]
    for i, threshold in enumerate(BONDS):
        lines.append(f"| {i+1} | " + " | ".join(slot[i] for slot in player["gear"]) + f" | {threshold} |")
    lines += ["", "Gear uses the skill tiers. Only the companion uses the commit thresholds above.", ""]
    for name, count in sorted(party["aides"].items()):
        info = GUIDES[name]
        n = stage(count, GUIDE_MARKS)
        lines.append(f"- {info['name']} · {name} · {count} credited commits · {n}/10 · {info['items'][n-1]}")
    return lines + [""]
