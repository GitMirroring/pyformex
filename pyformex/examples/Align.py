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
"""Align

Create some objects and align them.

.. metadata
  :level: beginner
  :topics: drawing
  :techniques: align, attrib, Formex
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

def run():
    X = pf.Formex('4:0123')
    X.attrib(color='red')
    Y = X.rotate(30)
    Y.attrib(color='green')
    Z = X.replic2(2, 2)
    Z.attrib(color='blue')

    pg.clear()
    L = [X, Y, Z]
    pg.draw(L)

    pg.pause()
    pg.clear()
    L1 = pf.align(L, '|0-')
    pg.draw(L1)

    pg.pause()
    pg.clear()
    L1 = pf.align(L, '|--')
    pg.draw(L1)

    pg.pause()
    pg.clear()
    L1 = pf.align(L, '|--', offset=(0.2, 0., 0.))
    pg.draw(L1)

    pg.pause()
    pg.clear()
    L1 = pf.align(L, '|--', offset=(0.2, 1., -2.))
    pg.draw(L1)

if __name__ == '__draw__':
    run()
# End
