import json,re,requests,time
from bs4 import BeautifulSoup
import feedparser
UA={"User-Agent":"MorningCast/1.0 (personal podcast)"}
F="""https://feeds.content.dowjones.io/public/rss/RSSWorldNews
https://feeds.content.dowjones.io/public/rss/RSSUSnews
https://feeds.content.dowjones.io/public/rss/WSJcomUSBusiness
https://feeds.content.dowjones.io/public/rss/socialeconomyfeed
https://rss.csmonitor.com/feeds/world
https://rss.csmonitor.com/feeds/all
https://thehill.com/feed/
https://thehill.com/homenews/feed/
https://www.newsnationnow.com/feed/
https://moxie.foxnews.com/google-publisher/world.xml
https://moxie.foxbusiness.com/google-publisher/economy.xml
https://www.washingtonexaminer.com/feed
https://www.washingtonexaminer.com/section/world/feed
https://www.washingtontimes.com/rss/headlines/news/world/
https://www.economist.com/the-world-this-week/rss.xml
https://www.cnbc.com/id/100727362/device/rss/rss.html
https://feeds.bbci.co.uk/news/world/rss.xml
https://www.sciencedaily.com/rss/top/science.xml
https://phys.org/rss-feed/breaking/
https://www.nasa.gov/news-release/feed/
https://www.sciencenews.org/feed""".split()
for u in F:
    try:
        r=requests.get(u,headers=UA,timeout=20);e=feedparser.parse(r.content).entries
        print("FEED",r.status_code,len(e),u)
        for x in e[:2]:
            t=BeautifulSoup(x.get('summary',''),'html.parser').get_text(' ',strip=True)
            try: a=requests.get(x.link,headers=UA,timeout=20);n=sum(len(p.get_text()) for p in BeautifulSoup(a.content,'html.parser').select('article p, main p'));s=a.status_code
            except Exception as z:n=0;s=type(z).__name__
            print("    ",x.get('published','')[:25],'|',x.title[:80],'|',t[:90],'| article',s,n)
    except Exception as z:print("FEED",type(z).__name__,u)
W="https://en.wikisource.org/w/api.php"
def S(q,n=8):
    j=requests.get(W,params=dict(action="query",list="search",srsearch=q,srlimit=n,format="json"),headers=UA,timeout=20).json()
    print("WS",q,"->",[x["title"] for x in j["query"]["search"]]);time.sleep(.5)
for q in ['Gateless Gate','Zen koan Mumon','intitle:"Lives of the Eminent Philosophers"','intitle:"Kwaidan"','Diogenes Cynic Alexander intitle:Lives','intitle:"Jataka"','intitle:Vasari Lives','intitle:"Plutarch"','intitle:"Aesop"','intitle:"Zhuangzi" OR intitle:"Chuang Tzu"','intitle:"Chekhov"','intitle:"Haydn"','intitle:"Satie"','intitle:"Spinoza"','intitle:"Buddhist" parable','intitle:"Japanese Fairy"',
 'intitle:"Invictus" Henley','intitle:"Ozymandias"','intitle:"The New Colossus"','intitle:"Requiem" Stevenson','intitle:"The Eagle" Tennyson','intitle:"Richard Cory"','intitle:"First Fig"','intitle:"There Will Come Soft Rains"','intitle:"The Lake Isle of Innisfree"','intitle:"Fire and Ice" Frost','intitle:"Cathay" Pound','Waley "Li Po" poem','intitle:Gitanjali','intitle:"Up-Hill" Rossetti']: S(q)
for u in ["https://plato.stanford.edu/robots.txt","https://plato.stanford.edu/entries/spinoza/","https://plato.stanford.edu/entries/marcus-aurelius/","https://www.gutenberg.org/cache/epub/57342/pg57342.txt","https://www.poetryfoundation.org/robots.txt"]:
    try:r=requests.get(u,headers=UA,timeout=20);print("URL",r.status_code,len(r.text),u,r.text[:300].replace("\n"," / "))
    except Exception as z:print("URL",type(z).__name__,u)
