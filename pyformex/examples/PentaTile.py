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
"""PentaTile

This example shows the tiling of a plane with different kind of pentagons.
"""
_level = 'advanced'
_topics = ['geometry']
_techniques = ['formex']

from pyformex.gui import guicore as pg
from pyformex.plugins.polygon import Polygon

nrep = 10

def replicate(F, trl, n):
    return [F.trl(trl*i) for i in range(n)]

def pentagonMann():
    """Creates a single Mann pentagon

    See http://www.huffingtonpost.com/2015/08/18/historic-tile-discovery-gives-math-world-a-big-jolt_n_8010250.html?utm_hp_ref=world&ir=World
    """
    # lengths of the sides
    lengths = np.array([1., 0.5, 1./np.sqrt(2.)/(np.sqrt(3.)-1), 0.5, 0.5])
    # inner angles of the pentagons
    angles = np.array([60., 135., 105., 90., 150.])
    rotations = 180.-angles
    grotations = np.roll(rotations.cumsum(), 1)
    print("lengths: %s" % lengths)
    print("angles: %s" % angles)
    print("rotations: %s" % rotations)
    print("cumulative rotations: %s" % grotations)
    u = pf.Coords([1., 0., 0.])
    X = pf.Coords([u.scale(l).rotate(r) for l, r in zip(lengths, grotations)])
    Y = X.cumsum(axis=0)
    return pf.fillBorder(Y, method='border')

def tileMann(nrep):
    F = pentagonMann().setProp(1)
    #F.attrib(color='blue')
    #draw(F)
    #drawNumbers(F.coords)
    G = F.reflect(1).setProp(2)
    #G.attrib(color='orange')
    #draw(G)
    #drawNumbers(G.coords)
    dir12 = F.coords[1] - F.coords[2]
    norm12 = dir12.rotate(90.)
    H = F.reflect(norm12, F.coords[1]).setProp(3)
    #drawNumbers(H.coords)
    #H.attrib(color='yellow')
    #draw(H)
    trl = F.coords[1] - G.coords[3]
    FGH = F+G+H # List([F, G, H])
    FGHr = FGH.rotate(180, around=0.5*(G.coords[1]+G.coords[2]))
    #draw(FGHr, color='red')
    tiling = replicate(FGH+FGHr, trl, nrep)
    pg.draw(tiling)

def run():
    pg.reset()
    pg.flat()
    pg.wireMode(3)
    pg.clear()
    pf.canvas.settings.colormap = pf.colorArray(['black', 'blue', 'orange', 'yellow'])
    tileMann(5)


if __name__ == '__draw__':
    run()


# End
