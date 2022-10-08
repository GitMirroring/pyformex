# flake8: noqa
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
import numpy as np

import pyformex as pf

from pyformex import arraytools as at
from pyformex import utils
from pyformex import software
from pyformex import simple
from pyformex import fileread
from pyformex import filewrite
from pyformex import colors

from pyformex.path import Path
from pyformex.timer import Timer
# from pyformex.utils import system, command
# from pyformex.colors import *
from pyformex.connectivity import Connectivity
from pyformex.coords import *
from pyformex.coordsys import *
from pyformex.curve import PolyLine, BezierSpline
from pyformex.elements import Elems
from pyformex.field import Field
from pyformex.formex import *
from pyformex.mesh import Mesh
from pyformex.polygons import Polygons
from pyformex.olist import List
from pyformex.varray import Varray
from pyformex.trisurface import *
from pyformex.project import Project
from pyformex.pzffile import PzfFile
from pyformex.geomfile import GeometryFile

#print("After loading core")
#print(sorted(globals().keys()))
#print(pyformex.utils)
