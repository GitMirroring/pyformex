#
##
##  This file is part of pyFormex 2.6  (Wed Aug 11 17:16:04 CEST 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2021 (C) Benedict Verhegghe (bverheg@gmail.com)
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
"""Remesh

This example illustrates remeshing a TriSurface
"""

_status = 'checked'
_level = 'normal'
_topics = ['surface']
_techniques = ['remesh']

from pyformex.gui.draw import *

def run():
    global S, T
    infile = pf.cfg['datadir'] / 'horse.off'
    S = TriSurface.read(infile)
    T = S.remesh_pyacvd(npoints=2000, ndiv=3).removeNonManifold().fixNormals('internal')
    print(T.isClosedManifold())
    print(T)
    layout(2,2)
    i = 0
    for M in (S,T):
        viewport(i)
        i += 1
        clear()
        smoothwire()
        view('xy')
        draw(M)

if __name__ == '__draw__':
    run()
# End
