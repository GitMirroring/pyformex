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
"""Carpetry

This example illustrates the use of the Mesh conversion techniques and the
creation of colored value plots on surfaces.

.. metadata
  :level: normal
  :topics: mesh, illustration, surface
  :techniques: color, random, image, movie, extrude
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

from pyformex.gui import image
from pyformex.plugins import surface_menu

def atExit():
    pf.cfg['gui/autozoomfactor'] = saved_autozoomfactor


def drawMesh(M):
    pg.clear()
    pg.draw(M)
    pg.drawText("%s %s elements" % (M.nelems(), M.elName()), (20, 20), size=20)

def run():
    # make sure this is a good aspect ratio if you want a movie
    nx, ny = 4, 3
    global saved_autozoomfactor
    saved_autozoomfactor = pf.cfg['gui/autozoomfactor']

    pf.cfg['gui/autozoomfactor'] = 2.0

    pg.clear()
    pg.view('front')
    pg.smooth()
    pg.transparent()
    pg.linewidth(1)

    M = pf.Mesh(eltype='quad4').subdivide(nx,ny).scale([nx,ny,0.]).setProp(1)

    V = surface_menu.SelectableStatsValues
    possible_keys = [k for k in V.keys() if not V[k][1]][:-1]
    nkeys = len(possible_keys)

    maxconv = 6
    minconv = 3
    minelems = 6000
    maxelems = 20000

    save = False

    def carpet(M):
        conversions = []
        nconv = np.random.randint(minconv, maxconv)
        while (len(conversions) < nconv and M.nelems() < maxelems) or M.nelems() < minelems:
            possible_conversions = list(M.eltype.conversions)
            i = np.random.randint(len(possible_conversions))
            conv = possible_conversions[i]
            conversions.append(conv)
            M = M.convert(conv,fuse=False)

        if M.elName() != 'tri3':
            M = M.convert('tri3',fuse=False)
            conversions.append('tri3')

        M = M.fuse().compact()
        print("%s patches" % M.nelems())
        print("conversions: %s" % conversions)
        # Coloring
        key = possible_keys[np.random.randint(nkeys)]
        print("colored by %s" % key)
        func = V[key][0]
        S = pf.TriSurface(M)
        val = func(S)
        pf.PF.update({'surface': S})
        surface_menu.selection.set(['surface'])
        surface_menu.showSurfaceValue(S, str(conversions), val, False)
        for a in pf.canvas.scene.decorations+pf.canvas.scene.annotations:
            pg.undraw(a)

    pg.clear()
    pg.flat()
    pg.lights(True)
    pg.transparent(False)

    if pf.interactive:
        pg.canvasSize(nx*200, ny*200)
        #canvasSize(720,576)
        print("running interactively")
        print(pf.Path.cwd())
        res = pg.askItems([
            _I('n', 1, text='Number of carpets'),
            _I('save', False, text='Save images'),
            ])
        if not res:
            return

        n = res['n']
        save = res['save']
        if save:
            image.saveImage(filename='Carpetry-000.jpg', multi=True,
                            hotkey=False, autosave=False, quality=95,
                            verbose=False)

        A = None
        for i in range(n):
            with pg.busyCursor():
                carpet(M)
            B = pf.canvas.actors[-1:]
            if A:
                pg.undraw(A)
            A = B
            if save:
                image.saveNext()

        if save:
            image.saveImage()  # turn off multisave mode
            # files = pf.utils.globFiles(image.multisave['filename'].glob())
            # image.createMovie(files, encoder='convert', delay=1, colors=256)

    else:
        import sys
        print(sys.argv)
        print(argv)
        pg.canvasSize(nx*200, ny*200)
        print("just saving image")
        from pyformex.gui import guimain
        with pg.busyCursor():
            carpet(M)
        image.saveImage('testje2.png')
        #return(all=True)
        guimain.quitGUI()


if __name__ == '__draw__':
    run()
# End
