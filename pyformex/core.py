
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
from pyformex.plugins.curve import PolyLine, BezierSpline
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
