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
"""Geometry menu

This is a pyFormex plugin menu. It is not intended to be loaded into
pyFormex using the plugin facility.

The geometry menu is the major interactive geometry menu in pyFormex.
Many features from other tool menus may later be inegrated into this one.
"""

import pyformex as pf
from pyformex import utils
from pyformex import fileread
from pyformex import filewrite
from pyformex import saveload
from pyformex import simple

from pyformex.geomfile import GeometryFile
from pyformex.gui import menu
from pyformex.plugins import objects
from pyformex.plugins import partition
from pyformex.plugins import sectionize
from pyformex.gui.draw import *

_name_ = 'geometry_menu'

# settings for this module
outline_linewidth = 2
outline_color = 'red'


##################### selection of objects ##########################

# We put these in an init function to allow --doctest to run without GUI

def _init_():
    global selection
    global selection_F, selection_M, selection_TS, selection_PL, selection_NC, setSelection, drawSelection
    if pf.GUI:
        selection = pf.GUI.selection['geometry']


def geomList():
    """Return a list with all the currently displayed geometry actors"""
    return selection.check()


def set_selection(clas='geometry'):
    sel = pf.GUI.selection.get(clas)
    if sel:
        res = sel.ask()
        if res is None:
            pf.warning('Nothing to select')
            return

        if not sel.names:
            print("Nothing selected")

        selection.set(sel.names)
        selection.draw()


def shrinkRedraw():
    """Toggle the shrink mode"""
    setShrink()
    selection.draw()


def draw_convex_hull(n):
    """Draw the convex hull of a Geometry.

    """
    pf.PF['_convex_hull_'] = H = named(n).convexHull()
    draw(H, color='red')

def draw_convex_hull2D(n):
    """Draw the 2D convex hulls of a Geometry.

    """
    pf.PF['_convex_hull_2D'] = H = [named(n).convexHull(i) for i in range(3)]
    draw(H, color='green')

# add a toggle for drawing the convex hulls
def toggleConvexHull(self, onoff=None):
    self.toggleAnnotation(draw_convex_hull, onoff)
def toggleConvexHull2D(self, onoff=None):
    self.toggleAnnotation(draw_convex_hull2D, onoff)

objects.DrawableObjects.toggleConvexHull = toggleConvexHull
objects.DrawableObjects.toggleConvexHull2D = toggleConvexHull2D

##################### read and write ##########################


# TODO: this should be moved to core (in script?)
def readGeometry(filename, filetype=None, **kargs):
    """Read geometry from a stored file.

    This is a wrapper function over several other functions specialized
    for some file type. Some file types require the existence of more
    than one file, may need to write intermediate files, or may call
    external programs.

    The return value is a dictionary with named geometry objects read from
    the file.

    If no filetype is given, it is derived from the filename extension.
    Currently the following file types can be handled.

    'pgf': pyFormex Geometry File. This is the native pyFormex geometry
        file format. It can store multiple parts of different type, together
        with their name.
    'surface': a global filetype for any of the following surface formats:
        'stl', 'gts', 'off', 'neu'
    'obj': .obj files (3- and 4-plex meshes only, no fancy things)
    'inp': Abaqus and CalculiX input format
    'tetgen':
    """
    filename = Path(filename)
    res = {}
    compr = None
    if filetype is None:
        filetype, compr = filename.ftype_compr()

    print("Reading file %s of type '%s' (%s)" % (filename, filetype, compr))

    if filetype == 'pgf':
        res = readGeomFile(filename)

    elif filetype == 'pzf':
        res = saveload.loadPZF(filename)

    elif filetype in ['obj', 'ply']:
        reader = {'obj':fileread.readOBJ, 'ply':fileread.readPLY}[filetype]
        coords, elems = reader(filename, mplex=kargs.get('mplex',None))
        coords = Coords(coords)
        name = next(utils.autoName(Mesh))
        for nplex in elems:
            if nplex <= 4:
                els = Elems(elems[nplex], eltype=None)
                mesh = Mesh(coords, els)
                res[f"{name}-{mesh.elems.eltype}"] = mesh
            else:
                pf.verbose(1, f"Skipping {elems[nplex].shape[0]} elements of plexitude {nplex}")

    # Beware! this should come after 'obj', otherwise
    # non-triangles in the .obj file will be skipped
    elif filetype in utils.fileTypes('surface'):
        surf = TriSurface.read(filename)
        name = next(utils.autoName(TriSurface))
        res = {name: surf}

    elif filetype == 'inp':
        parts = fileread.readInpFile(filename)
        color_by_part = len(parts) > 1
        j = 0
        for name in parts:
            for i, mesh in enumerate(parts[name].meshes()):
                p = j if color_by_part else i
                print("Color %s" % p)
                res["%s-%s" % (name, i)] = mesh.setProp(p)
            j += 1

    elif filetype in utils.fileTypes('tetgen'):
        from pyformex.plugins import tetgen
        res = tetgen.readTetgen(filename)

    else:
        error("Can not import from file %s of type %s" % (filename, filetype))

    return res


def importGeometry(select=True, draw=True, ftype=None, compr=False):
    """Read geometry from file.

    If select is True (default), the imported geometry becomes the current
    selection.
    If select and draw are True (default), the selection is drawn.
    """
    if ftype is None:
        ftype = ['pgf', 'pyf', 'pzf', 'surface', 'poly', 'off', 'stl', 'gts', 'smesh', 'neu', 'inp', 'all']
    elif isinstance(ftype, list):
        pass
    else:
        ftype = [ftype]
    cur = pf.cfg['workdir']
    #fn = askFilename(cur=cur, filter=ftype, compr=compr)
    from pyformex.gui.dialogs import FileDialog
    #print(ftype)
    if ftype == ['poly']:
        extra = [_I('mplex', 4)]
    else:
        extra = []
    #print(extra)
    dia = FileDialog(filter=ftype, mode='exist', extra=extra, compr=compr)
    res = dia.getResults()
    if res:
        print("Reading geometry file %s" % res['filename'])
        with busyCursor():
            res = readGeometry(**res)
            export(res)
        print("Items read: %s" % ', '.join(["'%s'(%s)" % (k, res[k].__class__.__name__) for k in res]))
        if select:
            selection.set([k for k in res.keys() if not k.startswith('_')])
            pf.GUI.selection['surface'].set([n for n in selection.names if isinstance(named(n), TriSurface)])

            if draw:
                selection.draw()
                zoomAll()
        return res
    return {}


def importPgf():
    importGeometry(ftype='pgf', compr=True)

def importPzf(_canvas=True, _camera=True):
    res = importGeometry(ftype='pzf', compr=False, draw=False)
    selection.draw()
    # TODO:  make camera settings an optional argument of zoomAll ?
    if '_canvas' in res:
        if _canvas or ack("The PZF file contains canvas and camera settings.\nDo you want to apply them?"):
            settings = res['_canvas']
            pf.GUI.viewports.loadConfig(settings)
            pf.GUI.viewports.update()
            # TODO: this is needed to update the camera. Not sure why:
            # isn't this included in viewports.update ???
            pf.canvas.update()
    elif '_camera' in res:
        if _camera or ack("The PZF file contains camera settings.\nDo you want to apply them?"):
            settings = res['_camera']
            # Force aspect to that of canvas
            settings['aspect'] = pf.canvas.aspect
            pf.canvas.camera.loadConfig(settings)
            pf.canvas.update()
    else:
        zoomAll()

def importSurface():
    importGeometry(ftype=['surface', 'pgf', 'vtk', 'all'], compr=True)

def importObj():
    importGeometry(ftype='obj')

def importPoly():
    importGeometry(ftype=['poly'])

def importInp():
    importGeometry(ftype='inp')

def importTetgen():
    importGeometry(ftype='tetgen')

def importAny():
    importGeometry(ftype=None)


def importModel(*filenames):
    """Read one or more element meshes into pyFormex.

    Models are composed of nodes and elems stored on a .mesh file.
    One or more filenames can be specified.
    If none is given, the user will be asaked.
    """
    if not filenames:
        filenames = askFilename(".", "*.mesh", mode='multi')
        if not filenames:
            return

    with busyCursor():
        for f in filenames:
            fn = Path(f)
            d = fileread.readMeshFile(fn)
            modelname = fn.stem
            export({modelname: d})
            M = fileread.extractMeshes(d)
            names = ["%s-%d"%(modelname, i) for i in range(len(M))]
            export2(names, M)


def readInp(fn=None):
    """Read an Abaqus .inp file and convert to pyFormex .mesh.

    """
    if fn is None:
        fn = askFilename(".", "*.inp", mode='multi')
        if not fn:
            return

        with busyCursor():
            for f in fn:
                fileread.convertInp(f)
        return


def writeGeometry(obj, filename, ftype=None, compr=False, **kargs):
    """Write the geometry items in objdict to the specified file.

    Returns the number of objects written.
    """
    nobj = 0
    filename = Path(filename)
    if ftype is None:
        ftype, compr = filename.ftype_compr()

    if ftype in ['pzf']:
        res = ask("Include the current camera/canvas settings?", ["No", "Camera only", "Full Canvas Layout"])
        if res.startswith("Camera"):
            obj['_camera'] = True
        elif res.startswith("Full"):
            obj['_canvas'] = True

    print("Writing file of type %s" % ftype)

    if ftype in utils.fileTypes('pgf', compr=compr):
        sep = '' if kargs['mode']=='binary' else ' '
        shortlines = kargs['mode'].startswith('short')
        nobj = writeGeomFile(filename, obj, sep=sep, shortlines=shortlines)

    elif ftype in utils.fileTypes('pzf', compr=compr):
        saveload.savePZF(filename, **obj)
        nobj = len(obj)

    elif ftype in utils.fileTypes('obj', compr=compr) or \
         ftype in utils.fileTypes('off', compr=compr) or \
         ftype in utils.fileTypes('ply', compr=compr):
        for name in obj:
            # There is only one because of the single selection mode
            mesh = obj[name]
            if not isinstance(mesh, Mesh):
                try:
                    mesh = mesh.toMesh()
                except Exception:
                    error("Object is not a Mesh and can not be converted to a Mesh.")
                    continue
            if ftype in utils.fileTypes('obj', compr=compr):
                filewrite.writeOBJ(filename, mesh)
            elif ftype in utils.fileTypes('off', compr=compr):
                filewrite.writeOFF(filename, mesh)
            elif ftype in utils.fileTypes('ply', compr=compr):
                filewrite.writePLY(filename, mesh.coords,
                                   {mesh.nplex():mesh.elems})
            nobj += 1

    else:
        error("Don't know how to export in '%s' format" % ftype)

    return nobj


def exportGeometry(ftype, single=False, compr=True, **kargs):
    """Write geometry to file.

    - ftype: output file format
    - single = True: write one object
    - compr = True: allow transparent compression
    """
    if ftype=='pzf':
        from pyformex.gui.menus.Globals import database as db
    else:
        db = selection
    db.ask(single=single)
    if not db.check(single=single):
        return

    cur = pf.cfg['workdir']
    res = askFile(cur=cur, filter=ftype, compr=compr, **kargs)
    if res:
        fn = res['filename']
        del res['filename']
        print(f"Writing geometry file {fn}")
        print(res)
        res = writeGeometry(db.odict(), fn, compr=compr, **res)
        print(f"Contents: {res}")


def exportPgf():
    kargs = {
        'compr': True,
        'compression': 4,
        'fmode': 'binary',
    }
    exportGeometry('pgf', single=False, **kargs)

def exportPzf():
    exportGeometry('pzf', single=False)
def exportOff():
    exportGeometry('off', single=True)
def exportObj():
    exportGeometry('obj', single=True)
def exportPly():
    exportGeometry('ply', single=True)


def convertGeometryFile():
    """Convert pyFormex geometry file to latest format."""
    cur = pf.cfg['workdir']
    fn = askFilename(cur=cur, filter=['pgf', 'all'])
    if fn:
        from pyformex.geomfile import GeometryFile
        print("Converting geometry file %s to version %s" % (fn, GeometryFile._version_))
        GeometryFile(fn).rewrite()

##################### properties ##########################


def setAttributes():
    """Set the attributes of a collection."""
    FL = selection.check()
    if FL:
        name = selection.names[0]
        F = FL[0]
        try:
            color = F.color
        except Exception:
            color = 'black'
        try:
            alpha = F.alpha
        except Exception:
            alpha = 0.7
        try:
            visible = F.visible
        except Exception:
            visible = True
        res = askItems([
            _I('caption', name),
            _I('color', color, itemtype='color'),
            _I('alpha', alpha, itemtype='fslider', min=0.0, max=1.0),
            _I('visible', visible, itemtype='bool'),
            ])
        if res:
            color = res['color']
            print(color)
            for F in FL:
                F.color = color
            selection.draw()


def printDataSize():
    for s in selection.names:
        S = named(s)
        try:
            size = S.info()
        except Exception:
            size = 'no info available'
        print("* %s (%s): %s" % (s, S.__class__.__name__, size))


##################### conversion ##########################

def toFormex(suffix=''):
    """Transform the selected Geometry objects to Formices.

    If a suffix is given, the Formices are stored with names equal to the
    object names plus the suffix, else, the original object names will be
    reused.
    """
    if not selection.check():
        selection.ask()

    if not selection.names:
        return

    names = selection.names
    if suffix:
        names = [n + suffix for n in names]

    values = [named(n).toFormex() for n in names]
    export2(names, values)

    clear()
    selection.draw()


def toMesh(suffix=''):
    """Transform the selected Geometry objects to Meshes.

    If a suffix is given, the Meshes are stored with names equal to the
    Formex names plus the suffix, else, the Formex names will be used
    (and the Formices will thus be cleared from memory).
    """
    if not selection.check():
        selection.ask()

    if not selection.names:
        return

    names = selection.names
    objects = [named(n) for n in names]
    if suffix:
        names = [n + suffix for n in names]

    print("CONVERTING %s" % names)
    meshes =  dict([(n, o.toMesh()) for n, o in zip(names, objects) if hasattr(o, 'toMesh')])
    print("Converted %s" % list(meshes.keys()))
    export(meshes)

    selection.set(list(meshes.keys()))


def toSurface(suffix=''):
    """Transform the selected Geometry objects to TriSurfaces.

    If a suffix is given, the TriSurfaces are stored with names equal to the
    Formex names plus the suffix, else, the Formex names will be used
    (and the Formices will thus be cleared from memory).
    """
    if not selection.check():
        selection.ask()

    if not selection.names:
        return

    names = selection.names
    objects = [named(n) for n in names]

    ok = [o.nplex()==3 for o in objects]
    print(ok)
    if not all(ok):
        warning("Only objects with plexitude 3 can be converted to TriSurface. I can not convert the following objects: %s" % [n for i, n in zip(ok, names) if not i])
        return

    if suffix:
        names = [n + suffix for n in names]

    print("CONVERTING %s" % names)
    surfaces =  dict([(n, TriSurface(o)) for n, o in zip(names, objects)])
    print("Converted %s" % list(surfaces.keys()))
    export(surfaces)

    selection.set(list(surfaces.keys()))


#############################################
### Perform operations on selection #########
#############################################


def scaleSelection():
    """Scale the selection."""
    FL = List(selection.checkOrAsk())
    if FL:
        res = askItems(caption = 'Scale Parameters', items=[
            _I('uniform', True),
            _I('scale1', 1.0, text='Uniform scale'),
            _I('scale3', (1.0, 1.0, 1.0), itemtype='point',
               text='Non-uniform scale'),
            ], enablers=[
                ('uniform', True, 'scale1'),
                ('uniform', False, 'scale3'),
            ])
        if res:
            scale = res['scale1'] if res['uniform'] else res['scale3']
            selection.changeValues(FL.scale(scale=scale))
            selection.drawChanges()


def translateSelection():
    """Translate the selection."""
    FL = List(selection.checkOrAsk())
    if FL:
        res = askItems(caption = 'Translation Parameters', items=[
            _C('',[
                _I('global', True,
                   tooltip='If checked, translate in global axis direction')
            ]),
            _C('',[
                _I('axis', 0, min=0, max=2)
            ]),
            _I('direction', (1.,0.,0.), itemtype='point'),
            _I('distance', 1.0),
            ], enablers=[
                ('global', True, 'axis'),
                ('global', False, 'direction'),
            ])
        if res:
            dir = res['axis'] if res['global'] else res['direction']
            dist = res['distance']
            selection.changeValues([
                F.translate(dir=dir, step=dist)
                for F in FL])
            selection.drawChanges()


def centerSelection():
    """Center the selection."""
    FL = List(selection.checkOrAsk())
    if FL:
        selection.changeValues([F.translate(-F.center()) for F in FL])
        selection.drawChanges()


def rotateSelection():
    """Rotate the selection."""
    FL = List(selection.checkOrAsk())
    if FL:
        res = askItems(caption = 'Rotation Parameters', items=[
            _C('',[
                _I('global', True,
                   tooltip='If checked, rotate around global axis')
            ]),
            _C('',[
                _I('axis', 0, min=0, max=2)
            ]),
            _I('direction', (1.,0.,0.), itemtype='point',
               tooltip='Vector along rotation axis'),
            _I('point', (0.,0.,0.), itemtype='point',
               tooltip='Point on rotation axis'),
            _I('angle', 90.0, tooltip='Rotation angle in degrees'),
            ], enablers=[
                ('global', True, 'axis'),
                ('global', False, 'direction'),
            ])
        if res:
            axis = res['axis'] if res['global'] else res['direction']
            angle = res['angle']
            around = res['point']
            print(type(around))
            if all([x==0.0 for x in around]):
                around = None
            selection.changeValues([
                F.rotate(angle=angle, axis=axis, around=around) for F in FL])
            selection.drawChanges()


def permuteAxes():
    """Permute the global axes."""
    FL = List(selection.checkOrAsk())
    if FL:
        res = askItems(caption = 'Axes Permutation Parameters', items=[
            _I('order', (0,1,2), itemtype='ivector',
               tooltip='The old axes to become the new x,y,z')
            ])
        if res:
            order = res['order']
            selection.changeValues([F.permuteAxes(order) for F in FL])
            selection.drawChanges()


#############################################
###  Property functions
#############################################


def splitProp():
    """Split the selected object based on property values"""
    from pyformex.plugins import partition

    F = selection.check(single=True)
    if not F:
        return

    name = selection[0]
    partition.splitProp(F, name)


#############################################
###  Create Geometry functions
#############################################


def convertFormex(F, totype):
    if totype != 'Formex':
        F = F.toMesh()
        if totype == 'TriSurface':
            F = TriSurface(F)
    return F


def convert_Mesh_TriSurface(F, totype):
    if totype == 'Formex':
        return F.toFormex()
    else:
        return globals()[totype](F)


base_patterns = [
    'l:1',
    'l:2',
    'l:12',
    'l:127',
    ]

def createGrid():
    from pyformex.plugins import surface_menu
    _data_ = _name_+'createGrid_data'
    dia = Dialog(
        items = [
            _I('name', '__auto__'),
            _I('object type', choices=['Formex', 'Mesh', 'TriSurface']),
            _I('base', choices=base_patterns),
            _I('nx', 4),
            _I('ny', 2),
            _I('stepx', 1.),
            _I('stepy', 1.),
            _I('taper', 0),
            _I('bias', 0.),
             ]
        )
    if _data_ in pf.PF:
        dia.updateData(pf.PF[_data_])
    res = dia.getResults()
    if res:
        pf.PF[_data_] = res
        name = res['name']
        if name == '__auto__':
            name = next(utils.autoName(res['object type']))
        F = Formex(res['base']).replic2(
            n1=res['nx'], n2=res['ny'],
            t1=res['stepx'], t2=res['stepy'],
            bias=res['bias'], taper=res['taper'])
        F = convertFormex(F, res['object type'])
        export({name: F})
        selection.set([name])
        if res['object type'] == 'TriSurface':
            surface_menu.selection.set([name])
        selection.draw()


def createRectangle():
    from pyformex.plugins import surface_menu
    _data_ = _name_+'createRectangle_data'
    dia = Dialog(
        items = [
            _I('name', '__auto__'),
            _I('object type', choices=['Formex', 'Mesh', 'TriSurface']),
            _I('nx', 1),
            _I('ny', 1),
            _I('width', 1.),
            _I('height', 1.),
            _I('bias', 0.),
            _I('diag', 'up', choices=['none', 'up', 'down', 'x-both']),
             ]
        )
    if _data_ in pf.PF:
        dia.updateData(pf.PF[_data_])
    res = dia.getResults()
    if res:
        pf.PF[_data_] = res
        name = res['name']
        if name == '__auto__':
            name = next(utils.autoName(res['object type']))
        F = simple.rectangle(
            nx=res['nx'], ny=res['ny'],
            b=res['width'], h=res['height'],
            bias=res['bias'], diag=res['diag'][0])
        F = convertFormex(F, res['object type'])
        export({name: F})
        selection.set([name])
        if res['object type'] == 'TriSurface':
            surface_menu.selection.set([name])
        selection.draw()


def createCylinder():
    from pyformex.plugins import surface_menu
    _data_ = _name_+'createCylinder_data'
    dia = Dialog(items=[
            _I('name', '__auto__'),
            _I('object type', choices=['Formex', 'Mesh', 'TriSurface']),
            _I('base diameter', 1.),
            _I('top diameter', 1.),
            _I('height', 2.),
            _I('angle', 360.),
            _I('div_along_length', 6),
            _I('div_along_circ', 12),
            _I('bias', 0.),
            _I('diag', 'up', choices=['none', 'up', 'down', 'x-both']),
            ],
        )
    if _data_ in pf.PF:
        dia.updateData(pf.PF[_data_])
    res = dia.getResults()
    if res:
        pf.PF[_data_] = res
        name = res['name']
        if name == '__auto__':
            name = next(utils.autoName(res['object type']))

        F = simple.cylinder(
            L=res['height'],
            D=res['base diameter'],
            D1=res['top diameter'],
            angle=res['angle'],
            nt=res['div_along_circ'],
            nl=res['div_along_length'],
            bias=res['bias'],
            diag=res['diag'][0]
            )

        F = convertFormex(F, res['object type'])
        export({name: F})
        selection.set([name])
        if res['object type'] == 'TriSurface':
            surface_menu.selection.set([name])
        selection.draw()


def createCone():
    from pyformex.plugins import surface_menu
    _data_ = _name_+'createCone_data'
    res = {
        'name': '__auto__',
        'object type': 'Formex',
        'radius': 1.,
        'height': 1.,
        'angle': 360.,
        'div_along_radius': 6,
        'div_along_circ': 12,
        'diagonals': 'up',
        }
    if _data_ in pf.PF:
        res.update(pf.PF[_data_])

    res = askItems(store=res, items=[
        _I('name'),
        _I('object type', choices=['Formex', 'Mesh', 'TriSurface']),
        _I('radius'),
        _I('height'),
        _I('angle'),
        _I('div_along_radius'),
        _I('div_along_circ'),
        _I('diagonals', choices=['none', 'up', 'down']),
        ])

    if res:
        pf.PF[_data_] = res
        name = res['name']
        if name == '__auto__':
            name = next(utils.autoName(res['object type']))

        F = simple.sector(r=res['radius'], t=res['angle'], nr=res['div_along_radius'],
                          nt=res['div_along_circ'], h=res['height'], diag=res['diagonals'])

        F = convertFormex(F, res['object type'])
        export({name: F})
        selection.set([name])
        if res['object type'] == 'TriSurface':
            surface_menu.selection.set([name])
        selection.draw()


def createSphere():
    from pyformex.plugins import surface_menu
    _data_ = _name_+'createSphere_data'
    dia = Dialog(
        items = [
            _I('name', '__auto__'),
            _I('object type', itemtype='radio', choices=['TriSurface', 'Mesh', 'Formex']),
            _I('method', choices=['icosa', 'octa', 'geo']),
            _I('ndiv', 8),
            _I('nx', 36),
            _I('ny', 18),
             ],
        enablers=[
            ('method', 'icosa', 'ndiv'),
            ('method', 'octa', 'ndiv'),
            ('method', 'geo', 'nx', 'ny'),
            ],
        )
    if _data_ in pf.PF:
        dia.updateData(pf.PF[_data_])
    res = dia.getResults()
    if res:
        pf.PF[_data_] = res
        name = res['name']
        if name == '__auto__':
            name = next(utils.autoName(res['object type']))
        if res['method'] in ['icosa', 'octa']:
            F = simple.sphere(res['ndiv'], base=res['method'])
            print("Surface has %s vertices and %s faces" % (F.ncoords(), F.nelems()))
            F = convert_Mesh_TriSurface(F, res['object type'])
        else:
            F = simple.sphere3(res['nx'], res['ny'])
            F = convertFormex(F, res['object type'])
            print("Surface has  %s faces" % F.nelems())
        export({name: F})
        selection.set([name])
        if res['object type'] == 'TriSurface':
            surface_menu.selection.set([name])
        selection.draw()


#############################################
###  Principal Axes
#############################################


def showPrincipal():
    """Show the principal axes."""
    from pyformex import coordsys
    F = selection.check(single=True)
    if not F:
        return
    # compute the axes
    if isinstance(F, TriSurface):
        res = ask("Does the model represent a surface or a volume?", ["Surface", "Volume"])
        I = F.inertia(res == "Volume")
    else:
        I = F.inertia()
    C = I.ctr
    Iprin, Iaxes = I.principal()
    printar("Center of gravity: ", C)
    printar("Principal Directions: ", Iaxes)
    printar("Principal Values: ", Iprin)
    printar("Inertia tensor: ", I)
    # display the axes
    CS = coordsys.CoordSys(rot=Iaxes, trl=C)
    size = F.dsize()
    drawAxes(CS, size=size, psize=0.1*size)
    data = (I, Iprin, Iaxes)
    export({'_principal_data_': data})
    return data


def rotatePrincipal():
    """Rotate the selection according to the last shown principal axes."""
    try:
        data = named('_principal_data_')
    except Exception:
        data = showPrincipal()
    FL = selection.check()
    if FL:
        ctr, rot = data[0].ctr, data[2]
        selection.changeValues([F.trl(-ctr).rot(rot.transpose()).trl(ctr) for F in FL])
        selection.drawChanges()


def transformPrincipal():
    """Transform the selection according to the last shown principal axes.

    This is analog to rotatePrincipal, but positions the object at its center.
    """
    try:
        data = named('_principal_data_')
    except Exception:
        data = showPrincipal()
    FL = selection.check()
    if FL:
        ctr, rot = data[0].ctr, data[2]
        selection.changeValues([F.trl(-ctr).rot(rot.transpose()) for F in FL])
        selection.drawChanges()


#############################################
###  Mesh functions
#############################################


def doOnSelectedMeshes(method):
    """Apply some method to all selected meshes"""
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    meshes = [method(m) for m in meshes]
    export2(selection.names, meshes)
    clear()
    selection.draw()


def reverseMesh():
    """Fuse the nodes of a Mesh"""
    doOnSelectedMeshes(Mesh.reverse)

def removeDegenerate():
    doOnSelectedMeshes(Mesh.removeDegenerate)

def removeDuplicate():
    doOnSelectedMeshes(Mesh.removeDuplicate)

def compactMesh():
    """Compact the Mesh"""
    doOnSelectedMeshes(Mesh.compact)

def peelOffMesh():
    """Peel the Mesh"""
    doOnSelectedMeshes(Mesh.peel)


def fuseMesh():
    """Fuse the nodes of a Mesh"""
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    res = askItems(caption='Fuse parameters', items=[
        _I('Relative Tolerance', 1.e-5),
        _I('Absolute Tolerance', 1.e-5),
        _I('Shift', 0.5),
        _I('Points per box', 1)])
    if not res:
        return

    before = [m.ncoords() for m in meshes]
    meshes = [m.fuse(
        rtol = res['Relative Tolerance'],
        atol = res['Absolute Tolerance'],
        shift = res['Shift'],
        ppb = res['Points per box'],
        ) for m in meshes]
    after = [m.ncoords() for m in meshes]
    print("Number of points before fusing: %s" % before)
    print("Number of points after fusing: %s" % after)
    names = ["%s_fused" % n for n in selection.names]
    export2(names, meshes)
    selection.set(names)
    clear()
    selection.draw()


def smoothMesh():
    """Smooth the Mesh."""
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    _name_ = 'Smoothing parameters'
    store = pf.PF.get(_name_, {
        'niter': 1,
        'lamb': 0.5,
        'mu': -0.5,
        'border': 'sep',
        'level': 1,
        'exclude': [],
        'weight': 'uniform',
        })
    res = askItems(caption=_name_, store=store, items=[
        _I('niter', min=1),
        _I('lamb', min=0.0, max=1.0),
        _I('mu', min=-1.0, max=0.0),
        _I('border', choices=['sep', 'fix', 'incl'],),
        _I('level', min=0, max=3),
        _I('exclude',),
        _I('weight', choices=['uniform', 'inverse', 'distance',
                              'sqinverse', 'sqdistance']),
    ],)
    if not res:
        return

    meshes = [m.smooth(**res) for m in meshes]
    export2(selection.names, meshes)
    clear()
    selection.draw()


def subdivideMesh():
    """Create a mesh by subdividing existing elements.

    """
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    eltypes = {m.elName() for m in meshes}
    print("eltypes in selected meshes: %s" % eltypes)
    if len(eltypes) > 1:
        warning("I can only subdivide meshes with the same element type\nPlease narrow your selection before trying conversion.")
        return

    oktypes = ['tri3', 'quad4']
    eltype = eltypes.pop()
    if eltype not in ['tri3', 'quad4']:
        warning("I can only subdivide meshes of types %s" % ', '.join(oktypes))
        return

    if eltype == 'tri3':
        items = [_I('ndiv', 4)]
    elif eltype == 'quad4':
        items = [_I('nx', 4), _I('ny', 4)]
    res = askItems(items)

    if not res:
        return
    if eltype == 'tri3':
        ndiv = [res['ndiv']]
    elif eltype == 'quad4':
        ndiv = [res['nx'], res['ny']]
    meshes = [m.subdivide(*ndiv) for m in meshes]
    export2(selection.names, meshes)
    clear()
    selection.draw()


def convertMesh():
    """Transform the element type of the selected meshes.

    """
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    eltypes = {m.elType() for m in meshes}
    print("eltypes in selected meshes: %s" % [str(e) for e in eltypes])
    if len(eltypes) > 1:
        warning("I can only convert meshes with the same element type\nPlease narrow your selection before trying conversion.")
        return
    if len(eltypes) == 1:
        fromtype = eltypes.pop()
        choices = ["%s -> %s" % (fromtype, to) for to in fromtype.conversions]
        if len(choices) == 0:
            warning("Sorry, can not convert a %s mesh"%fromtype)
            return
        res = askItems([
            _I('_conversion', itemtype='vradio', text='Conversion Type', choices=choices),
            _I('_compact', True),
            _I('_merge', itemtype='hradio', text="Merge Meshes", choices=['None', 'Each', 'All']),
            ])
        if res:
            globals().update(res)
            print("Selected conversion %s" % _conversion)
            totype = _conversion.split()[-1]
            names = ["%s_converted" % n for n in selection.names]
            meshes = [m.convert(totype) for m in meshes]
            if _merge == 'Each':
                meshes = [m.fuse() for m in meshes]
            elif  _merge == 'All':
                from pyformex.mesh import mergeMeshes
                #print(_merge)
                coords, elems = mergeMeshes(meshes)
                #print(elems)
                ## names = [ "_merged_mesh_%s" % e.nplex() for e in elems ]
                ## meshes = [ Mesh(coords,e,eltype=meshes[0].elType()) for e in elems ]
                ## print meshes[0].elems
                meshes = [Mesh(coords, e, m.prop, m.eltype) for e, m in zip(elems, meshes)]
            if _compact:
                print("compacting meshes")
                meshes = [m.compact() for m in meshes]

            export2(names, meshes)
            selection.set(names)
            clear()
            selection.draw()


def renumberMesh(order='elems'):
    """Renumber the nodes of the selected Meshes.

    """
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    meshes = [M.renumber(order) for M in meshes]
    export2(selection.names, meshes)
    clear()
    selection.draw()


def renumberMeshRandom():
    """Renumber the nodes of the selected Meshes in random order.

    """
    renumberMesh('random')


def renumberMeshFront():
    """Renumber the nodes of the selected Meshes in random order.

    """
    renumberMesh('front')


def getBorderMesh():
    """Create the border Meshes for the selected Meshes.

    """
    meshes = selection.checkOrAsk(allowed=Mesh)
    if not meshes:
        return

    meshes = [M.getBorderMesh() for M in meshes]
    names = ["%s_border" % n for n in selection.names]
    export2(names, meshes)
    selection.set(names)
    clear()
    selection.draw()


def addOutline():
    """Draw the outline of the current rendering"""
    w, h = pf.canvas.getSize()
    res = askItems([
        _I('w', w, text='Resolution width'),
        _I('h', h, text='Resolution height'),
        _I('level', 0.5, text='Isoline level'),
#        _I('Background color', 1),
        _I('nproc', 0, text='Number of processors'),
        ])

    if not res:
        return

    G = pf.canvas.outline(size=(res['w'], res['h']), level=res['level'], nproc=res['nproc'])
    OA = draw(G, color=outline_color, view='cur', bbox='last', linewidth=outline_linewidth, flat=-True, ontop=True)
    if OA:
        OA = OA.object
        export({'_outline_': OA})


################### menu #################

_menu = 'Geometry'


def mySettings():
    res = askItems([
        _I('outline_linewidth', outline_linewidth),
        _I('outline_color', outline_color),
        ])
    if res:
        globals().update(res)


def loadDxfMenu():
    pass


def toggleNumbersOntop():
    selection.editAnnotations(ontop='')


def create_menu():
    """Create the plugin menu."""
    from pyformex.plugins.dxf_menu import importDxf
    _init_()
    MenuData = [
        ("&Import ", [
            (utils.fileDescription('pzf').replace('z', '&z'), importPzf),
            (utils.fileDescription('pgf').replace('g', '&g'), importPgf),
            ('&'+utils.fileDescription('surface'), importSurface),
            ('&'+utils.fileDescription('poly'), importPoly),
            ('&'+utils.fileDescription('tetgen'), importTetgen),
            ('&'+utils.fileDescription('inp'), importInp),
            ("All known geometry formats", importAny),
            ("Abaqus .inp", [
                ("&Convert Abaqus .inp file", readInp),
                ("&Import Converted Abaqus Model", importModel),
                ]),
#            ("AutoCAD .dxf",[
#                ("&Import .dxf or .dxftext",importDxf),
#                ("&Load DXF plugin menu",loadDxfMenu),
#                ]),
            ('&Upgrade pyFormex Geometry File', convertGeometryFile, dict(tooltip="Convert a pyFormex Geometry File (.pgf) to the latest format, overwriting the file.")),
            ]),
        ("&Export ", [
            (utils.fileDescription('pzf').replace('z', '&z'), exportPzf),
            (utils.fileDescription('pgf').replace('g', '&g'), exportPgf),
            (utils.fileDescription('off').replace('ob', '&ob'), exportOff),
            (utils.fileDescription('obj'), exportObj),
            (utils.fileDescription('ply'), exportPly),
            ]),
        ("---", None),
        ("&Select ", [
            ('Any', set_selection),
            ('Formex', set_selection, {'data': 'formex'}),
            ('Mesh', set_selection, {'data': 'mesh'}),
            ('TriSurface', set_selection, {'data': 'surface'}),
            ('PolyLine', set_selection, {'data': 'polyline'}),
            ('Curve', set_selection, {'data': 'curve'}),
            ('NurbsCurve', set_selection, {'data': 'nurbs'}),
            ]),
        ("&Selection ", [
            ("&List", selection.printNames),
            ('&Print BBox', selection.printbbox),
            ('&Print Type/Size', printDataSize),
            ("&Clear", selection.clear),
            ("&Forget", selection.forget),
            ]),
        ("&(Re)Draw", selection.draw),
        ("---", None),
        ("Set &Attributes ", setAttributes),
        ("&Annotations ", [
             ("&Names", selection.toggleNames, dict(checkable=True)),
            ("&Elem Numbers", selection.toggleNumbers, dict(checkable=True)),
            ("&Node Numbers", selection.toggleNodeNumbers, dict(checkable=True, checked=selection.hasNodeNumbers())),
            ("&Free Edges", selection.toggleFreeEdges, dict(checkable=True, checked=selection.hasFreeEdges())),
            ("&Node Marks", selection.toggleNodes, dict(checkable=True, checked=selection.hasNodeMarks())),
            ('&Toggle Bbox', selection.toggleBbox, dict(checkable=True)),
            ('&Toggle Convex Hull', selection.toggleConvexHull, dict(checkable=True)),
            ('&Toggle Convex Hull 2D', selection.toggleConvexHull2D, dict(checkable=True)),
            ('&Toggle Shrink Mode', shrinkRedraw, dict(checkable=True)),
            ("&Toggle Numbers On Top", toggleNumbersOntop),
            ]),
        ("---", None),
        ("&Create Object", [
            ('&Grid', createGrid),
            ('&Rectangle', createRectangle),
            ('&Cylinder, Cone, Truncated Cone', createCylinder),
            ('&Circle, Sector, Cone', createCone),
            ('&Sphere', createSphere),
            ]),
        ("&Transform Objects", [
            ("&Scale", scaleSelection),
            ("&Translate", translateSelection),
            ("&Center", centerSelection),
            ("&Rotate", rotateSelection),
            ("&Permute Axes", permuteAxes),
            ("&Undo Last Changes", selection.undoChanges),
            ]),
        ("&Convert Objects", [
            ("To &Formex", toFormex),
            ("To &Mesh", toMesh),
            ("To &TriSurface", toSurface),
            ## ("To &PolyLine",toPolyLine),
            ## ("To &BezierSpline",toBezierSpline),
            ## ("To &NurbsCurve",toNurbsCurve),
            ]),
        ("&Property Numbers", [
            ("&Set", selection.setProp),
            ("&Delete", selection.delProp),
            ("&Split", splitProp),
            ]),
        ## ("&Shrink",shrink),
        ## ("&Bbox",
        ##  [('&Show Bbox Planes',showBbox),
        ##   ('&Remove Bbox Planes',removeBbox),
        ##   ]),
        ## ("&Clip/Cut",
        ##  [("&Clip",clipSelection),
        ##   ("&Cut With Plane",cutSelection),
        ##   ]),
        ## ("&Undo Last Changes",selection.undoChanges),
        ("---", None),
        ("Principal", [
            ("Show &Principal Axes", showPrincipal),
            ("Rotate to &Principal Axes", rotatePrincipal),
            ("Transform to &Principal Axes", transformPrincipal),
            ]),
        ## ("---",None),
        ## ("&Concatenate Selection",concatenateSelection),
        ## ("&Partition Selection",partitionSelection),
        ## ("&Create Parts",createParts),
        ## ("&Sectionize Selection",sectionizeSelection),
        ## ("---",None),
        ## ("&Fly",fly),
        ("Mesh", [
            ("&Reverse mesh elements", reverseMesh),
            ("&Convert element type", convertMesh),
            ("&Subdivide", subdivideMesh),
            ("&Smooth", smoothMesh),
            ("&Compact", compactMesh),
            ("&Fuse nodes", fuseMesh),
            ("&Remove degenerate", removeDegenerate),
            ("&Remove duplicate", removeDuplicate),
            ("&Renumber nodes", [
                ("In element order", renumberMesh),
                ("In random order", renumberMeshRandom),
                ("In frontal order", renumberMeshFront),
                ]),
            ("&Get border mesh", getBorderMesh),
            ("&Peel off border", peelOffMesh),
            ]),
        ("Outline", addOutline),
        ("---", None),
        ("Geometry Settings", mySettings),
        ("&Reload menu", reload_menu),
        ("&Close", close_menu),
        ]
    M = menu.Menu(_menu, items=MenuData, parent=pf.GUI.menu, before='help')
    ## if not utils.External.has('dxfparser'):
    ##     I = M.item("&Import ").item("AutoCAD .dxf")
    ##     I.setEnabled(False)
    return M


def show_menu():
    """Show the menu."""
    if not pf.GUI.menu.item(_menu):
        create_menu()


def close_menu():
    """Close the menu."""
    m = pf.GUI.menu.item(_menu)
    if m:
        m.remove()


def reload_menu():
    """Reload the menu."""
    from pyformex.plugins import refresh
    close_menu()
    refresh(_menu)
    show_menu()


####################################################################
######### What to do when the script is executed ###################

def run():
    _init_()
    reload_menu()

# if __name__ == '__draw__':
#     run()


# End
