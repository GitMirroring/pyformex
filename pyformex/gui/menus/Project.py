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
    return pf.askFilename(fn, ['pzf', 'pyf'], auto_suffix=True, caption=caption)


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
        proj = pf.project.Project(fn)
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


class ProjectDialog(pg.Dialog):
    """Project Dialog"""
    def __init__(self, project, selector='public'):
        self.proj = project
        # self.proj.setfilter(selector)
        # NOTE: filter has to come after objects because it sets it
        items = [
            _I('objects', itemtype='select', text='Contents',
               empty_ok=True, maxh=0,
               choices=self.proj.contents(selector), fast_sel=True),
            _I('filter', selector, text='Filter',
               choices=self.proj.available_filters(),
               func=self.refresh_choices),
            _I('like', '', func=self.refresh_choices, text='Names matching',
               tooltip="A regular expression to match the full object key"),
            _I('clas', '', text='Type',
               buttons=[('Apply', self.refresh_choices)],
               tooltip="A class or tuple of classes"),
            _I('sort', self.proj.sortkey, text='Sorting',
               choices=list(self.proj._sorting.keys()),
               itemtype='hradio', func=self.refresh_choices,
               tooltip="How to sort the contents"),
            _I('display', self.proj.display, text='Display',
               choices=list(self.proj._display.keys()),
               itemtype='hradio', func=self.refresh_choices,
               tooltip="How to sort the contents"),
        ]
        actions = [
            ('Refresh', self.refresh),
            ('Delete', self.delete_sel),
            ('Draw', self.draw_sel),
            ('Print', self.print_sel),
            ('Print All', self.print_all),
            ('Close', self.hide),
        ]
        super().__init__(caption='Project Dialog', items=items,
                         actions=actions)

    def refresh_choices(self, item=None):
        print(f"Refresh from {item}")
        try:
            fname = self['filter'].value()
        except:
            print("Can not get 'filter'")
            fname = 'public'
        try:
            like = self['like'].value()
        except:
            print("Can not get 'like'")
            like = ''
        try:
            clas = self['clas'].value()
            clas = eval(clas) if clas else None
        except:
            print("Can not get 'clas'")
            clas = None
        if not like:
            like = None
        try:
            sort = self['sort'].value()
        except:
            sort = self.proj.sortkey
        try:
            display = self['display'].value()
        except:
            display = self.proj.display
        self['objects'].setChoices(self.proj.contents(
            fname=fname, clas=clas, like=like, sort=sort, display=display))

    # TODO: this is unfinished
    def refresh_selection(self):
        # selection = [n for n in self.selection() if n in self.proj]
        # self['objects'].setChoices(self.proj.contents(selector))
        pass

    def refresh(self):
        self.refresh_choices()
        self.refresh_selection()

    def closeEvent(self, event):
        # print("Closing Project Manager")
        global pm
        pf.PM = pm = None
        event.accept()

    @property
    def selection(self):
        return [pf.PF.strip_type(n) for n in self['objects'].value()]

    @selection.setter
    def selection(self, names):
        print(f"SET SELECTION TO {names}")
        self['objects'].setChoices(
            [self.proj._display[self.proj.display](name, self.proj[name])])

    def print_all(self):
        print([pf.PF.strip_type(n) for n in self['objects']._choices_])

    def print_sel(self):
        print(self.selection)

    def draw_sel(self):
        print(f"DRAW {self.selection}")
        pf.clear()
        pf.draw(self.selection)

    def delete_sel(self):
        print(f"DELETE {self.selection}")
        pf.PF.forget(*self.selection)
        self.selection = []
        self.refresh_choices()


pf.PM = pm = None

def projectmanager():
    """Select and draw global variables."""
    global pm
    if pm is None:
        pf.PM = pm = ProjectDialog(pf.PF)
    pm.show()


def printall():
    """Print all project names."""
    print(pf.PF.contents(sort=True))


def setfilter():
    """Set a filter."""
    res = pf.askItems(caption="Set Project Filter", items=[
        _I('filter', pf.PF.selector, choices=pf.PF.available_filters()),
    ])
    if res:
        pf.PF.setfilter(res['filter'])


def select():
    """Select and draw global variables."""
    res = pf.askItems(caption="Select objects", items=[
        _I('objects', itemtype='select', choices=pf.PF.names()),
    ])
    if res:
        objects = res['objects']
        print(objects)
        pf.draw(objects)



def printsel():
    """Print selected project names."""
    print(pf.PF._objects.names)


def printval():
    """Print selected global variables."""
    pf.PF._objects.ask()
    pf.PF._objects.printval()


def printbbox():
    """Print selected global variables."""
    pf.PF._geometry.ask()
    pf.PF._geometry.printbbox()


def draw():
    """Draw selected variables."""
    pf.PF._geometry.ask()


def keep_():
    """Keep global variables."""
    pf.PF._objects.ask()
    pf.PF._objects.keep()


def forget_():
    """Forget global variables."""
    pf.PF._objects.ask()
    pf.PF._objects.forget()


def create():
    """Create a new global variable with default initial contents."""
    res = pg.askItems([('name', '')])
    if res:
        name = res['name']
        if name in pf.PF:
            pf.warning(f"{name=} already exists!")
        else:
            pf.PF.update({name: '__initial__'})


def edit():
    """Edit a global variable."""
    pf.PF._objects.ask(single=True)
    F = pf.PF._objects.check(single=True)
    if F is not None:
        name = pf.PF._objects.names[0]
        if hasattr(F, 'edit'):
            # Call specialized editor
            F.edit(name)
        else:
            # Use general editor
            res = pg.askItems([(name, repr(F), 'text')])
            if res:
                print(res)
                pf.PF.update(res)


def rename_():
    """Rename a global variable."""
    pf.PF._objects.ask(single=True)
    F = pf.PF._objects.check(single=True)
    if F is not None:
        oldname = pf.PF._objects.names[0]
        res = pg.askItems([('Name', oldname)], caption='Rename variable')
        if res:
            name = res['Name']
            pf.PF.update({name: F})
            pf.PF._objects.forget()
            pf.PF._objects.set(name)


def delete_all():
    printall()
    if pg.ack("Are you sure you want to unrecoverably delete all global variables?"):
        pf.PF.clear()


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



########## The menu ##########

menu_items = [
    ('Open', openProject),
    ('Import', importProject),
    ('Save', saveProject),
    ('Save As', saveAsProject),
    ('Close', closeProject),
    ('---', None),
    ('Manager', projectmanager),
    ('Clear', clearProject),
    ('List Contents', printall),
    ('Set filter', setfilter),
    ('Select', select),
    ('List Selection', printsel),
    ('Print Value', printval),
    ('Print BBox', printbbox),
    ('Draw', draw),
    ('Create', create),
    ('Change Value', edit),
    ('Rename', rename_),
    ('Keep', keep_),
    ('Delete', forget_),
    ('---', None),
    ('Convert Old Project File', convertProjectFile),
    ('Uncompress Old Project File', uncompressProjectFile),
]

# End
