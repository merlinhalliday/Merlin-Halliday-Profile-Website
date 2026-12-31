title: Andromeda Mining Outpost
category: Multiplayer beta · Phaser 4 · C#
order: 2
section: games
cover: amo
show_cover: true
alt: Station plan showing the original service rooms, the new departments and the B1 lift halfway along the concourse
format: png
app: /amo/
app_name: AMO beta
summary: It took the Surveyor 112 seconds to go down the mine, dig up a piece of amber and come back for the money. Nobody was playing the Surveyor.

It took the Surveyor 112 seconds to go down the mine, dig up a piece of amber and come back for the money.

I know this because I’ve got a test which follows the Surveyor about, checks what they’re carrying and, on their return, checks the balance on their ID card. They were eighteen credits better off. Nobody was playing the Surveyor.

I’m rather pleased with that. I’d like to be able to turn up on a quiet Tuesday evening, when absolutely nobody else fancies a game, and find myself wondering what’s keeping the lift.

## Going underground

The old outpost is in the top left of the map. You can still do the entire engineering drill up there. I used the way the jobs are grouped on Space Station 14’s Box Station to work out who ought to be next door to whom. I then gave the station generator a list of rooms it has to fit in, and a few rules about how to get from one to another.

I counted the squares you could actually get to, assuming you had the right keys. The old station had 1,770. The smallest of the 48 new layouts I tested had 8,437. That’s before you go down the mine.

Follow the main concourse east to **68, 23** and take the lift to B1. Press **M** again when you get there.

[![Survey of the fossil galleries with the lift on the left, blue carbon seams and gold amber deposits](/static/amo-galleries.png)](/static/amo-galleries.png)

The blue marks are carbon. The gold ones are amber. Take a pick, keep a hand free and bring a piece of amber back to the top of the shaft. You’ll need to be wearing an ID to get paid.

We’re digging up the remains of an alien biosphere to grow forests on other planets. One of the survey parties left this in a field camp.

> Carbon in the seam has growth rings. We signed off on planting a forest. I think we have been cutting one down.

## I’ve wired both guns to the same circuit

There are two sentry guns just beyond the bottom of the lift. Left to their own devices they fire once every three seconds. Put somebody at the controls and the gun gets through six shots in the same time. It still does the aiming for you.

A player on the Xeno side starts upstairs, amongst the crew. They can now come down in the lift, get beyond the guns and call in a swarm from the galleries. If enough of them get through the blast shield, the Xenos win.

In one test I left the guns unattended. After the first wave the shield was at 60 per cent. After the second it was at 20. The third got in. I ran the first wave again with the Security officer at one of the guns. Nothing got through.

Then I sent the engineer to isolate the Mining supply upstairs. That took care of both guns. The first wave got in.

## A good reason to help the enemy

The Governor runs the outpost on behalf of the Andromeda Crusader Corp. It has a very high opinion of human life and a rather low opinion of our ability to organise it ourselves. Type **gov** in local chat and it’ll find you something to do. The more damage the shield takes, the less control it has over the station.

The Agitators want to destroy the Governor so their marines can land. The Xenos would much prefer the marines stayed in orbit. The crew have to keep the Governor alive and the station intact for a twenty-minute shift.

So the Agitator who’s just cut the power to distract Security may have to go straight back and mend it. And if you catch somebody trying to save the Governor, that’s very nice of them, but it doesn’t entirely rule out their being a Xeno.

It’s still possible to win by blowing the generator or breaking containment. A Xeno can still snare an engineer and walk away wearing their face. The engineer keeps the keys.

## What counts as finished?

I’ve got a chapel, a court and a musicians’ club. I can put a piano in a room considerably faster than I can give somebody a good reason to miss the pianist.

I’ve started keeping a design document alongside the game. After each independent review, Astra records what it could demonstrate, what’s missing and the next test it would like to see pass. The next development session starts there. My favourite outstanding problem is deciding what happens if the laboratory wants your specimen kept cold just as you’re about to sell it.

For now the sample pays out, quite a few of the machines are scenery and several alarming things down the mine share the same artwork. If the Surveyor’s late, you’ll have to go and have a look.

## Joining a shift

Use a desktop browser. **WASD** moves, **E** lists things within reach and **X** swaps hands. **M** opens the map and **P** shows nearby cables. Press **Enter** to talk and **?** for the field guide. Local chat only reaches people nearby who can see you.

AMO is a work in progress, inspired by Space Station 13 and 14. I’ve used artwork and sounds from the open source Space Station 14 project. Here are the [individual artists, sources and licences](/amo/station/credits.txt).
