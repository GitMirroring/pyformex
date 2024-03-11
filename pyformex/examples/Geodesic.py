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
"""Geodesic Dome


.. metadata
  :level: beginner
  :topics: geometry, domes
  :techniques: dialog, color
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem




def run():
    pg.clear()
    pg.view('front')

    m=n=6
    f=0.8
    res = pg.askItems([
        _I('m', m),
        _I('n', n),
        _I('f', f),
    ])
    if not res:
        return

    m = res['m']
    n = res['n']
    f = res['f']

    v=0.5*np.sqrt(3.)
    a = pf.Formex([[[0, 0], [1, 0], [0.5, v]]], 1)
    aa = pf.Formex([[[1, 0], [1.5, v], [0.5, v]]], 2)
    pg.draw(a+aa)
    pg.sleep(1)

    d = a.replic2(m, min(m, n), 1., v, bias=0.5, taper=-1)
    dd = aa.replic2(m-1, min(m-1, n), 1., v, bias=0.5, taper=-1)
    pg.clear()
    pg.draw(d+dd)
    pg.sleep(1)

    e = (d+dd).rosette(6, 60, around=[m*0.5, m*v, 0])
    pg.draw(e)
    pg.sleep(1)

    g = e.mapd(2, lambda d: f*np.sqrt((m+1)**2-d**2), e.center(), [0, 1])
    pg.clear()
    pg.draw(g)

if __name__ == '__draw__':
    run()
# End
