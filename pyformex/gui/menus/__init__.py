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
"""pyFormex plugin menus.

This module contains the functions to detect and load the pyFormex
plugin menus.
"""
import sys
from types import ModuleType
import importlib

import pyformex as pf
from ..menu import Menu
from . import (Project, File, Settings, Viewport)  # REQUIRED

class PluginMenu():
    """A registered reloadable plugin menu.

    A plugin menu is a Python module living in an accessible package.
    The default package is pyformex.plugins. The module should define
    a function ``create_menu(before='help')``. This function should create
    and return a :class:`Menu` created as follows::

        menu.Menu(name, menu_items, parent=pf.GUI.menu, before=before)

    Here ``name`` is the displayed menu name and menu_items is the list
    of items in the menu. The menu should be a child of the main pyFormex
    menu, and be inserted before the Help menu (or a preceding menu).

    The plugin module can also define a function ``on_reload()``. If so,
    this function will be called when the plugin is reloaded.

    The plugin menu should then be registered by creating a PluginMenu
    instance.

    Parameters
    ----------
    name: str
        The name of the menu. This is the name as appearing in the menu bar.
        This is normally a single short capitalized word. It should be
        different from all other plugin menus (unless you want to override
        another plugin with the same name).
    modname: str, optional
        The name of the module that contains the plugin menu.
        The default value is the name converted to lower case and with
        '_menu' appended.
    package: str, optional
        The dotted name of the package containing the plugin module.
        The default is 'pyformex.plugins'.
    """

    # The register is kept in order of registering
    _register_ = {}

    def __init__(self, name, *, modname=None, package='pyformex.gui.menus',
                 persistent=False):
        self.name = name
        self.modname = modname if modname else self.name
        self.pkg = package
        self.module = None  # not loaded
        self.parent = None
        self.persistent = bool(persistent)
        self.__class__._register_[self.name] = self

    @property
    def fullname(self):
        return f"{self.pkg}.{self.modname}"

    @property
    def nicename(self):
        return self.name + ' Menu'

    # def load(self, reload=False):
    #     """Load the plugin menu"""

    def show(self, parent=None, before='help', reload=False):
        """Show the menu."""
        if pf.debugon(pf.DEBUG.PLUGIN):
            print(f"  {'Rel' if reload else 'L'}oading plugin menu:",
                  self.fullname)
        if parent is None:
            parent = pf.GUI.menu
        if reload and self.parent:  # first close (using old parent)
            action = self.parent.action(self.name)
            before = self.parent.nextItem(action)
            self.close()
        # import/reload the module
        importlib.import_module(self.fullname)
        self.module = module = sys.modules.get(self.fullname, None)
        if module:
            if reload:
                importlib.reload(module)
        else:
            pf.error("No such module: %s" % self.fullname)
        self.parent = parent  # set the new parent
        if self.module and not self.parent[self.name]:
            self.menu = Menu(self.name,
                             items=self.module.menu_items,
                             func=getattr(self.module, 'menu_func', None),
                             parent=self.parent, before=before)
            # Two ways for the extras
            # 1. as normal items in the menu
            # self.menu.insertItems([
            #     ("Reload Menu", self.reload),
            #     ("Close Menu", self.close),
            # ])
            # 2. as a small submenu
            self.menu.insertItems([('Menu', [
                ("Reload", self.reload),
                ("Close", self.close),
            ])])
            enabler = getattr(module, 'menu_enable', None)
            if callable(enabler):
                enabler(self.menu)

    def reload(self):
        self.load(reload=True)

    def close(self):
        """Close the menu."""
        if pf.debugon(pf.DEBUG.PLUGIN):
            print("  Closing plugin menu:", self.name)
        if self.parent:
            self.parent.removeItem(self.name)

    @classmethod
    def list(clas):
        """Return a list of registered plugin menus.

        Returns
        -------
        list of tuple
            A list of tuples (name, nicename), where name is the
            module name of the plugin and Nice Name is the beautified
            displayed name for user readability. Thus 'Geometry'
            can be displayed as 'Geometry Menu').
        """
        return [(m.name, m.nicename) for m in clas._register_.values()]


# Register the pyFormex plugin menus
PluginMenu('File', persistent=True)
PluginMenu('Settings', persistent=True)
PluginMenu('Viewport', persistent=True)
PluginMenu('Camera')
PluginMenu('Actions')
PluginMenu('Project', persistent=True)
PluginMenu('Geometry')
PluginMenu('Mesh')
PluginMenu('Surface')
PluginMenu('Tools')
PluginMenu('Draw2d')
PluginMenu('Nurbs')
# PluginMenu('Dxf')       # -> attic
# PluginMenu('Bifmesh')   # -> bifmesh app
# PluginMenu('Jobs')      # -> fe app
# PluginMenu('Postproc')  # -> fe app
PluginMenu('Help')


def loadConfiguredPlugins(ok_plugins=None, parent=None):
    """Load or unload plugin menus.

    Loads the specified plugins and unloads all others. If None
    specified, load the user configured plugins.
    """
    if pf.debugon(pf.DEBUG.MENU):
        print(f"{ok_plugins=}, {parent=}")
    if ok_plugins is None:
        ok_plugins = pf.cfg['gui/menus']
    elif ok_plugins == 'all':
        ok_plugins = list(PluginMenu._register_.keys())
    if parent is None:
        parent = pf.GUI.menu
    if pf.debugon(pf.DEBUG.MENU):
        print("Configured plugins:", ok_plugins)
    for p in PluginMenu._register_.values():  # this defines the order !
        if pf.debugon(pf.DEBUG.MENU):
            print("Plugin menu:", p.name)
        if p.name in ok_plugins:
            #print("SHOW")
            p.show(parent=parent)
        elif p.parent and not p.persistent:
            #print("CLOSE")
            p.close()


# End
