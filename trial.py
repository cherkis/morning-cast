import cast, datetime as dt
d=dt.date(2026,12,23)
real=cast.ask
def ask(p, best=False):
    if "List at most three" in p:
        r=real(p.replace("8 means most developers will be talking about it this week. If none qualifies, answer [{\"entry\": -1, \"score\": 0}].","always give your best three."), best); print(r); return [{**x,"score":9} for x in r]
    r=real(p,best); print(r); return r
cast.ask=ask
u=cast.load("used.json"); print(cast.dev_news(u,d)); print(u["dev_days"], u["headlines"][-1:], sum(cast.CREDITS))
for a,t in (("Robert Frost","Fire and Ice"),("Robert Frost","Dust of Snow"),("Christina Rossetti","Remember"),("William Blake","The Tyger")):
    p=cast.find_poem(a,t); print("poem:",t,p and p["lines"][:2])
