import cast, re
for a,t in (("Robert Frost","Fire and Ice"),("Christina Rossetti","Remember"),("Langston Hughes","The Negro Speaks of Rivers"),("Wilfred Owen","Anthem for Doomed Youth"),("Emily Brontë","No Coward Soul Is Mine")):
    last=cast.plain(a).split()[-1]; print("==",a,t)
    try:
        r=cast.get("https://poetrydb.org/author,title/"+cast.quote(f"{a};{t}")).json(); print(" db", str(r)[:120])
        for x in cast.source_search(f'intitle:"{t}" {last}', 6):
            s=cast.source_html(x); b=s.select(".ws-poem, .poem"); print("  ",x, last in cast.plain(s.get_text(" ")), len(b), [(len(q.get_text()),max(map(len,q.get_text().split(chr(10))))) for q in b[:3]], "" if b else str(s)[:700].replace("\n"," "))
    except Exception as e: print(" ERR",type(e).__name__,e)
