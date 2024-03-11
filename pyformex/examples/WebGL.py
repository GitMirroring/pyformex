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
"""WebGL

This example illustrates the use of the webgl plugin to create WebGL models
in pyFormex.

The example creates a sphere, a cylinder and a cone, draws them with color
and transparency, and exports an equivalent WebGL model in the current
working directory. Point your WebGL capable browser to the created
'scene1.html' file to view the WebGL model.

.. metadata
  :level: normal
  :topics: export
  :techniques: webgl
"""
import numpy as np
import pyformex as pf
pg = pf
from pyformex import _I, _G, _C, _T
_name = pf.Path(__file__).stem

pg = pf.gui.guicore

pf.cfg['render/experimental'] = False

def createGeometry():
    """Create some geometry.

    This example creates a sphere, a cone and a cylinder, all
    partially overlapping. It sets some rendering attributes
    on the objects.
    """
    # A sphere
    S = pf.simple.sphere().scale(1.2)

    # A Cone
    T = pf.simple.sector(1.0, 360., 6, 36, h=1.0, diag='u').toSurface().scale(1.5).reverse()

    # A Cylinder
    C = pf.simple.cylinder(1.2, 1.5, 24, 4, diag='u').toSurface().trl([0.5, 0.5, 0.5]).reverse()

    # A Cube
    D = pf.simple.cuboid().scale(3)

    # Add some rendering attributes. These attributes will be used
    # when doing default drawing. The attributes will also be exported
    # to WebGL models. Finally, the attributes can be used to create
    # a dialog for interactively changing the rendering.

    # Attributes can be created using different styles.

    # Style 1: specify them as parameters in the attrib() method call
    S.attrib(
        name = 'Sphere',
        caption = 'A sphere',
        color = 'red',
        alpha = 0.7,
        )

    T.attrib(
        name = 'Cone',
        caption = 'A cone',
        color = 'blue',
        alpha = 1.0,
       )

    C.attrib(
        name = 'Cylinder',
        caption = 'A cylinder',
        color = 'cyan',
        bkcolor = 'green',
        alpha = 1.0,
        )

    D.attrib(
        name = 'Cube',
        caption = 'A cube',
        color = 'yellow',
        visible = False,
        )

    # Style 2: alternately, you can directly set the values as attributes
    # on the created attrib. This style is mostly used to modify or add
    # some attribute afterward.
    T.attrib.alpha = 0.6

    return pf.List([S, T, C, D])


def run():
    pg.reset()
    pg.clear()
    pg.smooth()
    pg.transparent()
    pg.bgcolor('white')
    pg.view('right')

    # Create some geometrical objects
    objects = createGeometry()

    # make them available in the GUI
    pf.PF.update([(obj.attrib.name, obj) for obj in objects])

    # draw the objects
    pg.draw(objects)
    pg.zoomAll()

    # export to WebGL
    camera = pf.canvas.camera
    print("Camera focus: %s; eye: %s" % (camera.focus, camera.eye))
    if not pg.checkWorkdir():
        # Use the user's home as a last resort for a writable directory.
        pf.chdir(pf.Path.home())
    print(pf.Path.cwd())
    fn = pg.exportWebGL('Scene1',
                        title='Two spheres and a cone',
                        jsheader='// Created by pyFormex WebGL example',
                        cleanup=True)
    if fn and pg.ack("Show the model in your browser?"):
        pg.showHtml(fn)


if __name__ == '__draw__':
    run()

# End
