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
"""Parabolic Tower


.. metadata
  :level: beginner
  :topics: geometry
  :techniques: color
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

def parabolic_tower():
    h = 25.   # height of tower
    h1 = 18.  # height at neck of tower
    r = 10.   # radius at base of tower
    r1 = 5.   # radius at neck of tower
    m = 10    # number of sides at the base
    n = 8     # number of levels
    a = (r-r1)/h1**2; b = -2*a*h1; c = r; d = h/n
    g = lambda i: a*(d*i)**2 + b*d*i + c
    f = np.concatenate([
        [[[g(i), i, i], [g(i+1), i-1, i+1]],
         [[g(i), i, i], [g(i+1), i+1, i+1]],
         [[g(i+1), i-1, i+1], [g(i+1), i+1, i+1]]]
        for i in range(n)])
    F = pf.Formex(f, [3, 0, 1]).replic(m, 2, dir=1)
    T = F.cylindrical(scale=[1, 360./(2*m), d])
    return T

def run():
    pg.reset()
    pg.clear()
    T = parabolic_tower()
    pg.draw(T, view='bottom')

if __name__ == '__draw__':
    run()
# End
