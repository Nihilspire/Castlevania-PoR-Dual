#!/usr/bin/env python3
"""mkharness.py MainActivity.java OUT.java: the app's own screen layout code (which view is where, shown or not, in which
order) lifted out of MainActivity by name into a class `Act` that runs on the PC's JVM over the stand-in views of
Fakes.java. The code itself is copied as it is, so LayoutTest runs what the app runs. A member a release doesn't have yet
(`?` below) is left out."""
import re
import sys

src = open(sys.argv[1], encoding='utf-8').read()

# member: the text its declaration starts with (a method, a class or a one-line field)
MEMBERS = ['static final int SCREEN_ORIGINAL', 'static final int WIDE_MAX', 'static final int[] WIDE_FITS', 'static int wideFit(',
    'int wideFitNow(', 'int wideWanted(', 'int wideNow', 'void applyWide(', 'void gameSized(', 'int screenMode(', 'boolean swapped(',
    'boolean gameBelow(', 'boolean dominus(', 'boolean wideSingle(', 'boolean oneDisplay(', 'boolean wideRender(', '?boolean linkOn(',
    '?final StatusPage status', '?boolean statusMode(', '?boolean statusOn(', '?ScreenView sideScreen(', '?boolean noDrawer(', '?int sideFrame(', '?static int[] sideRect(', 'void swapScreens(',
    'int panelScale(', 'static final int PANEL_COLS', 'static int[] compactSize(', 'boolean panelCompact;', 'void setPanelCompact(',
    'void dropCompact(', 'boolean panelFull;', 'void setPanelFull(', 'void dropFull(', 'void sizePanel(', 'void stepBack(',
    'static int[][] dominusRects(', '?static int[][] dominusThree(', 'void arrangeViews(', 'Pane infoPane(', 'final class Pane extends', 'ValueAnimator slide;',
    'void setPanel(', 'void openMenu(', 'void closeMenu(']


def member(decl):
    opt = decl[0] == '?'
    decl = decl.lstrip('?')
    m = re.findall(r'(?m)^    ' + re.escape(decl) + r'.*$', src)
    if not m and opt:
        return ''
    if len(m) != 1:
        sys.exit('mkharness: %d of %r' % (len(m), decl))
    at = src.index('\n' + m[0]) + 1
    line = m[0].split('//')[0].rstrip()
    if line.endswith(';') and '{' not in line.split('=')[0]:
        return m[0] + '\n'
    i, depth = src.index('{', at), 0            # the body: its braces (none of this code has one in a string or comment)
    while True:
        c = src[i]
        depth += (c == '{') - (c == '}')
        i += 1
        if depth == 0:
            return src[at:i] + '\n'


out = ['package com.jack.pordual;', 'import android.animation.ValueAnimator;', 'final class Act extends Base {', '    Act() { act = this; make(); }']
out += [member(d) for d in MEMBERS]
out.append('    void make() { topPane = new Pane(this); lowPane = new Pane(this); topPane.name = "top"; lowPane.name = "low"; }')
out.append('}')
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
