title: Mars Escape 3000
category: PyWeek 2016 · Python · Pygame
order: 4
section: games
cover: mars
download: mars
summary: My 2016 game jam pathfinder lists the destination twice. The real expense turns out to be digging a single square.

In 2016, at university, I taught myself enough Python to enter PyWeek with my friends. We had a week to make a game. Naturally, I thought we’d have time for mining, crafting, a monster, eight civilians with individual escape plans and a fully functioning space programme.

In the days before coding assistants, the person responsible for explaining my Python to me was, regrettably, also the person who’d written it. Give my pathfinder three squares in a straight line and ask how to get from A to C. Here are the directions.

```text
B, C, C
```

I can only assume the monster wanted to make absolutely sure.

![The original Mars Escape 3000 title screen](/static/mars0.png)

## A fairly hostile introduction to graph theory

You dig through Mars, collect materials, build a rocket and try to get the civilians off the planet. There’s also a monster. Every time you dig a tunnel to make your own life easier you potentially make its life easier too.

![An astronaut digging through the ore in Mars Escape](/static/mars55.png)

## A shortcut for the wrong person

In this little map the monster and I are six squares apart. There’s a block of Martian rock in the middle of the direct route. Use **Trace parents** to see how far the monster has to walk. Now **Dig block** and trace it again.

<figure data-flow="tunnels"></figure>

Digging saves the monster four moves. There’s another nice detail in the original layout. Going round the top and going round the bottom both cost ten moves. Which route wins depends on the order I stored the neighbouring blocks in. I build that list by filtering the original map for excavated blocks. So when the two routes tie, the order in which I built the map gets the deciding vote. The order in which I dug the tunnels makes no difference.

I’m still quite pleased with this bit. Each accessible block has a list of neighbours. Walking one block north costs the same as walking one block east. That means I can use a breadth-first search to find a shortest route. Here’s part of the original.

```python
front = q.Queue()
front.put(mob_pos)
search_order = {}
search_order[mob_pos] = None # because it diddnt come from anywhere

while not front.empty():
    current = front.get()
    if current == player_pos:
        break
    for block in current.adj:
        if block not in search_order:
            front.put(block)
            search_order[block] = current
```

The queue makes the monster consider every square one move away before anything two moves away. The dictionary does two jobs. It tells me whether I’ve already visited a block and, crucially, which block I came from.

Imagine two tunnels join at the same square. The first route to reach that square gets to write its name down. By the time the scenic route arrives, the entry already exists. Once I find the player I follow those entries backwards, reverse the list and send the monster on its way.

The civilians use the same search to get to the rocket. I’d managed to reuse the code for rescuing people to get myself killed.

## Why we arrive twice

Here’s what happens once the search reaches the player.

```python
current = player_pos
path = []
while current != mob_pos:
    path.append(current)
    current = search_order[current]
path.reverse()
path.append(player_pos)
return path
```

We start at C, so the very first thing I do is put C on the list. Then B. Reverse it and we have the directions we wanted. At which point, apparently concerned for the welfare of the monster, I add C again.

A route from A to A returns a list containing A. There’s a small trap here for anyone enthusiastically deleting the extra line. With that line gone, “already there” and “can’t get there” both return an empty list. I’d check the callers before deciding whether I was happy with that. The civilians, for instance, have a separate check for whether they’ve reached the rocket.

I’ve left the double arrival in the download. There’s a much more interesting place to spend the effort.

## What happens when I dig one square?

The original map is 22 by 22. When the list of excavated blocks changes I do this.

```python
for block in New_Destroyed:
    block.get_adjacent(New_Destroyed)
```

Each block goes through the other excavated blocks and checks their positions against four possible offsets. At 200 open squares that’s 200 × 199 × 4, or **159,200 position comparisons** in the inner loop. I’ve done all that work before the monster has even asked for directions.

Dig one more square and only five blocks at most can have different neighbours. The new one and the four beside it. If I had a quick way to look up a block by its coordinates I could update just those links.

Which brings me, rather unfortunately, to my choice of coordinates.

## The rocket’s address

```python
self.name = "block " + str(x//BlockSize) + " row " + str(y//BlockSize)
```

Quite a helpful label for debugging. Unfortunately I then used it as a database.

```python
int(Completed[0].name.split(" ")[3])
```

That’s how you get the row of the first piece of the rocket. Changing “row” to “on row” would have had some fairly serious implications for the Martian space programme.

Today I’d key the map by a pair of integers. Finding the block above then looks like this.

```python
above = blocks[column, row - 1]
```

One change I’ve made in the downloadable version is how I handle a sealed tunnel. The original had a blanket exception handler round the reconstruction. That gave me exactly the same answer for “there’s rock in the way” and “Merlin’s made a typo”.

The search has already answered the question by the time I get here.

```python
if player_pos not in search_order:
    return []
```

## Have a go

Extract the ZIP and open a terminal in the extracted folder. I use Python 3.12 for this version.

```sh
python -m pip install -r requirements.txt
python Mars_Escape.py
```

Click Play. Use WASD to move and dig, Q to lay a trap and E to build. Each rocket section costs five materials. Start at the bottom left, add the piece on the right, then work upwards in pairs. Leave room for take-off.

I’ve kept the jam code recognisable, including the comment asking why I’m drawing the same rectangle repeatedly. Ten years later I’m afraid I still don’t have a satisfactory answer.
