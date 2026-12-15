title: What happened in those 44 seconds?
category: Python · WebSockets · Market data
order: 2
cover: runner
format: png
alt: The Coinbase BTC midpoint and both sides of the Polymarket Up book during the 23:25 UTC candle.
summary: Bitcoin moved about 0.22%. In the same 44 seconds an 83¢ bid became a 1¢ bid. I wanted to be able to wind the clock back and inspect the order books.

At 23:28:20 UTC on 15 December 2026 the best bid for Bitcoin on Coinbase was $44,430.56. Forty-four seconds later it was $44,332.39. If I plotted a day’s worth of Bitcoin prices on a graph the size of a postage stamp, I doubt I’d give that bit a second look.

On Polymarket the best bid for **Up** went from 83 cents to one cent.

There’s a fairly important detail missing from my postage stamp. By the second observation there were only 56 seconds left for Bitcoin to finish the five minutes at or above its opening reference price.

Select **BTC** and **Example** below. Click on the graph either side of 23:29 and look at the quantities in the table. **Live** takes you back to the current five minutes. You can also enter a date and time in UTC and step through the archive.

<iframe class="observatory" src="/observatory/" title="Candle Observatory — Coinbase and Polymarket depth, account rankings and consensus" loading="lazy"></iframe>

[Open the dashboard in its own tab](/observatory/) · [Read the Python on GitHub](https://github.com/merlinhalliday/candle-observatory)

## How much could I have seen at 83 cents?

Five shares. At 23:28:20 the best Up bid was for precisely five shares. Across the spread there were about 2,474 shares offered at 84 cents. By 23:29:04 there were about 2,644 shares bid at one cent and 820 offered at two.

I particularly like the five. A graph of the best prices gives that observation exactly the same visual weight as the one for 2,644 shares. If I’d only saved the price, I’d have permanently lost the distinction.

There’s another little trap here. Switch from Up to Down at the first observation and you’ll find those same quantities in reverse. The 84¢ offer for Up has a corresponding 16¢ bid for Down. Adding up both sides as independent evidence would give me a very impressive looking sample size.

## Two projects, three books and one clock

In [ws_scraper](https://github.com/merlinhalliday/ws_scraper) I had a Python class called `WsSnapshotAggregator`. It kept the latest state for each market and sampled on a one-second grid. Polygale tackled a different question. Given the public activity on a particular five-minute market, could I work out which way individual accounts appeared to lean before the clock started?

I’ve pulled those two ideas into a much smaller project called **Candle Observatory**. For each of seven assets I keep a dollar book from [Coinbase](https://docs.cdp.coinbase.com/exchange/websocket-feed/channels) and separate Up and Down books from [Polymarket](https://docs.polymarket.com/market-data/realtime-data).

Coinbase’s BTC-USD book carries on through 23:30. The two Polymarket books belong to a question which has just expired. There’s a fresh pair of token IDs for the next question. For a second or two I may have a perfectly good BTC price and absolutely nothing sensible to put underneath it.

The check in [collect.py](https://github.com/merlinhalliday/candle-observatory/blob/main/collect.py) that prevents the previous answer leaking into the new question is rather pleasingly small.

```python
pair = state.get(symbol)
books = pair[1] if pair and pair[0] == candle(now) else {}
```

Each connection starts with a snapshot. Subsequent updates replace the quantity at a price. A quantity of zero removes that price. I keep the sorted books in memory and save up to five levels on either side each second. That’s enough to inspect what was visible near the spread. Anything that appeared and disappeared between samples is gone.

The upper plot is halfway between the Coinbase bid and ask. The lower plot shows both prices for Up, in cents per dollar. The shared clock tells me what had reached my VPS by each sample. I couldn’t use it to establish which exchange moved first within a second. I also use Polymarket’s published result to score the outcome. Coinbase is an interesting comparison and has its own prices.

## I asked for 300 observations. Did I get them?

For the example above I got **299 timestamped rows**. Five of those had no usable Coinbase book. Four had no usable Up book. You can see a gap in the green line towards the beginning where the Coinbase connection dropped.

I discard the local book on disconnect and leave a gap if the last update is more than 15 seconds old. That’s a compromise. A quiet book can also fall foul of that rule. A WebSocket replying to a heartbeat tells me very little about the state of any one of the seven assets.

On the VPS the recent samples go into SQLite. Once a candle finishes I compress each asset’s rows together with Zstandard. There’s a lot of repetition between consecutive seconds. For this particular five minutes the seven compressed blocks together came to **207,030 bytes**, excluding database overhead and account records. The insert and the removal of the loose rows share a transaction.

The collector, the account tracker and the Plotly Dash application run as separate Linux services. Dash opens the database read-only. I can put a new version of [this website](/projects/jenkins) through Jenkins while the collector happily carries on observing the same five minutes.

## What constitutes a vote?

Polygale’s `_build_vote_summaries` is the bit I wanted to keep. Consider the 23:25 market again. I take [public activity](https://docs.polymarket.com/api-reference/feeds/list-trades) for that specific question from 23:20 up to, but excluding, 23:25. There are two different five-minute questions in play here. It’s remarkably easy to query the wrong one.

Suppose an account acquired 12 Up shares, disposed of nine and acquired four Down shares during that interval. Counting the largest individual observation would give me Up. Taking the net change leaves three Up and four Down. I count one Down vote.

I floor each side at zero because I don’t know what the account held before my window opened. Equal amounts get no vote. An account with a thousand observations still gets at most one vote. The [scorer](https://github.com/merlinhalliday/candle-observatory/blob/main/scores.py) keeps a separate record for each asset and displays a shortened hash of the public address.

For the example candle, the later count was **74 Up and 53 Down**. That’s quite different from saying 74 people expected Bitcoin to go up. One person can have several accounts, an account can change its mind, and I’m inferring a preference from a small slice of its activity.

## The result I’m most suspicious of is a good one

I kept Polygale’s original rule. An account needs at least 25 resolved votes on that asset and a success rate of at least 55%. At least two qualifying accounts must vote and they must all agree. A two–one majority is a split. The leaderboard shows the latest records even when you’re looking at an older graph.

Fourteen out of 25 is 56%. One more wrong answer makes it 14 out of 26, or 53.8%. I can promote and demote the same account in the space of five minutes without learning very much about it.

There’s a more subtle problem with doing this retrospectively. If I pick today’s most successful accounts and go back to see how well they did yesterday, yesterday’s results helped me choose them.

So the live panel looks ahead to the **next** candle. I save the last eligible tally I actually saw before it opened. Public reports can arrive late, so once the candle has ended I fetch the interval again for the individual records. The later count can change. The earlier consensus stays put. Where I have only historical activity I leave the reading blank.

The figure I’d like to put beside the accuracy of that rule is how often it had anything to say. If it got nine out of ten right, I’d be rather keen to know whether I’d been sitting there for eleven candles or eleven thousand.
