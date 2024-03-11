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
"""Mesh

This example illustrates some of the powerful methods provided by the
**Mesh** class. The example constructs a 2D or 3D (selectable by the user)
mesh by extruding a point into a line, the line into a surface, and in case
of a 3D structure, the surface into a volume.

In a sequence of steps, the example then draws the following geometries with
element numbers included:

- the extruded geometry,
- all the edges of all elements,
- the unique edges,
- all the faces of all elements,
- the unique faces,
- the border (in the 3D case, this is a set of faces, in the 2D case it is a
  set of lines.

At each step the number of elements is printed.

Remark
......
The script pauses at each step.
The user should click the **STEP** button to move the the next step, or the
**CONTINUE** button to move to the end of the script.

Script
......
Notice how the same script with the same methods is working for both the 2D
and the 3D cases.

Exercises
.........
1. Make this script also work for the 1D case.


.. metadata
  :level: beginner
  :topics: geometry, mesh
  :techniques: extrude, border, pause
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

def run():
    pg.clear()
    pg.smoothwire()
    pg.transparent()

    n = 3, 2, 5
    a = pf.Formex(pf.origin())

    res = pg.ask("Choose the model:", ["None", "2D", "3D", "Help"])
    if res == "None":
        return
    if res == "Help":
        pg.showDoc()
        return

    pg.showInfo("At each step, press Play/Step to continue")

    ndim = int(res[0])

    if ndim == 2:
        pg.view('front')
    else:
        pg.view('iso')

    for i in range(ndim):
        a = a.extrude(n[i], i)

    pg.draw(a)
    pg.drawNumbers(a)

    pg.clear()
    m = a.toMesh().setProp(1)
    pf.PF.update({'mesh': m})
    pg.draw(m)
    pg.drawNumbers(m)
    pg.pause(msg="%s elements" % m.nelems())


    pg.flat()
    e = pf.Mesh(m.coords, m.getLowerEntities(1)).setProp(2)
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    pg.pause(msg="%s edges" % e.nelems())

    e = pf.Mesh(m.coords, m.edges).setProp(2)
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    pg.pause(msg="%s unique edges" % e.nelems())

    pg.smoothwire()
    e = pf.Mesh(m.coords, m.getLowerEntities(2)).setProp(3)
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    pg.pause(msg="%s faces" % e.nelems())

    e = pf.Mesh(m.coords, m.faces).setProp(3)
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    pg.pause(msg="%s unique faces" % e.nelems())

    e = pf.Mesh(m.coords, m.getBorder()).setProp(4)
    pf.PF.update({'border': e})
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    pg.pause(msg="%s border elements" % e.nelems())

    pg.clear()
    m = m.setProp(np.arange(m.nelems()))
    pg.draw(m)
    pg.drawNumbers(m)
    pg.pause(msg="mesh with properties")

    e = m.getBorderMesh()
    pg.clear()
    pg.draw(e)
    pg.drawNumbers(e)
    print("border elements inherit the properties")

if __name__ == '__draw__':
    run()
# End
