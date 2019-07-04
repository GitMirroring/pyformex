#
##
##  This file is part of pyFormex 1.0.7  (Mon Jun 17 12:20:39 CEST 2019)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2019 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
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

"""Write geometry to file in a whole number of formats.

This module defines both the basic routines to write geometrical data
to a file and the specialized exporters to write files in a number of
well known standardized formats.

The basic routines are very versatile as well as optimized (using the version
in the pyFormex C-library) and allow to easily create new exporters for
other formats.
"""

import numpy as np

import pyformex as pf
from pyformex import Path
from pyformex.arraytools import checkArray
from pyformex import utils


def writeData(fil, data, fmt=None, sep='', end='\n'):
    """Write an array of numerical data to an open file.

    Parameters
    ----------
    fil: :term:`file_like`
        An object supporting the write(bytes) method, like an file opened
        in binary write mode.
    data: :term:`array_like`
        A numerical array of int or float type. For output, the array
        will be reshaped to a 2D array, keeping the length of the last axis.
    fmt: str, optional
        A format string compatible with the array data type.
        If not provided, the data are written using :func:`numpy.tofile`.
        If provided, the data are written in text mode using
        :func:`numpy.savetxt` with the specified `fmt`. The `sep` string
        is inserted as delimiter between individual items and the `end`
        string is inserted at the end of each row.
        The format string should contain a valid format converter for a
        a single data item. It may also contain the necessary spacing or
        separator. Examples are '%5i ' for int data and '%f,' or '%10.3e'
        for float data.
    sep: str, optional
        A string to be used as separator between single items.
        If an empty string and no `fmt` is provided, the data are written
        in binary mode. This is the default.
        For any other string, the data are written in ascii mode with
        the specified string inserted as separator between any two items.
    end: str, optional
        A string to be written at the end of the data block (if no `fmt`)
        or at the end of each row (with `fmt`). The default value is a newline
        character.

    Examples
    --------
    >>> i = np.eye(3)
    >>> f = Path('test_filewrite.out')
    >>> with f.open('w') as fil:
    ...     writeData(fil,i,sep=' ')
    >>> f.size()
    36
    >>> print(f.read_text())
    1.0 0.0 0.0 0.0 1.0 0.0 0.0 0.0 1.0
    >>> with f.open('w') as fil:
    ...     writeData(fil,i,fmt='%.4f',sep=' ')
    >>> f.size()
    64
    >>> print(f.read_text())
    1.0000 0.0000 0.0000
    0.0000 1.0000 0.0000
    0.0000 0.0000 1.0000
    <BLANKLINE>
    >>> f.remove()
    """
    if fmt is None:
        data.tofile(fil, sep)
    else:
        val = data.reshape(-1, data.shape[-1])
        np.savetxt(fil, data, fmt=fmt, delimiter=sep, newline=end, header='',
                   footer='', comments='# ', encoding=None)


def writeIData(fil, data, fmt, ind=1, sep=' ', end='\n'):
    """Write an indexed array of numerical data to an open file.

    Parameters
    ----------
    fil: :term:`file_like`
        An object supporting the write(bytes) method, like an file opened
        in binary write mode.
    data: :term:`array_like`
        A numerical array of int or float type. For output, the array
        will be reshaped to a 2D array, keeping the length of the last axis.
    fmt: str
        A format string compatible with the array data type.
        The data are written in text mode using
        :func:`numpy.savetxt` with the specified `fmt`. The `sep` string
        is inserted as delimiter between individual items and the `end`
        string is inserted at the end of each row.
        The format string should contain a valid format converter for a
        a single data item. It may also contain the necessary spacing or
        separator. Examples are '%5i ' for int data and '%f,' or '%10.3e'
        for float data.
    ind: int or int :term:`array_like`
        The row indices to write with the data. If an array, its length
        should be equal to the numbe of rows in the (2D-reshaped) `data`
        array. If a single int, it specifies the index for the first row,
        and the value will be automatically incremented for the other rows.
    sep: str, optional
        A string to be used as separator between single items.
        If an empty string and no `fmt` is provided, the data are written
        in binary mode. This is the default.
        For any other string, the data are written in ascii mode with
        the specified string inserted as separator between any two items.
    end: str, optional
        A string to be written at the end of the data block (if no `fmt`)
        or at the end of each row (with `fmt`). The default value is a newline
        character.

    Examples
    --------
    >>> i = np.eye(3)
    >>> f = Path('test_filewrite.out')
    >>> with f.open('w') as fil:
    ...     writeIData(fil,i,fmt='%.4f',sep=' ')
    >>> f.size()
    72
    >>> print(f.read_text())
    1  1.0000 0.0000 0.0000
    2  0.0000 1.0000 0.0000
    3  0.0000 0.0000 1.0000
    <BLANKLINE>
    >>> f.remove()
    """
    val = data.reshape(-1, data.shape[-1])
    nrows = val.shape[0]
    if isinstance(ind, int):
        ind = ind + np.arange(nrows)
    else:
        ind = ind.reshape(-1)
        if ind.shape[0] != nrows:
            raise ValueError("Index should have same length as data")
    # We need to write row by row
    for i in range(nrows):
        fil.write("%d  " % ind[i])
        np.savetxt(fil, val[i].reshape(1,-1), fmt=fmt, delimiter=sep, newline=end)


# Output of mesh file formats

def writeOFF(fn, mesh):
    """Write a mesh of polygons to a file in OFF format.

    Parameters:

    - `fn`: file name, by preference ending on '.off'
    - `mesh`: a Mesh
    """
    coords = mesh.coords
    elems = mesh.elems
    fil = open(fn, 'w')
    fil.write("OFF\n")
    fil.write("%d %d 0\n" % (coords.shape[0], elems.shape[0]))
    writeData(fil, coords, fmt='%f ')
    nelems = np.zeros_like(elems[:, :1])
    nelems.fill(elems.shape[1])
    elemdata = np.column_stack([nelems, elems])
    writeData(fil, elemdata, fmt='%i ')
    fil.close()


def writeOBJ(fn, mesh, name=None):
    """Write a mesh of polygons to a file in OBJ format.

    Parameters:

    - `fn`: file name, by preference ending on '.obj'
    - `mesh`: a Mesh
    - `name`: name of the Mesh to be written into the file. If None, and the
      Mesh has an .attrib.name, that name will be used.
    """
    from pyformex.plugins.export import ObjFile
    if name is None and hasattr(mesh, 'attrib'):
        name = mesh.attrib.name
    with ObjFile(fn) as fil:
        fil.write(mesh, name)


def writePLY(fn, mesh, comment=None):
    """Write a mesh to a file in PLY format.

    Parameters:

    - `fn`: file name, by preference ending on '.ply'
    - `mesh`: a Mesh
    - `comment`: an extra comment to add in the file header.
    """
    from pyformex.plugins.export import PlyFile
    with PlyFile(fn) as fil:
        fil.write(mesh, comment)


# Output of surface file formats

def writeGTS(fn, coords, edges, faces):
    """Write a mesh of triangles to a file in GTS format.

    Parameters:

    - `fn`: file name, by preference ending on '.gts'
    - `coords`: float array with shape (ncoords,3), with the coordinates of
      `ncoords` vertices
    - `edges`: int array with shape (nedges,2), with the definition of
      `nedges` edges in function of the vertex indices
    - `faces`: int array with shape (nfaces,3), with the definition of
      `nfaces` triangles in function of the edge indices
    """
    if coords.dtype.kind != 'f' or coords.ndim != 2 or coords.shape[1] != 3 or edges.dtype.kind != 'i' or edges.ndim != 2 or edges.shape[1] != 2 or faces.dtype.kind != 'i' or faces.ndim != 2 or faces.shape[1] != 3:
        raise RuntimeError("Invalid type or shape of argument(s)")

    fil = open(fn, 'w')
    fil.write("%d %d %d\n" % (coords.shape[0], edges.shape[0], faces.shape[0]))
    writeData(fil, coords, fmt='%f', sep=' ')
    writeData(fil, edges+1, fmt='%i', sep=' ')
    writeData(fil, faces+1, fmt='%i', sep=' ')
    fil.write("#GTS file written by %s\n" % pf.Version())
    fil.close()


# Output of surface file formats

def writeSTL(f, x, n=None, binary=False, color=None):
    """Write a collection of triangles to an STL file.

    Parameters:

    - `fn`: file name, by preference ending with '.stl' or '.stla'
    - `x`: (ntriangles,3,3) shaped array with the vertices of the
      triangles
    - `n`: (ntriangles,3) shaped array with the normals of the
      triangles. If not specified, they will be calculated.
    - `binary`: if True, the output file format  will be a binary STL.
      The default is an ascii STL. Note that creation of a binary STL
      requires the extermal program 'admesh'.
    - `color`: a single color can be passed to a binary STL and will be
      stpored in the header.
    """
    if not x.shape[1:] == (3, 3):
        raise ValueError("Expected an (ntri,3,3) array, got %s" % x.shape)

    if n is None:
        from pyformex import geomtools
        a, n = geomtools.areaNormals(x)
        degen = geomtools.degenerate(a, n)
        print("The model contains %d degenerate triangles" % degen.shape[0])
        x = np.column_stack([n.reshape(-1, 1, 3), x])

    if binary:
        write_stl_bin(f, x, color)
    else:
        write_stl_asc(f, x)


def write_stl_bin(fn, x, color=None):
    """Write a binary stl.

    Parameters:

    - `x`: (ntri,4,3) float array describin ntri triangles.
      The first item of each triangle is the normal, the other
      three are the vertices.
    - `color`: (4,) int array with values in the range 0..255. These are
      the red, green, blue and alpha components of the color. This is a
      single color for all the triangles, and will be stored in the header
      of the STL file.
    """
    fn = Path(fn)
    x = checkArray(x, shape=(-1, 4, 3), kind='f')
    if color is not None:
        #color = checkArray(color, shape=(4,), kind='i').astype(np.uint8)
        color = checkArray(color, shape=(4,), kind='u', allow='i').astype(np.uint8)
    def addTriangle(i):
        x[i].tofile(fil)
        fil.write('\x00\x00')

    print("Writing binary STL %s" % fn)
    ver = pf.fullVersion()
    if len(ver) > 50:
        ver = ver[:50]
    if color is None:
        color = ''
    else:
        color = "COLOR=%4s" % color.tostring()
        print("Adding %s to the header" % color)

    with fn.open('wb') as fil:
        head = "%-50s%-30s" % (ver, color)
        fil.write(head)
        ntri = x.shape[0]
        print("Number of triangles: %s" % ntri)
        np.array(ntri).astype(np.int32).tofile(fil)
        x = x.astype(np.float32)
        [addTriangle(i) for i in range(ntri)]
    print("Finished writing binary STL, %s bytes" % fn.size())


def write_stl_asc(fn, x):
    """Write a collection of triangles to an ascii .stl file.

    Parameters:

    - `fn`: file name, by preference ending with '.stl' or '.stla'
    - `x`: (ntriangles,3,3) shaped array with the vertices of the
      triangles
    """
    fn = Path(fn)
    if not x.shape[1:] == (4, 3):
        raise ValueError("Expected an (ntri,4,3) array, got %s" % x.shape)

    print("Writing ascii STL %s" % fn)
    with fn.open('w') as fil:

        fil.write("solid  Created by %s\n" % pf.fullVersion())
        for e in x:
            fil.write("  facet normal %s %s %s\n" % tuple(e[0]))
            fil.write("    outer loop\n")
            for p in e[1:]:
                fil.write("      vertex %s %s %s\n" % tuple(p))
            fil.write("    endloop\n")
            fil.write("  endfacet\n")
        fil.write("endsolid\n")
    print("Finished writing ascii STL, %s bytes" % fn.size())


# End
