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
"""Novation


.. metadata
  :level: normal
  :topics: geometry, surface
  :techniques: dialog, persistence, color
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem



def run():
    pg.reset()

    basechoices = ['Triangles', 'Quadrilaterals']
    renderchoices = pf.canvas.renderModes()
    res = pg.askItems([
        _I('baseGeom', itemtype='radio', choices=basechoices, text='Type of surface element'),
        _I('nbumps', 3, text='Number of bumps'),
        _I('rendermode', 'smoothwire', choices=renderchoices, text='Render mode'),
        _I('transp', False, text='Transparent'),
        _I('bottom', False, text='Add a bottom plate'),
        _I('shrink', False, text='Shrink elements'),
        _I('export', False, text='Export to .stl'),
        ])
    if not res:
        return

    globals().update(res)

    n = 10*nbumps

    if baseGeom == 'Triangles':
        # The base consists of two triangles
        e = pf.Formex([[[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[1, 0, 0], [1, 1, 0], [0, 1, 0]]], 1).replicm((n, n))
    else:
        # The base is one quadrilateral
        e = pf.Formex([[[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]]], 1).replicm((n, n))

    # Novation (Spots)
    s = nbumps+1
    r = n//s
    h = 12
    a = [[r*i, r*j, h]  for j in range(1, s) for i in range(1, s)]

    if bottom:
        # create a bottom
        b = e.reverse()
        #b.setProp(2)

    # create the bumps
    for p in a:
        e = e.bump(2, p, lambda x: np.exp(-0.5*x), [0, 1])

    pg.renderMode(rendermode)
    pg.setDrawOptions({'shrink': shrink})
    if transp:
        pg.transparent(True)
    if bottom:
        pg.draw(b, color='yellow', alpha=1.0)

    pg.draw(e, alpha=0.8)

    if export and checkWorkdir():
        F = e  # + b
        # Create triangles
        G = F.selectNodes([0, 1, 2])
        # If polygones, add more triangles
        for i in range(3, F.nplex()):
            G += F.selectNodes([0, i-1, i])
        pg.clear()
        pg.draw(G)
        from pyformex.filewrite import writeSTL
        writeSTL('novation.stl', G.coords)

if __name__ == '__draw__':
    run()
# End
