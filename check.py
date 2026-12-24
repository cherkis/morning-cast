"""Checks every news feed, and ten story subjects starting from the number given, without writing or recording anything."""
import sys, time

import cast

bad = 0
for name, url in (cast.CFG["feeds"] | cast.CFG["dev_feeds"]).items():
    try: n = len(cast.feedparser.parse(cast.get(url).content).entries)
    except Exception as x: n = 0; print(type(x).__name__, end=" ")
    bad += not n
    print("feed", "ok " if n else "BAD", name, n)
try: n = len(cast.hacker_news(cast.CFG["hacker_news_points"], 1.5))
except Exception as x: n = 0; print(type(x).__name__, end=" ")
bad += not n
print("feed", "ok " if n else "BAD", "Hacker News", n)
def look(t):
    try: return t[0], [(s["source"], s["title"], len(x)) for s, x in cast.library(t)]
    except Exception as x: return t[0], f"{type(x).__name__} {x}"
first = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
for t in cast.topics()[first:first + 10]:
    name, r = look(t); time.sleep(6)
    bad += isinstance(r, str)
    print("story", "BAD" if isinstance(r, str) else "ok ", name, r)
if bad: print(f"::warning::{bad} of the sources checked did not answer; see the lines marked BAD")
