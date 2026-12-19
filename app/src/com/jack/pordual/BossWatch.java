package com.jack.pordual;

/** BOSS HP (0.38; the user: "When in a boss room, can we have the boss HP bar pop up and a tip on how to defeat
 *  them"): which bosses are being fought and their HP, read from the game's memory. Plain Java (no Android), tested
 *  on the PC's JVM over RAM dumps of every boss fight (tests/boss). Addresses are USA's (RAM-MAP.md "Bosses");
 *  Europe's are 0x3520 on (`shift`), as the panel's.
 *
 *  What the desktop driver showed in every fight (tests/boss/README.md):
 *  - The game's entity slots are 0x160 bytes from 0x020FC500; the room's own entities (those its entity list places,
 *    the boss among them) take slots 0x31-0x80. What a boss throws or calls up (Dagon's tadpoles at 100 HP, a copy
 *    of Loretta, Medusa's snakes) goes in 0x81 on: never read.
 *  - A boss is a slot with the boss's enemy id at +0x132 (0x81-0x9A), its own code at +0 (an overlay's, 0x022xxxxx;
 *    Dullahan's armour pieces and Balore's, Gergoth's and Aguni's parts run arm9 code and carry the id too) and
 *    +0x120 bit 0x80 (alive) or 0x40 (dying: the HP reached 0 and 0x80 went). Its HP is +0x128; it has no max HP.
 *  - One boss may be several such slots. Those with +0x133 = 0 count if there are any (Legion's shell of bodies is 1,
 *    500 HP each, around its core; Abaddon's locusts are 1); Loretta, and Death beside Dracula, are 1 alone.
 *    Slots with different code are one boss's parts, its HP the lowest (Keremet: the cauldron keeps 666 while he
 *    loses his); slots with the same code are that many bosses (the Nest of Evil's two Creatures).
 *  - Global flags (0x0211174C) bit 0x2 is set in a boss's room from the moment you walk in (0x83 as the room loads,
 *    0x2 once the fight is on, still there after the boss falls while you stay), 0x4 once it's beaten. Without 0x2
 *    nothing is read.
 *  - Full HP is the ROM's (the bestiary's) but for four bosses the game sets apart as they start: Death in the
 *    Tower of Death 3333 (4444), Stella there 1875 (2500), the Nest of Evil's Doppelganger 2000 and twice the player's
 *    max HP (0.56: 4000 only at the 1000 of a finished Jonathan file; through 0.55 always taken as that) and Fake
 *    Grant 3500 (3800). A state loaded mid-fight still gets the right full bar. Where a boss is seen above that (a
 *    fight not seen in the tests, as the Boss Rush), the highest HP seen this fight is full. */
final class BossWatch {
    /** Main RAM reads; null or short when the game isn't running. Addresses are the game's own (shifted already). */
    interface Ram { byte[] read(int addr, int len); }

    static final int FLAGS = 0x0211174C, FIGHT = 0x2;
    static final int AREA = 0x02111785, SECTOR = 0x02111A32, PLAYER_MAX = 0x0211216E;   // u16, the pair's max HP
    static final int ENTS = 0x020FC500, SIZE = 0x160, FIRST_SLOT = 0x31, SLOTS = 0x50;   // slots 0x31-0x80
    static final int FIRST = 0x81, LAST = 0x9A, MAX_BARS = 3;
    /** Where the Europe game keeps what USA has at these addresses (RAM-MAP.md: 0x020F61B0 to past 0x02122C00). */
    static final int EU_SHIFT = 0x3520;

    /** The bosses' names, 0x81-0x9A (the ROM's English names). */
    static final String[] NAMES = {
        "BALORE", "GERGOTH", "ZEPHYR", "AGUNI", "ABADDON", "DOPPELGANGER", "FAKE TREVOR", "FAKE GRANT", "FAKE SYPHA",
        "DULLAHAN", "BEHEMOTH", "KEREMET", "ASTARTE", "LEGION", "DAGON", "DEATH", "STELLA", "LORETTA", "BRAUNER",
        "THE CREATURE", "WEREWOLF", "MEDUSA", "MUMMY MAN", "WHIP'S MEMORY", "DRACULA", "TRUE DRACULA" };
    /** Their HP in the ROM's enemy data (DNA +0x0E; research/por-research-notes.md, the same in both releases). */
    static final int[] HP = {
        3000, 3800, 3210, 4000, 5000, 2000, 3800, 3800, 3200, 600, 800, 666, 1500, 2000, 1800, 4444, 2500, 2500, 6000,
        4000, 4500, 3500, 4500, 5000, 6666, 6666 };

    /** Full HP for boss `id` fought in `area`/`sector` (seen in the driver as each fight starts, tests/boss). */
    static int fullHp(int id, int area, int sector, int playerMax) {
        if (id == 0x90 && area == 0 && sector == 7) return 3333;    // Death, the Tower of Death
        if (id == 0x91 && area == 0 && sector == 8) return 1875;    // Stella, before the Master's Keep
        if (id == 0x86 && area == 9) return 2000 + 2 * playerMax;   // the Nest of Evil's Doppelganger
        if (id == 0x88 && area == 9) return 3500;                   // Fake Grant
        return HP[id - FIRST];
    }

    final int shift;
    BossWatch(int shift) { this.shift = shift; }

    /** This frame's bosses (at most MAX_BARS), in the order first seen: a key per boss (id | instance << 8: the
     *  second Creature is 0x194), ids, HP, full HP. Empty arrays for none. Replaced whole each frame. */
    int[] keys = new int[0], ids = new int[0], hp = new int[0], max = new int[0];
    private final java.util.HashMap<Integer, Integer> seen = new java.util.HashMap<Integer, Integer>();   // key: highest HP
    private final java.util.ArrayList<Integer> order = new java.util.ArrayList<Integer>();

    /** Reads the fight; returns true if the bosses changed (who, HP or full HP). */
    boolean frame(Ram ram) {
        byte[] f = ram.read(FLAGS + shift, 4);
        if (f == null || f.length < 4 || (u32(f, 0) & FIGHT) == 0) return clear();
        byte[] a = ram.read(AREA + shift, 1), s = ram.read(SECTOR + shift, 1);
        byte[] e = ram.read(ENTS + shift + FIRST_SLOT * SIZE, SLOTS * SIZE);
        if (a == null || a.length < 1 || s == null || s.length < 1 || e == null || e.length < SLOTS * SIZE) return clear();
        int area = a[0] & 0xFF, sector = s[0] & 0xFF, playerMax = -1;
        // key: HP, in the order new bosses join (by id, then a boss's own alike: THE CREATURE 2 after THE CREATURE 1)
        java.util.LinkedHashMap<Integer, Integer> hpNow = new java.util.LinkedHashMap<Integer, Integer>();
        int[] at = new int[SLOTS];
        for (int id = FIRST; id <= LAST; id++) {
            int n = 0, n0 = 0;   // this id's slots (their offsets in e), how many of type 0
            for (int k = 0; k < SLOTS; k++) {
                int o = k * SIZE;
                if ((e[o + 0x132] & 0xFF) != id) continue;
                int code = u32(e, o);
                if (code < 0x02200000 || code >= 0x02400000) continue;   // a piece run by the game's common code
                if ((u16(e, o + 0x120) & 0xC0) == 0) continue;           // neither alive nor dying
                at[n++] = o;
                if (e[o + 0x133] == 0) n0++;
            }
            if (n == 0) continue;
            int m = 0;   // the slots that count: type 0 if any
            for (int j = 0; j < n; j++) if (n0 == 0 || e[at[j] + 0x133] == 0) at[m++] = at[j];
            boolean oneCode = true;
            for (int j = 1; j < m; j++) if (u32(e, at[j]) != u32(e, at[0])) oneCode = false;
            if (oneCode) {   // one boss, or that many alike
                for (int j = 0; j < m; j++) hpNow.put(id | j << 8, u16(e, at[j] + 0x128));
            } else {         // one boss's parts: the lowest
                int low = Integer.MAX_VALUE;
                for (int j = 0; j < m; j++) low = Math.min(low, u16(e, at[j] + 0x128));
                hpNow.put(id, low);
            }
        }
        // the order: bosses already shown keep their place, new ones after them; at most MAX_BARS
        java.util.ArrayList<Integer> now = new java.util.ArrayList<Integer>();
        for (Integer k : order) if (hpNow.containsKey(k)) now.add(k);
        for (Integer k : hpNow.keySet()) if (!now.contains(k)) now.add(k);
        while (now.size() > MAX_BARS) now.remove(now.size() - 1);
        seen.keySet().retainAll(hpNow.keySet());
        int c = now.size();
        int[] nk = new int[c], ni = new int[c], nh = new int[c], nm = new int[c];
        for (int j = 0; j < c; j++) {
            int k = now.get(j), h = hpNow.get(k), id = k & 0xFF;
            Integer was = seen.get(k);
            int high = was == null ? h : Math.max(was, h);
            seen.put(k, high);
            if (id == 0x86 && playerMax < 0) {
                byte[] p = ram.read(PLAYER_MAX + shift, 2);
                playerMax = p == null || p.length < 2 ? 1000 : u16(p, 0);
            }
            nk[j] = k; ni[j] = id; nh[j] = h; nm[j] = Math.max(fullHp(id, area, sector, playerMax), high);
        }
        order.clear(); order.addAll(now);
        boolean changed = !java.util.Arrays.equals(nk, keys) || !java.util.Arrays.equals(nh, hp) || !java.util.Arrays.equals(nm, max);
        keys = nk; ids = ni; hp = nh; max = nm;
        return changed;
    }

    private boolean clear() {
        boolean had = keys.length > 0;
        keys = new int[0]; ids = new int[0]; hp = new int[0]; max = new int[0];
        order.clear();
        seen.clear();
        return had;
    }

    static String name(int id) { return id >= FIRST && id <= LAST ? NAMES[id - FIRST] : "BOSS"; }

    /** The bars' names: a boss fought with others of its kind gets its number (THE CREATURE 1, THE CREATURE 2). */
    String[] names() {
        String[] out = new String[keys.length];
        for (int j = 0; j < keys.length; j++) {
            int alike = 0;
            for (int i : ids) if (i == ids[j]) alike++;
            out[j] = name(ids[j]) + (alike > 1 ? " " + ((keys[j] >> 8) + 1) : "");
        }
        return out;
    }

    /** The bosses as JSON for the panel: [{"id":138,"n":0,"hp":450,"max":600},...]. */
    String json() {
        StringBuilder b = new StringBuilder("[");
        for (int j = 0; j < keys.length; j++) {
            if (j > 0) b.append(',');
            b.append("{\"id\":").append(ids[j]).append(",\"n\":").append(keys[j] >> 8).append(",\"hp\":").append(hp[j])
             .append(",\"max\":").append(max[j]).append('}');
        }
        return b.append(']').toString();
    }

    static int u16(byte[] b, int o) { return (b[o] & 0xFF) | (b[o + 1] & 0xFF) << 8; }
    static int u32(byte[] b, int o) { return (b[o] & 0xFF) | (b[o + 1] & 0xFF) << 8 | (b[o + 2] & 0xFF) << 16 | (b[o + 3] & 0xFF) << 24; }
}
