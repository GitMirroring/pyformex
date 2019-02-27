#
##
##  This file is part of pyFormex 1.0.5  (Sat Feb 16 10:40:32 CET 2019)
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

"""A new format for saving pyFormex geometry/projects to file.

This module provides some functions to save pyFormex geometry and
other objects to a file, and load them back from these files.
For this purpose we use a new, experimental file format and the
filename extension .PZF (pyFormex zip format).

The new PZF format is experimental, and not complete (yet). Do not use it
yet to store data that have to persist over a long period. One day however
it could replace the current .PGF (geometry) and/or PYF (project) formats.

The new format is very robust, is easy to implement and extend, provides
easy ways of upgrading without losing contents, and guarantees openness to
other softwares and portability to other OSes and architectures.
It currently stores Formex, Mesh anf TriSurface objects, togerther with
the Fields added to the object, and even the drawing attributes.

Basically, PZF files are zip archives written with NumPy's savez function.
Being a zip file, they can be opened with most modern file managers, allowing
the user a view on what's inside. In future we could even provide facilities
to extract selected objects from the file and to open an archive directly
in pyFormex by just double clicking on the filename.
It also provides possibility to compress and even password-protect the
PZF contents.

Since most information in pyFormex objects is stored in NumPy arrays,
the choice of numpy.savez to write a whole set of arrays to a zip file
saved us a lot of own development, and guarantees future support and
stability of the format. However, numpy.savez only saves arrays, and we
need to store more things for pyFormex objects: the class name, some non-array
attributes (usually strings) like 'eltype', and the 'fields' and 'attrib'
attibutes. Fields are again mostly an array plus some strings, but 'attrib'
is a dict that could be quite complex, although it usually isn't.
And the complex things usually can be avoided: instead of setting
'color=some_large_color_array' in the attributes, one can add
'some_large_color_array' as a Field to the object, with 'some_field_name',
and then set a drawing attribute 'color=fld:some_field_name'.

Being a zip archive, the contents of it are individual files. Every
file contains exactly one numpy array. We encode some of the string data
into the file names: the object name, its class name, the attribute name.
For a field we also encode the field name and field type. Thus, the contents
of some stored PZF file can look like this::

    F__Formex__coords.npy
    F__Formex__prop.npy
    M__Mesh__attrib.npy
    M__Mesh__coords.npy
    M__Mesh__elems.npy
    M__Mesh__eltype.npy
    M__Mesh__field__elemc__dist3c.npy
    M__Mesh__field__node__dist.npy
    M__Mesh__field__node__dist3n.npy
    T__TriSurface__attrib.npy
    T__TriSurface__coords.npy
    T__TriSurface__elems.npy
    T__TriSurface__eltype.npy

The .npy extension of the files stresses the fact that each individual file
stores a numpy array in .npy format. They could be restored to plain numpy
arrays, but the pyFormex reader will take info from the file names and combine
them into proper pyFormex objects. The file name is made up from different
fields, separated  by two underscores '__'.

The first two fields are the object's name and class. Evidently, you can
not use a double underscore in an object name. From the file names, it is
immediately clear what this archive contains: a Formex 'F', a Mesh 'M' and
a TriSurface 'T'. The file manager will normally show the file names sorted
so that it is easy to see what each object consist of. It is also conceivable
to delete some files from the archive, or to extract the archive, move, delete,
change or rename some files, and zip the resulting files again.

The third field in the file name is the class attribute which has its data
stored in the file. For attributes like 'coords', 'elems' 'prop', that are
numpy arrays, this is evident. Attributes that are strings, like 'eltype',
will be converted by numpy to character arrays. We just need to convert them
back to strings when loading a PZF file. The 'attrib' attribute is more
complex: it is a dict that may contain different type of objects. The 'color'
key for example could have a string or an int or float array type. Currently
we are serializing the whole 'attrib' in a json format string, and store the
result (as a char array).

If the third component of the file name is 'field', it obviously stores a
Field of the object. This attribute can occur multiple times and has two
more components in its name: the Field's fldtype and fldname. The contents
of the file is again an array with the Field data.

The practical use is by these two function::

    from pyformex.plugins.geomfile2 import savePGF, loadPGF
    savePGF(filename,**kargs)
    dic = loadPGF(filename)

Though it is currently not enforced, we suggest to always use an extension
'.pzf' for the file name. The dictionary dic contains the pyFormex objects
with their names as keys.

Limitations: currently, only Formex, Mesh and TriSurface can be stored.

See also: example SaveLoad

"""
from __future__ import absolute_import, division, print_function
import numpy as np
import json

import pyformex as pf
from pyformex import utils
from pyformex.geometry import Geometry
from pyformex.formex import Formex
from pyformex.mesh import Mesh
from pyformex.trisurface import TriSurface
from pyformex.plugins.curve import PolyLine, BezierSpline


if pf.PY3:
    # Python3 correctly restores .json to 'str' (since this is unicode).
    json_loads = json.loads

else:

    # Under Python2, loading .json results in unicode strings
    # We need to change these to bytes in order to get back 'str' types.
    # Got this from stackoverflow.com

    def _byteify(data, ignore_dicts = False):
        # if this is a unicode string, return its string representation
        if isinstance(data, unicode):
            return data.encode('utf-8')
        # if this is a list of values, return list of byteified values
        if isinstance(data, list):
            return [ _byteify(item, ignore_dicts=True) for item in data ]
        # if this is a dictionary, return dictionary of byteified keys and values
        # but only if we haven't already byteified it
        if isinstance(data, dict) and not ignore_dicts:
            return {
                _byteify(key, ignore_dicts=True): _byteify(value, ignore_dicts=True)
                for key, value in data.iteritems()
            }
        # if it's anything else, return it in its original form
        return data

    def json_load_byteified(file_handle):
        return _byteify(
            json.load(file_handle, object_hook=_byteify),
            ignore_dicts=True
        )

    def json_loads_byteified(json_text):
        return _byteify(
            json.loads(json_text, object_hook=_byteify),
            ignore_dicts=True
        )

    json_loads = json_loads_byteified


def Geometry_pzf_dict(self):
    """Construct common part of all Geometry pzf dicts"""
    kargs = {}
    kargs['coords'] = self.coords
    if self.prop is not None:
        kargs['prop'] = self.prop
    if self.fields:
        for k in self.fields:
            f = self.fields[k]
            kargs['field__%s__%s' % (f.fldtype,k)] = f.data
    if self.attrib.keys():
        kargs['attrib'] = json.dumps(self.attrib)
    return kargs

def Formex_pzf_dict(self):
    kargs = Geometry.pzf_dict(self)
    if self.eltype:
        kargs['eltype'] = self.eltype
    return kargs

def Mesh_pzf_dict(self):
    kargs = Geometry.pzf_dict(self)
    kargs['elems'] = self.elems
    kargs['eltype'] = self.elName()
    return kargs

def PolyLine_pzf_dict(self):
    kargs = Geometry.pzf_dict(self)
    if self.closed:
        kargs['closed'] = []
    return kargs


Geometry.pzf_dict = Geometry_pzf_dict
Formex.pzf_dict = Formex_pzf_dict
Mesh.pzf_dict = Mesh_pzf_dict
PolyLine.pzf_dict = PolyLine_pzf_dict




def savePZF(filename,**kargs):
    """Save pyFormex objects to a file in PGF format.

    Parameters
    ----------
    filename: str
        Name of the file on which to save the objects. It is recommended
        to use an extension '.pzf'.
    kargs: keyword arguments
        The objects to be saved. Each object will be saved with a name
        equal to the keyword argument. Currently only objects of classes
        Formex, Mesh and TriSurface can be saved.

    Notes
    -----
    See also example SaveLoad.

    """
    save_dict = {}
    for k in kargs:
        o = kargs[k]
        if hasattr(o,'pzf_dict'):
            clas = o.__class__.__name__
            d = utils.prefixDict(o.pzf_dict(),'%s__%s__' % (k,clas))
        else:
            print("Object %s of type %s can not (yet) be written to PZF file: kipping." % (k,type(o)))
        save_dict.update(d)

    print("Saving %s objects to PZF file %s" % (len(save_dict),filename))
    print("Contents: %s" % sorted(save_dict.keys()))
    with open(filename,'wb') as fil:
        np.savez(fil,**save_dict)


def split_PZF_keys(d):
    D = {}

    for k in d:
        s = k.split('__')
        if len(s) >= 3:
            name, clas, attr = s[:3]
            od = D.setdefault(name, {'class':clas})
            od = D[name]
            if attr in ['eltype']:
                od[attr] = str(d[k])
            elif attr=='field':
                if 'fields' not in od:
                    od['fields'] = []
                od['fields'].append(k)
            else:
                od[attr] = None if d[k].tolist() is None else d[k]

    for k in D:
        if not 'class' in D[k]:
            raise ValueError("Invalid PZF file: no 'class' attribute for object'%s'" % k)
    return D


def loadFormex(**kargs):
    #print("loadFormex",kargs.keys())
    coords = kargs['coords']
    kargs = utils.selectDict(kargs,['prop','eltype'])
    if 'eltype' in kargs and kargs['eltype'] == 'None':
          del kargs['eltype']
    F = Formex(coords,**kargs)
    return F

def loadMesh(**kargs):
    #print("loadMesh",kargs.keys())
    kargs = utils.selectDict(kargs,['coords','elems','prop','eltype'])
    M = Mesh(**kargs)
    return M

def loadPolyLine(**kargs):
    #print("loadPolyLine",kargs.keys())
    closed = 'closed' in kargs
    kargs = utils.selectDict(kargs,['coords'])
    PL = PolyLine(closed=closed,**kargs)
    return PL

def loadFields(obj,pzfd,fields):
    """Load fields from pzf file on an object"""
    for f in fields:
        fldtype, fldname = f.split('__')[3:]
        data = pzfd[f]
        obj.addField(fldtype,data,fldname)

def loadAttrib(obj,attrib):
    """Load attrib dict on the object"""
    attrib = bytes(attrib)
    d = json_loads(attrib)
    print("attribs for %s object: %s" % (obj.__class__.__name__,d))
    obj.attrib(**d)


def loadPZF(fil):
    """Load pyFormex objects from a file in PGF format.

    Parameters
    ----------
    fil: str
        Name of the file from which to load the objects.
        It is normally a file with extension '.pzf'.

    Returns
    -------
    dict
        A dictionary with the objects read from the file. The keys in the dict
        are the object names used when creating the file.

    Notes
    -----
    See also example SaveLoad.

    """
    print("Reading PZF file %s" % fil)
    D = np.load(fil)
    d = split_PZF_keys(D)
    for k in d:
        O = None
        dk = d[k]
        clas = dk['class']
        del dk['class']
        print("Loading %s '%s'" % (clas,k))
        if clas == 'Formex':
            O = loadFormex(**dk)
        elif clas == 'Mesh':
            O = loadMesh(**dk)
        elif clas == 'TriSurface':
            O = loadMesh(**dk)
        elif clas == 'PolyLine':
            O = loadPolyLine(**dk)
        else:
            utils.warn("Objects of class '%s' can currently not yet be loaded" % clas)
        if O is not None:
            if 'fields' in dk:
                loadFields(O,D,dk['fields'])
            if 'attrib' in dk:
                loadAttrib(O,dk['attrib'])

        d[k] = O
    return d

# End
