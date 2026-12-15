title: S.T.A.R.T.
category: Phaser · Arcade
section: games
order: 7
cover: start
play: start
controls: Tap to intercept the falling objects. Each catch earns a point and each miss costs one. You have 45 seconds. Tap again after the round to replay.
summary: I stored game state in a sprite sheet. It worked beautifully until I imagined changing the artwork.

There’s a small feature in my old Phaser project that I’m quite fond of. You can tell how much charge you have left by looking at the picture on screen. So can the game.

In my original S.T.A.R.T. you could switch between three defence points by pressing 1, 2 or 3. The 45-second game above is based on one of them. It still stores the charge in the artwork.

## The picture is the counter

The artwork is a strip of eight frames. Frame zero is empty and frame seven is full. When you tap, the game reads the frame number.

```javascript
const charge = Number(cannon.frame.name);
if (charge === 0) return;
```

After a successful tap it shows the preceding frame. Once a second it advances a frame, up to a maximum of seven. If I update the picture I’ve also updated the value, which makes it fairly difficult for the two to get out of sync.

Now imagine I’d asked a friend to add a nice little pulsing effect when it’s fully charged. They add two frames at the end of the strip. Have I just increased the capacity by two? Should a pulse use up a charge? I appear to have given the artist some fairly surprising responsibilities.

I’d keep the current approach for this game. As soon as two different pictures can mean “full”, I’d give charge its own variable.

## The comment I left myself

My younger self had some reservations about the collision effect.

```javascript
maxParticles: 15 // Length of effect, emmiter still exists (might need clearing up?).
```

A very reasonable question, Merlin. A shame you appear to have left it for several years.

I was creating an emitter every time two objects collided. Limiting the number of particles each emitter could produce still left me with a new emitter for every successful catch. The current scene creates one emitter and calls `particles.explode(12, bomb.x, bomb.y)` on each collision.

It’s a useful distinction when I’m reading my own code. I can follow one collision and everything looks perfectly sensible. Follow the same object through forty collisions and I start asking why I’ve got forty of them.

## Why the last few seconds are odd

Try letting the game run without touching it. A new object appears once a second, starting 20 pixels above the screen. It travels at 110 pixels per second and counts as missed when its centre passes 720. That takes about 6.7 seconds.

When the countdown reaches zero, the scene pauses immediately. Anything still in flight escapes judgement. A catch with a second to go earns a point, but ignoring that same object costs you nothing.

I could stop spawning objects and let the last few finish their journey. I’m rather tempted to keep the frantic last second. It’s the one part of the game where I’m feeling particularly generous.
