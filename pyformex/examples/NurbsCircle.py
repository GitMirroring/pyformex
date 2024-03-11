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
"""NurbsCircle

Draws a number of Nurbs curves that were generated
from the same set of 8 control points (shown in black, numbered 0..7)
placed on the circumference of a square with side length 2.

The following curves are closed (and blended) Nurbs curves of different degree:

  :black: degree 1: linear
  :red: degree 2: quadratic
  :green: degree 3: cubic

The next four curves are unclosed, unblended Nurbs of degree 2, with non-unity
weight factors for the corner points. Allthough these curves are not blended,
they still have continuous derivatives (except for the one with weight 0.)
because of the appropriate position of the control points.

  :blue: weight = sqrt(2)
  :cyan: weight = sqrt(2)/2
  :magenta: weight = 0.25
  :white: weight = 0.

Finally, The dotted yellow curve is created with pf.simple.circle and shows 180
line segments approximately on the circumference of a circle with unit radius.

Notice that the curve with weigths equal to sqrt(2)/2 exactly represents a
circle.

.. metadata
  :level: advanced
  :topics: geometry, curve
  :techniques: nurbs, border
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

from pyformex.plugins.nurbs import Coords4

def drawThePoints(N, n, color=None):
    umin = N.knots[N.degree]
    umax = N.knots[-N.degree-1]
    u = umin + np.arange(n+1) * (umax-umin) / float(n)
    P = N.pointsAt(u)
    pg.draw(P, color=color, marksize=5)

def run():
    pg.clear()
    pg.linewidth(2)
    pg.flat()

    F = pf.Formex([[[1., 0., 0.]], [[1., 1., 0.]]]).rosette(4, 90.)
    pg.draw(F)
    pg.drawNumbers(F)
    pg.zoomAll()
    pg.setDrawOptions(bbox=None)
    pg.showDoc()

    pts = F.coords.reshape(-1, 3)

    pg.draw(pf.simple.circle(2, 4), color='yellow', linewidth=4)

    for degree, c in zip(range(1, 4), range(3)):
        N = pf.NurbsCurve(pts, degree=degree, closed=True)
        pg.draw(N, color=c)
        drawThePoints(N, 16, color=c)

    for w, c in zip([np.sqrt(2.), np.sqrt(2.)/2., 0.25, 0.], [3, 4, 5, 7]):
        wts = np.array([1., w] * 4).reshape(8, 1)
        pts4 = Coords4(pts)
        pts4.deNormalize(wts)
        pts4 = Coords4(np.concatenate([pts4, pts4[:1]], axis=0))
        N = pf.NurbsCurve(pts4, degree=2, closed=False, blended=False)
        pg.draw(N, color=c)
        drawThePoints(N, 16, color=c)


if __name__ == '__draw__':
    run()
# End
