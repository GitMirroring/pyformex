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

"""
import pyformex as pf
from .. import guiscript as pg
from .. import dialogs
from ..widgets import _I


##################### handle project contents ##########################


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


##################### database tools ##########################


class ProjectManager:
    """Functions to intereactively manage a project"""
    def __init__(self, project, clas=None, like=None, filter=None):
        self.proj = project
        self.clas = clas
        self.like = like
        self.filter = filter


    def contents(self, clas=None, like=None, filter=None):
        names = self.keys()
        if clas is not None:
            names = (n for n in names if isinstance(self[n], clas))
        if like is not None:
            names = (n for n in names if n.startswith(like))
        if filtr is not None:
            names = (n for n in names if filtr(n))
        return names


database = pf.PF


def printall():
    """Print all global variable names."""
    print(database.contents(sort=True))


def printval():
    """Print selected global variables."""
    database.ask()
    database.printval()


def printbbox():
    """Print selected global variables."""
    database.ask()
    database.printbbox()


def select():
    """Select and draw global variables."""
    database.ask()
    print(database.names)


def draw():
    """Draw selected variables."""
    drawable.ask()


def keep_():
    """Keep global variables."""
    database.ask()
    database.keep()


def forget_():
    """Forget global variables."""
    database.ask()
    database.forget()


def create():
    """Create a new global variable with default initial contents."""
    res = pg.askItems([('name', '')])
    if res:
        name = res['name']
        if name in database:
            pf.warning(f"{name=} already exists!")
        else:
            pf.PF.update({name: '__initial__'})


def edit():
    """Edit a global variable."""
    database.ask(single=True)
    F = database.check(single=True)
    if F is not None:
        name = database.names[0]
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
    database.ask(single=True)
    F = database.check(single=True)
    if F is not None:
        oldname = database.names[0]
        res = pg.askItems([('Name', oldname)], caption='Rename variable')
        if res:
            name = res['Name']
            pf.PF.update({name: F})
            database.forget()
            database.set(name)


def delete_all():
    printall()
    if pg.ack("Are you sure you want to unrecoverably delete all global variables?"):
        pf.PF.clear()


##################### handle project files ##########################


def askProjectFilename(fn=None, exist=False):
    """Ask the user for a Project file.

    """
    if fn is None:
        fn = pf.PF.filename
    if fn is None:
        fn = '.'
    return pf.askFilename(fn, ['pzf', 'pyf'], auto_suffix=True)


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
    fn = askProjectFilename(fn=fn, exist=exist)
    if not fn:
        return

    print(f"Opening project{fn}")
    with pg.busyCursor():  # loading may take a while
        closeProject()
        proj = pf.project.Project(fn)
    if proj is not None:
        set_project(proj)
    assert(database is pf.PF)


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
    global database
    pf.PF = database = proj
    pf.GUI.setcurproj(pf.PF.filename)
    listProject()
    assert(database is pf.PF)


def importProject(fn=None):
    """Import an existing project.

    Ask the user to select an existing project file, and then import
    all or selected data from it into the current project.
    """
    fn = askProjectFilename(fn=fn, exist=True)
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
    assert(database is pf.PF)


def saveAsProject(fn=None):
    """Save the current project under a new name.

    A new project file is created, with the contents of the current project.
    The new project file becomes the current one.
    """
    fn = askProjectFilename(fn=fn)
    if not fn:
        return
    if fn.exists() and not pg.ack(
            "Project file {fn} already exists, ok to overwrite?"):
        return
    print(f"Saving Project to file {fn}")
    pf.PF.filename = fn
    pf.GUI.setcurproj(pf.PF.filename)
    with pg.busyCursor():  # saving may take a while
        pf.PF.save()
    assert(database is pf.PF)


def saveProject():
    """Save the current project.

    If the current project has no filename, this is equivalent to
    :func:`saveAsProject`.
    It the projects has a filename and the contents has changed since the
    last save, it is saved to that file.
    """
    if pf.PF.filename is not None:
        saveAsProject()
    else:
        if pf.PF.hits:
            print("Saving Project contents", pf.PF.contents())
            # Always put the current version in projects saved from file menu!
            pf.PF.signature = pf.fullVersion()
            with pg.busyCursor():
                pf.PF.save()
    assert(database is pf.PF)


def listProject():
    """Print all global variable names"""
    print("pyFormex globals:", pf.PF.contents())


def clearProject():
    """Clear the contents of the current project"""
    pf.PF.clear()


def closeProject(save=None, clear=None):
    """Close the current project, possibly saving it.

    After closing, the current project is empty and has no connected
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
        if pf.PF.filename is not None:
            if save is None:
                save = pg.ack("Save the current project before closing it?")
            print(f"Closing project {pf.PF.filename} ({save=})")
            if save:
                saveProject()
                if pf.PF:
                    listProject()
                    if clear is None:
                        clear = pg.ask(
                            "What shall I do with the existing globals?",
                            ["Delete", "Keep"]) == "Delete"
    # OK we can clear the current project
    pf.PF.clear()
    pf.PF.filename = None
    pf.GUI.setcurproj(pf.PF.filename)
    assert(database is pf.PF)


def closeProjectWithoutSaving():
    """Close the current project without saving it"""
    closeProject(False)
    assert(database is pf.PF)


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


########## The menu ##########

menu_items = [
    ('Open', openProject),
    ('Import', importProject),
    ('Save', saveProject),
    ('Save As', saveAsProject),
    ('Close', closeProject),
    ('---', None),
    ('Clear', clearProject),
    ('List', printall),
    ('Select', select),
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
