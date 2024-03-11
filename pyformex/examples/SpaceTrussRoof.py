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
"""Double Layer Flat Space Truss Roof


.. metadata
  :level: normal
  :topics: geometry
  :techniques: dialog, animation, color, import, connect, interpolate
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

from pyformex import simple

roof = None

def createRoof():
    global roof

    dx = 180  # Modular size (cm)
    ht = 150  # Deck height
    nx = 14  # number of bottom deck modules in x direction (should be even)
    ny = 14  # number of bottom deck modules in y direction (should be even)
    colht = 560  # Column height
    m = 2        # Column multiplicity: should be an integer divisor of nx and ny
    coldx = m * dx  # column distance (should be a multiple of dx)
    ncx = nx//m + 1  # number of columns in x-direction
    ncy = ny//m + 1  # and in y-direction


    bot = (pf.Formex('l:1').replicm((nx, ny+1)) + pf.Formex('l:2').replicm((nx+1, ny))).scale(dx)
    bot.setProp(3)
    top = (pf.Formex('l:1').replicm((nx+1, ny+2)) + pf.Formex('l:2').replicm((nx+2, ny+1))).scale(dx).translate([-dx/2, -dx/2, ht])
    top.setProp(0)
    T0 = pf.Formex(4*[[[0, 0, 0]]])  # 4 times the corner of the bottom deck
    T4 = top.select([0, 1, nx+1, nx+2])  # 4 nodes of corner module of top deck
    dia = pf.formex.connect([T0, T4]).replicm((nx+1, ny+1), (dx, dx))
    dia.setProp(1)
    col = (pf.Formex([[[0, 0, -colht], [0, 0, 0]]]).replicm((ncx, 2), (m, ny)) + pf.Formex([[[0, m, -colht], [0, m, 0]]]).replicm((2, ncy-2), (nx, m))).scale([dx, dx, 1])
    col.setProp(2)

    roof = top+bot+dia+col


def run():
    pg.reset()
    pg.clear()
    pg.linewidth(1)
    pg.delay(1)

    if roof is None:
        createRoof()

    F = roof.rotate(-90, 0)  # put the structure upright
    pg.draw(F)

    pg.createView('myview1', (30., 0., 0.), True)
    pg.view('myview1', True)


    pg.setDrawOptions({'bbox': 'last'})
    for i in range(19):
        pg.createView('myview2', (i*10., 20., 0.), True)
        pg.view('myview2', True)
        pg.delay(0.1)

    # fly tru
    if pg.ack("Do you want to fly through the structure?"):
        totaltime = 10
        nsteps = 50
        # make sure bottom iz at y=0 and structure is centered in (x,z)
        F = F.centered()
        F = F.translate(1, -F.bbox()[0, 1])
        pg.clear()
        pg.linewidth(1)
        pg.draw(F)
        bb = F.bbox()
        # create a bottom plate
        B = pf.simple.rectangle(1, 1).swapAxes(1, 2).centered().scale(F.sizes()[0]*1.5)
        pg.smooth()
        pg.draw(B, color='slategrey')
        # Fly at reasonable height
        bb[0, 1] = bb[1, 1] = 170.
        ends = pf.Formex([[bb[0]]]).interpolate(pf.Formex([[bb[1]]]), [-0.5, 0.6])
        path = pf.Formex(ends.coords.reshape(-1, 2, 3)).subdivide(nsteps)
        pg.linewidth(2)
        pg.draw(path)
        steptime = float(totaltime)/nsteps
        pg.flyAlong(path, sleeptime=steptime)

if __name__ == '__draw__':
    run()
# End
