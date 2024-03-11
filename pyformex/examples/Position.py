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
"""Position

Position an object A thus that its three points X are aligned with the
three points X of object B.

.. metadata
  :level: beginner
  :topics: geometry
  :techniques: position
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

def drawObjectWithName(obj, name):
    """Draw an object and show its name at the center"""
    pg.drawText(name, obj.center(), size=40)
    pg.draw(obj)

def drawPointsNumbered(pts, color, prefix):
    """Draw a set of points with their number"""
    pg.draw(pts, color=color, ontop=True, nolight=True)
    pg.drawNumbers(pf.Coords(pts), prefix=prefix)


def run():
    pg.clear()
    pg.smoothwire()

    # The object to reposition
    A = pf.Formex('4:0123', 1).replic2(6, 3)
    # The object to define the position
    B = pf.Formex('3:016', 2).replic2(4, 4, taper=-1).trl(0, 7.)

    drawObjectWithName(A, 'Object A')
    drawObjectWithName(B, 'Object B')

    #define matching points

    X = A[0, [0, 3, 1]]
    drawPointsNumbered(X, 'red', 'X')

    Y = B[3, [1, 2, 0]]
    Y[2] = Y[0].trl([0., 1., 1.])
    drawPointsNumbered(Y, 'green', 'Y')
    pg.zoomAll()

    pg.pause()

    # Reposition A so that X are aligned with Y
    C = A.position(X, Y)
    pg.draw(C, color='blue')
    pg.zoomAll()

if __name__ == '__draw__':
    run()
# End
