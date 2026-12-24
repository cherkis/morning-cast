import cast
for a,t in (("Robert Frost","Fire and Ice"),("Christina Rossetti","Remember"),("Langston Hughes","The Negro Speaks of Rivers"),("Wilfred Owen","Anthem for Doomed Youth"),("Emily Brontë","No Coward Soul Is Mine")):
    p=cast.find_poem(a,t); print("==",t,"\n",*[l+"\n" for l in (p or {"lines":["NONE"]})["lines"]])
u=cast.load("used.json"); have=cast.load("poems.json"); print("MISSING", [r for r in u["poems_tried"] if not any(cast.plain(r.split("|")[1].strip())[:10] == cast.plain(h["title"])[:10] or cast.plain(r.split("|")[1].strip())[:14] in cast.plain(h["title"]+" "+h["lines"][0]) for h in have)])
