"""Once a month: looks for new sources, tests each one, and lists those that work in a GitHub issue. It changes nothing else."""
import collections, os, re, sys, time
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

import cast

LABEL, REPO = "new-sources", os.environ.get("GITHUB_REPOSITORY", "")
API = f"https://api.github.com/repos/{REPO}"
AUTH = {"Authorization": f"Bearer {os.environ.get('GH_TOKEN', '')}", "Accept": "application/vnd.github+json"}
NOT_A_SOURCE = ("ycombinator.com", "github.com", "github.io", "youtube.com", "twitter.com", "x.com", "reddit.com", "wikipedia.org",
                "archive.org", "archive.ph", "medium.com", "substack.com", "google.com", "arxiv.org")


def clean(s, n=160): return re.sub(r"[^\w\s.,:;'’′″()&/–-]", "", " ".join(str(s).split()))[:n].rstrip(". ")
def site(url): return (urlparse(url).hostname or "").removeprefix("www.")


def working_feed(home, guess=""):
    """(feed address, whether its articles can be read) for a site with a feed that was updated this week, or None."""
    if urlparse(home).scheme != "https" or "." not in site(home): return None
    links = []
    try:
        page = cast.get(home)
        links = [urljoin(page.url, l["href"]) for l in BeautifulSoup(page.content, "html.parser").select('link[rel~=alternate][href]')
                 if re.search("rss|atom", l.get("type", "")) and "comment" not in l["href"]]
    except requests.RequestException: pass
    for url in dict.fromkeys([guess] * guess.startswith("https://") + links[:3] + [urljoin(home, p) for p in ("/feed/", "/rss.xml", "/feed.xml")]):
        try: es = cast.feedparser.parse(cast.get(url).content).entries
        except requests.RequestException: continue
        dates = [time.mktime(e.published_parsed) for e in es if e.get("published_parsed")]
        if len(es) >= 5 and dates and max(dates) > time.time() - 7 * 86400:
            return url, any(len(cast.article(e.link)) > 500 for e in es[:2] if e.get("link"))
    return None


def dev_sites(known):
    """Sites that Hacker News readers voted up several times in the last month."""
    since = int(time.time()) - 31 * 86400
    hits = cast.get("https://hn.algolia.com/api/v1/search", params={"tags": "story", "hitsPerPage": 1000,
                    "numericFilters": f"created_at_i>{since},points>200"}).json()["hits"]
    n = collections.Counter(site(h["url"]) for h in hits if h.get("url"))
    return [(s, c) for s, c in n.most_common(40) if c >= 3 and s not in known and not any(s == x or s.endswith("." + x) for x in NOT_A_SOURCE)]


def suggestions(before):
    feeds = list(cast.CFG["feeds"])
    return {
        "news": cast.ask(f"""Suggest eight English-language news outlets for a short, politically balanced morning bulletin of important news: world affairs, economy, science.
It now uses {feeds}. Suggest reputable outlets of varied outlook, some left of centre, some centre, some right of centre, that report facts and offer a public RSS feed. No Al Jazeera, BBC, NPR or Guardian, no tabloids, no aggregators, nothing that is mainly opinion or commentary.
Leave out everything named here: {before}
Answer as JSON: [{{"name": "...", "homepage": "https://...", "feed": "the RSS address, if you know it", "leaning": "centre-right", "known_for": "at most twelve words"}}]""", best=True),
        "story": cast.ask(f"""Suggest twelve subjects for a five-minute literary almanac: writers, artists, legends, Zen teachers, philosophers, classical musicians, from many countries and centuries. Each needs a good anecdote and an English Wikipedia article.
Leave out these: {[t[0] for t in cast.topics()]}
And everything named here: {before}
Answer as JSON: [{{"title": "exact Wikipedia title", "why": "the anecdote, at most fifteen words"}}]""", best=True),
        "poem": cast.ask(f"""Suggest fourteen short, excellent poems in English, four to thirty lines, published before 1930, by varied poets, that sound well read aloud.
Leave out these: {cast.lines('poems_wanted.txt') + [p['title'] for p in cast.load('poems.json')]}
And everything named here: {before}
Answer as JSON: [{{"author": "...", "title": "...", "why": "at most twelve words"}}]""", best=True)}


def main(publish):
    before = ""
    if publish:
        r = requests.get(f"{API}/issues", headers=AUTH, params={"labels": LABEL, "state": "all", "per_page": 12}, timeout=25); r.raise_for_status()
        before = "\n".join(i["body"] or "" for i in r.json())[:20000]
    out, known = {k: [] for k in ("news", "dev", "story", "poem")}, {site(u) for u in (cast.CFG["feeds"] | cast.CFG["dev_feeds"]).values()}
    ideas = suggestions(before)
    note = lambda ok: "" if ok else " Only headlines and summaries can be read, not the articles."
    for x in ideas["news"]:
        f = working_feed(x["homepage"], x.get("feed", ""))
        print("news", x["name"], f)
        if f and f[0] not in cast.CFG["feeds"].values(): out["news"].append(f"**{clean(x['name'])}**, {clean(x['leaning'], 30)}: {clean(x['known_for'])}.{note(f[1])} [feed]({f[0]})")
    try:
        for s, c in dev_sites(known):
            if len(out["dev"]) == 4: break
            if s in before: continue
            f = working_feed(f"https://{s}/"); print("dev", s, c, f)
            if f and f[1]: out["dev"].append(f"**{s}**: {c} widely read posts in the last month. [feed]({f[0]})")
    except Exception as x: print("Hacker News skipped:", type(x).__name__, x)
    for x in ideas["story"]:
        if len(out["story"]) == 8: break
        try: shelf = cast.library([x["title"], "", ""])
        except Exception as e: print("story", x["title"], type(e).__name__); continue
        finally: time.sleep(5)
        if sum(len(t) for _, t in shelf) > 3000: out["story"].append(f"**{clean(x['title'])}**: {clean(x['why'])}. [article]({shelf[0][0]['url']})")
    for x in ideas["poem"]:
        if len(out["poem"]) == 8: break
        try: p = cast.find_poem(x["author"], x["title"])
        except Exception as e: print("poem", x["title"], type(e).__name__); continue
        finally: time.sleep(2)
        print("poem", x["title"], bool(p))
        if p and sum(bool(l.strip()) for l in p["lines"]) <= 40: out["poem"].append(f"**{clean(x['title'])}**, {clean(x['author'])}: {clean(x['why'])}")
    if not any(out.values()): sys.exit("nothing new passed the tests")
    body = "Each entry was tested: the feed is current, or the text was found. Nothing here is used until the owner adds it.\n"
    for key, head in (("news", "News outlets"), ("dev", "Software news"), ("story", "Story subjects"), ("poem", "Poems")):
        if out[key]: body += f"\n## {head}\n" + ("The political leanings are the AI model's own estimates, not measured ratings.\n\n" if key == "news" else "\n") + "\n".join(f"{i}. {l}" for i, l in enumerate(out[key], 1)) + "\n"
    print(body); print(f"Copilot AI credits used: {sum(cast.CREDITS):.1f}")
    if not publish: return
    requests.post(f"{API}/labels", headers=AUTH, json={"name": LABEL}, timeout=25)  # refused if it exists, which is fine
    r = requests.post(f"{API}/issues", headers=AUTH, timeout=25, json={"title": f"New sources to consider, {time.strftime('%B %Y')}", "body": body,
                      "labels": [LABEL], "assignees": [REPO.split("/")[0]]}); r.raise_for_status()
    requests.put(f"{API}/issues/{r.json()['number']}/lock", headers=AUTH, timeout=25).raise_for_status()
    print("listed at", r.json()["html_url"])


if __name__ == "__main__": main("--publish" in sys.argv)
