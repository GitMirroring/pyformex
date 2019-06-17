#
##
##  This file is part of pyFormex 1.0.7  (Mon Jun 17 12:20:39 CEST 2019)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2019 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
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

"""
from __future__ import absolute_import, division, print_function


_status = 'checked'
_level = 'beginner'
_topics = ['drawing']
_techniques = ['align', 'attrib', 'Formex']

from pyformex.gui.draw import *

def run():

    X = Formex('4:0123')
    X.attrib(color=red)
    Y = X.rotate(30)
    Y.attrib(color=green)
    Z = X.replic2(2, 2)
    Z.attrib(color=blue)

    clear()
    L = [X, Y, Z]
    draw(L)

    pause()
    clear()
    L1 = align(L, '|0-')
    draw(L1)

    pause()
    clear()
    L1 = align(L, '|--')
    draw(L1)

    pause()
    clear()
    L1 = align(L, '|--', offset=(0.2, 0., 0.))
    draw(L1)

    pause()
    clear()
    L1 = align(L, '|--', offset=(0.2, 1., -2.))
    draw(L1)

if __name__ == '__draw__':
    run()
# End
