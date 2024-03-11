#
##
##  SPDX-FileCopyrightText: © 2007-2024 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.5  (Thu Feb  8 19:11:13 CET 2024)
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
"""Flare


.. metadata
  :level: beginner
  :topics: geometry
  :techniques: color, dialog, transform, function
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem


def addFlares(F, dir=[0, 2]):
    """Adds flares at both ends of the structure.

    The flare parameters are hardcoded, a real-life example would
    make them adjustable.
    Returns the flared structure.
    """
    F = F.flare(m/4., -1., dir, 0, 0.5)
    F = F.flare(m/4., 1.5, dir, 1, 2.)
    return F

def run():
    # Some named colors (they should exist in /etc/X11/rgb.txt)
    color_choice = ['red', 'blue', 'orange', 'indianred', 'gold', 'pink', 'orchid', 'steelblue', 'turquoise', 'aquamarine', 'aquamarine1', 'aquamarine2', 'aquamarine3', 'aquamarine4', 'navy blue', 'royal blue']

    # Ask data from the user
    data = [
        _I('m', 36, text='number of cells in longest grid direction'),
        _I('n', 12, text='number of cells in shortes grid direction'),
        _I('f0', True, text='add flares on rectangle'),
        _I('f1', False, text='add flares on cylinder'),
        _I('f2', False, text='add flares on torus'),
        _I('geom', 'cylinder', itemtype='radio', choices=['rectangle', 'cylinder', 'torus'], text='geometry'),
        _I('color0', 'red', choices=color_choice),
        _I('color1', 'blue', choices=color_choice),
        ]
    res = pg.askItems(data)
    if not res:
        return

    # Add the returned data to the global variables
    globals().update(res)

    # Construct the geometry
    F = pf.Formex('3:.12.34', [0, 1]).replicm((m, n))
    if f0:
        F = addFlares(F)

    if geom != 'rectangle':
        F = F.translate(2, 1).cylindrical([2, 1, 0], [1., 360./n, 1.])
        if f1:
            F = addFlares(F, dir=[2, 0])
        if geom == 'torus':
            F = F.translate(0, 5).cylindrical([0, 2, 1], [1., 360./m, 1.])
            if f2:
                F = addFlares(F)

    # Draw the structure
    pg.clear()
    pg.view('iso')
    pg.draw(F, colormap=[color0, color1])

if __name__ == '__draw__':
    run()
# End
