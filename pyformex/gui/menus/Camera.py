#
##
##  SPDX-FileCopyrightText: © 2007-2022 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.1  (Sat May 21 14:49:50 CEST 2022)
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
"""Camera handling menu.

"""

from gettext import gettext as _

from pyformex.gui import draw, toolbar
from pyformex.gui.guifunc import viewport_function
from pyformex.plugins.cameratools import showCameraTool

@viewport_function
def zoomIn(*args, **kargs):
        pass
@viewport_function
def zoomOut(*args, **kargs):
        pass
@viewport_function
def dollyIn(*args, **kargs):
        pass
@viewport_function
def dollyOut(*args, **kargs):
        pass
@viewport_function
def panLeft(*args, **kargs):
        pass
@viewport_function
def panRight(*args, **kargs):
        pass
@viewport_function
def panDown(*args, **kargs):
        pass
@viewport_function
def panUp(*args, **kargs):
        pass
@viewport_function
def transLeft(*args, **kargs):
        pass
@viewport_function
def transRight(*args, **kargs):
        pass
@viewport_function
def transDown(*args, **kargs):
        pass
@viewport_function
def transUp(*args, **kargs):
        pass
@viewport_function
def rotLeft(*args, **kargs):
        pass
@viewport_function
def rotRight(*args, **kargs):
        pass
@viewport_function
def rotDown(*args, **kargs):
        pass
@viewport_function
def rotUp(*args, **kargs):
        pass
@viewport_function
def twistRight(*args, **kargs):
        pass
@viewport_function
def twistLeft(*args, **kargs):
        pass
@viewport_function
def lockCamera(*args, **kargs):
        pass
@viewport_function
def unlockCamera(*args, **kargs):
        pass
@viewport_function
def reportCamera(*args, **kargs):
        pass
@viewport_function
def zoomAll(*args, **kargs):
        pass
@viewport_function
def zoomRectangle(*args, **kargs):
        pass
@viewport_function
def saveCamera(*args, **kargs):
        pass
@viewport_function
def loadCamera(*args, **kargs):
        pass


MenuData = (_('&Camera'), [
    (_('&LocalAxes'), draw.setLocalAxes),
    (_('&GlobalAxes'), draw.setGlobalAxes),
    (_('&Projection'), toolbar.setProjection),
    (_('&Perspective'), toolbar.setPerspective),
    (_('&Zoom Rectangle'), zoomRectangle),
    (_('&Zoom All'), zoomAll),
    (_('&Zoom In'), zoomIn),
    (_('&Zoom Out'), zoomOut),
    (_('&Dolly In'), dollyIn),
    (_('&Dolly Out'), dollyOut),
    (_('&Pan Left'), panLeft),
    (_('&Pan Right'), panRight),
    (_('&Pan Down'), panDown),
    (_('&Pan Up'), panUp),
    (_('&Translate'), [
        (_('Translate &Left'), transLeft),
        (_('Translate &Right'), transRight),
        (_('Translate &Down'), transDown),
        (_('Translate &Up'), transUp),
        ]),
    (_('&Rotate'), [
        (_('Rotate &Left'), rotLeft),
        (_('Rotate &Right'), rotRight),
        (_('Rotate &Down'), rotDown),
        (_('Rotate &Up'), rotUp),
        (_('Rotate &ClockWise'), twistRight),
        (_('Rotate &CCW'), twistLeft),
        ]),
    (_('&Lock'), lockCamera),
    (_('&Unlock'), unlockCamera),
    ('---', None),
    (_('&Report'), reportCamera),
    (_('&Settings'), showCameraTool),
    (_('&Save'), saveCamera),
    (_('&Load'), loadCamera),
    ])


# End
