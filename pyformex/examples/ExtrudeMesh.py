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

"""ExtrudeMesh

This example illustrates Mesh extrusion using quadratic elements.

First, a Mesh is created consisting of a single point.
The point is extruded in the x-direction, resulting in a line.
The line is further extruded in y-direction to yield a quadratic surface.
A final extrusion in the z-direction delivers a quadratic volume.

.. metadata
  :level: beginner
  :topics: mesh
  :techniques: extrude, quadratic
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem






def run():
    pg.clear()

    nx, ny, nz = 5, 3, 4
    #nx,ny,nz = 3,2,2
    degree = 2           # create quadratic extrusions, change to 1 for linear
    serendipity = False
    show3Dbyborder = False
    noise = 0.0          # set nonzero to add some noise to the coordinates
    sleep = 0
    central = nx//2 + ny//2 * nx + nz//2 * ny * nx

    pg.smoothwire()
    pg.view('iso')
    pg.delay(0)

    a = pf.Formex([0., 0., 0.]).toMesh()   # a point pf.at.the origin
    print(a.elName())
    pg.draw(a, color='black')

    pg.delay(sleep)

    b = a.extrude(nx, 0, degree=degree)  # point extruded to quadratic line
    print(b.elName())
    pg.draw(b.coords, wait=False)
    pg.draw(b, color='red')

    c = b.extrude(ny, 1, degree=degree)  # line extruded to quadratic surface
    if serendipity:
        c = c.convert('quad8')  # .compact()
    print(c.elName())
    pg.draw(c.coords, wait=False)
    pg.draw(c, color='blue')
    #return

    #c1 = c.trl(2,1.)
    #d = c.connect(c1,degree=2)

    #d = d.convert('hex20')
    d = c.extrude(nz, 2, degree=degree)  # surface extruded to quadratic volume
    d = d.compact()
    print(d.elName())
    pg.clear()
    pg.draw(d.coords, wait=False)
    #drawNumbers(d.coords)
    pg.draw(d, color='yellow', bkcolor='black')

    if noise:
        e = d.addNoise(noise)
        pg.draw(e.coords, wait=False, clear=True)
        pg.draw(e, color='cyan')

    pg.drawNumbers(d)
    print("central = %s" % central)
    d.setProp(7)
    d.prop[central] = 0
    adj = [d.adjacency(i) for i in range(3)]
    # color the face adjacent elements blue
    a = adj[2][central]
    a = a[a>=0]
    d.prop[a] = 3
    # color the node but not face adjacent elements cyan
    a = adj[0].symdiff(adj[2])[central]
    a = a[a>=0]
    d.prop[a] = 4
    # color the node but not edge adjacent elements red
    a = adj[0].symdiff(adj[1])[central]
    a = a[a>=0]
    d.prop[a] = 1
    pg.clear()
    pg.draw(d.getBorderMesh())
    pf.PF.update({'ExtrudeMesh': d})

if __name__ == '__draw__':
    run()
# End
