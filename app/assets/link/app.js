/* Portrait of Ruin Dual: the slide-out panel, dressed in the game's own pause-menu art (art.js).
 * MASTERY: each owned sub-weapon's SP against what mastering it takes, and the best SP to farm here.
 * QUESTS: Wind's 37 quests, their status from the game, what each needs and where to get it.
 * DROPS: a card per enemy placed where you are (everything the game's enemy page shows, its bestiary
 * picture), with both drops at the real chance at your LCK; the cards turn over on a new area. A card tapped opens
 * its page (0.50), where a drop's TRACK button counts your kills for it (PLANNER, 0.47; on the page itself since
 * 0.52, with RESET and STOP), shown over the game while it's tracked.
 * One canvas, drawn at a whole number of screen pixels per page pixel, in the game's 8 px font. */
(function () {
  'use strict';
  var VERSION = '0.52';
  var N = window.Native, POR = window.POR, ART = window.ART;
  var cv = document.getElementById('c'), cx = cv.getContext('2d');
  var W = 360, H = 270, S = 1;

  // TAB SIZE (0.26, SETTINGS; the user: the tabs were "too hard to click", as Shantae's LINK BUTTONS): the tab plates'
  // height in page pixels for NORMAL, LARGE and LARGER (16 until 0.25). The label stays in the 8 px font, centred.
  // Native.tabSize() answers 0-2; a page without it (the Link, a test) has NORMAL.
  var TAB_H = [20, 26, 32], TH = TAB_H[0];
  function readTabSize() {
    var k = 0;
    try { k = N && N.tabSize ? +N.tabSize() || 0 : 0; } catch (e) { k = 0; }
    TH = TAB_H[Math.max(0, Math.min(TAB_H.length - 1, k))];
  }

  // colours: the menus' own (art.js, from the ROM's palettes) once read; these until then
  var C = {
    white: [248, 248, 248], silver: [176, 176, 184], dim: [120, 120, 136], faint: [72, 72, 88],
    gold: [232, 200, 104], red: [224, 96, 88], green: [120, 208, 136], blue: [104, 176, 255],
    fill: [28, 22, 44], dark: [12, 8, 20]
  };

  // Guide hints for Wind's quests (research/por-research-notes.md, from the Castlevania Wiki, Nyst's and
  // Crypt's guides). Item and enemy names are matched to the ROM's own names, so drop sources and areas
  // shown with them come from the game's data.
  var QUEST_HINTS = [
    { items: ['Potion', 'Castle Map 1'], hint: 'Buy Castle Map 1 from Vincent in the next room.' },
    { items: ['Ground Meat'], hint: 'City of Haze butcher room: punch the hanging meat bare-handed.' },
    { kill: ['Great Ghost'], hint: 'Sandy Grave: keep killing the respawning Ghosts until the Great Ghost comes.' },
    { kill: ['Hill Guard'], count: 10, hint: 'Defeat 10 Hill Guards in the Great Stairway.' },
    { hint: 'Button input as Jonathan: → ↓ ← → + Y.' },
    { hint: 'Spinning Art three times in a row in Wind\'s room.' },
    { kill: ['Dodo'], hint: 'Forgotten City, near Poison Worm. It appears at random and runs.' },
    { hint: 'Talk to Wind while cursed (a Lilith kiss below the Nation of Fools warp).' },
    { items: ['Statue\'s Tear'], hint: 'Nation of Fools: examine the statue at the lower left after accepting.' },
    { hint: 'Button input as Jonathan: ↑ ← ↓ → + Y.' },
    { items: ['Nun\'s Habit', 'Nun\'s Robes', 'Nun\'s Shoes'], hint: 'Charlotte wears all three. Shoes: City of Haze. Robes: hidden room near the Nation of Fools entrance. Habit: near the Sandy Grave entrance.' },
    { hint: 'Talk to Wind with gold ending in 777.' },
    { hint: 'Talk to Wind with MP at zero.' },
    { items: ['Thick Glasses'], hint: 'City of Haze, upper left of the first big hall after Dullahan.' },
    { master: ['Javelin'], hint: 'Master the Javelin.' },
    { hint: 'INT 100 or more (Charlotte, INT gear, a full INT Boost).' },
    { hint: 'Explore 888% of the map, all areas together.' },
    { kill: ['Ghoul King'], hint: '13th Street: kill respawning Ghouls until the Ghoul King comes.' },
    { hint: 'Talk to Wind with no gold at all.' },
    { kills: 1500, hint: '1,500 kills in all.' },
    { hint: 'MND 100 or more (Charlotte, Charm Necklaces, MIND Boost).' },
    { kills: 3000, hint: '3,000 kills in all.' },
    { items: ['Spade', 'Diamond', 'Heart', 'Club', 'Joker'], hint: 'Five cards, all enemy drops.' },
    { hint: 'Talk to Wind when the DS clock\'s hour is 12.' },
    { items: ['Moldy Bread', 'Amanita', 'Long Sword'], keep: ['Moldy Bread', 'Long Sword'], hint: 'Don\'t sell the Long Sword or Moldy Bread: there\'s no other.' },
    { items: ['Beehive'], hint: 'A Bee Hive drop in the Forest of Doom.' },
    { items: ['New York Steak'], hint: 'Also one behind a breakable ledge before The Creature.' },
    { hint: 'Dark Academy piano room, right of the second warp: wait inside for the ghost to play.' },
    { hint: 'Five different cakes (City of Haze, 13th Street, the hidden bakery).' },
    { hint: 'Press ↑ at the big cross in the 13th Street church.' },
    { hint: 'CON 100 or more: Stonewall held while talking to Wind.' },
    { items: ['Tome of Arms p1', 'Tome of Arms p2'], hint: 'Both are in the Nest of Evil.' },
    { kinds: 100, hint: 'Kill 100 different kinds of enemy.' },
    { master: ['Cross', 'Holy Water', 'Bible'], hint: 'Master Cross, Holy Water and Bible. Minotaurs in Dark Academy with a Master Ring.' },
    { hint: 'Own every Jonathan sub-weapon.' },
    { hint: 'Own every Charlotte spell.' },
    { kill: ['Gergoth'], hint: 'Nest of Evil: Charlotte\'s last hit on Gergoth with the Blank Book.' }
  ];

  // BOSS (0.38): a way to win each fight, in this app's own words (not a guide's). Keyed by the boss's enemy id
  // (POR.enemies, 0x81-0x9A); fights of several bosses have their own (bossTip). Weaknesses and resistances aren't
  // here: each boss's card shows the ROM's own. 0.42: each tip says only what was seen in the real fight in the
  // desktop driver (tests/boss/watch.py; tests/boss/README.md "The tips"); 0x98 Whip's Memory was never filmed.
  var BOSS_TIPS = {
    0x81: 'A pink glow over his face means a beam across the room that reaches you standing: get clear. Hits count only at his face. His free arm rises off the screen and slams down.',
    0x82: 'Its legs hurt to touch. Orbs gathering at its mouth mean a laser that sweeps down to its feet and back out. It leaps across the room at you, and near the end breathes purple gas over the floor.',
    0x83: 'Raised claws mean he stops time: the screen greys, you can\'t move, and the knives he leaves hanging drop when the colour returns. He also leaps to the top and dives at you on a slant, and throws three knives in a fan.',
    0x84: 'His fireballs land and run along the floor as walls of flame: jump them. When he rises off the screen he falls on you as a pillar of fire, flames running both ways. His claws reach the floor.',
    0x85: 'An orange ring flashing round him means a locust swarm: it loops the room or crosses it in lines. Later he raises his arms and they rain down. Up close he jabs with his rod and lunges low.',
    0x86: 'It fights as the hero you aren\'t playing. Watch its long whip, and its cross, which hits on the way out and again on the way back.',
    0x8A: 'Hit the body: the head floats out of reach. Watch the lance thrust along the floor and the fan of blades after his leap. When the head sets back on the neck, slashes and orbs spray out: keep moving.',
    0x8B: 'It plods after you and leaps over you, and touching it hurts. When it gallops off one end of the room it charges back in from that same end: be ready there.',
    0x8C: 'Hitting the cauldron raises the slime as a tall column with a face that throws red globs across the room, then sinks back. Small slimes crawl the floor too.',
    0x8D: 'Her red hearts charm Jonathan for a long time: he follows her and attacks Charlotte, and you play Charlotte. Keep him clear of them. Her leap leaves a green mist that hurts, and she thrusts her staff from a short way off.',
    0x8E: 'Attacking the mass makes parts fall off it, but you need to get to the center before you can start damaging it. The bodies that drop off walk the floor in crowds: keep clear. Once it bursts, the core hangs high in the middle: reach up at it, and watch for its chains of fireballs.',
    0x8F: 'Aim at the frog on its back: hits on the body are guarded. It swims from corner to corner. When the water drains and its back swells, its water jet attack runs along the floor and climbs the far wall: keep out of the far corner.',
    0x90: 'He swoops in with his scythe low along the floor, or rises over you and drives it straight down, while small sickles fly round the room. Later he hangs in a turning square of chains as his scythe flies at you alone: jump to hit him then.',
    0x91: 'She dashes about and hangs in the air, but lands to sweep blades along the floor: hit her then. From the air she sends a wave across at head height, and late on she leaves moons hanging that fly at you a moment later.',
    0x93: 'His red balls bounce across the room and leave lines of blood that stay: keep out of them. Small canvases mean his paintings are about to send creatures out, and the blue heads turn you to stone. His flying frame hurts to touch.',
    0x94: 'Stay out of his grab: it ends in a blast that throws you across the room. A raised bent arm means a burst of shots; he also fires a rocket that skims low, jumps to land on you and throws lightning from his hand.',
    0x95: 'He dashes in with a claw slash and lunges head first to knock you down. When he stands and throws his head back, wolves drop from above and run along the floor: jump them or cut them down.',
    0x96: 'Coils rise from the floor across the room: wait in a gap between them. She stays high at one end. Late in the fight a wave crosses the upper room and a great snake head sweeps the floor.',
    0x97: 'Tiles float off the walls and round the room, and the red ones burst into flame: watch every side. His bandages lash forward and run along the ceiling and the floor. Near the end, stone blocks pin you to the wall and push out spikes.',
    0x98: 'Keep moving so he never corners you, and learn his reach before you close in.',
    0x9A: 'Wings wrapped round him mean a rush along the floor, knee first. A dark cloud gathering means red claws sweeping the whole room: his hardest hit. He drops fire from his spread wings and slams down from high leaps. Below half, walls close in from both sides and he can\'t be hurt until they go.',
    trio: 'Sypha\'s grey clouds turn you to stone; later she switches to streams of fire, then purple comets. Grant crawls on the ceiling with a dagger and drops down at you. Trevor\'s chain whip reaches far, and he throws crosses, a big spinning one too.',
    sisters: 'Beating them without freeing them leads to the bad ending: free them with Charlotte\'s Sanctuary. A taunt can help get them close enough for Sanctuary. Stella swoops from above, Loretta fires ice across the room, and a circle on the ceiling follows you and drops ice.',
    dracula: 'Death dives straight down through you every few seconds: it\'s the biggest hit. Dracula vanishes in light and reappears, throws small fireballs across the room and big dark ones along the floor, and turns into bats that sweep low. Bringing either one down ends this part.'
  };
  var SANCTUARY = 41;   // Charlotte's spell (skill 0x29; spells start at 0x27, Toad Morph)

  var TABS = [['mastery', 'MASTERY'], ['quests', 'QUESTS'], ['drops', 'DROPS'], ['talk', 'TALK']];
  var state = {
    tab: localStorage.getItem('pd.tab') || 'mastery',
    scroll: { mastery: 0, quests: 0, drops: 0, detail: 0, shop: 0, talk: 0, boss: 0, enemy: 0 }, shopView: false,
    quest: 0, dropSel: -1, lastKill: -1, ram: null, loaded: false, art: false, error: '',
    enemyView: -1   // 0.50: the enemy whose page DROPS shows (a card tapped), -1 the cards
  };
  function numPref(k, d) { var v = parseInt(localStorage.getItem(k), 10); return isNaN(v) ? d : v; }
  // PLANNER's target (0.47) and its count: the app counts on the game's frames (TargetWatch.java, Native.plan) and
  // keeps them; these are the page's copy, and the count itself on a page without the app's (the Link). Since 0.52
  // the app shows the target over the game whenever there is one (no PIN): the page's 'pd.pin' is no longer kept.
  var plan = { g: numPref('pd.target', -1), kills: numPref('pd.tkills', 0), held: numPref('pd.theld', 0),
               got: numPref('pd.tgot', -1) };
  function planSave() {
    localStorage.setItem('pd.target', plan.g); localStorage.setItem('pd.tkills', plan.kills);
    localStorage.setItem('pd.theld', plan.held); localStorage.setItem('pd.tgot', plan.got);
  }
  function planNative() { return !!(N && N.plan && N.planSet); }
  if (!TABS.some(function (t) { return t[0] === state.tab; })) state.tab = 'drops';
  var hits = [];

  // ---- RAM (every address here is USA's, RAM-MAP.md; POR.ramAddr moves it for a Europe ROM, 0.27)
  function hex(addr, len) {
    var s = N.ram(POR.ramAddr(addr), len);
    if (!s || s.length < len * 2) return null;
    var b = new Uint8Array(len);
    for (var i = 0; i < len; i++) b[i] = parseInt(s.substr(i * 2, 2), 16);
    return b;
  }
  function u16(b, o) { return b[o] | (b[o + 1] << 8); }
  function u32(b, o) { return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0; }

  // BOSS's reads come from the app (Native.boss), not from here: keep this function's hex() reads in step with
  // linkapp/ra.js BLOCKS
  function poll() {
    if (!N.playing || !N.playing()) { state.ram = null; killPrev = planPrev = null; return; }
    var r = {};
    var g = hex(0x020F6284, 1);
    if (!g) { state.ram = null; killPrev = planPrev = null; return; }
    r.mode = g[0];
    var pos = hex(0x02111768, 0x20);
    r.room = u32(pos, 0);
    r.area = pos[0x1D];
    r.owned = hex(0x02111A6C, 54);   // a 4-bit count per skill (0 = not owned), 8 to a word
    r.sp = hex(0x02111CB8, 0x60);
    // Wind's quests (37 bytes), then TALK's flags (0.18): a byte per talk 0x714-0x747 at 0x02111ED4, bit 0
    // unlocked, bit 1 heard
    var qt = hex(0x02111EAC, 0x5C);
    r.quests = qt ? qt.subarray(0, 37) : null;
    r.talk = qt ? qt.subarray(0x28, 0x28 + 52) : null;
    r.kills = hex(0x02111D76, 155 * 2);
    r.seen = hex(0x02111AAC, 0x24);
    r.equip = hex(0x0211217C, 14);
    r.equip2 = hex(0x021121E8, 14);   // the second player's (0.34, HELD DROPS IN GREEN)
    // story flags (0x02111BB0, 0x02111BB4, 0x02111BF0) and the held items: a 4-bit count per item, low nibble
    // first, one block per kind from 0x02111BF8 (0.18: `have`; 0.14-0.17 read them as one run by global id,
    // right for consumables only)
    var inv = hex(0x02111BB0, 0x108);
    r.items = inv ? inv.subarray(0x48) : null;
    r.story = inv ? [u32(inv, 0), u32(inv, 4), u32(inv, 0x40)] : [0, 0, 0];
    var bf = hex(0x021119DC, 8);   // boss flags, then the play time (THE END reads them too)
    r.bosses = bf ? u32(bf, 0) : 0;
    var tr = hex(0x02122BE6, 2);   // the talk this room or fight sets for TALK, 0 for none
    r.talkRoom = tr ? u16(tr, 0) : 0;
    var l1 = hex(0x02111FE0, 2), l2 = hex(0x02112030, 2);
    r.lckJ = l1 ? u16(l1, 0) : 0;
    r.lckC = l2 ? u16(l2, 0) : 0;
    var place = POR.rooms[r.room];
    r.sector = place && place.area === r.area ? place.sector : 0;
    state.ram = r;
    shopWatch(r);
    endWatch(r);
    planPoll(r);
    killWatch(r);
    bossWatch();
  }

  // ---- BOSS (0.38; the user: "When in a boss room, can we have the boss HP bar pop up and a tip on how to defeat
  // them"). The app reads the fight (BossWatch.java: the bosses in the room, their HP and full HP; its bars go over
  // the game) and hands it here as Native.boss(): [{id, n, hp, max}], n numbering bosses of one kind; [] with no
  // fight, with SETTINGS > BOSS HELP not on HP BAR AND HINTS, and on pages without it (the Link, the Guide). 0.39, the
  // user: "Not a new tab, just it pops up when in a boss room, taking over the link panel. Has the HP bars and a tap
  // for hint": while a fight is on, the boss page is the whole panel (no tabs: a BOSS FIGHT plate where they stand),
  // its HP cards, and the way to win only once HINT is tapped (hidden again for each new boss). A fight starting
  // opens the panel where it doesn't cover the game (Native.bossOpens: not WIDE SINGLE SCREEN's drawer, where the app
  // says so over the game instead); with no boss for BOSS_GONE polls the fight is over: the tabs come back, as they
  // were, and the panel shuts again if it opened itself. Shut by hand, it stays shut until a boss not yet seen in
  // this fight comes (True Dracula).
  var BOSS_GONE = 12;   // polls, 3 s: Dracula's last form comes after a scene
  var boss = { list: [], last: [], ids: {}, on: false, hint: false, auto: false, gone: 0 };
  function bossRead() {
    var a = [];
    try { a = JSON.parse((N.boss && N.boss()) || '[]'); } catch (e) { a = []; }
    return Array.isArray(a) ? a.filter(function (b) { return b && POR.enemies[b.id]; }) : [];
  }
  function bossOpens() { try { return !!(N.bossOpens && N.bossOpens()); } catch (e) { return false; } }
  function panelShown() { try { return !!(N.panelOpen && N.panelOpen()); } catch (e) { return false; } }
  function bossWatch() {
    var list = bossRead();
    if (!list.length) {
      boss.list = [];
      if (boss.on && ++boss.gone >= BOSS_GONE) {
        boss.on = false; boss.hint = false; boss.ids = {};
        if (boss.auto && N.panel && !end.open) N.panel(false);
        boss.auto = false;
      }
      return;
    }
    var fresh = list.some(function (b) { return !boss.ids[b.id]; });
    list.forEach(function (b) { boss.ids[b.id] = 1; });
    boss.list = list; boss.last = list; boss.gone = 0; boss.on = true;
    if (fresh) {
      boss.hint = false; state.scroll.boss = 0;
      if (!end.open && N.panel && bossOpens() && !panelShown()) { boss.auto = true; N.panel(true); }
    }
  }
  function bossShown() {
    var r = state.ram;
    return boss.on && !(r && state.shopView && r.mode === SHOP);
  }
  // Stella is fought twice: alone in the Tower of Death (room 0:8:15), later with Loretta in the Master's Keep
  // (0:11:1). 0.50, the user: "There's a story falg of talking to Wind and finding out his real name that happens
  // after wards, or the flag of using the cog on the machine to open the door. Set it so her solo fight tip is shown
  // if one of those flags isnt set yet". Both are story flags at 0x02111BB0 (RAM-MAP.md): bit 30, set by Wind's scene
  // as he tells his real name (overlay 79, text 0x6CD; the game's TALK goes by it too, for the locket talk 0x725), and
  // bit 10, event 10, set as the cog goes into its machine (object 0x9E in 0:8:1, text 0x743, the Cog taken). Without
  // the game's flags (no RAM read), or in the Boss Rush (area 10, its own mode), her full HP decides as in 0.38-0.49:
  // 1875 alone in the Tower of Death, 2500 with her sister.
  var WIND_NAMED = 0x40000000, COG_IN = 0x400, BOSS_RUSH = 10;
  function stellaSolo(r, has, max) {
    if (r && r.items && r.area !== BOSS_RUSH) return !(r.story[0] & WIND_NAMED) || !(r.story[0] & COG_IN);
    return !has[0x92] && !(max[0x91] > 1875);
  }
  /** The way to win this fight: the tip's text, and a line of how things stand (or ''), with its colour. */
  function bossTip(list, r) {
    var has = {}, max = {};
    list.forEach(function (b) { has[b.id] = (has[b.id] || 0) + 1; max[b.id] = Math.max(max[b.id] || 0, b.max); });
    var out = { tip: '', note: '', col: C.white };
    if (has[0x87] || has[0x88] || has[0x89]) out.tip = BOSS_TIPS.trio;
    else if ((has[0x91] || has[0x92]) && stellaSolo(r, has, max)) out.tip = BOSS_TIPS[0x91];   // her first fight
    else if (has[0x91] || has[0x92]) {
      out.tip = BOSS_TIPS.sisters;
      var s = POR.findItem('Sanctuary'), sk = s >= SKILL0 ? s - SKILL0 : SANCTUARY;
      out.note = owned(r, sk) ? 'You have Sanctuary.' : 'You don\'t have Sanctuary yet.';
      out.col = owned(r, sk) ? C.green : C.red;
    }
    else if (has[0x99] || (has[0x90] && max[0x90] > 3333)) out.tip = BOSS_TIPS.dracula;   // Death alone in his tower: 3333
    else {
      var first = list[0] ? list[0].id : -1;
      out.tip = BOSS_TIPS[first] || '';
      if (has[0x94] > 1) out.note = 'Two of them: each has its own bar.';
    }
    return out;
  }

  // ---- HIGHLIGHT LAST KILL (0.34, SETTINGS, on by default; the user: "auto highlight the last enemy killed in DROPS
  // tab. The player can still selection others and scroll but this would make grinding easier as you can see the
  // drop rates"). The game counts each enemy's kills (0x02111D76, 155 u16, the bestiary's). From one poll to the next
  // (250 ms), a count or a few going up a little is a kill; any count going down, or many at once, is a state loaded,
  // a rewind or a new game, and picks nothing (so does the first poll after the menu: the counts start again). A kill
  // picks that enemy's DROPS card as a tap would (the gold edge, its line in the text box, LAST KILL before it) and
  // scrolls it into view the next time DROPS is drawn; taps and scrolls after that are the player's. An enemy the
  // place's list doesn't have (one another enemy calls up, as the Great Ghost) gets a card at the end while you stay
  // there. Bosses aren't picked. Native.followKills() answers the setting; a page without it (the Link, a test) has
  // it off.
  var killPrev = null, dropJump = -1;
  function followKills() { try { return !!(N.followKills && N.followKills()); } catch (e) { return false; } }
  function killWatch(r) {
    var k = r.kills, prev = killPrev;
    killPrev = k;
    if (!k || !prev) return;
    var rose = [], total = 0;
    for (var e = 0; e < 155; e++) {
      var d = u16(k, e * 2) - u16(prev, e * 2);
      if (d < 0) return;
      if (d > 0) { rose.push(e); total += d; }
    }
    if (!rose.length || rose.length > 3 || total > 8) return;
    rose = rose.filter(function (id) { return POR.enemies[id] && !POR.enemies[id].boss; });
    if (!rose.length) return;
    var here = areaEnemies().map(function (en) { return en.id; });
    var id = rose.filter(function (x) { return here.indexOf(x) >= 0; })[0];
    if (id === undefined) id = rose[0];
    state.lastKill = id; state.lastKillAt = r.area + ':' + r.sector;
    if (followKills()) { state.dropSel = id; dropJump = id; }
  }
  function owned(r, s) { return r && r.owned ? ((r.owned[s >> 1] >> ((s & 1) * 4)) & 15) !== 0 : false; }
  // each kind's block of held counts (the game's own count read, ov0 0x021E45A4): [first global id, count,
  // offset from 0x02111BF8]: consumables, weapons 0x02111C2C, body 0x02111C54, head 0x02111C74, legs
  // 0x02111C88, accessories 0x02111C98
  var HELD = [[0, 96, 0x00], [96, 73, 0x34], [169, 58, 0x5C], [227, 38, 0x7C], [265, 29, 0x90], [294, 42, 0xA0]];
  /** How many of item g (global id, DSVEdit's order) are held. */
  function have(r, g) {
    if (!r || !r.items) return 0;
    for (var k = 0; k < HELD.length; k++) {
      var i = g - HELD[k][0];
      if (i >= 0 && i < HELD[k][1]) return (r.items[HELD[k][2] + (i >> 1)] >> ((i & 1) * 4)) & 15;
    }
    return 0;
  }
  // HELD DROPS IN GREEN (0.34, SETTINGS, on by default; the user: "On DROPS tab, can we also highlight if the player has
  // that drop in their inventory, like change the text color to green or something. Also be a toggable option"):
  // held in the bag (have) or worn by either player. Each player's equipment (0x0211217C, 0x021121E8): u16 weapon,
  // sub-weapon, body, head, legs, accessory 1, 2, each its index in its own kind, 0 none ("---", the first of each
  // kind in POR.items: Master Ring is 294 + 0x0E); the sub-weapon is a skill, not an item. Native.markHeld()
  // answers the setting; a page without it (the Link, a test) has it off.
  // 0.35 (the user: "Fix the gap"): a drop that is a skill (global id 0x150 + its index: Jonathan's sub-weapons such
  // as the Axe Armor's Axe, Charlotte's spells such as the Skeleton's Summon Skeleton) is held once it's owned, by the
  // owned-skills counts (0x02111A6C, every skill of both players, not only MASTERY's sub-weapons). 0.34 checked only
  // the bag and the gear, so every skill drop stayed white.
  var WORN = [[0, 96], [2, 169], [3, 227], [4, 265], [5, 294], [6, 294]];   // [slot, the kind's first global id]
  var SKILL0 = 0x150;   // the first skill's global id: the item kinds above end at 294 + 42 = 336
  function holds(r, g) {
    if (!r || g < 0) return false;
    if (g >= SKILL0) return owned(r, g - SKILL0);
    if (have(r, g) > 0) return true;
    return [r.equip, r.equip2].some(function (eq) {
      return !!eq && WORN.some(function (w) { var v = u16(eq, w[0] * 2); return v > 0 && w[1] + v === g; });
    });
  }
  function markHeld() { try { return !!(N.markHeld && N.markHeld()); } catch (e) { return false; } }

  // ---- quest item warnings (0.14, the user's pick from the research's complaints: quest items can be
  // sold or used up and some have no other source). Every item an unfinished quest needs, held or not;
  // `keep` items are the ones the guides say exist once (research/por-research-notes.md section 4).
  var SHOP = 8;   // game state while a shop is open (0x020F6284)
  function questNeeds(r) {
    var out = [];
    if (!r || !r.quests) return out;
    QUEST_HINTS.forEach(function (hi, q) {
      if (!hi.items || (r.quests[q] & 8)) return;
      hi.items.forEach(function (nm) {
        var g = POR.findItem(nm);
        if (g < 0) return;
        out.push({ g: g, name: POR.itemName(g), quest: POR.quests[q] ? POR.quests[q].name : '', q: q,
                   have: have(r, g), keep: (hi.keep || []).indexOf(nm) >= 0 });
      });
    });
    return out;
  }
  /** In a shop, the held items unfinished quests need: the warning for the text box, or ''. */
  function shopWarning(r) {
    if (!r || r.mode !== SHOP) return '';
    var held = questNeeds(r).filter(function (n) { return n.have > 0; });
    if (!held.length) return '';
    var keep = held.filter(function (n) { return n.keep; }), other = held.filter(function (n) { return !n.keep; });
    function names(list) {
      var seen = {}, o = [];
      list.forEach(function (n) { if (!seen[n.name]) { seen[n.name] = 1; o.push(n.name); } });
      return o.join(', ');
    }
    var s = 'IN THE SHOP: ';
    if (keep.length) s += 'DON\'T SELL ' + names(keep) + ': the only ' + (keep.length > 1 ? 'ones' : 'one') + ' in the game. ';
    if (other.length) s += (keep.length ? 'Also k' : 'K') + 'eep ' + names(other) + ' for Wind\'s quests.';
    return s.trim();
  }
  // In a shop (the user's ask, 0.14) the panel opens itself on the shop view: every item you hold, marked
  // keep / quest / free to sell, with the warning in the text box; leaving the shop shuts it again (if it
  // opened itself) and gives back the tab you had. A tab tapped in the shop leaves the shop view.
  var shopAuto = false, wasShop = false;
  function shopWatch(r) {
    var inShop = !!(r && r.mode === SHOP);
    if (inShop && !wasShop) {
      state.shopView = true; state.scroll.shop = 0;
      if (N.panel) { shopAuto = true; N.panel(true); }
    }
    if (!inShop && wasShop) {
      state.shopView = false;
      if (shopAuto && N.panel) N.panel(false);
      shopAuto = false;
    }
    wasShop = inShop;
  }
  /** Every item held: { g, name, n, need } with need the quest need (keep first) or null; keep, quest, rest. */
  function heldItems(r) {
    var need = {}, out = [];
    questNeeds(r).forEach(function (q) { if (!need[q.g] || q.keep) need[q.g] = q; });
    for (var g = 0; g < 336; g++) {
      var n = have(r, g), nm = POR.itemName(g);
      if (n && nm && !/^-+$/.test(nm)) out.push({ g: g, name: nm, n: n, need: need[g] || null });   // "---": the table's unused entries
    }
    function rank(e) { return e.need ? (e.need.keep ? 0 : 1) : 2; }
    out.sort(function (a, b) { return rank(a) - rank(b) || a.g - b.g; });
    return out;
  }
  function drawShop(b) {
    var r = state.ram, list = heldItems(r);
    var nKeep = list.filter(function (e) { return e.need && e.need.keep; }).length;
    var nQuest = list.filter(function (e) { return e.need && !e.need.keep; }).length;
    txt('YOUR ITEMS: ' + list.length + ' kinds', b.x, b.y, C.white);
    var lx = b.x + b.w;   // the key, right-aligned: KEEP red, QUEST gold
    lx -= tw('QUEST'); txt('QUEST', lx, b.y, C.gold); lx -= tw('KEEP') + 8; txt('KEEP', lx, b.y, C.red);
    var cols = b.w >= 300 ? 2 : 1, gap = 10, cw = Math.floor((b.w - gap * (cols - 1)) / cols), rowH = 10;
    var y0 = b.y + 14, view = b.h - 14, rows = Math.ceil(list.length / cols);
    var maxScroll = Math.max(0, rows * rowH - view);
    state.scroll.shop = Math.max(0, Math.min(maxScroll, state.scroll.shop || 0));
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, b.w + 4, view); cx.clip();
    list.forEach(function (e, i) {
      var col = Math.floor(i / rows), row = i % rows;           // down the first column, then the next
      var x = b.x + col * (cw + gap), y = y0 + row * rowH - state.scroll.shop;
      if (y < y0 - rowH || y > y0 + view) return;
      var c = e.need ? (e.need.keep ? C.red : C.gold) : C.white, cnt = 'x' + e.n;
      txt(clip(e.name, cw - tw(cnt) - 6), x, y, c);
      txt(cnt, x + cw, y, e.need ? c : C.silver, 'right');
    });
    cx.restore();
    scrollHit('shop', b.x - 2, y0, b.w + 4, view, maxScroll);
    help = nKeep || nQuest ? '' : 'Nothing you hold is needed for Wind\'s quests: all safe to sell.';
  }

  // ---- THE END (0.16, the Dual Playbook's end report): through the ending and its credits the panel opens
  // itself and becomes the run's report, the game's own numbers, with a field to sign with a finger and the
  // date and time beside it. SAVE keeps a signed card (localStorage pd.hall, newest first); CLOSE holds it
  // shut until this ending is over; a new ending opens a new one. After an ending a THE END tab brings the
  // card back with the file's numbers as they stand, and its CARDS button shows the signed ones, read-only.
  // RAM: RAM-MAP.md (play time, boss flags, mode, difficulty, level, EXP, gold, explored map tiles).
  var MAPS = [["Dracula's Castle", 0x02111794], ['City of Haze', 0x021118AC], ['13th Street', 0x021118D6],
              ['Sandy Grave', 0x021118F8], ['Forgotten City', 0x02111922], ['Nation of Fools', 0x02111812],
              ['Burnt Paradise', 0x02111844], ['Forest of Doom', 0x0211186C], ['Dark Academy', 0x02111890],
              ['Nest of Evil', 0x0211194E]];
  var MAP_SHORT = ['Castle', 'Haze', '13th St.', 'Sandy', 'Forgotten', 'Fools', 'Paradise', 'Forest', 'Academy', 'Nest'];
  var MAP_BASE = 0x02111794, MAP_LEN = 0x1DA;   // every area's explored-tile bits, 2 a tile
  var mapTiles = null;   // each map's tile count, the game's own table (arm9 0x020BF914 in USA, MapGetTotalNumTiles)
  // boss flags 0x021119DC bits 1-16: Dullahan to Death (DSVEdit's list). Not Dracula's (17): a finished file clears it
  // after the credits (every 1000% save holds 0x00F9FFFE); the card's heading says he's beaten
  var BOSS_BITS = 16;
  var PARTY = ['JONATHAN & CHARLOTTE', 'RICHTER & MARIA', 'STELLA & LORETTA', 'OLD AXE ARMOR'];
  // The endings, as seen in the desktop driver (tests/endcard). The good one (0.16, mkending.py): after True
  // Dracula the game plays the epilogue in area 12 (game state 2), then the credits in game state 0x0C (DSVEdit
  // calls it "Credits (bad end)"; the good ending's credits use it, area still 12). The bad one (0.22,
  // mkbadending.py): Stella and Loretta beaten without being freed, a scene in their room, then one in area 12
  // (state 2), then GAME OVER (state 6), with no credits. Its scene sets story bit 15 (0x02111BB0, event 15)
  // until GAME OVER puts the flags back; the good ending never sets it. So area 12 alone can't tell them apart.
  var EPILOGUE = 12, CREDITS = 0x0C, BAD_SCENE = 0x8000;
  /** Which ending this is: the bad ending's own story flag, else the good one. */
  function whichEnding(r) { return r.story && (r.story[0] & BAD_SCENE) ? 'bad' : 'good'; }
  /** The ending is playing: the epilogue in play, or the credits. */
  function endingNow(r) { return !!r && ((r.mode === 2 && r.area === EPILOGUE) || r.mode === CREDITS); }

  function readMapTiles() {
    try {
      var b = POR.arm9(POR.R.mapTiles, 20), t = [];
      for (var i = 0; i < 10; i++) t.push(b[i * 2] | (b[i * 2 + 1] << 8));
      mapTiles = t.every(function (n) { return n > 0 && n < 2000; }) ? t : null;
    } catch (e) { mapTiles = null; }
  }
  /** Each map's explored share as the game works it out (MapGetPercentExplored 0x02032DF0): tiles with either
   *  bit set, times 1000, over the map's tile count, rounded down; the total is the sum (1000.0% = 10000). */
  function mapShares(bits) {
    if (!bits || !mapTiles) return null;
    return MAPS.map(function (m, a) {
      var o = m[1] - MAP_BASE, n = 0;
      for (var i = 0; i < mapTiles[a]; i++) {
        var hw = bits[o + (i >> 3) * 2] | (bits[o + (i >> 3) * 2 + 1] << 8);
        if ((hw >> ((i & 7) * 2)) & 3) n++;
      }
      return Math.floor(n * 1000 / mapTiles[a]);
    });
  }
  function popcount(v) { var n = 0; while (v) { n += v & 1; v >>>= 1; } return n; }
  /** The run's numbers, read now. */
  function snapshot() {
    var r = state.ram, c = { at: Date.now(), v: VERSION, ending: '' };
    var t = hex(0x021119DC, 8), m = hex(0x02111F51, 5), p1 = hex(0x02112168, 1),
        ex = hex(0x021121C0, 8), bits = hex(MAP_BASE, MAP_LEN);
    if (r && endingNow(r)) c.ending = whichEnding(r);
    c.mode = m ? m[0] : 0; c.hard = m ? m[4] === 1 : false;
    c.time = t ? u32(t, 4) : 0;
    c.bosses = t ? popcount((u32(t, 0) >>> 1) & ((1 << BOSS_BITS) - 1)) : 0; c.bossesAll = BOSS_BITS;
    c.lv = p1 ? p1[0] : 0;   // the pair share one level (the pause screen's LV)
    c.exp = ex ? u32(ex, 0) : 0; c.gold = ex ? u32(ex, 4) : 0;
    c.maps = mapShares(bits);
    c.map = c.maps ? c.maps.reduce(function (a, b) { return a + b; }, 0) : -1;
    c.quests = 0; c.kinds = 0; c.kills = 0; c.mastered = 0;
    if (r) {
      for (var q = 0; q < 37; q++) if (r.quests[q] & 8) c.quests++;
      for (var e = 0; e < 155; e++) { var k = u16(r.kills, e * 2); c.kills += k; if (k) c.kinds++; }
      var all = POR.subweapons.filter(function (s) { return s.need > 0; });
      all.forEach(function (s) { if (u16(r.sp, s.index * 2) & 0x8000) c.mastered++; });
      c.masterAll = all.length;
    }
    c.kindsAll = POR.enemies ? Math.min(155, POR.enemies.length) : 155;
    try { c.dev = !!(N.devUsed && N.devUsed()); } catch (e2) { c.dev = false; }
    // the Link (RetroArch) answers a block it wasn't polling one round later: read again next poll
    c.partial = !(t && m && p1 && ex && bits && r);
    return c;
  }
  var end = { open: false, manual: false, auto: false, shut: false, inEnd: false, snap: null, sig: [], saved: false,
              view: 'card', hallAt: 0, msg: '', box: null, compact: false };
  function loadHall() { try { return JSON.parse(localStorage.getItem('pd.hall') || '[]'); } catch (e) { return []; } }
  function ended() { return localStorage.getItem('pd.ended') === '1' || loadHall().length > 0; }
  function openEnd(manual) {
    if (end.compact) setCompact(false);
    end.snap = snapshot(); end.sig = []; end.saved = false; end.open = true; end.manual = manual;
    end.view = 'card'; end.msg = '';
    if (N.panel) { end.auto = !manual; N.panel(true); }
  }
  // fromApp: the app shut the panel itself (onPanelShut), so it isn't asked to again
  function closeEnd(shut, fromApp) {
    end.open = false; end.view = 'card';
    if (shut && end.inEnd) end.shut = true;
    if (end.auto && N.panel && !fromApp) { end.compact = false; N.panel(false); }   // the app drops the box as it shuts
    else if (!fromApp) setCompact(false);
    end.compact = false;
    end.auto = false;
  }
  // 0.44, the Dual Playbook's "Single screen: the end card shrinks after it's signed" (from Wario Land 2 Dual 0.22):
  // in WIDE SINGLE SCREEN the panel is a drawer over the game, so a card left open through the credits hides them.
  // SAVE makes it a small 4:3 box at the screen's right edge (Native.panelCompact, MainActivity: 30% of the height)
  // with only the time, the date and the signature. A tap on the box brings the whole card back; shutting the panel
  // (the tab, LINK PANEL, BACK, the pause menu) shuts the card (onPanelShut). With a second display nothing changes.
  function setCompact(on) {
    if (end.compact === on) return;
    end.compact = on;
    if (N && N.panelCompact) N.panelCompact(on);
  }
  window.onPanelShut = function () { if (end.compact) { closeEnd(true, true); draw(); } };
  /** The saved card, small: the time as large as fits, the date under it, the signature below. */
  function drawEndSmall() {
    var c = end.snap || {}, d = new Date(c.at || Date.now());
    var dS = d.getFullYear() + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + ('0' + d.getDate()).slice(-2);
    var tS = ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
    cx.fillStyle = css(C.dark, 0.96); cx.fillRect(0, 0, W, H);
    cx.strokeStyle = css(C.gold); cx.lineWidth = 1; cx.strokeRect(1.5, 1.5, W - 3, H - 3);
    // whole multiples of the 8 px font: the time up to 4x, the date up to 2x, each held to the box's width, and both
    // small enough to leave the signature at least a third of the box
    var room = W - 12, ts = Math.max(1, Math.min(4, Math.floor(room / Math.max(1, tw(tS))))),
        ds = Math.max(1, Math.min(2, Math.floor(room / Math.max(1, tw(dS)))));
    while (ts > 1 && 6 + 8 * ts + 3 + 8 * ds + 4 > H * 0.62) ts--;
    if (6 + 8 * ts + 3 + 8 * ds + 4 > H * 0.62) ds = 1;
    function big(s, y, k, col) {
      cx.save(); cx.translate(Math.round((W - tw(s) * k) / 2), y); cx.scale(k, k); txt(s, 0, 0, col); cx.restore();
    }
    big(tS, 6, ts, C.white);
    big(dS, 6 + 8 * ts + 3, ds, C.silver);
    // the signature in what's left, the field's points as shares of the box below the date
    var sy = 6 + 8 * ts + 3 + 8 * ds + 4, sx = 6, sw = W - 12, sh = H - sy - 6;
    cx.save(); cx.beginPath(); cx.rect(sx, sy, sw, sh); cx.clip();
    cx.strokeStyle = css(C.white); cx.lineWidth = 2; cx.lineCap = 'round'; cx.lineJoin = 'round';
    end.sig.forEach(function (st) {
      cx.beginPath();
      st.forEach(function (p, i) { var px = sx + p[0] * sw, py = sy + p[1] * sh; if (i) cx.lineTo(px, py); else cx.moveTo(px, py); });
      if (st.length === 1) cx.lineTo(sx + st[0][0] * sw + 0.5, sy + st[0][1] * sh);
      cx.stroke();
    });
    cx.restore();
    end.box = { small: [0, 0, W, H], time: [Math.round((W - tw(tS) * ts) / 2), 6, tw(tS) * ts, 8 * ts], sig: null };
    // no buttons: the whole box is one tap, back to the full card
    hits.push({ x: 0, y: 0, w: W, h: H, name: 'small', act: function () { setCompact(false); } });
  }
  /** Each poll: open at an ending, hold a CLOSE until it's over, and after it let an unsigned or saved card go. */
  function endWatch(r) {
    if (!r) return;   // the menu is up: nothing is known, nothing changes
    var now = endingNow(r);
    if (now && !end.inEnd) {
      end.inEnd = true; end.shut = false;
      localStorage.setItem('pd.ended', '1');
      if (end.open && end.manual) closeEnd(false);   // a card opened from the tab gives way to this ending's
    }
    if (end.open && end.snap && end.snap.partial && !end.saved) {
      var c = snapshot();
      c.ending = end.snap.ending;   // the card stays what it opened as
      end.snap = c;
    }
    // 0.22: the bad ending's flag, seen after the card opened, turns this ending's card to the bad one; never back,
    // and never a saved card. The game sets it on the frame the area becomes 12 (tests/endcard/badorder.py), but a
    // poll reads the two apart, and the Link over RetroArch can answer them on different frames
    if (now && end.open && !end.manual && !end.saved && end.snap && end.snap.ending === 'good' &&
        whichEnding(r) === 'bad') end.snap.ending = 'bad';
    if (now && !end.open && !end.shut) openEnd(false);
    if (!now && end.inEnd) {
      end.inEnd = false; end.shut = false;
      if (end.open && !end.manual && end.view !== 'hall' && !(end.sig.length && !end.saved)) closeEnd(false);
    }
  }
  function endButtons(y, list) {
    var gap = 3, bw = Math.floor((W - 8 - gap * (list.length - 1)) / list.length);
    // one look for the row: the scroll ends on every plate, or (one label too long for them) on none
    var plain = state.art && list.some(function (b) { return Math.max(16, bw - 64) < ART.textW(b[0]) + 6; });
    list.forEach(function (b, i) {
      var x = 4 + i * (bw + gap);
      cx.globalAlpha = b[2] ? 0.45 : 1;
      if (state.art) ART.plate(cx, x, y, bw, b[0], plain);
      else { cx.strokeStyle = css(C.silver); cx.strokeRect(x + 0.5, y + 0.5, bw - 1, 15); txt(b[0], x + bw / 2, y + 4, C.white, 'center'); }
      cx.globalAlpha = 1;
      var hit = { x: x, y: y - 2, w: bw, h: Math.min(20, H - (y - 2)), name: b[3] || b[0], off: !!b[2] };
      if (!b[2]) hit.act = b[1];
      hits.push(hit);
    });
  }
  function fmtTime(f) {
    var s = Math.floor(f / 60), h = Math.floor(s / 3600), mi = Math.floor(s / 60) % 60;
    return h + ':' + ('0' + mi).slice(-2) + ':' + ('0' + s % 60).slice(-2);
  }
  function fmtN(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function pct(v) { return (v / 10).toFixed(2) + '%'; }   // as the pause screen's RATE: 987.00% (the game's own tenths)
  function drawEnd() {
    var hall = loadHall(), viewing = end.view === 'hall' && hall.length;
    if (end.view === 'hall' && !hall.length) end.view = 'card';
    if (viewing) end.hallAt = Math.max(0, Math.min(end.hallAt, hall.length - 1));
    var entry = viewing ? hall[end.hallAt] : null, c = viewing ? entry.c : end.snap || {};
    var strokes = viewing ? entry.s || [] : end.sig, compact = W < 300 || H < 280;
    // the header: the game's title plate, the ending, the party and mode, a DEV mark
    if (state.art) ART.plate(cx, 4, 2, W - 8, viewing ? 'SIGNED CARD ' + (end.hallAt + 1) + ' OF ' + hall.length : 'THE END');
    else txt('THE END', W / 2, 6, C.gold, 'center');
    var y = 21;
    // the main game's two endings (0.22: the bad one is Stella and Loretta beaten, not Brauner; 0.16-0.21 said
    // "BRAUNER DEFEATED" and never showed it); the other modes' ending says which mode
    var head = !c.ending ? 'THE RUN SO FAR'
             : c.mode ? (['', 'RICHTER MODE', 'SISTERS MODE', 'OLD AXE ARMOR MODE'][c.mode] || 'THIS MODE') + ' CLEARED'
             : c.ending === 'good' ? 'DRACULA DEFEATED' : 'THE BAD ENDING';
    txt(clip(head, W - 8), W / 2, y, C.gold, 'center'); y += 10;
    txt(clip((PARTY[c.mode] || PARTY[0]) + (c.hard ? '   HARD' : '   NORMAL'), W - 8), W / 2, y, C.silver, 'center'); y += 10;
    if (c.dev) { txt(clip('DEV GOD MODE / PHASE USED', W - 8), W / 2, y, C.red, 'center'); y += 10; }
    // the bottom band: the signature field, the date and time beside it, the buttons under both
    var btnH = 16, by = H - 2 - btnH;
    var sigH = H < 280 ? 56 : Math.max(60, Math.min(84, Math.floor(H * 0.25))), sy = by - 4 - sigH;   // a tall drawer gets the big field
    var d = new Date(c.at || Date.now());
    var dS = d.getFullYear() + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + ('0' + d.getDate()).slice(-2);
    var tS = ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
    var dateW = Math.max(tw(dS), tw(tS)) + 10, sw = W - 8 - dateW - 6, sx = 4;
    cx.fillStyle = css(C.dark, 0.92); cx.fillRect(sx, sy, sw, sigH);
    cx.strokeStyle = css(end.saved || viewing ? C.gold : C.silver); cx.lineWidth = 1; cx.strokeRect(sx + 0.5, sy + 0.5, sw - 1, sigH - 1);
    cx.save(); cx.beginPath(); cx.rect(sx + 1, sy + 1, sw - 2, sigH - 2); cx.clip();
    cx.strokeStyle = css(C.white); cx.lineWidth = 2; cx.lineCap = 'round'; cx.lineJoin = 'round';
    strokes.forEach(function (st) {
      cx.beginPath();
      st.forEach(function (p, i) { var px = sx + p[0] * sw, py = sy + p[1] * sigH; if (i) cx.lineTo(px, py); else cx.moveTo(px, py); });
      if (st.length === 1) cx.lineTo(sx + st[0][0] * sw + 0.5, sy + st[0][1] * sigH);
      cx.stroke();
    });
    cx.restore();
    if (!strokes.length) txt(viewing ? 'NOT SIGNED' : end.msg || 'SIGN HERE', sx + sw / 2, sy + sigH / 2 - 4, end.msg ? C.red : C.dim, 'center');
    var dx = sx + sw + 6 + dateW / 2, dy = sy + sigH / 2 - 9;
    txt(dS, dx, dy, C.white, 'center'); txt(tS, dx, dy + 10, C.silver, 'center');
    end.box = { sig: [sx, sy, sw, sigH], date: [sx + sw + 6, dy, dateW, 18] };
    if (!viewing) hits.push({ x: sx, y: sy, w: sw, h: sigH, sig: true });
    // the tiles (or the maps one by one) in the menus' frame between the header and the band
    var fy = y + 1, fh = Math.floor((sy - 3 - fy) / 8) * 8, fw = Math.floor((W - 4) / 8) * 8, fx = Math.floor((W - fw) / 2);
    if (state.art && fh >= 64) ART.frame(cx, fx, fy, fw, fh);
    else { cx.strokeStyle = css(C.faint); cx.strokeRect(fx + 0.5, fy + 0.5, fw - 1, fh - 1); }
    // inside the frame as the pages have it (its corner curls take the first 18 px)
    var framed = state.art && fh >= 64;
    var b = framed ? { x: fx + 18, y: fy + 16, w: fw - 36, h: fh - 32 } : { x: fx + 6, y: fy + 4, w: fw - 12, h: fh - 8 };
    if (end.view === 'areas') drawAreas(b, c); else drawTiles(b, c);
    // the buttons
    if (viewing) endButtons(by, [['<', function () { end.hallAt = Math.max(0, end.hallAt - 1); }, end.hallAt === 0, 'prev'],
                                 ['BACK', function () { end.view = 'card'; if (!end.snap) closeEnd(false); }, false, 'back'],
                                 ['>', function () { end.hallAt = Math.min(hall.length - 1, end.hallAt + 1); }, end.hallAt >= hall.length - 1, 'next']]);
    else endButtons(by, [['CLEAR', function () { end.sig = []; end.msg = ''; end.saved = false; }, !end.sig.length, 'clear'],
                         ['SAVE', saveEnd, end.saved, 'save'],
                         end.view === 'areas' ? ['BACK', function () { end.view = 'card'; }, false, 'back']
                                              : [compact ? 'CARDS' : 'CARDS ' + hall.length, function () { end.view = 'hall'; end.hallAt = 0; }, !hall.length, 'cards'],
                         ['CLOSE', function () { closeEnd(true); }, false, 'close']]);
  }
  function drawTiles(b, c) {
    var mapV = c.map >= 0 ? c.map : -1;
    var tiles = [   // named as the game's pause screen names them where it shows them (TIME, LV, TOTAL KILLS)
      ['TIME', fmtTime(c.time || 0), -1],
      ['MAP', mapV >= 0 ? pct(mapV) : '-', mapV >= 0 ? mapV / 10000 : -1, 'areas'],
      ['QUESTS', (c.quests || 0) + '/37', (c.quests || 0) / 37],
      ['BOSSES', (c.bosses || 0) + '/' + (c.bossesAll || BOSS_BITS), (c.bosses || 0) / (c.bossesAll || BOSS_BITS)],
      ['MASTERED', (c.mastered || 0) + '/' + (c.masterAll || 0), c.masterAll ? (c.mastered || 0) / c.masterAll : 0],
      ['ENEMIES', (c.kinds || 0) + '/' + (c.kindsAll || 155), (c.kinds || 0) / (c.kindsAll || 155)],
      ['LEVEL', String(c.lv || 0), -1],
      ['KILLS', fmtN(c.kills || 0), -1]];
    if (b.h >= 5 * 22) tiles.push(['EXP', fmtN(c.exp || 0), -1], ['GOLD', fmtN(c.gold || 0), -1]);   // room for a fifth row
    var cols = 2, gap = 8, cw = Math.floor((b.w - gap) / cols), rows = Math.ceil(tiles.length / cols);
    var rh = Math.max(16, Math.min(32, Math.floor(b.h / rows))), top = b.y + Math.max(0, Math.floor((b.h - rows * rh) / 2));   // centred in a tall frame
    tiles.forEach(function (t, i) {
      var x = b.x + (i % cols) * (cw + gap), y = top + Math.floor(i / cols) * rh;
      var full = t[2] >= 1;
      txt(clip(t[0], cw - tw(t[1]) - 6), x, y + 1, C.silver);
      txt(t[1], x + cw, y + 1, full ? C.gold : C.white, 'right');
      if (t[2] >= 0) bar(x, y + 11, cw, 3, t[2], full ? C.gold : C.silver);
      if (t[3] && c.maps) hits.push({ x: x - 2, y: y - 1, w: cw + 4, h: rh, act: function () { end.view = 'areas'; }, name: 'map' });
    });
  }
  function drawAreas(b, c) {
    var cols = 2, gap = 8, cw = Math.floor((b.w - gap) / cols), rows = 5, rh = Math.max(13, Math.min(30, Math.floor(b.h / rows)));
    MAPS.forEach(function (m, a) {
      var x = b.x + Math.floor(a / rows) * (cw + gap), y = b.y + (a % rows) * rh, v = c.maps ? c.maps[a] : 0, full = v >= 1000;
      var room = cw - tw('100.00%') - 6, name = tw(m[0]) <= room ? m[0] : MAP_SHORT[a];   // a narrow page: the short name
      txt(clip(name, room), x, y + 1, C.silver);
      txt(pct(v), x + cw, y + 1, full ? C.gold : C.white, 'right');
      bar(x, y + 11, cw, 2, v / 1000, full ? C.gold : C.silver);
    });
  }
  function saveEnd() {
    if (!end.sig.length) { end.msg = 'SIGN HERE FIRST'; return; }
    var hall = loadHall();
    hall.unshift({ c: end.snap, s: end.sig.map(function (st) { return st.map(function (p) { return [+p[0].toFixed(4), +p[1].toFixed(4)]; }); }) });
    try { localStorage.setItem('pd.hall', JSON.stringify(hall.slice(0, 30))); end.saved = true; end.msg = ''; }
    catch (e) { end.msg = 'COULD NOT KEEP IT'; return; }
    // 0.44: where the panel is a drawer over the game (WIDE SINGLE SCREEN), out of the credits' way
    var over = false;
    try { over = !!(N.panelCompact && N.panelOn && N.panelOn()); } catch (e2) { over = false; }
    if (over) setCompact(true);
  }

  // ---- drawing helpers: the game's font and pieces when read, plain canvas text until then
  function txt(s, x, y, col, align) {
    s = String(s);
    if (state.art) {
      var w = ART.textW(s);
      if (align === 'center') x -= w / 2; else if (align === 'right') x -= w;
      return ART.text(cx, s, x, y, col || C.white, [0, 0, 0]);
    }
    cx.font = '9px sans-serif'; cx.fillStyle = 'rgb(' + (col || C.white).join(',') + ')';
    cx.textAlign = align || 'left'; cx.textBaseline = 'top';
    cx.fillText(s, x, y);
    return cx.measureText(s).width;
  }
  function tw(s) { if (state.art) return ART.textW(String(s)); cx.font = '9px sans-serif'; return cx.measureText(String(s)).width; }
  function wrap(s, w) {
    if (state.art) return ART.wrap(s, w);
    var out = [];
    String(s).split('\n').forEach(function (para) {
      var line = '';
      para.split(' ').forEach(function (wd) { var t = line ? line + ' ' + wd : wd; if (tw(t) > w && line) { out.push(line); line = wd; } else line = t; });
      out.push(line);
    });
    return out;
  }
  function css(rgb, a) { return a === undefined ? 'rgb(' + rgb.join(',') + ')' : 'rgba(' + rgb.join(',') + ',' + a + ')'; }
  /** A bar in the menus' colours: a dark track with a silver edge, filled to f. */
  function bar(x, y, w, h, f, col) {
    cx.fillStyle = css(C.dark); cx.fillRect(x, y, w, h);
    cx.fillStyle = css(col || C.silver); cx.fillRect(x, y, Math.round(w * Math.max(0, Math.min(1, f))), h);
    cx.strokeStyle = css(C.faint); cx.lineWidth = 1; cx.strokeRect(x - 0.5, y - 0.5, w + 1, h + 1);
  }
  function rowSel(x, y, w, h) { cx.fillStyle = css(C.silver, 0.16); cx.fillRect(x, y, w, h); }

  // ---- views
  function lck() { var r = state.ram; return r ? Math.max(r.lckJ, r.lckC) : 0; }
  function masterRings() {
    var r = state.ram, n = 0;
    if (!r) return 0;
    if (u16(r.equip, 10) === 0x0E) n++;
    if (u16(r.equip, 12) === 0x0E) n++;
    return n;
  }
  function areaEnemies() {
    var r = state.ram;
    if (!r || !POR.placed) return [];
    return POR.enemiesIn(r.area, r.sector).filter(function (e) { return !e.boss; });
  }
  var help = '';   // the text box's line for the page shown

  /** The inside of the ornate frame: where each page draws. */
  function body() { return { x: 18, y: 42, w: W - 36, h: H - 42 - 76 }; }

  function drawMastery(b) {
    var r = state.ram, ring = masterRings(), mult = ring === 2 ? 4 : ring === 1 ? 2 : 1;
    var all = POR.subweapons.filter(function (s) { return s.need > 0; });
    var subs = all.filter(function (s) { return owned(r, s.index); });
    var done = 0;
    subs.forEach(function (s) { if (r && (u16(r.sp, s.index * 2) & 0x8000)) done++; });
    var best = null;
    areaEnemies().forEach(function (e) { if (e.sp && (!best || e.sp > best.sp)) best = e; });
    // the counts on the left, the best SP here on the right; on a second line when they'd meet (0.12:
    // they overlapped on the Duo's lower display)
    var head = subs.length ? 'MASTERED ' + done + ' OF ' + subs.length + (subs.length < all.length ? '   OWNED ' + subs.length + ' OF ' + all.length : '')
                           : 'OWNED 0 OF ' + all.length;
    var bestS = best ? 'BEST HERE: ' + best.name + ' ' + best.sp * mult + ' SP' + (mult > 1 ? ' (RING x' + mult + ')' : '')
                     : (POR.placed ? 'NO SP FROM ENEMIES HERE' : '');
    var two = bestS && tw(head) + 12 + tw(bestS) > b.w;
    txt(head, b.x, b.y, C.white);
    if (two) txt(clip(bestS, b.w), b.x, b.y + 10, C.silver);
    else txt(bestS, b.x + b.w, b.y, C.silver, 'right');
    help = 'SP comes from kills with Jonathan\'s equipped sub-weapon.';
    var y0 = b.y + (two ? 24 : 14), rowH = 36, view = b.h - (y0 - b.y);
    if (!subs.length) { txt('NO SUB-WEAPONS YET', b.x + b.w / 2, y0 + 30, C.dim, 'center'); return; }
    var maxScroll = Math.max(0, subs.length * rowH - view);
    state.scroll.mastery = Math.max(0, Math.min(maxScroll, state.scroll.mastery));
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, b.w + 4, view); cx.clip();
    var equipped = r ? u16(r.equip, 2) : -1;
    subs.forEach(function (s, i) {
      var y = y0 + i * rowH - state.scroll.mastery;
      if (y < y0 - rowH || y > y0 + view) return;
      var v = r ? u16(r.sp, s.index * 2) : 0, cur = v & 0x1FFF, m = (v & 0x8000) !== 0;
      var eq = equipped === s.index;   // P1's equipped skill: the skill's own index, 0 = none
      if (eq) rowSel(b.x - 2, y - 1, b.w + 4, rowH - 2);
      // the sub-weapon itself, as the game draws it (its mastered look once mastered), in a dark box
      cx.fillStyle = css(C.dark, 0.85); cx.fillRect(b.x, y, 32, 32);
      cx.strokeStyle = css(m ? C.gold : C.faint); cx.lineWidth = 1; cx.strokeRect(b.x - 0.5, y - 0.5, 33, 33);
      var pic = state.art && ART.skillIcon ? ART.skillIcon(s.index, m) : null;
      if (pic) {
        var sc = Math.min(1, 32 / pic.width, 32 / pic.height), pw = Math.max(1, Math.round(pic.width * sc)), ph = Math.max(1, Math.round(pic.height * sc));
        cx.drawImage(pic, b.x + Math.floor((32 - pw) / 2), y + Math.floor((32 - ph) / 2), pw, ph);
      }
      // two lines (0.12; one line ran the SP count into the kills): the name and its SP over the bar
      // and the kills left to master it with the best SP here
      var nx = b.x + 40, right = b.x + b.w, ty = y + 6, by2 = y + 20;
      var spS = m ? 'MASTERED' : cur + ' / ' + s.need + ' SP';
      txt(clip(s.name, right - nx - tw(spS) - 8), nx, ty, m ? C.gold : (cur ? C.white : C.silver));
      txt(spS, right, ty, m ? C.gold : C.white, 'right');
      var killS = !m && best && cur < s.need ? Math.ceil((s.need - cur) / (best.sp * mult)) + ' kills' : '';
      var barW = Math.max(16, right - nx - (killS ? tw(killS) + 8 : 0));
      bar(nx, by2 + 2, barW, 4, m ? 1 : cur / s.need, m ? C.gold : C.silver);
      if (killS) txt(killS, right, by2, C.silver, 'right');
    });
    cx.restore();
    scrollHit('mastery', b.x, y0, b.w, view, maxScroll);
  }

  function questStatus(bits) {
    if (bits & 8) return { t: 'DONE', c: C.green };
    if (bits & 4) return { t: 'READY: SEE WIND', c: C.gold };
    if (bits & 2) return { t: 'ACCEPTED', c: C.blue };
    if (bits & 1) return { t: 'OFFERED', c: C.white };
    return { t: 'NOT OFFERED YET', c: C.dim };
  }

  function sourcesFor(g) {
    var out = [];
    POR.enemies.forEach(function (e) {
      var base = e.drop1 === g ? e.chance1 : e.drop2 === g ? e.chance2 : 0;
      if (base) out.push({ e: e, pct: POR.dropPct(base, lck()) });
    });
    out.sort(function (a, b) { return b.pct - a.pct; });
    return out;
  }

  function drawQuests(b) {
    // 0.50: rows 15 page px tall (11 through 0.49: 14-19 dp on the Duo and the Konkr, 11 on the Pocket S; the user:
    // "Quest LOG we can increase the sizing a little bit to help"), the text centred in them
    var r = state.ram, listW = Math.round(b.w * 0.38), y0 = b.y, rowH = 15, ty = 4, view = b.h;
    var maxScroll = Math.max(0, 37 * rowH - view);
    state.scroll.quests = Math.max(0, Math.min(maxScroll, state.scroll.quests));
    var done = 0;
    if (r) for (var q = 0; q < 37; q++) if (r.quests[q] & 8) done++;
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, listW + 4, view); cx.clip();
    POR.quests.forEach(function (qq, i) {
      var y = y0 + i * rowH - state.scroll.quests;
      if (y < y0 - rowH || y > y0 + view) return;
      var bits = r ? r.quests[i] : 0, st = questStatus(bits);
      if (i === state.quest) rowSel(b.x - 2, y, listW + 4, rowH);
      // a red ! for an unfinished quest whose one-of-a-kind item you hold (0.14), else its status dot
      var hiq = QUEST_HINTS[i] || {}, atRisk = !(bits & 8) && (hiq.keep || []).some(function (nm) { return have(r, POR.findItem(nm)) > 0; });
      if (atRisk) txt('!', b.x, y + ty, C.red);
      else { cx.fillStyle = css(st.c); cx.fillRect(b.x, y + ty + 2, 3, 3); }
      txt(qq.name, b.x + 6, y + ty, (bits & 8) ? C.dim : (bits ? C.white : C.faint));
      clipHit({ x: b.x - 2, y: y, w: listW + 4, h: rowH, act: (function (k) { return function () { state.quest = k; state.scroll.detail = 0; }; })(i) }, y0, view);
    });
    cx.restore();
    scrollHit('quests', b.x - 2, y0, listW + 4, view, maxScroll);

    var x = b.x + listW + 10, w = b.x + b.w - x;
    var qd = POR.quests[state.quest], hi = QUEST_HINTS[state.quest] || {}, bits0 = r ? r.quests[state.quest] : 0, st0 = questStatus(bits0);
    var lines = [];
    function add(s, col) { wrap(s, w).forEach(function (l) { lines.push({ s: l, c: col }); }); }
    add(qd.name, C.gold);
    add(st0.t + '   (' + done + ' / 37 DONE)', st0.c);
    add(' ', C.white);
    add(qd.desc.replace(/\n/g, ' '), C.white);
    add(' ', C.white);
    if (hi.hint) { add('WHERE', C.gold); add(hi.hint, C.silver); add(' ', C.white); }
    (hi.items || []).forEach(function (nm) {
      var g = POR.findItem(nm), n = r ? have(r, g) : -1, done = (bits0 & 8) !== 0;
      // how many you hold (0.14), and a warning for the ones that exist once
      add((g >= 0 ? POR.itemName(g) : nm) + ':' + (n >= 0 && g >= 0 && !done ? '  HAVE ' + n : ''),
          n > 0 && !done ? C.green : C.white);
      if ((hi.keep || []).indexOf(nm) >= 0 && !done)
        add('  KEEP IT: the only one in the game. Don\'t sell it.', C.red);
      var src = g >= 0 ? sourcesFor(g) : [];
      if (!src.length) add('  not an enemy drop', C.dim);
      src.slice(0, 4).forEach(function (s) {
        var places = POR.placed ? POR.placesOf(s.e) : [];
        add('  ' + s.e.name + '  ' + s.pct.toFixed(2) + '%' + (places.length ? '  (' + places.join(', ') + ')' : ''), C.silver);
      });
    });
    (hi.kill || []).forEach(function (nm) {
      var id = POR.findEnemy(nm);
      if (id < 0) return;
      var e = POR.enemies[id], k = r ? u16(r.kills, id * 2) : 0;
      add('Defeat ' + e.name + (hi.count ? ' x' + hi.count : '') + ':  killed ' + k + (hi.count ? ' / ' + hi.count : ''), C.white);
      var places = POR.placed ? POR.placesOf(e) : [];
      if (places.length) add('  ' + places.join(', '), C.silver);
    });
    (hi.master || []).forEach(function (nm) {
      POR.subweapons.forEach(function (s) {
        if (s.name.toLowerCase() !== nm.toLowerCase()) return;
        var v = r ? u16(r.sp, s.index * 2) : 0;
        add('Master ' + s.name + ':  ' + ((v & 0x8000) ? 'MASTERED' : (v & 0x1FFF) + ' / ' + s.need + ' SP'), C.white);
      });
    });
    if (hi.kills && r) { var tot = 0; for (var e1 = 0; e1 < 155; e1++) tot += u16(r.kills, e1 * 2); add('Kills so far: ' + tot + ' / ' + hi.kills, C.white); }
    if (hi.kinds && r) { var kinds = 0; for (var e2 = 0; e2 < 155; e2++) if (u16(r.kills, e2 * 2)) kinds++; add('Kinds killed: ' + kinds + ' / ' + hi.kinds, C.white); }
    add(' ', C.white);
    if (qd.reward) { add('REWARD', C.gold); add(qd.reward, C.white); }
    var lh = 10, dmax = Math.max(0, lines.length * lh - view);
    state.scroll.detail = Math.max(0, Math.min(dmax, state.scroll.detail));
    cx.fillStyle = css(C.dark, 0.45); cx.fillRect(x - 4, y0 - 2, w + 6, view + 2);
    cx.save(); cx.beginPath(); cx.rect(x - 2, y0, w + 2, view); cx.clip();
    lines.forEach(function (l, i) { txt(l.s, x, y0 + 1 + i * lh - state.scroll.detail, l.c); });
    cx.restore();
    scrollHit('detail', x - 4, y0, w + 6, view, dmax);
    help = 'Tap a quest. Status comes from the game itself.';
  }

  function enemySprite(e, x, y, w, h, dim) {
    var sp = ART.enemySprite ? ART.enemySprite(e.id) : null;
    if (!sp) return false;
    var s = Math.min(1, w / sp.width, h / sp.height);
    var dw = Math.round(sp.width * s), dh = Math.round(sp.height * s);
    cx.globalAlpha = dim ? 0.28 : 1;
    cx.drawImage(sp, x + Math.round((w - dw) / 2), y + Math.round((h - dh) / 2), dw, dh);
    cx.globalAlpha = 1;
    return true;
  }

  // ---- DROPS: a card for each enemy placed where you are, with everything the game's own enemy page
  // shows (its bestiary picture, number, name, kills, HP, EXP, SP, both drops, weaknesses and
  // resistances) and each drop's chance at your LCK. A new place turns the cards over to its enemies.
  var CARD_H = 68, cardCol = null;
  function cardColours() {
    if (cardCol || !state.art) return cardCol;
    cardCol = {   // from the game's own enemy card art (art.js ART.cardColour)
      header: ART.cardColour(0xe4, 4, 4), bar: ART.cardColour(0xa4, 4, 4), box: [10, 8, 18]
    };
    return cardCol;
  }
  function clip(s, w) {
    if (tw(s) <= w) return s;
    while (s.length > 1 && tw(s + '..') > w) s = s.slice(0, -1);
    return s + '..';
  }
  function drawCard(e, x, y, w, L, kills, sel, mark) {
    var cc = cardColours() || { header: [96, 60, 40], bar: [64, 100, 120], box: [10, 8, 18] };
    cx.fillStyle = css(C.dark, 0.75); cx.fillRect(x, y, w, CARD_H);
    cx.strokeStyle = css(sel ? C.gold : C.faint); cx.lineWidth = 1; cx.strokeRect(x + 0.5, y + 0.5, w - 1, CARD_H - 1);
    // the picture in its box
    cx.fillStyle = css(cc.box); cx.fillRect(x + 2, y + 2, 64, 64);
    cx.strokeStyle = css(cc.header); cx.strokeRect(x + 1.5, y + 1.5, 65, 65);
    enemySprite(e, x + 2, y + 2, 64, 64, !kills);
    var hx = x + 69, hw = w - 71;
    // header: number, name, kills
    cx.fillStyle = css(cc.header); cx.fillRect(hx, y + 2, hw, 10);
    var kl = 'KILLED ' + kills, nw = hw - tw(kl) - 46;
    txt('NO.' + (e.id + 1), hx + 3, y + 3, C.white);
    txt(clip(e.name, nw), hx + 38, y + 3, C.white);
    txt(kl, hx + hw - 3, y + 3, kills ? C.white : C.silver, 'right');
    // HP, EXP, SP
    var sx = hx + 3, sy = y + 15;
    [['HP', e.hp], ['EXP', e.exp], ['SP', e.sp]].forEach(function (p) {
      sx += txt(p[0] + ' ', sx, sy, C.silver);
      sx += txt(String(p[1]), sx, sy, C.white) + 10;
    });
    // the two drops on the game's drop bars, numbered as it numbers them
    [[e.drop1, e.chance1], [e.drop2, e.chance2]].forEach(function (d, i) {
      var dy = y + 26 + i * 11;
      cx.fillStyle = css(cc.bar); cx.fillRect(hx, dy, hw, 10);
      cx.fillStyle = 'rgb(16,14,24)'; cx.fillRect(hx + 1, dy + 1, 9, 8);
      txt(String(i + 1), hx + 3, dy + 1, C.white);
      if (d[0] < 0) { txt('-', hx + 14, dy + 1, C.silver); return; }
      var pct = d[1] ? POR.dropPct(d[1], L).toFixed(2) + '%' : '';
      // HELD DROPS IN GREEN (0.34): a drop you hold or wear, its name in green
      txt(clip(POR.itemName(d[0]), hw - 20 - tw(pct)), hx + 14, dy + 1, mark && holds(state.ram, d[0]) ? C.green : C.white);
      if (pct) txt(pct, hx + hw - 3, dy + 1, C.white, 'right');
      // PLANNER's target (0.47): a gold edge round its bar
      if (plan.g >= 0 && d[0] === plan.g) { cx.strokeStyle = css(C.gold); cx.lineWidth = 1; cx.strokeRect(hx + 0.5, dy + 0.5, hw - 1, 9); }
    });
    // weaknesses and resistances (the element boxes on the game's card)
    [['WEAK', e.weak, C.gold], ['RESISTS', e.resist, C.blue]].forEach(function (p, i) {
      var ey = y + 49 + i * 9, lw = txt(p[0], hx + 3, ey, p[2]) + 5;
      var names = POR.elementNames(p[1]);
      txt(clip(names.length ? names.join(', ') : '-', hw - lw - 6), hx + 3 + lw, ey, names.length ? C.white : C.faint);
    });
  }

  var dropsKey = null, flip = null, flipRaf = 0;
  function animate() {
    flipRaf = 0;
    if (!flip) return;
    draw();
    if (flip) flipRaf = requestAnimationFrame(animate);
  }

  function drawDrops(b) {
    var r = state.ram, L = lck();
    if (!POR.placed) { txt('READING WHERE EVERY ENEMY LIVES...', b.x + b.w / 2, b.y + 40, C.silver, 'center'); return; }
    if (state.enemyView >= 0 && POR.enemies[state.enemyView]) { drawEnemy(b); return; }   // a card's page (0.50)
    var list = areaEnemies(), place = r ? POR.areaName(r.area, r.sector) : '';
    var key = place + ':' + list.map(function (e) { return e.id; }).join(',');
    if (dropsKey !== null && key !== dropsKey && state.tab === 'drops') {
      // a new place: the old cards turn over to the new ones, one after another
      flip = { old: dropsList, t0: performance.now() };
      state.scroll.drops = 0;
      if (!flipRaf) flipRaf = requestAnimationFrame(animate);
    }
    dropsKey = key;
    txt(place + ': ' + list.length + ' kinds', b.x, b.y, C.white);
    // HIGHLIGHT LAST KILL (0.34): an enemy killed here that the list doesn't have, its card at the end while you stay
    var lk = state.lastKill >= 0 ? POR.enemies[state.lastKill] : null;
    if (lk && r && state.lastKillAt === r.area + ':' + r.sector && list.indexOf(lk) < 0) list = list.concat([lk]);
    dropsList = list;
    txt('LCK ' + L, b.x + b.w, b.y, C.silver, 'right');
    var colsN = Math.max(1, Math.floor((b.w + 6) / 236)), gap = 6;
    var cw = Math.floor((b.w - gap * (colsN - 1)) / colsN), rowH = CARD_H + gap;
    var y0 = b.y + 14, view = b.h - 14;
    var n = Math.max(list.length, flip ? flip.old.length : 0);
    var maxScroll = Math.max(0, Math.ceil(n / colsN) * rowH - gap - view);
    // the last kill's card into view, once (not while the cards turn over or a finger is on the list)
    if (dropJump >= 0 && !flip && !drag) {
      var ji = -1;
      list.forEach(function (en, i) { if (en.id === dropJump) ji = i; });
      if (ji >= 0) {
        var top = Math.floor(ji / colsN) * rowH;
        if (top < state.scroll.drops) state.scroll.drops = top;
        else if (top + CARD_H > state.scroll.drops + view) state.scroll.drops = top + CARD_H - view;
      }
      dropJump = -1;
    }
    state.scroll.drops = Math.max(0, Math.min(maxScroll, state.scroll.drops));
    var now = performance.now(), TURN = 170, STEP = 45, mark = markHeld();
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, b.w + 4, view); cx.clip();
    for (var i = 0; i < n; i++) {
      var x = b.x + (i % colsN) * (cw + gap), y = y0 + Math.floor(i / colsN) * rowH - state.scroll.drops;
      if (y < y0 - rowH || y > y0 + view) continue;
      var e = list[i], s = 1, showOld = false;
      if (flip) {
        var t = now - flip.t0 - i * STEP;
        if (t < TURN) { showOld = true; s = Math.max(0, 1 - Math.max(0, t) / TURN); }
        else s = Math.min(1, (t - TURN) / TURN);
      }
      var who = showOld ? flip.old[i] : e;
      if (!who || s <= 0) continue;
      var kills = r ? u16(r.kills, who.id * 2) : 0;
      cx.save();
      if (s < 1) { cx.translate(x + cw / 2, 0); cx.scale(s, 1); cx.translate(-(x + cw / 2), 0); }
      drawCard(who, x, y, cw, L, kills, !showOld && state.dropSel === who.id, mark);
      if (s < 1) { cx.fillStyle = 'rgba(0,0,0,' + (0.6 * (1 - s)).toFixed(2) + ')'; cx.fillRect(x, y, cw, CARD_H); }
      cx.restore();
      if (!showOld && s >= 1) {
        // 0.50: the whole card opens its page (drawEnemy), where the drops are tapped. 0.47-0.49 shared the card's
        // right side out between its two drops (27-42 dp tall on the Duo, 21-24 on the Pocket S: docs/touch-targets.md)
        // and left the card only its picture, name row and RESISTS
        clipHit({ x: x, y: y, w: cw, h: CARD_H, card: who.id, act: (function (id) { return function () { enemyOpen(id); }; })(who.id) }, y0, view);
      }
    }
    cx.restore();
    if (flip && now - flip.t0 > TURN * 2 + STEP * n) flip = null;
    scrollHit('drops', b.x - 2, y0, b.w + 4, view, maxScroll);
    var sel = state.dropSel >= 0 ? POR.enemies[state.dropSel] : null;
    help = sel && list.indexOf(sel) >= 0 ? (state.dropSel === state.lastKill ? 'LAST KILL: ' : '') + sel.name + ': ' + sel.desc
         : 'Tap a card for its page and its drops. Drop chances use the game\'s own formula at your LCK.';
  }
  var dropsList = [];

  // ---- DROPS' enemy page (0.50; the user: "For the DROPS, we can make it nested so tapping on the card opens it full
  // panel, then you can tap the drop there to start tracking"). A card tapped opens its enemy over the whole page: the
  // picture, number, name, kills, HP, EXP, SP, WEAK and RESISTS; each drop a bar 48 dp tall or more with its chance at
  // your LCK, the kills that takes on average and how many you hold; where it lives; the game's description. One list
  // that scrolls, BACK pinned under it to the cards (as the DROPS tab is).
  // 0.52 (the user: "Let's make the TRACK auto pin to game screen. Remove the lowest menu and add the buttons needed
  // for tracking and reset to the large card of the monster inside"): no PLANNER view under the page. A drop not
  // tracked has a TRACK button at its bar's right, the whole bar its tap area: tapped, it's the target from 0 kills
  // (another target's count ends) and the app shows it over the game. The tracked drop's bar has a gold edge and its
  // count in a line of its own (side by side: in the TRACK button's place), and RESET and STOP go beside BACK.
  // The drops come straight after the picture; where the picture and two drops don't fit in view together
  // (DOMINUS, ORIGINAL's top display: short pages) they come first, under the name, and where two bars stacked still
  // don't (DOMINUS at a larger TAB SIZE, on the Konkr at any) they stand side by side, the names wrapped: both whole
  // and 48 dp tall with no scroll. The card stays picked (its gold edge) for the cards.
  function enemyOpen(id) {
    if (!POR.enemies[id]) return;
    state.dropSel = id; state.enemyView = id; state.scroll.enemy = 0;
  }
  function drawEnemy(b) {
    var r = state.ram, e = POR.enemies[state.enemyView], L = lck(), mark = markHeld();
    var cc = cardColours() || { header: [96, 60, 40], bar: [64, 100, 120], box: [10, 8, 18] };
    var kills = r ? u16(r.kills, e.id * 2) : 0, x = b.x, w = b.w;
    var ph = TH, py = b.y + b.h - ph, y0 = b.y, view = Math.max(0, py - 4 - y0);
    var dh = Math.max(30, Math.ceil(48 * (window.devicePixelRatio || 1) / S)), gap = 4;   // a drop's bar, 48 dp or more
    function labelled(label, names) {   // WEAK / RESISTS: the label, the names wrapped beside it
      var lw = tw(label) + 5, ls = wrap(names.length ? names.join(', ') : '-', w - lw);
      return { label: label, lw: lw, lines: ls, none: !names.length };
    }
    var weak = labelled('WEAK', POR.elementNames(e.weak)), res = labelled('RESISTS', POR.elementNames(e.resist));
    var nd = [e.drop1, e.drop2].filter(function (g) { return g >= 0 && POR.itemName(g); }).length;
    var where = POR.placed ? POR.placesOf(e) : [], here = r ? POR.areaName(r.area, r.sector) : '';
    var isHere = !!here && where.indexOf(here) >= 0;   // as the planner's: HERE in gold
    var whereLines = wrap(where.length ? (isHere ? 'HERE: ' : '') + where.join(', ') : '-', w);
    var desc = e.desc ? wrap(String(e.desc).replace(/\n/g, ' '), w) : [];
    // the page's parts, each [height, draw(y)], laid out first so the list knows its height
    var NAME = [12, function (y) {
      var no = 'NO.' + (e.id + 1);
      txt(clip(e.name, w - tw(no) - 8), x, y, C.gold);
      txt(no, x + w, y, C.silver, 'right');
    }];
    var PIC = [70, function (t) {   // the picture in its box, the kills and stats beside it
      cx.fillStyle = css(cc.box); cx.fillRect(x + 1, t + 1, 64, 64);
      cx.strokeStyle = css(cc.header); cx.lineWidth = 1; cx.strokeRect(x + 0.5, t + 0.5, 65, 65);
      enemySprite(e, x + 1, t + 1, 64, 64, !kills);
      var sx = x + 72;
      [['KILLED', kills], ['HP', e.hp], ['EXP', e.exp], ['SP', e.sp]].forEach(function (p, i) {
        var yy = t + 4 + i * 14, lw = txt(p[0] + ' ', sx, yy, C.silver);
        txt(clip(String(p[1]), x + w - sx - lw), sx + lw, yy, i === 0 && !kills ? C.silver : C.white);
      });
    }];
    // where even the name and two bars stacked don't fit in view (DOMINUS at a larger TAB SIZE, and on the Konkr at
    // any), the two bars go side by side, so both are whole without a scroll
    var pair = NAME[0] + 12 + 2 * dh + gap > view;
    // the tracked drop's bar, stacked, has three lines: 36 page px at least (0.52). Only the list's height follows it,
    // never the order or the pairing above (those hang on dh alone)
    function barH(dg) { return !pair && plan.g >= 0 && dg === plan.g ? Math.max(dh, 36) : dh; }
    function bar(dg, di, bx, by, bw, bh) {   // a drop in the game's drop-bar colour, numbered as the game numbers them
      var ch = di ? e.chance2 : e.chance1, p = ch ? Math.min(100, POR.dropPct(ch, L)) : 0;
      var isT = plan.g >= 0 && dg === plan.g, n = heldCount(r, dg), tx = bx + 16, full = bw >= w, name = POR.itemName(dg);
      cx.fillStyle = css(cc.bar); cx.fillRect(bx, by, bw, bh);
      cx.fillStyle = 'rgb(16,14,24)'; cx.fillRect(bx + 1, by + 1, 11, bh - 2);
      txt(String(di + 1), bx + 4, by + Math.floor((bh - 8) / 2), C.white);
      // TRACK (0.52) on a drop not tracked: a button the bar's height at its right where every drop's name and chance
      // on the page fit beside it (tallTrack: the drawer and wider, most enemies), else a boxed word at the right of a
      // line; the whole bar is its tap area either way
      var bW = tw('TRACK') + 10, tall = full && !isT && tallTrack;
      var tw0 = bw - 20 - (tall ? bW + 4 : 0), rx = bx + bw - 4 - (tall ? bW + 4 : 0);
      var pct = ch ? pctText(p) : '', held = n ? 'HELD ' + n : '';
      var ncol = mark && holds(r, dg) ? C.green : C.white;
      var avg = !ch ? '' : p >= 100 ? 'EVERY KILL' : p <= 0 ? 'NO CHANCE' : 'AVG ' + kAvg(p) + (kAvg(p) === 1 ? ' KILL' : ' KILLS');
      var avgS = p > 0 && p < 100 ? 'AVG ' + kAvg(p) : avg;
      // the tracked drop's count, longest first: TRACKING: KILLED n, or GOT ONE AFTER n KILLS once a copy came (green)
      var gotIt = isT && plan.got >= 0 && n > plan.held, ccol = gotIt ? C.green : C.gold;
      var counts = !isT ? [] : gotIt ? ['GOT ONE AFTER ' + plan.got + (plan.got === 1 ? ' KILL' : ' KILLS'), 'GOT ONE: ' + plan.got, 'GOT ONE']
                 : ['TRACKING: KILLED ' + plan.kills, 'KILLED ' + plan.kills, plan.kills + ' KILLS', String(plan.kills)];
      function fit(list, room) {
        for (var k = 0; k < list.length; k++) if (tw(list[k]) <= room) return list[k];
        return clip(list[list.length - 1], room);
      }
      // a line: [left text, its colour, right items [text, colour, boxed] from the bar's right edge leftward]
      function rw(items) { var t = 0; items.forEach(function (it) { t += tw(it[0]) + (it[2] ? 6 : 0) + 6; }); return t; }
      var TRK = ['TRACK', C.white, true], lines = [];
      if (full) {   // stacked: the name and chance; the kills to expect, HELD (and TRACK); the tracked one's count
        var r1 = pct ? [[pct, C.white]] : [], r2 = (!isT && !tall ? [TRK] : []).concat(held ? [[held, C.green]] : []);
        lines.push([clip(name, tw0 - rw(r1)), ncol, r1]);
        lines.push([clip(tw(avg) <= tw0 - rw(r2) ? avg : avgS, tw0 - rw(r2)), C.silver, r2]);
        if (isT) lines.push([fit(counts, tw0), ccol, []]);
      } else {   // side by side: the name (two lines at most), TRACK or the count, the chance and the kills where there's room
        var max = Math.floor((bh + 2) / 10), right = isT ? [fit(counts, tw0), ccol] : TRK;
        var withPct = pct && tw(pct) + rw([right]) <= tw0;
        var nl = wrap(name, tw0);
        if (nl.length > 2) nl = [nl[0], nl.slice(1).join(' ')];
        var pctAlone = pct && !withPct && nl.length + 2 <= max;
        if (nl.length + 1 + (pctAlone ? 1 : 0) > max) nl = [name];
        nl.forEach(function (l) { lines.push([clip(l, tw0), ncol, []]); });
        if (pctAlone) lines.push([pct, C.white, []]);
        lines.push([withPct ? pct : '', C.white, [right]]);
        if (avg && lines.length < max) lines.push([clip(avgS, tw0), C.silver, []]);
      }
      var ly = by + Math.floor((bh - (lines.length * 10 - 2)) / 2);
      lines.forEach(function (l, i) {
        var yy = ly + i * 10, cur = rx;
        if (l[0]) txt(l[0], tx, yy, l[1]);
        l[2].forEach(function (it) {
          var t = tw(it[0]);
          if (it[2]) {   // TRACK on a line: a dark box round the word
            cx.fillStyle = 'rgb(16,14,24)'; cx.fillRect(cur - t - 6, yy - 1, t + 6, 10);
            cx.strokeStyle = css(C.white); cx.lineWidth = 1; cx.strokeRect(cur - t - 5.5, yy - 0.5, t + 5, 9);
            txt(it[0], cur - 3, yy, it[1], 'right');
            cur -= t + 12;
          } else {
            txt(it[0], cur, yy, it[1], 'right');
            cur -= t + 6;
          }
        });
      });
      if (tall) {   // TRACK, a dark button the bar's height
        var kx = bx + bw - 3 - bW;
        cx.fillStyle = 'rgb(16,14,24)'; cx.fillRect(kx, by + 3, bW, bh - 6);
        cx.strokeStyle = css(C.white); cx.lineWidth = 1; cx.strokeRect(kx + 0.5, by + 3.5, bW - 1, bh - 7);
        txt('TRACK', kx + bW / 2, by + Math.floor((bh - 8) / 2), C.white, 'center');
      }
      // the target: a gold edge round its bar, as on the cards
      if (isT) { cx.strokeStyle = css(C.gold); cx.lineWidth = 1; cx.strokeRect(bx + 0.5, by + 0.5, bw - 1, bh - 1); }
    }
    var shown = [e.drop1, e.drop2].filter(function (g) { return g >= 0 && POR.itemName(g); }), barsH = 0;
    shown.forEach(function (g, k) { barsH += barH(g) + (k ? gap : 0); });
    var tallTrack = !pair && shown.every(function (g) { return tw(POR.itemName(g)) + 6 + tw('100.00%') <= w - 24 - (tw('TRACK') + 10); });
    var DROPS = [12 + (nd ? (pair ? dh : barsH) : 10) + 8, function (y) {
      txt('DROPS AT LCK ' + L, x, y, C.gold);
      y += 12;
      if (!nd) txt('NO DROPS', x, y, C.faint);
      var two = pair && nd === 2, bw = two ? Math.floor((w - gap) / 2) : w;
      [e.drop1, e.drop2].forEach(function (dg, di) {
        if (dg < 0 || !POR.itemName(dg)) return;
        var bx = two && di ? x + w - bw : x, bh = barH(dg);
        bar(dg, di, bx, y, bw, bh);
        // the bar and half the gap round it: two drops' areas meet (below each other, or beside: at the gap's middle)
        var mid = x + bw + gap / 2, hx = two && di ? mid : x - 2, hw = two ? (di ? x + w + 2 - mid : mid - hx) : w + 4;
        clipHit({ x: hx, y: y - gap / 2, w: hw, h: bh + gap, card: e.id, drop: dg, name: 'drop:' + e.id + ':' + di,
                  act: (function (gg) { return function () { track(gg); }; })(dg) }, y0, view);
        if (!two) y += bh + gap;
      });
    }];
    var ELEM = [(weak.lines.length + res.lines.length) * 10 + 6, function (y) {   // weaknesses and resistances
      [[weak, C.gold], [res, C.blue]].forEach(function (p) {
        var part = p[0];
        txt(part.label, x, y, p[1]);
        part.lines.forEach(function (l, i) { txt(l, x + part.lw, y + i * 10, part.none ? C.faint : C.white); });
        y += part.lines.length * 10;
      });
    }];
    var WHERE = [12 + whereLines.length * 10 + 6, function (y) {   // where it lives (HERE in gold)
      txt('WHERE', x, y, C.gold);
      whereLines.forEach(function (l, i) { txt(l, x, y + 12 + i * 10, isHere ? C.gold : where.length ? C.silver : C.faint); });
    }];
    var DESC = [desc.length * 10, function (y) { desc.forEach(function (l, i) { txt(l, x, y + i * 10, C.white); }); }];
    // the order hangs on the layout only (the view and the bars' height, for two drops), never on the enemy
    var parts = NAME[0] + PIC[0] + 12 + 2 * dh + gap <= view ? [NAME, PIC, DROPS, ELEM, WHERE, DESC]
              : [NAME, DROPS, PIC, ELEM, WHERE, DESC];
    var total = 0;
    parts.forEach(function (p) { total += p[0]; });
    var maxScroll = Math.max(0, total - view);
    state.scroll.enemy = Math.max(0, Math.min(maxScroll, state.scroll.enemy || 0));
    var y = y0 - state.scroll.enemy;
    cx.save(); cx.beginPath(); cx.rect(x - 2, y0, w + 4, view); cx.clip();
    parts.forEach(function (p) { p[1](y); y += p[0]; });
    cx.restore();
    scrollHit('enemy', x - 2, y0, w + 4, view, maxScroll);
    // BACK; RESET and STOP while one of this enemy's drops is tracked (0.52)
    var here = plan.g >= 0 && (e.drop1 === plan.g || e.drop2 === plan.g) && !!POR.itemName(plan.g);
    var list = [['BACK', 'enemy:back', function () { state.enemyView = -1; }, 1]];
    if (here) list.push(['RESET', 'plan:reset', planReset, 1], ['STOP', 'plan:stop', function () { setTarget(-1); }, 1]);
    plates(b, py, ph, list);
    // the text box shows two lines on most layouts: what matters first
    var over = planNative();
    help = (state.enemyView === state.lastKill ? 'LAST KILL. ' : '') +
           (here ? (over ? 'Shown over the game. ' : '') + 'Counting kills of every enemy that drops it.'
            : plan.g >= 0 && POR.itemName(plan.g) ? 'Tracking ' + POR.itemName(plan.g) + '. TRACK to switch.'
            : 'TRACK counts your kills for a drop' + (over ? ' and shows it over the game.' : '.'));
  }

  // ---- PLANNER (0.47; Dawn of Sorrow Dual 0.4's and Order of Ecclesia Dual 0.18's, the user: "Let's add the planner
  // tab from Dawn of Sorrow and OoE to this game", then "let it start by tapping on a drop listed in the DROP tab
  // instead of its own tab"). No tab of its own. 0.47-0.51: a drop tapped (on a card, since 0.50 on the card's enemy
  // page) opened a view of it with every enemy that drops it, the count, RESET, STOP, PIN TO GAME and TRACK THIS.
  // 0.52 (the user: "Let's make the TRACK auto pin to game screen. Remove the lowest menu and add the buttons needed
  // for tracking and reset to the large card of the monster inside. This eliminates some menuing"): that view is
  // gone. The enemy page (drawEnemy) has it all: TRACK on each drop not tracked (the target from 0 kills: track),
  // the tracked drop's count on its bar (TRACKING: KILLED n, GOT ONE AFTER n KILLS once a copy comes: its enemies'
  // kills since), RESET and STOP beside BACK. The app shows the target over the game's top right whenever there is
  // one, with the panel shut, under the boss bars in a fight (ScreenView.drawPin, BossBars.pinTop): no PIN.
  // On the cards the target's drop has a gold edge. The app counts (TargetWatch.java, on the game's frames, kept across
  // sessions, so it goes on with the panel shut): this hands it the target (Native.planSet: its enemies; every
  // ordinary enemy that drops it, as bosses' drops don't come by farming), reads the count each poll (Native.plan) and
  // keeps the pin's name and best odds current (Native.planInfo). A page without it (the Link) counts by its own
  // polls, as killWatch reads kills, and has no pin.
  var planSent = '', planPrev = null;   // the last poll's kill counts, for the page's own count (null: none yet)
  function targetEnemies(g) {
    return POR.enemies.filter(function (e) { return e && !e.boss && g >= 0 && (e.drop1 === g || e.drop2 === g); });
  }
  // kills to expect at p percent a kill: on average 100 / p; nine times in ten within ln 0.1 / ln(1 - p)
  function kAvg(p) { return p <= 0 ? 0 : p >= 100 ? 1 : Math.max(1, Math.round(100 / p)); }
  function kNine(p) { return p <= 0 ? 0 : p >= 100 ? 1 : Math.ceil(Math.log(0.1) / Math.log(1 - p / 100)); }
  function pctText(p) { return p.toFixed(2) + '%'; }
  /** The target's enemies at your LCK now, best chance first (those here first among equals):
   *  {e, pct, avg, nine, here, where}. */
  function targetOdds(g) {
    var L = lck(), here = {};
    if (state.ram && POR.placed) areaEnemies().forEach(function (e) { here[e.id] = 1; });
    return targetEnemies(g).map(function (e) {
      var c = Math.max(e.drop1 === g ? e.chance1 : 0, e.drop2 === g ? e.chance2 : 0);
      var p = c ? Math.min(100, POR.dropPct(c, L)) : 0;
      return { e: e, pct: p, avg: kAvg(p), nine: kNine(p), here: !!here[e.id], where: POR.placed ? POR.placesOf(e).join(', ') : '' };
    }).sort(function (a, b) { return b.pct - a.pct || (b.here ? 1 : 0) - (a.here ? 1 : 0); });
  }
  function oddsLine(x) { return !x ? '' : x.pct >= 100 ? 'EVERY KILL' : x.pct <= 0 ? 'NO CHANCE' : pctText(x.pct) + '  AVG ' + x.avg; }
  /** How many of g you hold: in the bag and worn by either player; a skill 1 once owned (TargetWatch.heldOf). */
  function heldCount(r, g) {
    if (!r || g < 0) return 0;
    if (g >= SKILL0) return owned(r, g - SKILL0) ? 1 : 0;
    var n = have(r, g);
    if (g >= 96) [r.equip, r.equip2].forEach(function (eq) {
      if (eq) WORN.forEach(function (w) { var v = u16(eq, w[0] * 2); if (v > 0 && w[1] + v === g) n++; });
    });
    return n;
  }
  /** A new target (-1: none), its count from 0: to the app, which counts, or kept here. */
  function setTarget(g) {
    plan.g = g; plan.kills = 0; plan.got = -1; plan.held = heldCount(state.ram, g); planPrev = null;
    planSave();
    if (planNative()) {
      var odds = g >= 0 ? oddsLine(targetOdds(g)[0]) : '';
      N.planSet(JSON.stringify({ g: g, name: g >= 0 ? POR.itemName(g) : '', odds: odds,
        enemies: targetEnemies(g).map(function (e) { return e.id; }) }));
      planSent = g >= 0 ? POR.itemName(g) + '|' + odds : '';
    }
  }
  function planReset() {
    plan.kills = 0; plan.got = -1; plan.held = heldCount(state.ram, plan.g);
    planSave();
    if (planNative()) N.planReset();
  }
  /** TRACK (0.52): a drop's bar tapped on the enemy page: the target from 0 kills, unless it already is. */
  function track(g) {
    if (g < 0 || !POR.itemName(g) || g === plan.g) return;
    setTarget(g);
  }
  function inGame(r) { return !!r && (r.mode === 2 || r.mode === 7 || r.mode === SHOP || r.mode === 9); }
  // each poll: the app's count (and the pin's name and odds when they change: your LCK, a ring), or on a page without
  // it the target's enemies' kills since the last poll by TargetWatch's rules (any count down or all up by more than 8:
  // a load, nothing counted)
  function planPoll(r) {
    if (planNative()) {
      var s = null;
      try { s = JSON.parse(N.plan() || 'null'); } catch (e) { s = null; }
      if (s) { plan.g = s.g; plan.kills = s.kills; plan.held = s.held; plan.got = s.got; }
      if (plan.g >= 0 && N.planInfo) {   // state.ram is this poll's: the odds at its LCK
        var name = POR.itemName(plan.g), odds = oddsLine(targetOdds(plan.g)[0]);
        if (name && name + '|' + odds !== planSent) { N.planInfo(name, odds); planSent = name + '|' + odds; }
      }
      return;
    }
    if (plan.g < 0 || !inGame(r) || !r.kills) { planPrev = null; return; }
    var k = r.kills, last = planPrev, n = heldCount(r, plan.g);
    planPrev = k;
    if (!last) {   // the first poll in a game (TargetWatch's first read)
      if (n < plan.held || (n > plan.held && plan.got < 0)) { plan.held = n; plan.got = -1; planSave(); }
      return;
    }
    var ids = {}, load = false, rise = 0, mine = 0;
    targetEnemies(plan.g).forEach(function (e) { ids[e.id] = 1; });
    for (var e = 0; e < 155 && !load; e++) {
      var d = u16(k, e * 2) - u16(last, e * 2);
      if (d < 0) load = true;
      else { rise += d; if (ids[e]) mine += d; }
    }
    if (rise > 8) load = true;
    if (!load) plan.kills += mine;
    if (load) { if (!(plan.got >= 0 && n > plan.held)) { plan.held = n; plan.got = -1; } }
    else if (n < plan.held) { plan.held = n; plan.got = -1; }
    else if (n > plan.held && plan.got < 0) plan.got = plan.kills;
    else if (n <= plan.held && plan.got >= 0) plan.got = -1;
    planSave();
  }
  /** Plates side by side at y, h tall (TAB SIZE's, as the boss page's HINT): [label, name, act, share]. */
  function plates(b, y, h, list) {
    var gap = 4, x = b.x, room = b.w - gap * (list.length - 1), tot = 0;
    list.forEach(function (p) { tot += p[3]; });
    list.forEach(function (p, i) {
      var w = i === list.length - 1 ? b.x + b.w - x : Math.floor(room * p[3] / tot);
      if (state.art) ART.plate(cx, x, y, w, p[0], true, h);
      else { cx.strokeStyle = css(C.silver); cx.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1); txt(p[0], x + w / 2, y + Math.floor((h - 8) / 2), C.white, 'center'); }
      var hh = Math.max(h + 6, Math.ceil(48 * (window.devicePixelRatio || 1) / S));
      hits.push({ x: x - (i ? gap / 2 : 2), y: y + Math.floor((h - hh) / 2), w: w + (i ? gap / 2 : 2) + (i === list.length - 1 ? 2 : gap / 2), h: hh, name: p[1], act: p[2] });
      x += w + gap;
    });
  }
  // ---- BOSS's page (0.38): a card per boss (its bestiary picture, name, HP on a live bar, the ROM's weaknesses and
  // resistances), then the way to win; all one list that scrolls. After the fight the last cards stay until it goes.
  // 0.39: the way to win only after the HINT plate, pinned under the list, is tapped (again: hidden).
  var BOSS_H = 42;
  function drawBossCard(bo, x, y, w, name) {
    var e = POR.enemies[bo.id], cc = cardColours() || { header: [96, 60, 40], bar: [64, 100, 120], box: [10, 8, 18] };
    var down = bo.hp <= 0;
    cx.fillStyle = css(C.dark, 0.75); cx.fillRect(x, y, w, BOSS_H);
    cx.strokeStyle = css(C.faint); cx.lineWidth = 1; cx.strokeRect(x + 0.5, y + 0.5, w - 1, BOSS_H - 1);
    cx.fillStyle = css(cc.box); cx.fillRect(x + 2, y + 2, BOSS_H - 4, BOSS_H - 4);
    cx.strokeStyle = css(cc.header); cx.strokeRect(x + 1.5, y + 1.5, BOSS_H - 3, BOSS_H - 3);
    enemySprite(e, x + 2, y + 2, BOSS_H - 4, BOSS_H - 4, down);
    var hx = x + BOSS_H + 1, hw = w - BOSS_H - 3;
    cx.fillStyle = css(cc.header); cx.fillRect(hx, y + 2, hw, 10);
    var hp = down ? 'DEFEATED' : bo.hp + ' / ' + bo.max;
    txt(hp, hx + hw - 3, y + 3, down ? C.gold : C.white, 'right');
    txt(clip(name, hw - tw(hp) - 12), hx + 3, y + 3, C.white);
    bar(hx + 1, y + 15, hw - 2, 5, bo.max > 0 ? bo.hp / bo.max : 0, C.red);
    [['WEAK', e.weak, C.gold], ['RESISTS', e.resist, C.blue]].forEach(function (p, i) {
      var ey = y + 23 + i * 9, lw = txt(p[0], hx + 3, ey, p[2]) + 5;
      var names = POR.elementNames(p[1]);
      txt(clip(names.length ? names.join(', ') : '-', hw - lw - 6), hx + 3 + lw, ey, names.length ? C.white : C.faint);
    });
  }
  function drawBoss(b) {
    var r = state.ram, list = boss.list.length ? boss.list : boss.last;
    var kinds = {};
    list.forEach(function (bo) { kinds[bo.id] = (kinds[bo.id] || 0) + 1; });
    if (r) txt(clip(POR.areaName(r.area, r.sector), b.w), b.x, b.y, C.silver);
    var t = bossTip(list, r), gap = 4, step = BOSS_H + gap;
    var any = !!(t.tip || t.note), show = any && boss.hint;
    var lines = show ? wrap(t.tip, b.w - 4) : [], note = show && t.note ? wrap(t.note, b.w - 4) : [];
    // the HINT plate at the box's foot (TAB SIZE's height, as the tabs), the list above it
    var ph = TH, py = b.y + b.h - ph;
    var y0 = b.y + 14, view = (any ? py - 4 : b.y + b.h) - y0;
    var tipY = list.length * step + 4;
    var height = show ? (t.tip ? tipY + 12 : tipY) + (lines.length + note.length) * 10 : list.length * step - gap;
    var maxScroll = Math.max(0, height - view);
    state.scroll.boss = Math.max(0, Math.min(maxScroll, state.scroll.boss || 0));
    var sy = y0 - state.scroll.boss;
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, b.w + 4, view); cx.clip();
    list.forEach(function (bo, i) {
      var y = sy + i * step;
      if (y > y0 - step && y < y0 + view) {
        var nm = POR.enemies[bo.id].name + (kinds[bo.id] > 1 ? ' ' + (bo.n + 1) : '');
        drawBossCard(bo, b.x, y, b.w, nm);
      }
    });
    var ty = sy + tipY;
    if (show && t.tip) {
      txt('HOW TO WIN', b.x, ty, C.gold);
      lines.forEach(function (l, i) { txt(l, b.x + 2, ty + 12 + i * 10, C.white); });
      note.forEach(function (l, i) { txt(l, b.x + 2, ty + 12 + (lines.length + i) * 10, t.col); });
    } else if (note.length) note.forEach(function (l, i) { txt(l, b.x + 2, ty + i * 10, t.col); });
    cx.restore();
    scrollHit('boss', b.x - 2, y0, b.w + 4, view, maxScroll);
    if (any) {
      var label = boss.hint ? 'HIDE HINT' : 'TAP FOR HINT';
      if (state.art) ART.plate(cx, b.x, py, b.w, label, true, ph);
      else { cx.strokeStyle = css(C.silver); cx.strokeRect(b.x + 0.5, py + 0.5, b.w - 1, ph - 1); txt(label, b.x + b.w / 2, py + Math.floor((ph - 8) / 2), C.white, 'center'); }
      // its tap area 48 dp tall or more, as the tabs' (0.26); shown: scrolled to the way to win (the draw keeps it
      // within the list)
      var hh = Math.max(ph + 6, Math.ceil(48 * (window.devicePixelRatio || 1) / S));
      hits.push({ x: b.x - 2, y: py + Math.floor((ph - hh) / 2), w: b.w + 4, h: hh, name: 'hint', act: function () {
        boss.hint = !boss.hint; state.scroll.boss = boss.hint ? tipY : 0;
      } });
    }
    help = boss.list.length ? 'HP as the game counts it. The tabs come back when the fight ends.'
         : 'The tabs come back in a moment.';
  }

  // ---- TALK (0.18, the user's ask: what the pause menu's TALK command says now, listed like a script). The
  // talks are text 0x714-0x747 (Jonathan and Charlotte); the game picks one when TALK is chosen (arm9
  // 0x02038D20): it first unlocks or locks some by what you own and the story so far (below, as it does),
  // then plays the talk the room or fight has set (0x02122BE6), else the first unlocked one not yet heard,
  // else one heard before at random. Checked in the desktop driver against the flags the game writes.
  var TALK0 = 0x714, TALK_N = 52, NO_ONE = 0x736;   // 0x736: "no one to talk to", a line, not a talk
  function talkNow(r) {
    if (!r || !r.talk || !r.owned) return null;
    var f = Array.prototype.slice.call(r.talk);
    function on(id) { f[id - TALK0] |= 1; }
    function off(id) { f[id - TALK0] &= ~1; }
    function sk(n) { return owned(r, n); }
    var ev0 = r.story[0], ev1 = r.story[1], ev2 = r.story[2];
    on(0x714);
    if (sk(0x5C)) [0x71B, 0x71C, 0x71E, 0x746].forEach(on);
    if (sk(0x5D)) {
      [0x71D, 0x71F, 0x721, 0x722].forEach(on);
      for (var s = 0x52; s <= 0x5B; s++) if (sk(s)) { on(0x724); break; }
    }
    if (sk(0x66) || sk(0x67) || sk(0x68)) on(0x723);
    if (have(r, 0x129) && !(ev0 & 0x40000000)) on(0x725); else off(0x725);
    if (have(r, 0x4E)) on(0x727); else off(0x727);
    if (ev1 & 0x20) off(0x72A); else if ((ev1 & 0x10) && (ev2 & 2)) on(0x72A);
    if (ev1 & 8) off(0x72B); else if (r.bosses & 0x4000) on(0x72B);
    var t = { heard: [], fresh: [], pool: [], id: TALK0, why: 'new' };
    f.forEach(function (v, i) {
      var id = TALK0 + i;
      if ((v & 2) && id !== NO_ONE) t.heard.push(id);
      if ((v & 1) && !(v & 2)) t.fresh.push(id);
      if ((v & 1) && (v & 2)) t.pool.push(id);
    });
    if (r.talkRoom) { t.id = r.talkRoom >= TALK0 && r.talkRoom < TALK0 + TALK_N ? r.talkRoom : 0x71B; t.why = 'room'; }
    else if (t.fresh.length) t.id = t.fresh[0];
    else if (t.pool.length) { t.id = -1; t.why = 'random'; }
    return t;
  }
  // When every unlocked talk is heard the game plays one of them at random (0.18, the user's ask): the tab shows
  // one of those, picked again when the room changes, the panel opens or the TALK tab is tapped.
  var talkPick = null;
  function randomTalk(t, r) {
    var key = t.pool.join(',');
    if (!talkPick || talkPick.room !== r.room || talkPick.key !== key)
      talkPick = { room: r.room, key: key, id: t.pool[Math.floor(Math.random() * t.pool.length)] };
    return talkPick.id;
  }
  // The faces (0.18, the user's layout): Jonathan's on the right of his lines, Charlotte's (and anyone else's) on
  // the left, mirrored there so it looks at the text. A face is the top 100 x 100 of the game's 128 x 128 portrait
  // (head and collar), drawn FACE page pixels square.
  var FACE = 40, FACE_SRC = [14, 2, 100, 100];
  function talkFace(sp) {
    var p = sp.portrait;
    if (p === undefined || !state.art) return null;
    var right = p <= 0x09, cvs = ART.portrait(p, !right);
    return cvs ? { cv: cvs, right: right } : null;
  }
  // The tab has no text box (the user's): its page runs to the bottom. strip: the panel can be shut here, so the
  // page's bottom row holds the back button (draw()) and the counts beside it.
  function drawTalk(b, strip) {
    var r = state.ram, t = talkNow(r);
    if (!t) { txt('NO TALK TO READ', b.x + b.w / 2, b.y + 30, C.dim, 'center'); return; }
    var id = t.id >= 0 ? t.id : randomTalk(t, r);
    var head = t.why === 'room' ? 'TALK NOW: THIS PLACE\'S OWN' : t.why === 'random' ? 'TALK NOW: ONE HEARD BEFORE' : 'TALK NOW: A NEW ONE';
    var count = 'HEARD ' + t.heard.length + '   NEW ' + t.fresh.length;
    var two = !strip && tw(head) + 12 + tw(count) > b.w;   // a narrow page: the counts on a second line
    txt(head, b.x, b.y, C.white);
    if (strip) txt(count, b.x, b.y + b.h - 16, C.silver);
    else if (two) txt(count, b.x, b.y + 10, C.silver); else txt(count, b.x + b.w, b.y, C.silver, 'right');
    var y0 = b.y + (two ? 24 : 14), view = b.h - (y0 - b.y) - (strip ? 28 : 0), lh = 10, ind = 8, gap = 6, items = [], y = 0;
    function line(s, col, x, right) { items.push({ s: s, c: col, x: x, y: y, right: right }); y += lh; }
    function para(s, col, x, w) { wrap(s, w).forEach(function (l) { line(l, col, x); }); }
    function speech(sp) {
      var face = talkFace(sp);
      if (!face) {   // no portrait (the "no one to talk to" line): the name, the text under it
        if (sp.who) line(sp.who, C.gold, 0);
        para(sp.text, C.white, sp.who ? ind : 0, b.w - (sp.who ? ind : 0));
        return;
      }
      // the face at the top of its side; the name and the text in the rest of the width, Jonathan's name against
      // his face; the next speech starts below both
      var top = y, w = b.w - FACE - gap, tx = face.right ? 0 : FACE + gap;
      items.push({ face: face.cv, x: face.right ? b.w - FACE : 0, y: top });
      if (sp.who) line(sp.who, C.gold, face.right ? w : tx, face.right);
      para(sp.text, C.white, tx, w);
      y = Math.max(y, top + FACE) + 4;
    }
    // the talk alone (the user's: no list of those heard before)
    POR.speeches(id).forEach(speech);
    var max = Math.max(0, y - view);
    state.scroll.talk = Math.max(0, Math.min(max, state.scroll.talk || 0));
    cx.save(); cx.beginPath(); cx.rect(b.x - 2, y0, b.w + 4, view); cx.clip();
    items.forEach(function (it) {
      var yy = y0 + it.y - state.scroll.talk;
      if (it.face) {
        if (yy > y0 + view || yy + FACE < y0) return;
        // a 100-pixel face in 40 page pixels (80-160 screen pixels): smoothed, unlike the 8 px font
        cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high';
        cx.drawImage(it.face, FACE_SRC[0], FACE_SRC[1], FACE_SRC[2], FACE_SRC[3], b.x + it.x, yy, FACE, FACE);
        cx.imageSmoothingEnabled = false;
        return;
      }
      if (yy < y0 - lh || yy > y0 + view) return;
      txt(it.s, b.x + it.x, yy, it.c, it.right ? 'right' : undefined);
    });
    cx.restore();
    scrollHit('talk', b.x - 2, y0, b.w + 4, view, max);
  }

  // ---- scrolling by drag
  var drag = null;
  function scrollHit(key, x, y, w, h, max) { hits.push({ x: x, y: y, w: w, h: h, scroll: key, max: max }); }
  // A row or card part-scrolled out of its list takes taps only where it shows. Until 0.26 a DROPS card scrolled up
  // past the list's top kept its whole box, over the header and the tabs, and took the taps meant for them.
  function clipHit(h, top, height) {
    var y1 = Math.max(h.y, top), y2 = Math.min(h.y + h.h, top + height);
    if (y2 <= y1) return;
    h.y = y1; h.h = y2 - y1;
    hits.push(h);
  }
  // How far a finger may move and still tap (0.26): 8 CSS pixels (dp), Android's touch slop, in page pixels. It was
  // 3 page pixels (about 4.5 dp on the Duo), so a tap that wobbled became a little drag and did nothing.
  function slop() { return Math.max(3, 8 * (window.devicePixelRatio || 1) / S); }

  function backdrop() {
    var g = cx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, css(C.fill)); g.addColorStop(1, css(C.dark));
    cx.fillStyle = g; cx.fillRect(0, 0, W, H);
  }

  function draw() {
    hits = [];
    cx.imageSmoothingEnabled = false;
    backdrop();
    if (!state.loaded) { txt(state.error || 'READING THE ROM...', W / 2, H / 2 - 4, C.silver, 'center'); return; }
    if (end.open && end.compact) { drawEndSmall(); return; }   // 0.44: saved, in WIDE SINGLE SCREEN's small box
    if (end.open) { drawEnd(); return; }   // THE END takes the whole page
    var r = state.ram;
    // the tabs: the game's title plates, the page's own lit; after an ending, THE END too (0.16). Always the plain
    // plate (0.19, the user's): ART.plate drops the scroll ends only where a label is too long for them, so at
    // ORIGINAL's width MASTERY and QUESTS were plain and DROPS and TALK ornate
    // 0.39: in a boss fight none: the boss page takes the panel, a BOSS FIGHT plate where the tabs stand
    var shopping = !!(r && state.shopView && r.mode === SHOP), fighting = bossShown();
    var tabs = fighting ? [] : TABS.slice();
    if (!fighting && ended()) tabs.push(['end', 'THE END']);
    var pw = Math.floor((W - 8) / Math.max(1, tabs.length));
    var fy = 4 + TH + 4;   // the frame's top, under the tabs (TAB SIZE; 24 until 0.25)
    if (fighting) {
      var title = boss.list.length ? 'BOSS FIGHT' : 'FIGHT OVER';
      if (state.art) ART.plate(cx, 4, 4, W - 8, title, true, TH);
      else txt(title, W / 2, 4 + Math.floor((TH - 8) / 2), C.white, 'center');
    }
    tabs.forEach(function (t, i) {
      var on = state.tab === t[0] && !shopping;
      cx.globalAlpha = on ? 1 : 0.55;
      if (state.art) ART.plate(cx, 4 + i * pw, 4, pw - 2, t[1], true, TH);
      else txt(t[1], 4 + i * pw + pw / 2, 4 + Math.floor((TH - 8) / 2), on ? C.white : C.dim, 'center');
      cx.globalAlpha = 1;
      // the tap band (0.26): the tab's whole column from the page's top edge to halfway down the frame's top
      // border (48 dp at least, but short of the page's text 18 below the frame's top), the first and last out to
      // the page's sides; above every other tap (top) and acting on the finger going down, so it never turns into a
      // scroll of the list below
      var x0 = i === 0 ? 0 : 4 + i * pw, x1 = i === tabs.length - 1 ? W : 4 + (i + 1) * pw;
      var bandH = Math.min(fy + 14, Math.max(fy + 8, Math.ceil(48 * (window.devicePixelRatio || 1) / S)));
      hits.push({ x: x0, y: 0, w: x1 - x0, h: bandH, top: true, name: 'tab:' + t[0], act: (function (k) { return function () {
        if (k === 'end') { openEnd(true); return; }
        if (k === 'drops' && state.tab === 'drops' && !state.shopView) state.enemyView = -1;   // 0.50: DROPS again: the cards
        state.tab = k; state.shopView = false; localStorage.setItem('pd.tab', k); if (k === 'drops') ensurePlaced();
        if (k === 'talk') talkPick = null;   // TALK tapped: another random pick
      }; })(t[0]) });
    });
    // the page in the ornate frame; a small page (DOMINUS at 3x: 256 x 232) keeps a 2-line text box
    var fixed = false;
    try { fixed = !!(N.fixed && N.fixed()); } catch (e) { fixed = false; }
    var compact = W < 300 || H < 280;
    // TALK has no text box (0.18, the user's): its frame runs to the bottom
    var noBox = !!r && !shopping && !fighting && state.tab === 'talk';
    var fh =Math.floor((H - fy - (noBox ? 4 : compact ? 44 : 52)) / 8) * 8, fw = Math.floor((W - 4) / 8) * 8, fx = Math.floor((W - fw) / 2);
    if (state.art) ART.frame(cx, fx, fy, fw, fh);
    else { cx.strokeStyle = css(C.silver); cx.strokeRect(fx + 0.5, fy + 0.5, fw - 1, fh - 1); }
    var b = { x: fx + 18, y: fy + 18, w: fw - 36, h: fh - 34 };
    help = '';
    if (!r) {
      txt('PORTRAIT OF RUIN', b.x + b.w / 2, b.y + b.h / 2 - 12, C.silver, 'center');
      txt('THE PANEL WAKES WHEN YOU PLAY', b.x + b.w / 2, b.y + b.h / 2 + 2, C.dim, 'center');
      txt('v' + VERSION, b.x + b.w / 2, b.y + b.h / 2 + 16, C.faint, 'center');
    } else if (shopping) drawShop(b);
    else if (fighting) drawBoss(b);
    else if (state.tab === 'mastery') drawMastery(b);
    else if (state.tab === 'quests') drawQuests(b);
    else if (state.tab === 'talk') drawTalk(b, !fixed);
    else drawDrops(b);
    if (noBox) {   // no text box; where the panel can be shut, the game's back button in the page's corner
      if (!fixed) {
        var bb = { x: b.x + b.w - 24, y: b.y + b.h - 24, w: 24, h: 24 };
        if (state.art) ART.backButton(cx, bb.x, bb.y);
        else { cx.strokeStyle = css(C.silver); cx.strokeRect(bb.x + 0.5, bb.y + 0.5, 23, 23); txt('<', bb.x + 12, bb.y + 8, C.white, 'center'); }
        hits.push({ x: bb.x - 4, y: bb.y - 4, w: bb.w + 8, h: bb.h + 8, name: 'back', act: function () { N.panel(false); } });
      }
      return;
    }
    // the text box: the page's help line, and the game's back button (back to the game; none where the
    // panel can't be shut, DOMINUS, whose text then runs the box's width)
    var by = fy + fh + 2, bh = Math.max(24, Math.floor((H - by - 2) / 8) * 8), bw = Math.floor((W - 4) / 8) * 8;
    var btn = state.art ? ART.box(cx, fx, by, bw, bh, !fixed) : null;
    if (!state.art) { cx.strokeStyle = css(C.silver); cx.strokeRect(fx + 0.5, by + 0.5, bw - 1, bh - 1); btn = fixed ? null : { x: fx + bw - 28, y: by + 2, w: 24, h: bh - 4 }; }
    // in a shop holding items Wind's quests still need, the text box warns instead (0.14)
    var warn = shopWarning(r), helpCol = warn ? C.gold : C.white;
    if (warn) help = warn;
    wrap(help, bw - (fixed ? 24 : 52)).slice(0, Math.max(1, Math.floor((bh - 12) / 10))).forEach(function (l, i) { txt(l, fx + 12, by + 8 + i * 10, helpCol); });
    if (btn) hits.push({ x: btn.x - 4, y: btn.y - 4, w: btn.w + 8, h: btn.h + 8, act: function () { N.panel(false); } });
  }

  function at(ev) {
    var bb = cv.getBoundingClientRect();
    return { x: (ev.clientX - bb.left) / bb.width * W, y: (ev.clientY - bb.top) / bb.height * H };
  }
  // the tabs' bands (top) first, then the rest, the last drawn first
  function find(p, scroll) {
    for (var pass = 0; pass < 2; pass++) {
      for (var i = hits.length - 1; i >= 0; i--) {
        var h = hits[i];
        if (!!h.top !== (pass === 0)) continue;
        if (p.x >= h.x && p.x < h.x + h.w && p.y >= h.y && p.y < h.y + h.h && (!!h.scroll === !!scroll)) return h;
      }
    }
    return null;
  }
  // a finger on THE END's signature field draws; points kept as shares of the field, so a kept card draws
  // its signature at any size
  var signing = false;
  function sigPoint(p) {
    var s = end.box && end.box.sig;
    return s ? [Math.max(0, Math.min(1, (p.x - s[0]) / s[2])), Math.max(0, Math.min(1, (p.y - s[1]) / s[3]))] : [0, 0];
  }
  cv.addEventListener('pointerdown', function (ev) {
    var p = at(ev);
    if (end.open && end.view !== 'hall' && !end.saved && hits.some(function (h) { return h.sig && p.x >= h.x && p.x < h.x + h.w && p.y >= h.y && p.y < h.y + h.h; })) {
      signing = true; end.msg = ''; end.sig.push([sigPoint(p)]);
      try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* a test's synthetic pointer */ }
      draw(); return;
    }
    // a tab acts as the finger goes down (0.26, as Shantae's): no wait for the finger to lift, no scroll
    var t = find(p, false);
    if (t && t.top && t.act) { drag = { done: true }; t.act(); draw(); return; }
    var s = find(p, true);
    drag = { p: p, s: s, start: s ? state.scroll[s.scroll] : 0, moved: false };
  });
  cv.addEventListener('pointermove', function (ev) {
    if (signing) { end.sig[end.sig.length - 1].push(sigPoint(at(ev))); draw(); return; }
    if (!drag || drag.done) return;
    var p = at(ev), dy = p.y - drag.p.y;
    if (Math.abs(dy) > slop()) drag.moved = true;
    if (drag.s && drag.moved) { state.scroll[drag.s.scroll] = Math.max(0, Math.min(drag.s.max, drag.start - dy)); draw(); }
  });
  cv.addEventListener('pointerup', function (ev) {
    if (signing) { signing = false; draw(); return; }
    var d = drag; drag = null;
    if (d && (d.moved || d.done)) return;
    // 0.50: what the finger went down on, as Android's own buttons do. Through 0.49 the point it lifted at, so a tap
    // that wobbled (up to the slop, 8 dp) near a row's edge could pick the next quest (docs/touch-targets.md)
    var h = find(d && d.p ? d.p : at(ev), false);
    if (h && h.act) { h.act(); draw(); }
  });
  // a touch the system takes back: nothing held (a drag left set would stop the page's redraws)
  cv.addEventListener('pointercancel', function () { drag = null; if (signing) { signing = false; draw(); } });

  function resize() {
    readTabSize();
    var dpr = window.devicePixelRatio || 1, pw = window.innerWidth * dpr, ph = window.innerHeight * dpr;
    // the page's own pixels: about 360 wide (the game's menus are 256); a whole number of screen pixels each
    S = Math.max(1, Math.floor(pw / 360));
    // a narrow column would leave the 8 px font at 1:1; there, pages of 300-480 page pixels across
    if (pw / S > 480) S = Math.max(1, Math.floor(pw / 300));
    // the app may ask for more (0.11, DOMINUS and the WIDE SINGLE SCREEN drawer on the Duo's 1920 x 1080
    // display: 3, the user found 2 too small to read there); the page then lays out narrower
    var want = 0;
    try { want = N && N.minScale ? +N.minScale() || 0 : 0; } catch (e) { want = 0; }
    if (want > S) S = want;
    W = Math.floor(pw / S); H = Math.floor(ph / S);
    cv.width = W * S; cv.height = H * S;
    cv.style.width = (W * S / dpr) + 'px'; cv.style.height = (H * S / dpr) + 'px';
    cx.setTransform(S, 0, 0, S, 0, 0);
    cx.imageSmoothingEnabled = false;
    draw();
  }

  function ensurePlaced() {
    if (POR.placed || !state.loaded) return;
    setTimeout(function () { try { POR.placeEnemies(); } catch (e) { state.error = 'PLACES: ' + e.message; } draw(); }, 30);
  }

  function boot() {
    try {
      if (!N.romReady || !N.romReady()) { state.error = 'NO ROM YET'; draw(); return; }
      state.loaded = POR.load();
      if (!state.loaded) state.error = POR.error || 'COULD NOT READ THE ROM';
      else readMapTiles();
      if (state.loaded && ART && ART.init()) {
        state.art = true;
        C.white = ART.col.white; C.silver = ART.col.silverHi; C.fill = ART.col.fill; C.dark = [8, 6, 14];
      }
    } catch (e) { state.error = 'ROM: ' + e.message; }
    draw();
    setTimeout(ensurePlaced, 400);
  }
  window.romChanged = function () { state.loaded = false; POR.placed = false; boot(); };
  // opened: TALK picks again (in a boss fight the boss page is the panel). Shut by hand, a panel BOSS opened stays
  // the player's: not shut again when the fight ends (0.38)
  window.onPanel = function (open) {
    if (open) { talkPick = null; poll(); draw(); }
    else boss.auto = false;
  };
  window.relayout = function () { resize(); };   // the app's layout changed (Native.minScale may differ)
  // for tests (tests/linktest.py): pick a quest or a card as a tap would; pretend to change place
  window.__test = {
    quest: function (k) { state.quest = k; state.scroll.detail = 0; draw(); },
    card: function (id) { state.tab = 'drops'; state.dropSel = id; poll(); draw(); },
    place: function (area, sector) { poll(); if (state.ram) { state.ram.area = area; state.ram.sector = sector; } draw(); },
    // THE END (tests/endcard/endtest.py): a poll now, its state, a tap on a named button or tab, where things are
    poll: function () { poll(); draw(); },
    // TALK's pick (tests/talk), the talk the tab shows (the random one too) and its speeches' portraits
    talk: function () {
      var t = talkNow(state.ram);
      if (t) { t.shown = t.id >= 0 ? t.id : randomTalk(t, state.ram); t.faces = POR.speeches(t.shown).map(function (sp) { return sp.portrait; }); }
      return t;
    },
    // DROPS' cards with each drop and whether HELD DROPS IN GREEN marks it (0.34, tests/lastkill)
    marks: function () {
      var m = markHeld();
      return dropsList.map(function (e) {
        return { id: e.id, drops: [e.drop1, e.drop2].map(function (g) { return [g, m && holds(state.ram, g)]; }) };
      });
    },
    // every item held, as the shop view lists it (tests/textcheck/items7.sh)
    held: function () {
      poll();
      return heldItems(state.ram).map(function (e) {
        return { name: e.name, n: e.n, kind: POR.items[e.g].kind, mark: e.need ? (e.need.keep ? 'KEEP' : 'QUEST') : '' };
      });
    },
    end: function () {
      return { open: end.open, manual: end.manual, shut: end.shut, inEnd: end.inEnd, view: end.view, saved: end.saved,
               strokes: end.sig.length, msg: end.msg, hall: loadHall().length, ended: ended(), snap: end.snap, auto: end.auto,
               hallAt: end.hallAt, compact: end.compact };
    },
    tap: function (name) {
      for (var i = hits.length - 1; i >= 0; i--) if (hits[i].name === name && hits[i].act) { hits[i].act(); draw(); return true; }
      return false;
    },
    names: function () { return hits.filter(function (h) { return h.name; }).map(function (h) { return h.name; }); },
    // 0.26 (tests/tabtap): every tap and drag area in CSS pixels, the page's state, a list scrolled to v (its max back)
    hits: function () {
      var bb = cv.getBoundingClientRect(), k = bb.width / W;
      return hits.map(function (h) {
        return { name: h.name || '', top: !!h.top, scroll: h.scroll || '', act: !!h.act, card: h.card === undefined ? -1 : h.card,
                 r: [bb.left + h.x * k, bb.top + h.y * k, h.w * k, h.h * k] };
      });
    },
    // BOSS (0.38, tests/boss/bosspage.py): the fight as the page holds it, the tip for it, the page shown, the hint
    // shown (0.39)
    boss: function () {
      var t = bossTip(boss.list.length ? boss.list : boss.last, state.ram);
      return { on: boss.on, shown: bossShown(), hint: boss.hint, auto: boss.auto, gone: boss.gone,
               list: boss.list, last: boss.last, tip: t.tip, note: t.note, help: help };
    },
    // every tip (keys: the enemy id in decimal, or a fight's name), for a test to see each is reached
    bossTips: function () { return BOSS_TIPS; },
    // PLANNER (0.47, tests/planner/plantest.js): the target and its count as the page holds them, what's held of it,
    // and its enemies' odds (the first the pin's line)
    plan: function () {
      return { g: plan.g, kills: plan.kills, held: plan.held, got: plan.got, native: planNative(),
               tab: state.tab, help: help, heldNow: heldCount(state.ram, plan.g), dropSel: state.dropSel, enemyView: state.enemyView,
               odds: plan.g >= 0 ? targetOdds(plan.g).map(function (x) { return { id: x.e.id, pct: x.pct, avg: x.avg, nine: x.nine, here: x.here }; }) : [] };
    },
    // 0.52: TRACK tapped on drop g (as a tap on its bar would; -1: STOP)
    track: function (g) { if (g < 0) setTarget(-1); else track(g); draw(); return help; },
    // 0.50: an enemy's page opened as a tap on its card would (-1: back to the cards)
    enemyOpen: function (id) { state.tab = 'drops'; state.shopView = false; if (id < 0) state.enemyView = -1; else enemyOpen(id); draw(); return help; },
    state: function () {
      return { tab: state.tab, scroll: JSON.parse(JSON.stringify(state.scroll)), dropSel: state.dropSel, quest: state.quest,
               TH: TH, S: S, W: W, H: H, slop: slop(), lastKill: state.lastKill, help: help,
               enemyView: state.enemyView,
               drops: dropsList.map(function (e) { return e.id; }) };
    },
    scroll: function (key, v) {
      state.scroll[key] = v; draw();
      var m = 0; hits.forEach(function (h) { if (h.scroll === key) m = h.max; });
      return m;
    },
    layout: function () {
      var bb = cv.getBoundingClientRect(), k = bb.width / W;
      function css(a) { return a ? [bb.left + a[0] * k, bb.top + a[1] * k, a[2] * k, a[3] * k] : null; }
      var btn = hits.filter(function (h) { return h.name && /^(clear|save|cards|close|back|prev|next)$/.test(h.name); })
                    .map(function (h) { return { name: h.name, r: css([h.x, h.y, h.w, h.h]) }; });
      return { sig: css(end.box && end.box.sig), date: css(end.box && end.box.date), btns: btn, vw: innerWidth, vh: innerHeight, W: W, H: H, S: S,
               small: css(end.box && end.box.small), time: css(end.box && end.box.time) };
    }
  };

  window.addEventListener('resize', resize);
  resize();
  boot();
  setInterval(function () { if (state.loaded && !window.__stopPoll) { poll(); if (!drag) draw(); } }, 250);
})();
