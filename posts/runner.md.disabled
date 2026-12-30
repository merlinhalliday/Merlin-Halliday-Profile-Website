title: Would I still pick yesterday’s winners?
category: Python · Market data · Statistics
order: 2
cover: runner
format: png
alt: An ETH account with a 53.8% win rate, a mean entry of 47.9 cents and a rising cumulative score.
summary: I ranked 197 accounts on twelve hours of Ethereum markets, kept the top ten and gave them another twelve hours. Then I discovered what the account in first place had been doing.

The account at the top of my leaderboard had picked the right side of 77 out of 133 Ethereum markets. It had also bought the wrong side of **all 133**.

I’d been looking at its first purchase in each market. When I went back through the activity, I found that in every single one it had bought both Up and Down.

I rather like a result that makes me question what on earth I’ve put on the vertical axis.

## Give the same ten accounts another twelve hours

On Polymarket there’s a new question every five minutes. Will the price of ETH finish at or above its opening reference price? Each share in the winning outcome pays a dollar. The other side pays nothing.

I took 288 consecutive questions, starting at 14:25 UTC on 15 December 2026. I divided them straight down the middle and used the first 144 to build a leaderboard. To qualify, an account needed a clear first purchase in at least 25 of those markets. That left me with 197 accounts.

I picked the ten with the highest score, drew a line at 02:25 UTC and kept exactly those ten for the remaining 144 questions. An account could disappear altogether and I’d still keep it in the group.

**Select ETH study** to reproduce the comparison. Pick a row to see the account’s history, then select a point on its graph to inspect the five minutes behind it. **Latest** returns to the most recent settled markets.

<iframe class="observatory" src="/observatory/" title="Candle Observatory — explore account performance and completed five-minute markets" loading="lazy"></iframe>

[Open the explorer in its own tab](/observatory/) · [Browse the Python on GitHub](https://github.com/merlinhalliday/candle-observatory)

## What’s a win worth?

Imagine I get nine questions right out of ten. I pay 95 cents a time. I’ve spent $9.50 and got $9 back. An extremely gratifying 90% and I’m down 50 cents.

That’s why I wanted the entry price next to the win rate. For each account I take the first recorded buy **during** the five minutes, give it one share at that price and see what that share would have paid at settlement.

```python
score = int(side == winner) - price
```

It follows that the average score per entry is simply the fraction correct minus the average price paid. For example, the account at the top of the first half, `a78e5329`, finished the full day with 148 correct out of 275. Its mean entry cost 47.90 cents. That works out at about 5.91 cents per observation.

A useful check on my arithmetic. A fairly dreadful way to reconstruct that particular account’s finances.

I’ve ignored the quantities it chose, later purchases, sales, fees and anything it held before the question opened. The dollar amounts in the explorer describe the same one-share exercise for everybody. I can’t tell you what the owner actually earned.

## The bit I couldn’t see in the leaderboard

In the first half the ten leaders scored a combined **+$75.39 across 953 entries**. In the second half they participated more often, with **1,078 entries**, and scored **+$9.21**. Seven of the ten were still positive.

That’s a drop from 7.91 cents per entry to 0.85 cents. The account in second place went from +$9.98 to −$6.46.

I’d be surprised if the first twelve hours didn’t look good. I’d just spent quite a bit of Python finding the ten accounts for which they looked particularly good.

Now tick **Exclude markets where the account bought both sides**. The original leader vanishes. The new top ten score +$74.96 in the first half and +$52.36 in the second.

Tempting, isn’t it? I came up with that filter after looking at the results. I also need the activity from the rest of a market to know whether an account bought the other side. I can use it to describe behaviour afterwards. I couldn’t have known it at the instant of the first purchase.

For a proper follow-up I’d write down the rules first, leave them alone and repeat the comparison over fresh days. Ten accounts buying into the same five-minute question can all be right for exactly the same reason. A thousand entries don’t give me a thousand independent experiments.

## 17 December · What happened to the ten I picked?

I left both lists of accounts alone and looked at the next 144 ETH markets, from 14:25 UTC on 16 December to 02:25 the following morning. The original ten scored **−$7.85 across 926 entries**. Five finished positive. My original leader, which had appeared in 275 of the previous 288 markets, made one qualifying appearance in the next 144.

The ten I’d picked with the two-sided filter did rather better. They scored **+$45.68 across 491 entries** with the filter still on. Then I tried a slightly different question.

**What if I use yesterday’s behaviour to choose the accounts, then count everything they do today?**

I kept those same ten addresses and put back the first buys from markets in which they went on to buy the opposite side. That added 417 observations. Between them those 417 scored **−$32.39**, bringing the total down to **+$13.29 across 908 entries**. Nine accounts appeared. I left the tenth on the list with a score of zero.

That’s the distinction I’d missed. I can know at breakfast which accounts bought both sides yesterday. I can’t know at breakfast which of today’s first buys I’ll be throwing away by teatime. The difference between those two scores comes entirely from what I let myself find out afterwards.

I’ve put the [calculation for all three periods on GitHub](https://github.com/merlinhalliday/candle-observatory/blob/main/study.sql). This is still one short sequence of markets, and I chose the filter after seeing the original results.

## Seven very quiet questions

While checking the figures I noticed a curious stretch in the original sample. From 15:25 to 16:00 UTC on 15 December, all seven assets had published outcomes and **no in-window buys in the public feed**. I asked the API again for each market and got the same answer. The Coinbase candles were there throughout.

I don’t know whether that was a quiet market, a pause or a hole in the reporting. I do know it affected a number I’d been rather pleased with. The leading ETH account appeared in 275 of 288 settled markets, or 95.5%. Of the 281 markets in which I could see a qualifying purchase by anybody, it appeared in 97.9%.

I’ve kept all the settled questions in the coverage calculation. The explorer now shows how many had an observable first buy alongside that denominator.

## What I look for when I click on an account

**Coverage** is the fraction of the available settled markets in which I can count a first buy. An account appearing in 275 of 288 questions has a very different habit from one that turns up six times. Markets per day uses the elapsed observation period, including days the account sat out. I leave it blank for periods shorter than a day.

**Mean delay** measures seconds from the start of the question. Getting the direction right four seconds in and getting it right with four seconds left are two rather different achievements. The price at entry helps explain the difference.

**Both sides** tells me how often a second outcome featured in that account’s purchases. Addresses are pseudonymous and one person can control several. I don’t know the intention behind any of them.

The highlighted minute in the table is the one containing the purchase. Its Polymarket price can differ from the account’s actual entry. The adjacent Coinbase candles give me a dollar price for comparison. I take the final result from Polymarket itself.

## The collector I switched off

In [ws_scraper](https://github.com/merlinhalliday/ws_scraper) I’d built a one-second snapshot aggregator. In Polygale I’d been keeping a running tally of how often accounts appeared to get the direction right. My first attempt at combining them kept 21 order books in memory on my VPS.

After about ten and a half hours I’d saved 36,360 timestamped rows per asset. There should have been 37,533. I’d managed to give myself a rather interesting problem in WebSocket reliability, when the question I wanted to answer needed a price, a time, an account and an outcome.

So I switched the sockets off.

A Linux timer now runs [a small Python collector](https://github.com/merlinhalliday/candle-observatory/blob/main/collect.py) every five minutes. It fetches [one- and five-minute Coinbase candles](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles), Polymarket minute prices and the published results for seven assets. It gives activity ten minutes to arrive after the close and retries unresolved questions.

I read the [public activity](https://docs.polymarket.com/api-reference/feeds/list-trades) one page at a time. Several purchases of the same outcome in the first second get a quantity-weighted price. If both outcomes appear in that second, I can’t reliably put them in order, so I leave that account out of that question.

SQLite keeps the compact observations under a hash of the public address. Flask reads them and Plotly draws the chart. The page stays still while I’m reading it. There’s something to be said for a leaderboard that gives me time to work out why the account at the top is there.
