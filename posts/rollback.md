title: I deliberately broke my deployment pipeline
category: Testing · Recovery
order: 12
cover: reports
format: png
alt: Jenkins showing six passing tests in the rehearsal job.
summary: A missing ship, a stubborn ocean and an unhealthy release. Three faults that needed three different tests.

The screenshot above is the reassuring part. Six tests passed. I was rather more interested in what I could get away with before any of them complained.

I took a disposable copy of the assembled site and introduced three faults. I timed the checks individually on my VPS. The live site stayed on build 9 throughout.

## 0.4 seconds to lose a ship

I removed `voyage/ship.png` from the candidate. The file check stopped the build before a browser had to do anything.

There’s a good reason to keep this apparently trivial check. If the terrain generator happens to produce a land world, a perfectly happy explorer can walk around it without ever needing a boat.

## 14.1 seconds to discover an ocean

For the second experiment I put the ship back and changed the generator so it always requested Islands, regardless of what I’d selected.

The page loaded. The JavaScript was valid. The map was beautiful. Unfortunately I’d asked for a continent.

```python
frame.locator("#world").select_option("land")
frame.locator("button").click()
expect(frame.locator("output")).to_contain_text("Walking")
```

That assertion failed. The 14.1 seconds include the browser checks leading up to it and the wait for the expected text. They tell me very little about how quickly my algorithm generates an island.

## 27.1 seconds to get the old site back

I gave the real release script a temporary directory with two numbered releases and a little HTTP service listening on a different port. Release 1 answered normally. Release 2 returned HTTP 503.

I watched the script switch the link, wait for the new release to report healthy, give up and restore the previous link. I checked the service again afterwards.

Most of the time was spent waiting for the candidate. I’d allowed it 25 attempts with a one-second pause between them. Shortening that wait would make my demonstration quicker. It would also make a slow but otherwise successful restart more likely to be treated as a failure.

## The bit I can’t roll back with a link

If you add a task in [WAID](/projects/waid) while I’m deploying the site, you’re entitled to expect it to be there afterwards. The database lives outside the numbered release directories.

That makes a future schema change an interesting constraint. I’d want the previous version of the application to be able to read the new data before I called that deployment reversible.
