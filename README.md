# Morning Cast

Makes a podcast episode every morning on GitHub's servers: a few news stories, one story from the arts or philosophy, and a poem. It does not use a Claude plan.

| Step | Done by | Cost |
| --- | --- | --- |
| Run each morning at 4:37 AM Phoenix time | GitHub Actions | Free for public repositories |
| Read the news | BBC, NPR, Guardian and Al Jazeera feeds | Free |
| Write the script | GitHub Copilot, on your own plan | Copilot AI credits; each run prints how many |
| Find the story and the poem | Wikipedia and poetrydb.org | Free |
| Read it aloud | Kokoro, an open-source voice | Free |
| Host the podcast | GitHub Pages | Free |

## Set up
1. Make a token at https://github.com/settings/personal-access-tokens/new. Your own account is the resource owner. Under Account permissions, add "Copilot Requests". Give it no other permission. When it expires, make a new one and replace the secret.
2. In this repository: Settings > Secrets and variables > Actions > New repository secret. Name it `COPILOT_GITHUB_TOKEN` and paste the token.
3. Actions tab > Morning cast > Run workflow. Wait for the green tick.
4. Settings > Pages > Source: Deploy from a branch > `gh-pages`, `/ (root)` > Save.
5. On the iPhone: Apple Podcasts > Library > "..." > Add a Show by URL > `https://OWNER.github.io/REPOSITORY/feed.xml`.

## Change things
- `settings.json`: news feeds, number of stories, voices, how many episodes to keep, the Copilot model (`auto` lets Copilot choose, and is the only choice on Copilot Free), and respellings for names the voice gets wrong.
- `data/topics.txt`: subjects for the story, as Wikipedia article titles.
- `data/poems_wanted.txt`: poems to use. The first run stores their texts in `data/poems.json`, where you can add your own. Use only poems out of copyright.
- `.github/workflows/daily.yml`: the start time, in UTC.

Optional backup: a free Gemini key from https://aistudio.google.com/apikey, saved as the secret `GEMINI_API_KEY`, is used when Copilot fails or its credits run out.

If no writer answers, the episode reads news summaries as published and skips the story. If the run fails, GitHub emails you.
