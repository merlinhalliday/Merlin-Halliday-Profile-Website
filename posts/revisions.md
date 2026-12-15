title: Which version of my game did I actually release?
category: Git · Build provenance
order: 11
cover: evidence
format: png
alt: The first Jenkins rehearsal archived the release manifest and two checksum files in a 41-second build.
summary: What I’d have to keep if someone asked me for the exact build I tested last Thursday.

Imagine I’ve spotted a spelling mistake in an article. I correct it and deploy the website. In the meantime I’ve been fiddling with the probability of water spreading in [De Novo Terra](/projects/voyage).

If my deployment takes the latest version of each project, correcting my spelling can quite literally change the geography.

## A fairly boring solution

I keep a small file called `projects.json` with the website. Each entry names a project and the commit I want. The interesting part of a routine game update is the diff. I should be able to see that the revision of Pipes has changed and the revisions of the other four projects have stayed put.

I can test a new piece of pipe in isolation. I still want a second check that the pipes display inside the article, that the files ended up in the right directory and that the controls work on a phone. That’s where the website build earns its keep.

## The first rehearsal

I gave Jenkins local mirrors of the five project repositories and a disposable checkout of the website. The agent fetched the pinned commits, ran the tests and archived the candidate. The run at the top of this page took 41 seconds. I deliberately left the production switch out of that exercise.

Three of the things I kept are visible in the screenshot.

* **release.json** tells me what went in, including the six revisions.
* **checksums.sha256** lets me check the individual files after extracting them.
* **release.sha256** lets me check the entire compressed package before opening it.

The package itself stays on my server. It contains the selected photos and CV that I publish here, which I prefer to keep out of permanent public Git history.

## What I’d give QA

Knowing the commits gets me a long way towards rebuilding a release. It doesn’t guarantee that I’ll get the same bytes back. Even the timestamps inside my Mars Escape ZIP can change.

For a patch I’d much rather promote the archive that passed its tests. I keep the Python wheels with it so I can create the environment without asking a package index what’s available today.

The distinction is easy to demonstrate. I can stop talking to GitHub altogether, unpack the retained candidate, start Gunicorn and ask it [which revision it’s running](/build). That’s a rather more convincing answer than pointing at a green tick.
