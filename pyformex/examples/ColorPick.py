#
##
##  SPDX-FileCopyrightText: © 2007-2023 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.4  (Thu Nov 16 18:07:39 CET 2023)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: https://pyformex.org
##  Project page: https://savannah.nongnu.org/projects/pyformex/
##  Development: https://gitlab.com/bverheg/pyformex
##  Distributed under the GNU General Public License version 3 or later.
##
##  This program is free software: you can redistribute it and/or modify
##  it under the terms of the GNU General Public License as published by
##  the Free Software Foundation, either version 3 of the License, or
##  (at your option) any later version.
##
##  This program is distributed in the hope that it will be useful,
##  but WITHOUT ANY WARRANTY; without even the implied warranty of
##  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
##  GNU General Public License for more details.
##
##  You should have received a copy of the GNU General Public License
##  along with this program.  If not, see http://www.gnu.org/licenses/.
##
"""ColorPick

This example shows a custom colormap and allows the user to pick a color
and retrieve its name and value. Currently it only
"""

_level = 'normal'
_topics = ['color']
_techniques = ['color', 'colormap', 'pick']

from pyformex.gui.draw import *
from pyformex import colors
from pyformex.globalformat import floatformat, intformat

import math

def print_color(i):
    color = colornames[i]
    if i < len(colors.PF_colors):
        c = colors.PF_colors[color]
    else:
        c = colors.X11_colors[color]
    printc(twosquares, end='', color=c.web)
    with floatformat('.4f'):
        c1 = f"Color({c.red:.4f}, {c.green:.4f}, {c.blue:.4f})"
    with intformat('3'):
        c2 = f"RGB={tuple(c.RGB)}"
    print(f"{c1}, {c2}, web={c.web!r}, name={color!r}")

def report_color(self):
    try:
        i = self.picked[0][0]
        print_color(i)
    except Exception as e:
        print(e)
        pass

def simulate_pick(rect=None):
    """Create the events for picking the specified rectangle"""
    events = pf.canvas.mouse_click_events((200, 200), 'left')
    pf.canvas.events.extend(events)
    events = pf.canvas.mouse_click_events((240, 230), 'left')
    pf.canvas.events.extend(events)
    events = pf.canvas.mouse_click_events((200, 200), 'right')
    pf.canvas.events.extend(events)


def run():
    clear()
    flatwire()
    csets = color.colorsets()
    print(csets)
    res = askItems([_I('coll', choices=color.colorsets(), itemtype='hradio')])
    print(res)
    return
    colornames = color.colornames
    colormap = np.concatenate([colorArray(colors.PF_colors.values()),
                               colorArray(colors.X11_colors.values())])
    maxlen = max(len(color) for color in colornames)
    twosquares = "\u2B1B" * 2 + ' '

    return
    npf = len(colors.PF_colors)
    nx11 = len(colors.X11_colors)
    ncolors = len(colornames)
    ny = math.ceil(math.sqrt(ncolors / pf.canvas.aspect))
    nx = math.ceil(ncolors / ny)
    print(f"{npf=}, {nx11=}, {ncolors=}, {nx=}, {ny=}, {nx*ny=}")
    print(f"{colormap.shape=}")
    M = Mesh(eltype='quad4').scale(pf.canvas.aspect, 0).subdivide(nx, ny)
    M.setProp('range')
    print(M.shape)
    print(M.prop)
    iblack = colornames.index('black')
    M.prop[M.prop >= ncolors] = iblack
    draw(M, colormap=colormap)
    if pf.GUI.runallmode:
        # Start an autopick function
        t = Timer(2, simulate_pick)
    pick('element', func=report_color, prompt=
         'Pick any color to show its name and value (ESC or right mouse to stop)')


if __name__ == '__draw__':
    run()

# End
