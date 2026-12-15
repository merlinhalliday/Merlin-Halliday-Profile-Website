// Each example returns snapshots. Stepping backwards never re-rolls the example.
function pipes() {
    // Orange frames from pipe_data.json. Board positions run left to right.
    const tiles = {6:10, 7:11, 8:13, 9:40, 11:39};
    const frames = [];
    function show(stage, count, depth, text) {
        const path = [6, 7, 8, 9].slice(0, depth);
        if (count === 5) path.push(11);
        const cells = [];
        for (let i = 0; i < 15; i++) {
            const placed = i === 3 || (i >= 6 && i < 6 + Math.min(count, 4)) || (i === 11 && count === 5);
            let style = '';
            if (placed) {
                const frame = i === 3 ? 5 : tiles[i];
                const x = (frame % 14) * 100 / 13;
                const y = Math.floor(frame / 14) * 100 / 16;
                style = 'background-position:' + x + '% ' + y + '%';
            }
            const active = i === path.at(-1);
            cells.push({kind: placed ? 'pipe' + (active ? ' tip' : '') : '', style,
                        label: i === 4 && count >= 4 ? '×' : ''});
        }
        frames.push({stage, cells, text, info: count + ' orange tiles  ·  path depth ' + path.length});
    }
    show(0, 1, 1, 'Start at the outlined junction. The blue tile belongs to another builder. Follow the orange builder for one branch.');
    show(1, 2, 2, 'Take the east exit, type 1. The new tile accepts 1 on the west and offers 2 on the east. There’s room beyond it.');
    show(1, 3, 3, 'The second adaptor accepts 2 and offers 1. Each placement adds a tile to the board and a record to the path.');
    show(1, 4, 4, 'Turn north. The corner above is still empty, so the bend passes the look-ahead test. Can anything go in that corner?');
    show(2, 4, 3, 'No. The corner has two edges, a blue neighbour and the bend below. No possible tile has a free exit. Pop the bend from the path.');
    show(2, 4, 2, 'The right adaptor only connects east and west. Both squares are occupied. Pop again. The bend stays on screen.');
    show(2, 4, 1, 'The left adaptor is boxed in too. One more pop brings us back to the junction. Compare the two counts.');
    show(3, 5, 1, 'Try south instead. The new elbow accepts 1 from the north and has space to the east. Both branches now occupy the board.');
    return frames;
}

function neighbours(i, width, size) {
    const result = [];
    if (i % width) result.push(i - 1);
    if (i % width < width - 1) result.push(i + 1);
    if (i >= width) result.push(i - width);
    if (i + width < size) result.push(i + width);
    return result;
}

// A miniature Islands run. Repeatable draws make the in-place changes visible.
function terrain(seed) {
    const chance = {water:.39, sand:.36, grass:.35, mud:.35};
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    const pick = items => items[Math.floor(random() * items.length)];
    const grid = Array.from({length:45}, () => random() < .48 ? 'water' : pick(['grass','mud','sand']));
    const frames = [];
    const wet = () => grid.filter(kind => kind === 'water').length;
    let best, winner, error = Infinity;
    function show(stage, title, text, old = grid) {
        const cells = grid.map((kind, i) => ({kind, label: kind === old[i] ? '' : '•'}));
        frames.push({stage, cells, text, info: title + '  ·  ' + wet() + '/45 water  ·  target 69%'});
    }
    show(0, 'Seed', 'Blue is water, green is grass, gold is sand and brown is mud. This example uses five rounds. Dots will mark squares that changed.');
    for (let round = 1; round <= 5; round++) {
        const title = 'Round ' + round;
        const old = [...grid];
        for (let x = 0; x < 9; x++) {
            for (let y = 0; y < 5; y++) {
                const kind = grid[y * 9 + x];
                if (random() >= chance[kind]) continue;
                const nx = x + pick([-1,0,1]);
                const ny = y + pick([-1,0,1]);
                if (nx >= 0 && nx < 9 && ny >= 0 && ny < 5) grid[ny * 9 + nx] = kind;
            }
        }
        show(1, title, 'Scan down each column from left to right. A new patch can spread again if its turn is still to come.', old);
        const grown = [...grid];
        for (let x = 0; x < 9; x++) {
            for (let i = x; i < grid.length; i += 9) {
                const sides = neighbours(i, 9, grid.length);
                if (!sides.some(j => grid[j] === grid[i])) grid[i] = grid[pick(sides)];
            }
        }
        show(2, title, 'Each isolated square copies a random side neighbour. Diagonals don’t count. Dots show the net effect of this pass.', grown);
        const gap = Math.abs(wet() / grid.length - .69);
        if (gap < error) {
            best = [...grid];
            winner = round;
            error = gap;
        }
        show(3, title, 'Water covers ' + Math.round(wet() * 100 / grid.length) + '%. ' +
             (winner === round ? 'Save this map as the closest so far.' : 'Keep round ' + winner + ' in memory. A tie also favours the earlier map.'));
    }
    const flip = best.filter(kind => kind === 'water').length <= grid.length / 2;
    best.forEach((kind, i) => grid[i] = flip ? (kind === 'water' ? 'grass' : 'water') : kind);
    show(4, 'Round ' + winner, 'Restore round ' + winner + '. ' + (flip ?
        'Land still dominates. Islands turns all land into water and old water into grass.' :
        'Water already dominates. The coastline stays as it was.') + ' Next the ship needs a connected sea.');
    return frames;
}

function tunnels(dug) {
    const map = ['.......', '.#####.', 'M..#..P', '.#####.', '.......'].join('').split('');
    if (dug) map[17] = '.';
    const frames = [];
    const queue = [14];
    const parent = new Map([[14, null]]);
    const distance = new Map([[14, 0]]);
    const route = [];
    function show(stage, text) {
        const cells = map.map((symbol, i) => {
            let kind = symbol === '#' ? 'rock' : '';
            if (parent.has(i)) kind = 'visited';
            if (queue.includes(i)) kind = 'queued';
            if (route.includes(i)) kind = 'route';
            return {kind, label: symbol === '.' ? distance.get(i) : symbol === '#' ? '' : symbol};
        });
        frames.push({stage, cells, text, info: 'Queued ' + queue.length + '  ·  discovered ' + parent.size +
            (route.length ? '  ·  moves ' + (route.length - 1) : '')});
    }
    show(0, 'M is the monster. P is the player. The striped blocks are solid. The queue starts with just M.');
    while (queue.length) {
        const depth = distance.get(queue[0]);
        const layer = queue.length;
        for (let i = 0; i < layer; i++) {
            const here = queue.shift();
            if (here === 20) {
                for (let j = here; j !== null; j = parent.get(j)) route.unshift(j);
                show(2, 'P comes off the queue. Follow the first parent of each square back to M, then reverse. The highlighted line is one shortest route.');
                show(3, 'The jam code adds P again after reversing. That gives ' + route.length + ' entries for ' + (route.length - 1) + ' moves. Toggle the middle block to compare routes.');
                return frames;
            }
            for (const next of neighbours(here, 7, map.length)) {
                if (map[next] === '#' || parent.has(next)) continue;
                queue.push(next);
                parent.set(next, here);
                distance.set(next, depth + 1);
            }
        }
        show(1, 'Processed distance ' + depth + '. Mint squares are waiting in the queue. Each number is the distance from M. The first visit fixes the parent.');
    }
    show(2, 'The queue is empty. There is no route to P.');
    return frames;
}

const examples = {
    pipes: {width:5, title:'A dead end in eight steps', stages:['Start at junction','Can a tile fit? → Place','No fit → Retreat','Free exit → Branch'], run:pipes},
    terrain: {width:9, title:'Five rounds on a tiny island map', stages:['Seed','Spread','Cull','Score ↺','Restore'], run:terrain},
    tunnels: {width:7, title:'A shortcut through Mars', stages:['Queue M','Visit next layer ↺','Trace parents','Return path'], run:tunnels}
};

function mount(figure) {
    const name = figure.dataset.flow;
    const example = examples[name];
    let dug = false;
    let seed = 42;
    let frames = example.run(name === 'terrain' ? seed : dug);
    let index = 0;
    figure.innerHTML = `
        <figcaption></figcaption>
        <div class="flow-body"><div class="stages"></div><div class="board" aria-hidden="true"></div></div>
        <div class="readout" aria-live="polite"><strong></strong><p></p></div>
        <div class="steps">
          <button class="prev">← Back</button><span></span><button class="next">Next →</button>
          <button class="change"></button>
        </div>`;
    const find = selector => figure.querySelector(selector);
    find('figcaption').textContent = example.title;
    const board = find('.board');
    board.style.gridTemplateColumns = 'repeat(' + example.width + ',1fr)';
    const stages = example.stages.map((label, stage) => {
        const button = document.createElement('button');
        button.textContent = label;
        button.onclick = () => {
            let next = frames.findIndex((frame, i) => i > index && frame.stage === stage);
            if (next < 0) next = frames.findIndex(frame => frame.stage === stage);
            draw(next);
        };
        find('.stages').append(button);
        return button;
    });
    function draw(i) {
        index = i;
        const frame = frames[index];
        stages.forEach((button, step) => button.setAttribute('aria-current', step === frame.stage ? 'step' : 'false'));
        board.replaceChildren();
        for (const cell of frame.cells) {
            const square = document.createElement('span');
            square.className = cell.kind;
            if (cell.style) square.style.cssText = cell.style;
            square.textContent = cell.label ?? '';
            board.append(square);
        }
        find('strong').textContent = frame.info;
        find('p').textContent = frame.text;
        find('.steps span').textContent = (index + 1) + ' / ' + frames.length;
        find('.prev').disabled = index === 0;
        find('.next').textContent = index === frames.length - 1 ? 'Replay' : 'Next →';
        find('.change').textContent = name === 'terrain' ? 'New seed' : dug ? 'Fill block' : 'Dig block';
    }
    find('.prev').onclick = () => draw(index - 1);
    find('.next').onclick = () => draw((index + 1) % frames.length);
    find('.change').hidden = name === 'pipes';
    find('.change').onclick = () => {
        if (name === 'tunnels') dug = !dug;
        frames = example.run(name === 'terrain' ? ++seed : dug);
        draw(0);
    };
    draw(0);
}

document.querySelectorAll('figure[data-flow]').forEach(mount);
