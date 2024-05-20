#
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
"""Project menu.

Menu for handling Project contents and Project files.
"""
import pyformex as pf
from pyformex.project import Project, SORTKEY
from .. import guiscript as pg
from ..widgets import _I, _C


##################### handle project files ##########################


def askProjectFilename(fn=None, exist=False, caption='Select Project File'):
    """Ask the user for a Project file.

    """
    if fn is None:
        fn = pf.PF.filename
    if fn is None:
        fn = '.'
    return pf.askFilename(fn, 'project', auto_suffix=True, caption=caption)


def openProject(fn=None, exist=False, read_only=False):
    """Open a (new or old) Project file.

    Ask the user for a Project file name and open the Project. This loads
    the project data and sets the selected file as the target for Project
    save operations. If a Project was already open, it is saved and closed
    first.

    Parameters
    ----------
    fn: :term:`path-like`

    Returns
    -------
    Project | None
        The opened Project, or None if the user canceled the dialog.
    """
    fn = askProjectFilename(fn=fn, exist=exist, caption='Open Project')
    if not fn:
        return

    print(f"Opening project{fn}")
    with pg.busyCursor():  # loading may take a while
        closeProject()
        try:
            proj = pf.project.Project(fn)
        except Exception as e:
            pf.error(f"..\n\nCould not open project file {fn} "
                     f"due to the following error:\n {e}")
            proj = None
    if proj is not None:
        set_project(proj)


def set_project(proj):
    """Make the specified project the current project.

    The current project is thrown away (make sure you have saved it if needed)
    and the provided project becomes the current project.

    Parameters
    ----------
    proj: Project
        A Project
    """
    if not isinstance(proj, pf.project.Project):
        raise ValueError("Expected a Project")
    pf.PF = proj
    if pf.PM:
        pf.PM.close()
    pf.GUI.setcurproj(pf.PF.filename)
    listProject()


def importProject(fn=None):
    """Import an existing project.

    Ask the user to select an existing project file, and then import
    all or selected data from it into the current project.
    """
    fn = askProjectFilename(fn=fn, exist=True, caption='Import Project')
    if not fn:
        return
    proj = pf.project.Project(fn)
    if proj:  # only if non-empty
        keys = proj.contents()
        res = pg.askItems([
            _I('mode',
               choices=['All', 'Defined', 'Undefined', 'Selected', 'None'],
               itemtype='radio'),
            _I('selected', choices=keys, itemtype='select'),
        ], caption='Select variables to import')
        if res:
            mode = res['mode'][0]
            if mode == 'A':
                pass
            elif mode == 'D':
                proj = pf.utils.selectDict(proj, pf.PF)
            elif mode == 'U':
                proj = pf.utils.removeDict(proj, pf.PF)
            elif mode == 'S':
                proj = pf.utils.selectDict(proj, res['selected'])
            elif mode == 'N':
                return
            print("Importing symbols:", sorted(proj.keys()))
            pf.PF.update(proj)
            listProject()


def saveAsProject(fn=None):
    """Save the current project under a new name.

    A new project file is created, with the contents of the current project.
    The new project file becomes the current one.

    Returns
    -------
    bool
        True if the project was saved, False if not (because the user
        canceled the dialog or didn't allow overwriting an existing file).
    """
    fn = askProjectFilename(fn=fn, caption='Save Project As')
    if not fn:
        return False
    if fn.exists() and not pg.ack(
            f"Project file {fn} already exists, overwrite?"):
        return False
    print(f"Saving Project to file {fn}")
    pf.PF.filename = fn
    pf.GUI.setcurproj(pf.PF.filename)
    with pg.busyCursor():  # saving may take a while
        pf.PF.save()
        return True
    return False


def saveProject():
    """Save the current project.

    If the current project has no filename, this is equivalent to
    :func:`saveAsProject`.
    It the projects has a filename and the contents has changed since the
    last save, it is saved to that file.
    """
    if pf.PF.filename is None:
        return saveAsProject()
    else:
        if pf.PF.hits:
            print("Saving Project contents", pf.PF.contents())
            # Always put the current version in projects saved from file menu!
            pf.PF.signature = pf.fullVersion()
            with pg.busyCursor():
                pf.PF.save()
                return True
            return False
        else:
            return True


def listProject():
    """Print all global variable names"""
    print("pyFormex globals:", pf.PF.contents())


def clearProject():
    """Clear the contents of the current project"""
    if pf.ack("Are you sure you want to delete everything?"):
        pf.PF.clear()


def closeProject(save=None, clear=None):
    """Close the current project, possibly saving it.

    After closing, the current project is empty and not connected to a
    project file.

    Parameters
    ----------
    save: bool, optional
        If True or False, determines whether the project should be
        saved prior to closing it. The default is to ask it from the
        user if there are unsaved changes in the project and the project
        is connected to a project file.
    - `clear`: None, True or False.
    """
    if pf.PF.hits:
        if save is None:
            save = pg.ack("Save the current project before closing it?")
        print(f"Closing project {pf.PF.filename} ({save=})")
        if save:
            saveProject()
    pf.PF.filename = None
    pf.GUI.setcurproj(pf.PF.filename)
    pf.PF.clear()


def convertProjectFile():
    proj = pf.project.Project(pf.PF.filename)
    if proj is not None:
        if pf.debugon(pf.DEBUG.PROJECT | pf.DEBUG.INFO):
            print("Converting project file", proj.filename)
        proj.convert(proj.filename.replace('.pyf', '_converted.pyf'))


def uncompressProjectFile():
    proj = openProject(pf.PF.filename, access=['u'], default='u', exist=True)
    if proj is not None:
        proj.uncompress(proj.filename.replace('.pyf', '_uncompressed.pyf'))


##################### handle project contents ##########################


def fmt_bbox(bb):
    import numpy as np
    return 'BBox(' + np.array2string(bb, separator=', ').replace('\n','') + ')'


def objectInfo(obj, info):
    """Return some info about an object"""
    if info == 'Bbox':
        s = f"({obj.__class__.__name__}): {fmt_bbox(pf.bbox(obj))}"
    elif info == 'SurfaceType' and hasattr(obj,'surfaceType'):
        manifold, orientable, closed, mincon, maxcon = obj.surfaceType()
        if not manifold:
            s = "is not a manifold"
        else:
            s_closed = 'a closed' if closed else 'an open'
            s_orient = 'orientable' if orientable else 'non-orientable'
            s = f"is {s_closed} {s_orient} manifold"
    elif info == 'SurfaceStats' and hasattr(obj, 'stats'):
        s = obj.stats()
    else:
        s = ''
    return s


class ProjectManager(pg.Dialog):
    """Project Manager"""
    sortmethods = {
        'No sorting': SORTKEY.NONE,
        'Name': SORTKEY.NAME,
        'Type, Name': SORTKEY.TYPENAME,
    }
    # exporttypes = ['pzf', 'pyf']
    # if pf.Module.has('h5py'):
    #     exporttypes.append('hdf5')

    def __init__(self, project, selector='public'):
        self.proj = project
        self.sel_actions = {
            'Accept': (self.accept_sel,),
            'List': (self.list_sel,),
            'Draw': (self.draw_sel,),
            'Delete': (self.delete_sel,),
            'Keep': (self.keep_sel,),
            'Invert': (self.invert_sel,),
            'Rename': (self.rename_sel,),
            'Edit': (self.edit_sel,),
            'Export': (self.export_sel,),
            'Object': (self.print_sel,),
            'Bbox': (self.print_info, 'Bbox'),
            'SurfaceType': (self.print_info, 'SurfaceType'),
            'SurfaceStats': (self.print_info, 'SurfaceStats'),
       }
        # NOTE: filter has to come after objects because it sets it
        human, ignore, name, typ = self.proj.sortkey.split()
        typename = self.proj.sortkey & SORTKEY.TYPENAME
        sort = pf.utils.rev_lookup(self.sortmethods, typename)
        items = [
            _I('action', choices=list(self.sel_actions.keys()), itemtype='push',
               text='With selection:', func=self.on_sel_action, count=9,
               checkable=False),
            _I('objects', itemtype='select', text='Contents',
               choices=self.proj.contents(selector), empty_ok=True, maxh=0,
               # buttons=[('Refresh', self.refresh),],
               fast_sel=True),
            _C('', [
                _I('filter', selector, text='Filter',
                   choices=self.proj.available_filters(),
                   func=self.refresh_choices),
            ], spacer='r'),
            _C('', [
                _I('sort', sort, text='Sort',
                   choices=list(self.sortmethods.keys()),
                   func=self.refresh_choices,
                   tooltip="How to sort the contents"),
            ], spacer='r'),
            _C('', [
                _I('human', human, text='Human sort',
                   func=self.refresh_choices,
                   tooltip="How to sort the contents"),
            ], spacer='r'),
            _C('', [
                _I('ignore', ignore, text='Ignore case',
                   func=self.refresh_choices,
                   tooltip="How to sort the contents"),
            ], spacer='r'),
            _C('', [
                _I('display', self.proj.display, text='Display',
                   choices=list(self.proj._display.keys()),
                   func=self.refresh_choices,
                   tooltip="How to sort the contents"),
            ], spacer=''),
            # _C('', [
            _I('like', '', func=self.refresh_choices, text='Names matching',
               tooltip="A regular expression to match the full object key"),
            # ], spacer='', newline=True),
            # _C('', [
            _I('clas', '', text='Type(s)',
               # func=self.refresh_choices,
               buttons=[('Apply', self.refresh_choices)],
               tooltip="A class or tuple of classes"),
            # ], spacer=''),
        ]
        actions = project_actions + [
            ('List All', self.list_all),
            ('List Matches', self.list_matches),
            ('Refresh', self.refresh),
            ('Hide', self.hide),
        ]
        super().__init__(caption='Project Manager', items=items,
                         actions=actions, message='Project:')

    def refresh_choices(self, item=None):
        # print(f"Refresh from {item}")
        # we need the try because this function may be called
        # before all fields are constructed.
        # TODO: try to do late activation of widget callback functions
        try:
            fname = self['filter'].value()
        except KeyError:
            fname = None
        try:
            like = self['like'].value()
            if not like:
                like = None
        except KeyError:
            like = None
        try:
            clas = self['clas'].value()
            clas = eval(clas) if clas else None
        except KeyError:
            clas = None
        try:
            sort = self.sortmethods[self['sort'].value()]
            human = self['human'].value()
            ignore = self['ignore'].value()
            sort = SORTKEY.combine(sort, human=human, ignore=ignore)
        except KeyError:
            sort = self.proj.sortkey
        try:
            display = self['display'].value()
        except KeyError:
            display = self.proj.display
        self['objects'].setChoices(self.proj.contents(
            fname=fname, clas=clas, like=like, sort=sort, display=display))

    # TODO: this is unfinished
    def refresh_selection(self):
        # selection = [n for n in self.selection() if n in self.proj]
        #self['objects'].setChoices(self.proj.contents(selector))
        #self['objects'].setSelected(
        pass

    def refresh(self):
        self.refresh_choices()
        self.refresh_selection()

    def closeEvent(self, event):
        # print("Closing Project Manager")
        global pm
        pf.PM = pm = None
        event.accept()

    def on_sel_action(self, button):
        sel = self.selection
        if not sel:
            pf.warning("You have to make a selection first")
            return
        action = button.text()
        if action in self.sel_actions:
            func, *data = self.sel_actions[action]
            func(*data)

    @property
    def choices(self):
        return [self.proj.strip_type(n) for n in self['objects']._choices_]

    @property
    def selection(self):
        """Returns names of selected objects"""
        return [self.proj.strip_type(n) for n in self['objects'].value()]

    @selection.setter
    def selection(self, names):
        print(f"SET SELECTION TO {names=}")
        print(f"{self['objects']._choices_=}")
        displ_names = [n for n in self['objects']._choices_
                       if self.proj.strip_type(n) in names]
        print(f"{displ_names=}")
        self['objects'].setSelected(displ_names, excl=True)

    def sel_values(self):
        """Returns selected objects"""
        return [self.proj[name] for name in self.selection]

    def sel_items(self):
        """Returns selected items"""
        return zip(self.selection, self.sel_values())

    #TODO: can this be implemented by setting a persistent filter in Project
    def sel_objects(self):
        """Return a dict with the selected objects"""
        return dict(self.sel_items())

    def not_implemented(self):
        pf.warning("This option is not implemented (yet)")

    def list_all(self):
        """Print all Project keys"""
        print(self.proj.contents('all', display='Name'))

    def list_matches(self):
        """Print all names passing filter"""
        print(self.choices)

    ### functions operating on a selection ###

    def list_sel(self):
        print(self.selection)

    def print_sel(self):
        self.proj.pprint('Project selection:\n', self.selection)

    def print_info(self, info):
        """Print some info about an object"""
        print(f"{info} info for selection:")
        for name, obj in self.sel_items():
            s = objectInfo(obj, info)
            if s:
                print(f"* {name} {s}")
        if info == 'bbox':
            bb = pf.bbox(self.sel_values())
            print("** Overall:", fmt_bbox(bb))

    def draw_sel(self):
        print(f"DRAW {self.selection}")
        pf.clear()
        pf.draw(self.selection)

    def delete_sel(self):
        print(f"DELETE {self.selection}")
        self.proj.forget(*self.selection)
        self.selection = []
        self.refresh_choices()

    def keep_sel(self):
        self.proj.forget([k for k in self.proj.keys() if k not in self.selection])
        self.refresh_choices()

    def invert_sel(self):
        self.selection = [k for k in self.choices if k not in self.selection]
        self.refresh_selection()

    def rename_sel(self):
        """Rename selected variables"""
        newnames = []
        for name in self.selection:
            res = pg.askItems([('Name', name)], caption='Rename variable')
            if res:
                newname = res['Name']
                if newname != name:
                    if newname in self.proj:
                        pf.warning(f"An object named {newname} already exists. "
                                   f"I will not rename {name}.")
                        newname = name
                    else:
                        self.proj.rename(name, newname)
            newnames.append(newname)
        self.refresh_choices()
        self.selection = newnames

    def edit_sel(self):
        """Edit a global variable."""
        for name in self.selection:
            obj = self.proj[name]
            if hasattr(obj, 'edit'):
                # Call specialized editor
                F.edit(name)
            elif isinstance(obj, (str, int, float)):
                # Use general editor
                res = pg.askItems([(name, obj)])
                if res:
                    print(res)
                    self.proj.update(res)


    def export_sel(self, ftype=None):
        ftype = 'project'
        compr = False
        cur = pf.cfg['workdir']
        res = pg.askFile(cur, filter=ftype, compr=compr)
        if res:
            # convert widget data to writeGeometry parameters
            fn = res.pop('filename')
            print(f"Writing geometry file {fn}")
            nobj = pf.writeGeometry(fn, self.sel_objects(), compr=compr, **res)
            print(f"Objects written: {nobj}")

    ### functions for making a selection ###

    def accept_sel(self):
        if self.validate():
            self.returncode = pg.Dialog.ACCEPTED
            self.signals.SELECTED.emit()
        else:
            self.returncode = pg.Dialog.REJECTED
            self.results = {}

    def cancel_sel(self):
        self.returncode = pg.Dialog.REJECTED
        self.results = {}
        self.signals.SELECTED.emit()

    def wait_sel(self, close=False, hide=False):
        from ..widgets import QtCore
        self.show()
        loop = QtCore.QEventLoop()
        self.signals.SELECTED.connect(loop.quit)
        self.rejected.connect(loop.quit)
        loop.exec_()
        if hide:
            self.hide()
        if close:
            self.close()
        return self.results

    def ask_sel(self, single=False, allowed=None):
        """Ask the user to make a selection"""
        sel = self.wait_sel()
        if self.returncode == pg.Dialog.ACCEPTED:
            return self.selection


pf.PM = None

def projectmanager():
    """Select and draw global variables."""
    if pf.PM is None:
        pf.PM = ProjectManager(pf.PF)
    pf.PM.show()
    return pf.PM


def editFormex(F, name):
    """Edit a Formex"""
    items = [_I('coords', repr(F.coords), 'text')]
    if F.prop is not None:
        items.append(_I('prop', repr(F.prop), 'text'))
    items.append(_I('eltype', F.eltype))
    res = pg.askItems(items)
    if res:
        x = eval(res['coords'])
        p = res.get('eltype', None)
        if isinstance(p, str):
            p = eval(p)
        e = res['eltype']
        print(x)
        print(p)
        print(e)
        F.__init__(x, F.prop, e)


pf.Formex.edit = editFormex

def printall():
    """Print all names in the project"""
    # REMARK: this is different from projectmanager().print_all
    print(sorted(pf.PF.keys()))

########## The menu ##########

project_actions = [
    ('Open', openProject),
    ('Import', importProject),
    ('Save', saveProject),
    ('Save As', saveAsProject),
    ('Close', closeProject),
    ('Clear', clearProject),
]
menu_items = project_actions + [
    ('Contents', printall),
    ('---', None),
    ('Manager', projectmanager),
    ('---', None),
    ('Convert Old Project File', convertProjectFile),
    ('Uncompress Old Project File', uncompressProjectFile),
]

# End
