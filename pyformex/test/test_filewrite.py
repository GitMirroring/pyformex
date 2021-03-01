#
##
##  This file is part of pyFormex 2.4  (Thu Feb 25 13:39:20 CET 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2020 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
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

"""Unit tests for the pyformex.fileread/write/ module

These unit test are based on the pytest framework.

"""
import pyformex as pf
import numpy as np

from pyformex.fileread import *
from pyformex.filewrite import *
from pyformex.saveload import *
from pyformex.mesh import Mesh

M = Mesh(eltype='quad4').convert('tri3-u')

pf.verbose(1,"\n===> Writing uncompressed files")

writeOFF('test_filewrite.off', M)
writeOBJ('test_filewrite.obj', M)
writePLY('test_filewrite.ply', M.coords, {3:M.elems})
writePLY('test_filewrite_mesh.ply', M)
writeGTS('test_filewrite.gts', M.toSurface())
writeSTL('test_filewrite.stl', M.toFormex())
writeSTL('test_filewrite_binary.stl', M.toFormex(), binary=True)
writePGF('test_filewrite.pgf', [M])
savePZF('test_filewrite.pzf', mesh=M)

pf.verbose(1,"\n===> Writing compressed files")

writeOFF('test_filewrite.off.gz', M)
writeOBJ('test_filewrite.obj.gz', M)
writePLY('test_filewrite.ply.gz', M.coords, {3:M.elems})
writePLY('test_filewrite_mesh.ply.gz', M)
writeGTS('test_filewrite.gts.gz', M.toSurface())
writeSTL('test_filewrite.stl.gz', M.toFormex())
writeSTL('test_filewrite_binary.stl.gz', M.toFormex(), binary=True)
writePGF('test_filewrite.pgf.gz', [M])
# !! PZF is a zip, no further compressing needed

pf.verbose(1,"\n===> Reading back uncompressed files")

readOFF('test_filewrite.off')
readOBJ('test_filewrite.obj')
readPLY('test_filewrite.ply')
readPLY('test_filewrite_mesh.ply')
readGTS('test_filewrite.gts')
readSTL('test_filewrite.stl')
readSTL('test_filewrite_binary.stl')
readPGF('test_filewrite.pgf')
loadPZF('test_filewrite.pzf')

pf.verbose(1,"\n===> Reading back compressed files")

readOFF('test_filewrite.off.gz')
readOBJ('test_filewrite.obj.gz')
readPLY('test_filewrite.ply.gz')
readPLY('test_filewrite_mesh.ply.gz')
readGTS('test_filewrite.gts.gz')
readSTL('test_filewrite.stl.gz')
readSTL('test_filewrite_binary.stl.gz')
readPGF('test_filewrite.pgf.gz')
# !! PZF is a zip, no further compressing needed

# End
