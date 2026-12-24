import cast, datetime as dt
d=dt.date(2026,12,23)
for h in cast.headlines(cast.CFG["dev_feeds"]): print(h["source"],"|",h["title"],"|",h["url"])
u=cast.load("used.json"); print(cast.dev_news(u,d)); print(u["dev_days"], sum(cast.CREDITS))
print("cap:", cast.dev_news({"headlines":[],"dev_days":["2026-12-18","2026-12-20","2026-12-22"]}, d))
print("poem:", bool(cast.find_poem("Robert Frost","Fire and Ice")), cast.find_poem("Nobody Atall","No Such Poem"))
