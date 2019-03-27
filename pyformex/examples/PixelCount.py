#
##
##  This file is part of pyFormex 1.0.6  (Tue Mar 19 11:06:48 CET 2019)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2018 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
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
"""PixelCount

Count the pixels from a snapshot of the pyFormex canvas
"""
from __future__ import absolute_import, division, print_function


_status = 'checked'
_level = 'normal'
_topics = ['camera','image']
_techniques = ['image']

from pyformex.gui.draw import *
import pyformex as pf
from pyformex.simple import cylinder
from pyformex.gui.image import saveImage
from pyformex.plugins.imagearray import image2array

def run():

    clear()
    bgcolor('white')
    perspective(False)
    flat()

    #create the geometry
    F = cylinder(L=8., D=2., nt=36, nl=20, diag='u').centered().toSurface()
    print(type(F))
    F = F.close(method='planar').fixNormals().fuse().compact()
    G = F.rotate(57., 0).rotate(12., 1).trl([1.,0.,2.])
    I = F.boolean(G,'-')
    p = I.partitionByAngle(35)
    I.setProp(p+1)
    draw(I)


    #set the camera focus to the center of the cut and the eye set in the z direction with distance D
    focus = I.selectProp(2).compact().center()
    D = 4
    dir = array([1,0,0,])
    pf.canvas.camera.lookAt(focus=focus,eye=focus+dir*D)

    #ensure that the object is between the camera clipping planes
    pf.canvas.camera.setClip( D*1e-5, D*10000)
    pf.canvas.update()

    #~ Creating the image array from the canvas
    #~ this is a workaround as the image array cannot be taken directly from the buffer
    tmpimg = utils.tempFile(suffix='.png').name
    saveImage(tmpimg)
    imar = image2array(tmpimg,'RGB')
    os.remove(tmpimg)
    npixels = imar.shape[0] * imar.shape[1]
    uniq,ind = at.uniqueRowsIndex(imar.reshape(-1,3))
    pal = imar.reshape(-1,3)[uniq]
    cnt = np.bincount(ind)
    for col, npx in zip(pal,cnt):
        print ('The image has color RGB %s in %d pixels (%2.0f%%)' % (col, npx, 100*npx/npixels))


if __name__ == '__draw__':
    run()
