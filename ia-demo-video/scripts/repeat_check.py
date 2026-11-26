#!/usr/bin/env python3
"""Flag banned words and repetition in a narration script.

Usage: python3 repeat_check.py script/scenes.json [--profile voice/profile.json]

Reports, per scene and for the whole script:
- BANNED: words that must never appear ("theme", "themes", "thematic" and the stock phrases list).
- REPEAT: a content word (not from the inquiry question) used 3+ times in one scene, or in two sentences in a row.
- OPENER: two sentences in a row that start with the same two words (e.g. "According to ... According to").
- PHRASE: any 3-word phrase used 3+ times across the script (source names and the inquiry question excepted).
- VOCAB (with --profile): words the writer never used in their samples, for a second look (not an error).
Exit code 1 if BANNED or OPENER hits exist.
"""
import json, re, sys
from collections import Counter

BANNED = {"theme", "themes", "thematic", "thematically"}
STOCK = ["it is worth noting", "it is important to note", "plays a crucial role", "plays a pivotal role", "in today's",
         "delve", "tapestry", "landscape of", "realm of", "underscores", "a testament to", "navigate the complexities",
         "multifaceted", "nuanced", "foster", "leverage", "pivotal", "paramount", "seamless", "robust", "holistic",
         "shed light on", "ever-evolving", "game-changer", "moreover", "furthermore"]
STOP = set("""a an the and or but so of to in on at for from by with as is are was were be been being it its this that these those
there their they them he she we you i my our your not no yes do does did has have had can could would should will may might
than then also very more most less least about into over under between because if when while which who whom what how why
one two three four five six seven eight nine ten source sources percent per cent ai teens teenagers""".split())
KEEP_PHRASES = {"source a", "source b", "source c"}


def words(s):
    return re.findall(r"[a-z][a-z'\-]*", s.lower())


def sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", s) if x.strip()]


def main():
    path = sys.argv[1]
    prof = None
    if "--profile" in sys.argv:
        prof = json.load(open(sys.argv[sys.argv.index("--profile") + 1]))
    scenes = json.load(open(path))
    # topic words from the inquiry question (first sentence of the first scene) may repeat freely
    STOP.update(words(sentences(scenes[0]["text"])[0]))
    bad = 0
    allw = []
    tri = Counter()
    for sc in scenes:
        sid, text = sc["id"], sc["text"]
        low = text.lower()
        ws = words(text)
        allw += ws
        for w in ws:
            if w in BANNED:
                print(f"BANNED {sid}: '{w}'"); bad += 1
        for p in STOCK:
            if p in low:
                print(f"BANNED {sid}: stock phrase '{p}'"); bad += 1
        if "theme" in sc.get("section", "").lower():
            print(f"BANNED {sid}: section title uses 'theme' ({sc['section']})"); bad += 1
        c = Counter(w for w in ws if w not in STOP and len(w) > 3)
        for w, n in c.items():
            if n >= 3:
                print(f"REPEAT {sid}: '{w}' x{n}")
        ss = sentences(text)
        for a, b in zip(ss, ss[1:]):
            wa, wb = words(a), words(b)
            if len(wa) > 1 and len(wb) > 1 and wa[:2] == wb[:2]:
                print(f"OPENER {sid}: two sentences in a row start '{' '.join(wa[:2])}'"); bad += 1
            ca = {w for w in wa if w not in STOP and len(w) > 4}
            cb = {w for w in wb if w not in STOP and len(w) > 4}
            for w in sorted(ca & cb):
                print(f"REPEAT {sid}: '{w}' in back-to-back sentences")
        for i in range(len(ws) - 2):
            tri[" ".join(ws[i:i + 3])] += 1
    for p, n in tri.most_common():
        if n < 3:
            break
        if not any(k in p for k in KEEP_PHRASES) and not all(w in STOP for w in p.split()):
            print(f"PHRASE whole script: '{p}' x{n}")
    if prof:
        known = set(prof.get("vocabulary_set", []))
        if known:
            new = sorted({w for w in allw if w not in known and w not in STOP and len(w) > 6})
            print("VOCAB not in writer samples (check):", ", ".join(new[:80]))
    print("OK" if not bad else f"{bad} blocking issue(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
