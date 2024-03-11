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
"""ColorImage

This example illustrates how to display and transform 2D images.
First, a 2D image is read from a file. You can select a file by clicking on
the filename button.
Then a grid type geometry is constructed. The size of the grid can be set,
and the image will be rescaled to that size.
The individual elements of the grid are attributed colors corresponding with
the image pixel values.
Finally, before the result is drawn, the geometry can be transformed into some
other shape or be projected on a another surface.

.. metadata
  :level: normal
  :topics: image
  :techniques: color, image
"""
import numpy as np
import pyformex as pf
from pyformex import _I
from pyformex.gui.widgets import ImageView
from pyformex.plugins.imagearray import QImage, qimage2glcolor
_name = pf.Path(__file__).stem

viewer = None

def selectImage(field):
    fn = pf.askImageFile(field.value())
    if fn:
        viewer.showImage(fn)
        loadImage(fn)
    return fn


def loadImage(fn):
    global image, scaled_image
    image = QImage(fn)
    if image.isNull():
        pf.warning("Could not load image '%s'" % fn)
        return None

    w, h = image.width(), image.height()
    print("size = %sx%s" % (w, h))

    dialog = pf.currentDialog()
    if dialog:
        dialog.updateData({'nx': w, 'ny': h})

    maxsiz = 40000.
    if w*h > maxsiz:
        scale = np.sqrt(maxsiz/w/h)
        w = int(w*scale)
        h = int(h*scale)
    return w, h


def drawTransformedImage(filename, nx, ny, transform):
    if image is None:
        print("Loading image")
        loadImage(filename)
    if image is None:
        return

    # Create the colors
    sz = image.size()
    print("Image size is (%s,%s)" % (sz.width(), sz.height()))
    color, colortable = qimage2glcolor(image.scaled(nx, ny))
    print("Converting image to color array")

    # Create a 2D grid of nx*ny elements
    print("Creating grid")
    R = float(nx)/np.pi
    # L = float(ny)
    F = pf.Formex('4:0123').replicm((nx, ny)).centered()
    F = F.translate(2, R)

    # Transform grid
    if transform == 'cylindrical':
        F = F.cylindrical([2, 0, 1], [2., 90./float(nx), 1.]).rollAxes(-1)
    elif transform == 'spherical':
        F = F.spherical(scale=[1., 90./float(nx), 2.]).rollAxes(-1)
    elif transform == 'projected_on_cylinder':
        F = F.projectOnCylinder(2*R, 1)
    pf.clear()
    print("Drawing Colored grid")
    pf.draw(F, color=color, colormap=colortable)
    # pf.drawText('Created with pyFormex', (20, 40), size=24)
    pf.view('iso0')
    # pf.zoomAll()


    ## pf.layout(2)
    ## pf.viewport(0)
    ## drawTransform('cylindrical')
    ## pf.zoomAll()

    ## pf.viewport(1)
    ## drawTransform('spherical')
    ## pf.zoomAll()


def run():
    global image, scaled_image, viewer
    if viewer:
        viewer.close()
    pf.resetAll()
    pf.flat()
    pf.lights(False)
    pf.transparent(False)
    # default image file
    filename = pf.cfg['datadir'] / 'butterfly.png'
    image = None
    scaled_image = None
    w, h = 200, 200
    viewer = ImageView(filename)  # image viewer widget
    res = pf.askItems(modal=False, items=[
        _I('filename', filename, text='Image file', itemtype='push',
           func=selectImage),
        viewer,   # image previewing widget
        _I('nx', w, text='width'),
        _I('ny', h, text='height'),
        _I('transform', itemtype='hradio', choices=(
            'flat', 'cylindrical', 'spherical', 'projected_on_cylinder')),
    ])
    if res:
        drawTransformedImage(**res)


if __name__ == '__draw__':
    run()
# End
