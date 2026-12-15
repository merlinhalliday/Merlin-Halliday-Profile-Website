title: Pipes
category: Interactive visualisation · Phaser
order: 5
section: games
cover: pipes
play: pipes
controls: Click an empty square to start a pipe. Pause and use Step to advance every builder by one turn.
summary: My first pipe hit a dead end after 25 pieces. It went on to occupy 816 squares. Where did the space come from?

By line three of my original design notes I’m wondering whether individual sections of pipe could be the children of a genetic algorithm. I hadn’t yet established how to get two bits of pipe to fit together.

What I ended up making is a little experiment in how much of a screen you can fill by making very local decisions. There’s no score. I just like watching the thing grow.

## What counts as a fit?

Each time I click an empty square I create a builder. It picks a random piece, puts it down and remembers where it started. From then on it can only grow out of an open connector.

I store the connectors in `pipe_data.json` in compass order, starting at north. A zero means the side is closed. A 1 or a 2 can mate with the same number on the opposite face of another piece.

| Piece | North | East | South | West |
| --- | --- | --- | --- | --- |
| Junction | 1 | 1 | 1 | 1 |
| Left adaptor | 0 | 2 | 0 | 1 |
| Right adaptor | 0 | 1 | 0 | 2 |
| Bend to the north from the west | 1 | 0 | 0 | 1 |

Read the table as a journey from left to right. I can leave the junction heading east with a 1, widen the pipe to a 2, narrow it back to a 1 and turn north. That’s the orange branch in this example.

<figure data-flow="pipes"></figure>

## The corner I can’t fill

Here’s the test I apply to every possible piece at the next square.

```javascript
const options = pieces.filter(tile =>
    tile.compatible[next.incoming] === next.type &&
    exits(next.x, next.y, tile).length > 0
);
```

The first line of the test checks the joint. The second looks one square further ahead. Can I leave the new piece through at least one open side and land on an empty square inside the board?

The bend passes because the corner is empty. A piece **in** the corner fails because it would have nowhere to go. I’ve written a rule to keep the thing growing which makes it impossible to fill the last square by growth alone. I can still cheat by clicking in it.

There’s another subtlety. I shuffle the available directions, then pick a random piece from the first direction with any valid options. Say I’ve got four possible pieces to the east and just one to the south. Each direction still has a fifty-fifty chance. Putting all five pieces in a bag and pulling one out would send me east about 80% of the time.

## What’s happening during an empty step?

There are two records of where a builder has been. `occupied` is the board everyone shares. Each builder also has a stack called `path`. Placing a piece adds it to both. If every direction fails, this is the entire retreat.

```javascript
builder.path.pop();
```

The piece stays put. All I’ve changed is which piece will get a turn next time. In the example, three apparently wasted turns take us back to the junction. Its southern exit is still free.

That’s a depth-first traversal with a particularly stubborn memory. I’ll reconsider a junction but I’ll never pull up a length of pipe and try a different fitting in its place.

## How much difference does that one line make?

I ran the same placement code 100 times with one builder starting at column 20, row 12. I gave each run a different random seed, stepped until the path was empty and counted occupied squares at two points.

- At the first step that placed nothing, the mean was **49 squares**.
- When the builder finally ran out of places to try, the mean was **831.37 squares** out of 960.

In 99 of the 100 runs it placed at least one more piece after getting stuck. In the first run I’d have stopped at 25 pieces if I’d treated the first dead end as the end of the simulation. It finished with 816.

The amusing bit is that I can tell you exactly how many steps that took. The first piece is placed by the click. That leaves 815 steps that add a piece and 816 steps that pop one off the path. **1,631 steps**, of which slightly more than half draw absolutely nothing.

## Three builders, one board

The three colours in the demo take turns in the order they were added. Orange can claim the square blue was relying on a moment ago. Blue has to check again when its turn comes round.

My notes mention competition for scarce resources. I did at least get that far. The resource is floor space.
