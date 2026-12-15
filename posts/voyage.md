title: How much of an ocean can you actually sail on?
category: De Novo Terra × Millenium · Phaser
order: 6
section: games
cover: voyage
play: voyage
controls: Choose Islands or Continents and generate a world. Tap a destination or use WASD. Try reaching the opposite coast without changing worlds.
summary: Two of my maps had 369 squares of water each. On one of them the ship could reach only 192.

I used to have a ship I could sail around a map I’d made earlier, and a terrain generator that produced an unlimited supply of maps I couldn’t do anything with. Introducing the two seemed fairly sensible.

Then I had to decide where to put the boat.

## A small experiment

I generated 100 worlds with the Islands preset and 50 growth cycles, using a fixed sequence of random seeds so I could go back and look at them. I picked out the pair with the biggest difference in navigable area among maps with exactly the same amount of water.

Each map is 30 squares across and 18 down. Both have 369 water squares. I’ve darkened any water the ship can’t get to from the largest connected stretch.

**World 22. All 369 squares are connected.**

![Terrain from run 22 with one continuous body of water](/static/sea-22.webp)

**World 26. The largest stretch contains 192 squares.**

![Terrain from run 26 with the 177 unreachable water squares shaded dark blue](/static/sea-26.webp)

That’s 177 squares of perfectly good water I’ve managed to put on the wrong side of the land. These are deliberately extreme examples. What interests me is that the number I use to select a nice island map gives these two exactly the same score.

## Why the last map rarely wins

Here’s a cut-down version of my Islands preset. I’ve shrunk the world to 45 squares so you can follow individual changes. Press **Score** repeatedly to skip to the end of each round, or **Next** to see what happened in between.

<figure data-flow="terrain"></figure>

On the first seed, round two has 31 water squares out of 45. That’s 68.9%, almost exactly the 69% I asked for. By round five I’ve got 37. If I simply returned the grid at the end of the loop, I’d have spent three rounds making my answer worse.

So I keep a copy of the best map and let the experiment carry on. I copy the biome names because the cells themselves are about to change again.

```javascript
const error = Math.abs(fraction - target);
if (error < difference) {
    best = cells.map(cell => cell.kind);
    difference = error;
}
```

## Where the coastline comes from

The first roll determines what’s on the map. In Islands I start each square with a 48% chance of water for a run under 12 cycles, or 38% for a longer run. Otherwise I pick from grass, mud and sand. Continents starts at 16% water. Those numbers are quite separate from the odds of spreading.

My original De Novo Terra experiment is a cellular automaton. On each pass, water has a 39% chance of attempting to spread, sand 36%, and grass and mud 35% each. It picks an offset between −1 and 1 on each axis. Occasionally it picks itself, which is a fairly unproductive turn.

I update the grid in place, one column at a time. If a patch of water spreads one square to the right, its new square can have a go later in the same pass. Spread left and it has to wait until the next one. I’d be interested to see how much of the geography I’m accidentally creating with a for loop.

After each pass, a square with no neighbours of its own kind to the north, east, south or west copies one of them. I called this bit `cull`, which sounds a little severe for what is essentially a change of carpet.

Continents scores each round against 27% water. Surprise me picks a target between 25% and 75% for the whole run. If Islands or Continents ends up with the wrong majority, I turn water into grass and all land into water. A dead heat on Islands gets one extra square of sea.

The slightly cheeky consequence is that the shape of a perfectly good island can end up being the shape of a lake.

## The artist and the navigator disagree

To choose a tile image I look at **eight** neighbours, starting at the top left and going clockwise. This is the diagram from my notes.

```text
0 1 2
7 · 3
6 5 4
```

I record a one for each neighbour that matches the centre. The resulting pattern is a key into `lookup.json`, which gives me a different sprite for each biome. Diagonals matter if you want the corners to look right.

The ship, on the other hand, can move in **four** directions. Two patches of sea touching at a corner might look tantalisingly close. You can spend quite a long time clicking the other one.

## How I pick a starting square

If more than half the grid is water, I put you in the Millenium ship. Otherwise you get the explorer from my later WorldGen project. Grass, sand and mud are all walkable.

I take the first unvisited square we can travel on and run a breadth-first search. That finds the whole area we could reach from there. I mark those squares as seen and repeat until I’ve accounted for the map. Then I pick a random starting point in the biggest area.

The same `routes()` function also remembers how it got to every square. Click a destination and I follow those breadcrumbs backwards to plot your course. It’s a variation on the code I wrote in [Mars Escape](/projects/mars) to help a monster find me.

If I wanted to turn this into a trading game, I’d put possible ports on the map before choosing which world to keep. An enormous ocean with two ports next door to one another would still make for a fairly disappointing career at sea.
