#!/usr/bin/env python3
"""make_dev_app.py APPDIR: turns a copy of app/ into the DEV app (tools/build_dev_apk.sh). The release
sources are never changed: every DEV difference is made here, on the copy, at build time.

- label "PoR Dual DEV" (res/values/strings.xml); the package is renamed to com.jack.pordual.dev by aapt
  (--rename-manifest-package), so it installs beside the release with its own saves;
- Native.dev(god, phase): the dev library's GOD and PHASE (native/porjni.c, core cheats/engine.c, -DPOR_DEV);
- MainActivity: applySettings() passes the `devGod` / `devPhase` prefs (default off) to the core; the
  menu's Host.info() reports them and that this is the dev build;
- the launcher (assets/menu/index.html): DUAL DEV under the title, and in SETTINGS a DEV row for each
  toggle: DEV GOD MODE (HP held at max, hits take nothing) and DEV PHASE (no hit lands: enemies pass
  through you, no knockback). docs/roomscan.md.
- 0.16: either toggle on since the game started sets MainActivity.devUsed, which THE END card shows as its
  DEV mark (LinkBridge.devUsed; the release never sets it)."""
import os
import sys

A = sys.argv[1]


def edit(rel, old, new, count=1):
    p = os.path.join(A, rel)
    s = open(p, encoding='utf-8').read()
    if s.count(old) != count:
        sys.exit('make_dev_app: %s: expected %d of %r, found %d' % (rel, count, old[:60], s.count(old)))
    open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))


edit('res/values/strings.xml', '<string name="app_name">Portrait of Ruin Dual</string>',
     '<string name="app_name">PoR Dual DEV</string>')

edit('src/com/jack/pordual/Native.java', '    static native void border(int style);\n',
     '    static native void border(int style);\n'
     '    /** DEV build only: GOD (HP held at max, hits take nothing) and PHASE (no hit lands on the player). */\n'
     '    static native void dev(boolean god, boolean phase);\n')

edit('src/com/jack/pordual/MainActivity.java', '        Native.border(BORDER_STYLE[borderMode()]);\n',
     '        Native.border(BORDER_STYLE[borderMode()]);\n'
     '        Native.dev(prefs.getBoolean("devGod", false), prefs.getBoolean("devPhase", false));   // DEV build\n'
     '        if (prefs.getBoolean("devGod", false) || prefs.getBoolean("devPhase", false)) devUsed = true;   // THE END\'s mark\n')

edit('src/com/jack/pordual/MainActivity.java', '                o.put("swap", swapped());\n',
     '                o.put("swap", swapped());\n'
     '                o.put("dev", true);\n'
     '                o.put("devGod", prefs.getBoolean("devGod", false));\n'
     '                o.put("devPhase", prefs.getBoolean("devPhase", false));\n')

edit('assets/menu/index.html', "    var html = page === 'ach' ? '' : '<h1>PORTRAIT OF RUIN</h1><h2>DUAL</h2>';",
     "    var html = page === 'ach' ? '' : '<h1>PORTRAIT OF RUIN</h1><h2>DUAL' + (info.dev ? ' DEV' : '') + '</h2>';")

edit('assets/menu/index.html',
     "      s.push(['BACK', function(){ page = 'main'; sel = 0; render(); }]);",
     "      if (info.dev) {   // the DEV build's own row: GOD MODE and PHASE (docs/roomscan.md)\n"
     "        s.push(['DEV GOD MODE: ' + (info.devGod ? 'ON' : 'OFF'), function(){ H.set('devGod', !info.devGod); I(); render(); }]);\n"
     "        s.push(['DEV PHASE: ' + (info.devPhase ? 'ON' : 'OFF'), function(){ H.set('devPhase', !info.devPhase); I(); render(); }]);\n"
     "      }\n"
     "      s.push(['BACK', function(){ page = 'main'; sel = 0; render(); }]);")

edit('assets/menu/index.html', "    foot.textContent = 'v' + info.version + ' · ",
     "    foot.textContent = 'v' + info.version + (info.dev ? ' DEV' : '') + ' · ")
print('make_dev_app: DEV changes made in', A)
