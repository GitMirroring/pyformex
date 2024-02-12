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

"""pyFormex

pyFormex is a tool for generating, manipulating and transforming large
geometrical models of 3D structures by sequences of mathematical transformations.

pyFormex is not a complete application for all 3D modelling needs, but rather a
programming framework to quickly develop specialized 3D applications.

pyFormex contains:

#. A well tested library of classes aimed at efficiently handling 3D geometry,
   especially triangulized surfaces, finite element meshes and curves.
#. A collection of low level support classes to build upon.
#. A Qt based library for fast and easy GUI development to provide interactive
   support interactive geometry handling.
#. A quality OpenGL rendering engine to display the geometry and computational
   results.
#. A vast set of examples demonstrating many of the possibilities.
#. A compiled acceleration library for some time critical functions.

pyFormex has been under development since 2004 and is still maintained by
the original author. It is distributed under the GNU General Public License
version 3 or later.
"""
import sys
import os

from ._startup import *
from .path import Path

# Placeholder for excutable, if pyformex: filled in by startup.py
_executable = Path(sys.executable)
print(f"INIT: {_executable=}")
print(f"{__name__=}")

# Are we running tests?
_pytest = 'pytest' in sys.modules
_doctest = False
# Are we importing from Sphinx doc generator?
_sphinx = 'sphinx' in sys.modules

# #### Detect install type ########

# # Install type.
# # This can have the following values:
# #     'U' : normal installation as user (from source or tarball)
# #           The builtin pyFormex removal is activated.
# #     'R' : normal installation as root (from source or tarball)
# #           The builtin pyFormex removal is activated.
# #     'G' : unreleased version running from GIT sources: no installation
# #           required. This is set if the directory containing the
# #           pyformex start script is a git repository. The builtin pyFormex
# #           removal is deactivated.
# #     'D' : Distribution package of a released version, official or not
# #           (e.g. Debian package). The distribution package tools should
# #           be used to install/uninstall. The builtin pyFormex removal is
# #           deactivated.
# #
# _installtype = 'R'

# pyformexdir = Path(__file__).parent
# if (pyformexdir.parent / '.git').exists():
#     _installtype = 'G'
#     from ._source import do_all
#     do_all()
#     del do_all
# else:
#     if os.getuid() != 0 and (pyformexdir / 'doc').is_writable_dir():
#         _installtype = 'U'


################ pyFormex global variables and functions ###############

# The GUI parts
app_started = False
interactive = False
app = None  # the QApplication
GUI = None  # the GUI QMainWindow
canvas = None  # the OpenGL Drawing widget controlled by the running script
console = None  # alternate Python console

# initialize some global variables used for communication between modules

# the options found on the command line
# this is replaced with the options read from the command line
# but we define it here with an attribute debuglevel, so that we can
# use debug (unintentionally) before the debuglevel is set


# Important pyFormex globals
PF = {}  # explicitely exported globals
GS = None  # only set in gui mode

# TODO: move this to script.py

scriptName = None
scriptlock = set()
scriptMode = None

# print function allowing a (nonfunctional) 'color' argument
def _print_col(*args, color='black', **kargs):
    print(*args, **kargs)

# Error printing in nongui mode
def _print_err(*args, **kargs):
    file = kargs.pop('file', sys.stderr)
    print(*args, **kargs, file=file)


printc = _print_col
warning = _print_err
error = _print_err


def _busy(state=True):
    """Flag a busy state to the user"""
    if state:
        print("This may take some time...")


def busy(state=True):
    """Flag a busy state to the user"""
    if GUI:
        GUI.setBusy(state)
    else:
        _busy(state)


from ._debug import *

####################################################################
##  Configuration ##

from .config import Config  # noqa: E402
# Create a config instance
cfg = Config({'pyformexdir': pyformexdir})
# load the factory defaults
cfg.load(cfg['pyformexdir'] / 'pyformexrc')

# Set the current session configurations in pyformex module
prefcfg = None  # the preferenced configuration
refcfg = None  # the reference configuration
preffile = None  # the file where the preferenced configuration will be saved

from . import software
from .software import Module, External


def publicKeys(skip='_'):
    return sorted([k for k in globals().keys() if not k.startswith(skip)])

print("pyFormex global definitions:", publicKeys('__'))
print("pyFormex public definitions:", publicKeys())


# Import the remaining pyFormex core functionality

from .main import run, onExit


# Remove symbols that were imported for local use
del Config


# End
