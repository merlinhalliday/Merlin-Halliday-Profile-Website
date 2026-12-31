title: How far is it to Containment?
category: AMO · Procedural map generation
order: 2.5
section: games
cover: outpost
alt: A cutaway of station 184 with the generator on the left, the Governor’s blue eye in the middle and the mine on the right
summary: On two of my space stations I put Security exactly the same distance from the thing they’re supposed to be guarding. On one of them it’s another 40 steps to get there.

If you’re in Security on the station above and somebody rings to say there’s a problem at Containment, it’s just along to the right. You’re two squares out of line with the spot where you need to stand.

The quickest way there involves going eighteen squares in the wrong direction.

## A small experiment

When I was [making islands](/projects/voyage) I found two worlds with exactly the same amount of sea and had a look at how much of it you could sail on. I’ve been trying much the same thing with the corridors in [Andromeda Mining Outpost](/projects/amo).

I generated 1,024 stations. On each one I stood an imaginary officer in the middle of Security and counted how many squares across and how many up or down it was to the spot where you can operate Containment. Then I gave the officer the keys and worked out how far they’d actually have to walk.

I grouped the stations by the first figure. The biggest difference in the second was 40 steps. Two pairs tied for first place. I picked the pair where the unobstructed walk came to **61**.

<figure id="outpost-routes">
  <div><a href="/static/outpost-25.webp">Station 25 ↗</a><span>65 steps</span></div>
  <svg viewBox="56 45 74 28" role="img" aria-label="Station 25. A short run north from Security leads to a passage almost all the way east to Containment.">
    <image href="/static/outpost-25.webp" width="160" height="96"/>
    <path d="M67.5 65.5 V58.5 H91.5 V59.5 H110.5 V60.5 H118.5 V55.5"/>
    <circle cx="118.5" cy="55.5" r="1.1"/>
  </svg>
  <section hidden>
    <label for="stride">Steps taken</label><output for="stride">65</output>
    <input id="stride" type="range" min="0" max="105" value="65">
    <button type="button" value="0">Start</button>
    <button type="button" value="65">Step 65</button>
    <button type="button" value="105">Finish</button>
  </section>
  <div><a href="/static/outpost-184.webp">Station 184 ↗</a><span>105 steps</span></div>
  <svg viewBox="54 11 74 34" role="img" aria-label="Station 184. The officer heads north through the Armoury and comes back down the far side to get to Containment.">
    <image href="/static/outpost-184.webp" width="160" height="96"/>
    <path d="M62.5 36.5 V28.5 H61.5 V18.5 H85.5 V22.5 H96.5 V20.5 H109.5 V21.5 H113.5 V31.5 H121.5 V36.5 H120.5 V38.5 H121.5"/>
    <circle cx="121.5" cy="38.5" r="1.1"/>
  </svg>
  <figcaption>Two shortest walks from Security to the orange ring. Select a station number for the whole floor plan.</figcaption>
</figure>

On 25 you go 51 across and ten up. A couple of little doglegs cost you four extra steps. On 184 it’s 59 across and two down. Look where the officer’s got to by the time their colleague on 25 has arrived. They’ve been through the Armoury and they’re just passing the Bureau.

There’s a very simple way of finding these routes. Write a zero where you’re standing. Put a one on every square you can step into from there, a two on every unmarked square you can reach from a one, and so on. When you get to Containment you can read off the distance. To draw the walk, start there and keep going to a smaller number.

I’ve allowed four directions, given the officer access through every door and charged nothing for opening one. In the game you can walk diagonally and somebody can turn the power off. I wouldn’t use this to set the officer’s lunch break.

## Where to put the pub

My first attempt at making a bigger station was tremendously good at producing floor. The smallest of the 48 maps I measured had 8,437 squares you could walk on, before you went down the mine. I’d given an awful lot of people very similar rectangular offices.

I started again with the mine. If you had to build the place a bit at a time, there’d be quite a long list of things you’d want within easy reach of a lift full of rock. I doubt you’d put the pub on it.

There are sixty rooms in the new plan. Each gets a preferred patch of ground, a size and, usually, a neighbour it would particularly like to have. I reserve the awkward sites first. The mine has to be out on one edge, the generator gets a second skin of wall and the Governor gets a 23 by 19 chamber near the middle. I’ve had to reserve the space outside its front door as well. That’s where the crew arrive.

For each possible site I charge five points for every square away from the preferred address. The refinery costs another nine for every square of gap between it and the shaft. So it’s worth moving the refinery a square off site to close that gap. The bar would quite like to be near the market and incurs a penalty for getting too close to either the mine or the generator.

Some sites are out of the question at any price. There are two faults in the rock. You can put a bridge across one but you can’t build a hospital on it.

## Who got there first?

Once I know where everything fits I lay the roads in the order the place was built. First the mining camp, then the extra plant and accommodation, then the corporation moves in. Security gets its own building rather late in proceedings. By the time somebody wants a tool crib or a few shops we’re fitting them into the gaps.

On station 184 the shops end up in the gap between the Armoury and the Brig. It’s a splendid spot to be selling crowbars.

<figure id="outpost-eras" hidden>
  <svg viewBox="0 0 160 96" role="img" aria-label="Station 184 with the rooms of each successive building phase revealed over the finished road network.">
    <defs>
      <clipPath id="built-rooms">
        <path d="M130 29H149V46H130ZM115 32H128V43H115ZM127 16H144V27H127ZM114 17H125V28H114ZM131 48H150V59H131ZM138 61H149V70H138ZM123 7H132V14H123ZM99 75H108V88H99ZM42 7H53V14H42Z"/>
        <path d="M12 15H33V32H12ZM146 18H155V27H146ZM17 34H26V43H17ZM4 34H13V43H4ZM29 34H40V47H29ZM12 56H23V63H12ZM12 65H25V74H12ZM32 4H39V13H32ZM4 45H13V52H4ZM55 10H66V17H55ZM31 73H46V86H31Z"/>
        <path d="M67 45H90V64H67ZM81 34H94V43H81ZM122 61H135V78H122ZM111 53H120V62H111ZM137 72H146V79H137ZM122 48H129V59H122ZM81 4H98V13H81ZM100 8H109V19H100ZM4 76H15V89H4ZM123 80H132V91H123ZM108 64H117V73H108ZM147 81H156V90H147ZM76 70H85V87H76ZM98 21H109V30H98ZM134 81H143V88H134ZM112 76H119V85H112ZM41 52H50V65H41ZM52 55H65V66H52ZM48 68H59V81H48ZM30 58H39V67H30ZM65 78H74V87H65ZM87 79H96V88H87ZM98 41H105V52H98ZM93 54H104V63H93Z"/>
        <path d="M57 30H68V43H57ZM57 19H66V28H57ZM70 36H79V43H70ZM48 41H55V50H48ZM6 4H13V13H6ZM96 32H105V39H96ZM28 49H39V56H28ZM68 4H77V11H68ZM46 23H55V30H46ZM97 65H106V72H97Z"/>
        <path d="M111 8H120V15H111ZM49 83H58V90H49ZM17 79H26V86H17ZM140 7H149V14H140ZM70 27H79V34H70ZM87 15H96V22H87Z"/>
      </clipPath>
    </defs>
    <image href="/static/outpost-184.webp" width="160" height="96" opacity=".2"/>
    <image href="/static/outpost-184.webp" width="160" height="96" clip-path="url(#built-rooms)"/>
  </svg>
  <div>
    <button type="button" aria-label="Previous building phase">←</button>
    <output>Phase 1 of 5</output>
    <button type="button" aria-label="Next building phase">→</button>
  </div>
  <figcaption aria-live="polite">
    <span>Mining camp · 9 rooms. Look at the little group on the right. The mine already has its own refinery, forge and freight stores.</span>
    <span>Industrial expansion · 20 rooms. The generator goes in on the far left. The first miners finally get a proper mess, at the other end of the station.</span>
    <span>Corporate settlement · 44 rooms. The Governor takes the middle. Medical fits in just below Cargo. The bar gets the better end of the public square.</span>
    <span>Militarisation · 54 rooms. Security fits in beside Dispatch. The Armoury happens to be on a very useful through route.</span>
    <span>Last additions · 60 rooms. The tool crib gets a spot up by the stores. The shops squeeze into the last bit of space next to Security.</span>
  </figcaption>
</figure>

Each addition joins up with its nearest predecessor. Left at that you’d have a perfectly good way of getting from any building to any other, with an unfortunate tendency to go back the way you came. So I put in a few through routes. You can follow the ore from the shaft to Cargo, go on to the market, past the Governor and back to the shaft.

The road builder is allowed to widen a path into spare ground either side. It can’t take a shortcut through the Brig. If there’s room on the pavement for a crate I check all eight squares round it before putting it down. I’ve got quite enough detours as it is.

[Open the full-sized cutaway of station 184](/static/outpost.webp). Compare the narrow passage outside the tool crib with the great expanse of paving in front of the blue eye. Some of what you can see is scenery. The locker in the forge really does contain carbon, steel and a toolbox.

## Trying the doors without the keys

I run the counting exercise again from arrivals with an ordinary member of the public. If they can’t get to Medical I’ve made a mistake. If they *can* get to the Governor’s controls I’ve also made a mistake.

I try the engineering and mining passes, check there’s somewhere to stand beside the equipment and look for at least two places to start a nest out of sight of the cameras. Then I send a miner down to B1 and bring them back up in the test. This last bit was a great deal easier when the lift was always in the same place.

Of the 1,024 stations, 1,022 passed first time. On numbers 34 and 326 I ran out of room for the shops. Both fitted on the second attempt. I got 469 different lift positions and between 6,618 and 7,712 walkable squares upstairs. Every one of them is smaller by that measure than the smallest of my previous lot.

## What it costs the Surveyor

Back on the two stations at the top I left the rest of the crew standing still and let the Surveyor get on with the job. I stopped the clock when the money appeared on their ID card.

| Station | Security to Containment | Surveyor’s round trip | Pay |
| --- | --- | --- | --- |
| 25 | 65 steps | 2 min 20 sec | 18 credits |
| 184 | 105 steps | 2 min 56 sec | 18 credits |

I can’t blame those extra 36 seconds on the architect. I’ve changed the caves underneath the station as well. To find out how much difference moving the lift makes I’d have to give them both the same mine.

I’m quite happy to lose the floor. What I’d like to know now is whether, on station 184, it’s worth sending somebody out to stand guard **before** the phone rings.

[Join a shift](/amo/) in a desktop browser and press **M**. You can switch off the names and the department colours separately. See if you can find the mine without either.

The plans and cutaway are renders of the game maps. The cutaway uses cropped and layered artwork from [Space Station 14](https://github.com/space-wizards/space-station-14). Here are the [artists, sources and licences](/amo/station/credits.txt).
