title: Why am I running Jenkins for a personal website?
category: Jenkins · Release engineering
order: 1
cover: jenkins
alt: Output from Jenkins build 8, from packaging Mars Escape to a successful release.
summary: It takes one command to copy my website to a server. It takes rather more work to prove you can still sail a boat.

I do know how to use scp.

If this were just a collection of Markdown files, I’d struggle to justify running a build server. The more interesting question is what I’d have to test before I could tell you, with a straight face, that the website works.

I’d like you to be able to download my [2016 PyWeek entry](/projects/mars), reorder your tasks in [WAID](/projects/waid) and [generate a continent](/projects/voyage). I’d also like you to be able to walk on it.

I’ve used Jenkins for Docker deployments at IQVIA and for reporting pipelines at Rentokil Initial. One advantage of having my own build server is that I get to write acceptance criteria involving boats.

## Where six repositories meet

The first nine builds of this site started with an archive assembled on my PC. Jenkins unpacked it, created a Python environment, checked the files and switched the site over. I could tell you exactly which build was running and still have a job telling you which version of the game was in it.

Here’s how I’ve organised the replacement.

<figure class="pipeline">
<div><strong>Website commit</strong><br>Flask, articles, pipeline and five project revisions</div>
<span>↓</span>
<div><strong>Jenkins agent</strong><br>Fetch each revision and assemble one candidate</div>
<span>↓</span>
<div><strong>Test</strong><br>Python · JavaScript · Chromium</div>
<span>↓</span>
<div><strong>Archive</strong><br>Package, manifest and checksums</div>
<span>↓</span>
<div><strong>Activate</strong><br>Check build identity or restore the previous release</div>
</figure>

The website is the only project with any business knowing where all the others live. Pipes doesn’t care whether I’ve written an article about it. I can run it on its own with a local web server. WAID has a Flask Blueprint so I can give it a tiny application of its own or register it with this one.

## Which process answered?

Caddy serves the games. Gunicorn runs Flask. Both use a directory link called `current`. I can replace that link in one operation while a Python worker is still serving the previous version.

Suppose I read the build number from the file behind that link on every health check. An old worker could obligingly read me the new number. Instead I load it once, when the application starts.

```python
metadata = json.loads(release.read_text())
build = metadata["build"]
```

The release script asks [the application](/health) for that number and requests the homepage. The browser has a vote too. If a new button arrives with an old copy of the JavaScript, two perfectly successful HTTP requests can still leave me with a button that does absolutely nothing.

That’s why I make the browser choose Continents and check that the explorer is on foot. Then I send it back to sea.

[How I pin a game to a release](/projects/revisions) · [What happened when I broke three things](/projects/rollback)
