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
"""Lamella Dome

The lamella dome is a framed dome that has no meridional nor horizontal bars,
but only diagonal bars spiraling downward from the top ring to the bottom
ring.

.. metadata
  :level: beginner
  :topics: geometry, domes
  :techniques: color
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem




def run():
    pg.clear()
    nx=12   # number of modules in circumferential direction
    ny=8    # number of modules in meridional direction
    rd=100  # radius of the sphere cap
    t=50    # slope of the dome at its base (= half angle of the sphere cap)
    a=2     # size of the top opening
    rings=False  # set to True to include horizontal rings
    e1 = pf.Formex([[[0, 0], [1, 1]]], 1).rosette(4, 90).translate([1, 1, 0])  # diagonals
    e2 = pf.Formex([[[0, 0], [2, 0]]], 0)  # border
    f1 = e1.replicm((nx, ny), (2, 2))
    if rings:
        f2 = e2.replicm((nx, ny+1), (2, 2))
    else:
        f2 = e2.replicm((nx, 2), (2, 2*ny))
    g = (f1+f2).translate([0, a, 1]).spherical(scale=[180./nx, t/(2*ny+a), rd], colat=True)
    pg.draw(e1+e2)

    pg.draw(f1+f2)

    pg.clear()
    pg.draw(g)

if __name__ == '__draw__':
    run()
# End
