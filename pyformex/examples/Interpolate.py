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
"""Interpolate

This examples illustrates the working of the 'interpolate' method.

First, two lines are created, each one consisting of two line segments.
Then new lines are created by interpolating between the two.
Next, an interpolation is created with the element order swapped.
Finally, the lines are subdivided in smaller segments.

.. metadata
  :level: beginner
  :topics: geometry
  :techniques: color, interpolate, subdivide
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem




def run():
    pg.clear()
    pg.flat()

    a = pf.Formex([[[0, 0, 0], [1, 0, 0]], [[1, 0, 0], [2, 0, 0]]]).setProp([1, 2])
    b = pf.Formex([[[0, 1, 0], [1, 1, 0]], [[1, 1, 0], [2, 1, 0]]]).setProp([3, 4])
    print("Two lines")
    pg.draw([a, b])
    pg.drawNumbers(a)
    pg.drawNumbers(b)

    n = 5

    pg.pause()
    c = a.interpolate(b, n)
    print("Interpolate between the two")
    pg.clear()
    pg.draw(c)
    pg.drawNumbers(c)

    pg.pause()
    d = a.interpolate(b, n, swap=True)
    pg.clear()
    print("Interpolate again with swapped order")
    pg.draw(d)
    pg.drawNumbers(d)
    #return

    pg.pause()
    f = c.subdivide(n)
    f.setProp((1, 3))
    pg.clear()
    print("Subdivide the set of lines")
    pg.draw(f)
    pg.drawNumbers(f)


if __name__ == '__draw__':
    run()
# End
