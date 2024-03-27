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
from .Settings import updateSettings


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


def printall():
    """Print all global variable names."""
    print(pf.PF.contents(sort=True))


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

def openProject(fn=None, exist=False, access=['wr', 'rw', 'w', 'r'],
                default=None):
    """Open a (new or old) Project file.

    A :class:`~gui.dialogs.ProjectDialog` is shown to ask the user for
    a Project file name and the access modalities. The parameters are used
    to set some sensible defaults and delimit the options.
    Depending on he results of the dialog, either a new project is created
    or an old one is opened, or nothing is done.

    Parameters
    ----------
    fn: :term:`path_like`
        If specified, the Project file dialog is shown with this file
        initially selected. If not specified, the dialog starts with an
        empty file name in the current directory.
    exist: bool
        If True, only existing Projects can be selected and the function
        will work like :func:`openExistingProject`. If False (default),
        the user can create new project files as well as open existing ones.
    access: list of str
        A list of :class:`Project` access modes to be presented to
        the user. The possible access modes are:

        - 'wr': open in write mode but read the project first if it exist,
        - 'rw': like 'wr', but the project must exist (and be read first),
        - 'w': overwrite the project if it exists,
        - 'r': open for read only."
    default: str
        The access mode that is initially selected in the dialog.
        If not provided, the first option of ``access`` will be used.

    Returns
    -------
    Project | None
        The opened Project, or None if the user canceled the dialog.
    """
    if isinstance(access, str):
        access = [access]
    cur = fn if fn else '.'
    res = dialogs.ProjectDialog(
        cur, ['pyf', 'all'], exist=exist, access=access,
        default=default, convert=True).getResults()
    if not res:
        return

    # OK, we have all data, now create/open the project
    print(f"Opening project with params {res}")
    with pg.busyCursor():  # loading  may take a while
        return pf.project.Project(res['filename'])


def readProjectFile(fn):
    """Read a project from file fn.

    Parameters
    ----------
    fn: :term:`path_like`
        The name of the project file to read.

    Returns
    -------
    Project | None
        The loaded Project if the file was successfully read, else None.

    Notes
    -----
        Reading a Project file does not make that Project the current Project.
        See :func:`SetProject`.
    """
    return pf.project.Project(fn)


def setProject(proj):
    """Make the specified project the current project.

    Parameters
    ----------
    proj: Project
        An open Project, such as returned by :func:`readProjectFile`.

    .. note:: The remainder is obsolete

    The user is asked for a Project file name and the access modalities.
    Depending on the results of the dialog:

    - either an new project is create or an old is opened,
    - the old data may be discarded, added to the current pyFormex globals,
      or replace them
    - the opened Project may become the current Project, or its data are
      just imported in the current Project.


    The default will let the user create new project files as well as open
    existing ones.
    Use create=False or the convenience function openProject to only accept
    existing project files.

    If a compression level (1..9) is given, the contents will be compressed,
    resulting in much smaller project files at the cost of

    Only one pyFormex project can be open at any time. The open project
    owns all the global data created and exported by any script.

    If makeDefault is True, an already open project will be closed and
    the opened project becomes the current project.
    If makeDefault is False, the project data are imported into pf.PF
    and the current project does not change. This means that if a project was
    open, the imported data will be added to it.

    If addGlobals is None, the user is asked whether the current globals
    should be added to the project. Set True or False to force or reject
    the adding without asking.
    """
    from .File import openScript, editApp
    print("Setting current project to", proj.filename)
    print("Project contents:", proj.contents())
    keep = {}
    if pf.PF:
        print("Current pyFormex globals:", pf.PF.contents())
        _delete = "Delete"
        _add = "Keep non existing"
        _overwrite = "Keep all (overwrite project)"
        res = pg.ask("What shall I do with the current pyFormex globals?",
                     [_delete, _add, _overwrite])
        if res == _add:
            keep = pf.utils.removeDict(pf.PF, proj)
        elif res == _overwrite:
            keep = pf.PF
    pf.PF = proj
    if keep:
        pf.PF.update(keep)
    if pf.PF.filename:
        updateSettings({
            'curproj': pf.PF.filename,
            'workdir': pf.Path(pf.PF.filename).parent,
        }, save=True)
    pf.GUI.setcurproj(pf.PF.filename)

    if hasattr(proj, '_autoscript_'):
        _ignore = "Ignore it!"
        _show = "Show it"
        _edit = "Load it in the editor"
        _exec = "Execute it"
        res = pg.ask(
            "There is an autoscript stored inside the project.\nIf you"
            " received this project file from an untrusted source, you"
            " should probably not execute it.", [_ignore, _show, _edit, _exec])
        if res == _show:
            res = pg.showText(proj._autoscript_)
            return
        if res == _exec:
            pg.playScript(proj._autoscript_)
        elif res == _edit:
            fn = "_autoscript_.py"
            pg.checkWorkdir()
            f = open(fn, 'w')
            f.write(proj._autoscript_)
            f.close()
            openScript(fn)
            editApp(fn)

    if hasattr(proj, 'autofile') and pg.ack(
            f"The project has an autofile attribute: {proj.autofile}\n"
            "Shall I execute this script?"):
        pg.processArgs([proj.autofile])

    listProject()


def createProject():
    """Open an new project.

    Ask the user to select an existing project file, and then open it.
    """
    closeProject()
    proj = openProject(pf.PF.filename, exist=False)
    if proj is not None:  # a project was selected
        setProject(proj)


def openExistingProject():
    """Open an existing project.

    Ask the user to select an existing project file, and then open it.
    """
    closeProject()
    proj = openProject(pf.PF.filename, exist=True)
    if proj is not None:  # a project was selected
        setProject(proj)


def importProject():
    """Import an existing project.

    Ask the user to select an existing project file, and then import
    all or selected data from it into the current project.
    """
    proj = openProject(exist=True, access='r')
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
            print("Importing symbols:", proj.contents())
            pf.PF.update(proj)
            listProject()


def setAutoScript():
    """Set the current script as autoScript in the project"""
    if pf.cfg['curfile'] and pf.GUI.canPlay:
        pf.PF._autoscript_ = open(pf.cfg['curfile']).read()


def setAutoFile():
    """Set the current script/app as autofile in the project"""
    if pf.cfg['curfile'] and pf.GUI.canPlay:
        pf.PF.autofile = pf.cfg['curfile']


def removeAutoScript():
    delattr(pf.PF, '_autoscript_')


def removeAutoFile():
    delattr(pf.PF, 'autofile')


def saveProjectAsPZF():
    """Save the project in PZF format"""
    fn = pf.askFilename(filter='pzf')
    if fn:
        pf.PzfFile(fn).save(pf.PF)


def saveProject():
    """Save the current project.

    If the current project is a named one, its contents are written to file.
    This function does nothing if the current project is a temporary one.
    """
    if pf.PF.filename is not None:
        print("Saving Project contents", pf.PF.contents())
        # Always put the current version is projects saved from file menu!
        pf.PF.signature = pf.fullVersion()
        with pg.busyCursor():
            pf.PF.save()


def saveAsProject():
    """Save the current project under a new name.

    A new project file is created, with the contents of the current project.
    The new project file becomes the current one.
    """
    proj = openProject(pf.PF.filename, exist=False, access=['w'], default='w')
    #
    #
    # TODO: can we do proj.update(pf.PF) and pf.PF = proj instead ?
    #
    if proj is not None:  # even if empty
        pf.PF.filename = proj.filename
        pf.PF.gzip = proj.gzip
        pf.PF.access = proj.access
        pf.PF.signature = proj.signature
        pf.PF.mode = proj.mode
        pf.PF.protocol = proj.protocol
        saveProject()
    if pf.PF.filename is not None:
        updateSettings({
            'curproj': pf.PF.filename,
            'workdir': pf.Path(pf.PF.filename).parent,
        }, save=True)
        pf.GUI.setcurproj(pf.PF.filename)


def listProject():
    """Print all global variable names"""
    print("pyFormex globals:", pf.PF.contents())

def clearProject():
    """Clear the contents of the current project"""
    pf.PF.clear()

def closeProject(save=None, clear=None):
    """Close the current project, saving it or not.

    Parameters:

    - `save`: None, True or False. Determines whether the project should be
      saved prior to closing it. If None, it will be asked from the user.
      Note that this parameter is only used for named Projects. Temporary
      Projects are never saved implicitely.
    - `clear`: None, True or False.
    """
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
    if clear:
        pf.PF.clear()
    pf.PF.filename = None
    pf.GUI.setcurproj('None')
    updateSettings({
        'curproj': pf.PF.filename,
    }, save=True)


def closeProjectWithoutSaving():
    """Close the current project without saving it"""
    closeProject(False)


def convertProjectFile():
    proj = openProject(pf.PF.filename, access=['c'], default='c', exist=True)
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
    ('List contents', printall),
    ('Select', select),
    ('Print Value', printval),
    ('Print BBox', printbbox),
    ('Draw', draw),
    ('Create', create),
    ('Change Value', edit),
    ('Rename', rename_),
    ('Keep', keep_),
    ('Delete', forget_),
    ('Delete All', delete_all),
    ('---', None),
    ('Start new project', createProject),
    ('Open new/existing project', openExistingProject),
    ('Import a project', importProject),
    ('Set current script as AutoScript', setAutoScript),
    ('Remove the AutoScript', removeAutoScript),
    ('Set current script as AutoFile', setAutoFile),
    ('Remove the AutoFile', removeAutoFile),
    ('Save project', saveProject),
    ('Save project As', saveAsProject),
    ('Clear project', clearProject),
    ('Close project', closeProject),
    ('---', None),
    ('Convert Project File', convertProjectFile),
    ('Uncompress Project File', uncompressProjectFile),
]

# End
