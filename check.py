"""Checks every news feed, story subject and poem, without writing or recording anything."""
import sys
from concurrent.futures import ThreadPoolExecutor

import cast

bad = 0
for name, url in cast.CFG["feeds"].items():
    try: n = len(cast.feedparser.parse(cast.get(url).content).entries)
    except Exception as x: n = 0; print(type(x).__name__, end=" ")
    bad += not n
    print("feed", "ok " if n else "BAD", name, n)
def look(t):
    try: return t[0], [(s["source"], s["title"], len(x)) for s, x in cast.library(t)]
    except Exception as x: return t[0], f"{type(x).__name__} {x}"
with ThreadPoolExecutor(3) as ex:
    for name, r in ex.map(look, cast.topics()):
        bad += isinstance(r, str)
        print("story", "BAD" if isinstance(r, str) else "ok ", name, r)
cast.save = lambda *a: None
for p in cast.build_poems({"poems_tried": []}): print("poem", p["author"], "|", p["title"], "|", len(p["lines"]), "|", " / ".join(p["lines"][:2]), "...", p["lines"][-1])
sys.exit(bad > 0)
