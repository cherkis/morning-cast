# Morning Cast

A short podcast to wake up to: a few stories from science and technology, two tales worth retelling, and a poem. A new episode comes out every morning at about 5 AM Phoenix time and runs about eight minutes.

No politics unless it is too big to leave out, no celebrity gossip and no sports.

## How to listen

Add this address to your podcast app:

```
https://cherkis.github.io/morning-cast/feed.xml
```

- **Apple Podcasts on iPhone:** Library > "..." > Add a Show by URL, paste the address, tap Follow.
- **Other apps:** look for "Add by URL" or "Add RSS feed".

It is free, and you need no account.

## What goes into an episode

- **News:** science and technology from ScienceDaily, NASA, Quanta Magazine, BBC, The Wall Street Journal, Financial Times, CNBC, Fox News and Wired. Each episode's notes link its sources.
- **Software news:** one item, at most three times a week and only when something is worth telling, found through Hacker News and InfoQ.
- **Two stories, both tied to the date:** an odd or dramatic episode, and an invention, a discovery or another historic event. They come from Wikipedia, the Stanford Encyclopedia of Philosophy, and old books on Wikisource, among them *The Gateless Gate*, Lafcadio Hearn's *Kwaidan*, Diogenes Laertius, Vasari and the 1911 *Encyclopaedia Britannica*.
- **A koan or an old tale with a moral**, every few days.
- **The poem:** poems out of copyright, from PoetryDB and Wikisource.

## How it is made

A scheduled job in this repository gathers the material, an AI model (GitHub Copilot) writes the script, and a synthetic voice ([Kokoro](https://github.com/thewh1teagle/kokoro-onnx)) reads it. No person checks an episode before it is published, so mistakes are possible. Follow the links in the notes for anything that matters.

Once a month another job looks for new sources, tests them, and lists them under Issues. Nothing on the list is used until the owner adds it.

The music is real shakuhachi, played by Todd Barton: three phrases from the [samples of the album *Ro*](https://freesound.org/people/makenoisemusic/sounds/470651/) (public domain dedication, CC0).
