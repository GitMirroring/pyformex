#
##
##  This file is part of pyFormex 2.5  (Wed Mar 24 20:37:37 CET 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2021 (C) Benedict Verhegghe (bverheg@gmail.com)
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

"""Deprecated functionality of the Mesh class.

The Mesh methods in this module are deprecated and will likely be removed in
a future version of pyFormex. Their use is highly discouraged.
"""

import numpy as np

from pyformex.mesh import Mesh
from pyformex import utils
from pyformex import arraytools as at
utils.warn('The plugins.mesh_ext module is deprecated and will be removed in future. If you need any of its functionality, ask the developers to port it to some other module.')

##############################################################################

# If any of these functions is useful, they should be incorporated in elements

def subdivideLinear(self, ndiv, fuse=True):
    """Linear subdivision

    A nonlinear mesh is first converted to linear mesh, then subdivided and
    converted back.
    """
    if self.elType().isLinear():
        return self.subdivide(*ndiv, fuse=fuse)
    elname = self.elName()
    M = self.convert('linear', fuse=fuse)
    M = M.subdivide(*ndiv, fuse=fuse)
    return M.convert(elname, fuse=fuse)

## GDS: this should probably be the only sibdivide function exposed to the user!!!
# We need examples to show where this is useful
def subdivideIsopar(self, ndiv, totype=None, fuse=True):
    """Isoparametric subdivision

    A supra-linear mesh is subdivided using the isoparametric transformation.
    The returned mesh is linear if totype is None.
    totype should be the same shape: e.g. a quad cannot be subdivided with tri

    The fuse is passed to all functions that have it.
    """
    if totype!=None:
        if elNameLinear(self.elName())!=elNameLinear(totype):
            raise ValueError('you can only change element order in subdivideIsopar')
    if isLinear(self):
        M = self.subdivide(*ndiv, fuse=fuse)
        if totype!=None:
            M = M.convert(totype, fuse=fuse)
        return M
    else:
        #entrance type define isopar
        isop= self.elName()
        #create the isopar
        if totype==None:
            totype = elNameLinear(self.elName())
        v = Mesh(eltype=isop).coords
        #create the patch
        f = subdivideLinear(Mesh(eltype=totype), ndiv, fuse=fuse)
        # map the patch
        M = Mesh.concatenate([f.isopar(isop, h, v) for h in self.coords[self.elems]], fuse=fuse)
        return M.setProp(self.prop, [prod(ndiv)])


#
# TODO: what with other element types ?
#       can this be generalized to 2D meshes?
#       can the listed numerica data not be found from elements.py?
#

def scaledJacobian(self, scaled=True, blksize=100000):
    """Compute a quality measure for volume meshes.

    Parameters:

    - `scaled`: if False returns the Jacobian at the corners of each
      element. If True, returns a quality metrics, being the
      minimum value of the scaled Jacobian in each element (at one corner,
      the Jacobian divided by the volume of a perfect brick).

    - `blksize`: int: to reduce the memory required for large meshes, the
      Mesh is split in blocks with this number of elements.
      If not positive, all elements are handled at once.

    If `scaled` is True each tet or hex element gets a value between
    -1 and 1.
    Acceptable elements have a positive scaled Jacobian. However, good
    quality requires a minimum of 0.2.
    Quadratic meshes are first converted to linear.
    If the mesh contain mainly negative Jacobians, it probably has negative
    volumes and can be fixed with the correctNegativeVolumes.
    """
    ne = self.nelems()
    if blksize>0 and ne>blksize:
        slices = splitrange(n=self.nelems(), nblk=self.nelems()//blksize)
        return np.concatenate([self.select(np.arange(slices[i], slices[i+1])).scaledJacobian(scaled=scaled, blksize=-1) for i in range(len(slices)-1)])
    if self.elName()=='hex20':
        self = self.convert('hex8')
    elif self.elName()=='tet10':
        self = self.convert('tet4')
    if self.elName()=='tet4':
        iacre=np.array([
        [[0, 1], [1, 2], [2, 0], [3, 2]],
        [[0, 2], [1, 0], [2, 1], [3, 1]],
        [[0, 3], [1, 3], [2, 3], [3, 0]],
        ], dtype=int)
        nc = 4
    elif self.elName()=='hex8':
        iacre=np.array([
        [[0, 4], [1, 5], [2, 6], [3, 7], [4, 7], [5, 4], [6, 5], [7, 6]],
        [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4]],
        [[0, 3], [1, 0], [2, 1], [3, 2], [4, 0], [5, 1], [6, 2], [7, 3]],
        ], dtype=int)
        nc = 8
    acre = self.coords[self.elems][:, iacre]
    vacre = acre[:, :, :, 1]-acre[:, :, :, 0]
    cvacre = np.concatenate(vacre, axis=1)
    J = at.vectorTripleProduct(*cvacre).reshape(ne, nc)
    if not scaled:
        return J
    else:
        # volume of 3 normal edges
        normvol = np.prod(at.length(cvacre), axis=0).reshape(ne, nc)
        Jscaled = J/normvol
        return Jscaled.min(axis=1)


#####################################################
#
# Install
#
Mesh.scaledJacobian = scaledJacobian
Mesh.subdivideIsopar = subdivideIsopar
# End
