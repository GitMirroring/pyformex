# flake8: noqa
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
##  the Free Softwae Foundation, either version 3 of the License, or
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
"""Default imports in the scripting language.

This module defines which symbols are always imported when
you run a script, and thus constitute the core part
of the pyFormex scripting language.

All the definitions in this module are imported into the pyformex module
at the end of the pyFormex startup. The recommended way to use the core
is to use the short 'pf' alias::

  import pyformex as pf

and then prefix everyhing you need with a 'pf.'.

There is a similar :mod:`gui.guicore` module with the GUI functionality.

Examples
--------
>>> import pyformex as pf
>>> print(pf.version())
pyFormex 4...
>>> print(pf.Color('red'))
(1.0, 0.0, 0.0)

Warning
-------
This module is currently in transient state and subject to future changes.
"""
from . import arraytools
from . import candy
from . import color
from . import coords
from . import curve
from . import fileread
from . import filewrite
from . import formex
from . import geomtools
from . import inertia
from . import mesh
from . import software
from . import script
from . import simple
from . import utils
from .plugins import nurbs

at = arraytools
gt = geomtools

from .arraytools import Int, Float, DEG, RAD, sind, cosd, tand
from .color import Color, colorArray, palette
from .coords import Coords, bbox, bboxIntersection, align, pattern, origin
from .coordsys import CoordSys
from .curve import BezierSpline, PolyLine, Contour
from .elements import Elems
from .field import Field
from .fileread import readGeometry
from .filetools import (File, TempFile, TempDir, NameSequence, autoName,
                        getDocString, metadoc)
from .filetype import fileTypes, fileDescriptor, setFiletypeFromFilter
from .filewrite import  writeGeometry
from .formex import Formex, connect
from .geometry import Geometry
from .geomfile import GeometryFile
from .globalformat import floatformat, intformat
from ._main import onExit, savePreferences
from .mesh import Mesh
from .multi import splitArgs, multitask
from .namespace import Namespace
from .path import Path, hsortkey, sortkey
from .polygons import Polygons
from .project import Project
from .pzffile import PzfFile
from .olist import List
from .software import Version, Module, External, formatDict
from .script import chdir, mkdir, breakpt, exit
from .timing import Timing
from .trisurface import TriSurface, mergedSurface, fillBorder
from .utils import command
from .varray import Varray

from .plugins.nurbs import NurbsCurve, globalInterpolationCurve, NurbsSurface


# End
