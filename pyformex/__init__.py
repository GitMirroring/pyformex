#
##
##  This file is part of pyFormex 1.0.6  (Tue Mar 19 11:06:48 CET 2019)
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
"""pyFormex core module initialization.

This module initializes the pyFormex global variables and
defines a few essential functions.
It is the very first thing that is executed when starting pyFormex.
It is loaded even before main.
"""
from __future__ import absolute_import, division, print_function

import os, sys
import time, datetime

__prog__ = "pyformex"
__version__ = "1.0.6-r1"
__revision__ = __version__
Copyright = 'Copyright (C) 2004-2019 Benedict Verhegghe'
Url = 'http://pyformex.org'
Description = "pyFormex is a tool for generating, manipulating and transforming large geometrical models of 3D structures by sequences of mathematical transformations."

# set start date/time
StartTime = datetime.datetime.now()

startup_messages = ''
startup_warnings = ''
started = False

# Placeholder for excutable, filled in by startup.py
executable = sys.executable
print(executable)

#########  Check Python version #############

# A single variable to flag Python2
PY2 = sys.hexversion < 0x03000000
PY3 = not PY2

# intended Python version
# We only support 3.4+
minimal_version = 0x03040000
target_version = 0x03070000
future_version = 0x03080000

if PY2:
    # No more support for pre 2.7
    # 2.7 support will end on Jan 1, 2020
    minimal_version = 0x02070000
    target_version = 0x02070000
    future_version = 0x03000000


def major(v):
    """Return the major component of version"""
    return v >> 24

def minor(v):
    """Return the minor component of version"""
    return (v & 0x00FF0000) >> 16

def human_version(v):
    """Return the human readable string for version"""
    return "%s.%s" % (major(v),minor(v))


if sys.hexversion < minimal_version:
    # Older than minimal
    startup_warnings += """
#######################################################################
##  Your Python version is %s, but pyFormex requires Python >= %s. ##
##  We advice you to upgrade your Python version. Getting pyFormex   ##
##  running on Python versions from 2.5 is possible but may require  ##
##  minor adjustements. Older versions are more problematic.         ##
#######################################################################
""" % (human_version(sys.hexversion), human_version(minimal_version))
    print(startup_warnings)
    sys.exit()

if sys.hexversion & 0xFFFF0000 > target_version:
    # Major,minor newer than target:
    startup_warnings += """
#######################################################################
##  Your Python version is %s, but pyFormex has only been tested    ##
##  with Python <= %s. We expect pyFormex to run correctly with     ##
##  your Python version, but if you encounter problems, please       ##
##  contact the developers at http://pyformex.org.                   ##
#######################################################################
""" % (human_version(sys.hexversion), human_version(minimal_version))
    #print(startup_warnings)

if PY2:
    if datetime.date.today() >= datetime.date(2020,1,1):
        startup_warnings += """
#######################################################################
##  Your are running pyFormex with Python version %s, but pyFormex  ##
##  support for Python 2.x has ended as of Jan 1, 2020.              ##
##  Consider running pyFormex on Python 3.6 or higher, so you can    ##
##  enjoy continued support and updates.                             ##
#######################################################################
""" % (human_version(sys.hexversion), )


# Compatibility between Python2 and Python3
# We keep these in separate modules, because the ones for 2k might
# not compile in 3k and vice-versa.

if PY2:
    from pyformex.compat_2k import *
    startup_messages += py2_warning
if PY3:
    from pyformex.compat_3k import *
    startup_messages += py3_warning


#### Detect install type ########

# Install type.
# This can have the followig values:
#     'S' : obsolete (used to refer to Subversion sources)
#     'G' : unreleased version running from GIT sources: no installation
#           required. This is set if directory containing the
#           pyformex start script is a git repository.
#     'R' : normal (source) Release, i.e. tarball (default). Installation
#           is done with 'python setup.py install' in the unpacked source.
#           The builtin pyFormex removal is activated.
#     'D' : Distribution package of a released version, official or not
#           (e.g. Debian package). The distribution package tools should
#           be used to install/uninstall. The builtin pyFormex removal is
#           deactivated.
#

installtype = 'R'

# DO NOT USE Path here!!! We need to defer import of Path
pyformexdir = os.path.dirname(__file__)
parentdir = os.path.dirname(pyformexdir)
if os.path.exists(os.path.join(parentdir,'.git')):
    installtype = 'G'

########## acceleration libraries ##############

libraries = [ 'misc_', 'nurbs_' ]

########## Special adjustements for source versions ############

if installtype in 'SG':
    # We are running from a source tree (Git)

    def run_cmd(cmd):
        """Run command"""
        import subprocess
        P = subprocess.Popen(cmd,stdout=subprocess.PIPE,shell=True,universal_newlines=True)
        out,err = P.communicate()
        return P.returncode,out,err

    # Clean the source tree
    source_clean = os.path.join(pyformexdir,'source_clean')
    if os.path.exists(source_clean):
        try:
            run_cmd(str(source_clean))
        except:
            print("Error while executing %s, ignore error and continue" % source_clean)

    # Running from source tree: make sure the compiled libraries are up-to-date
    libdir = os.path.join(pyformexdir,'lib')

    def checkLibraries():
        # find extension used by compiled library (.so)
        import sysconfig
        ext = sysconfig.get_config_var('SO')
        if ext is None:
            ext = '.so'
        msg = ''
        for lib in libraries:
            src = os.path.join(libdir,lib)+'.c'
            obj = os.path.join(libdir,lib)+ext
            if not os.path.exists(obj) or os.stat(obj).st_mtime < os.stat(src).st_mtime:
                msg += "\nThe compiled library '%s' is not up to date!" % lib
        return msg


    msg = checkLibraries()
    if msg:
        # Try rebyuilding
        print("Rebuilding pyFormex libraries, please wait")
        if PY2:
            target = 'lib'
        else:
            target = 'lib3'
        cmd = "cd %s/..; make %s" % (pyformexdir,target)
        os.system(cmd)
        msg = checkLibraries()

    if msg:
        # No success
        msg += """

I had a problem rebuilding the libraries in %s/lib.
You should probably exit pyFormex, fix the problem first and then restart pyFormex.
""" % pyformexdir
    startup_warnings += msg

    # Set the proper revision number when running from git sources

    def set_revision():
        global __revision__
        cmd = 'cd %s && git describe --always' % pyformexdir
        sta,out,err = run_cmd(cmd)
        if sta == 0:
            __revision__ = out.split('\n')[0].strip()
        else:
            print("Could not set revision")

    def set_branch():
        cmd = 'cd %s && git symbolic-ref -q HEAD' % pyformexdir
        sta,out,err = run_cmd(cmd)
        if sta == 0:
            branch = out.split('\n')[0].split('/')[-1]
        else:
            print("Could not set branch name")

    set_revision()
    set_branch()


################ pyFormex global variables and functions ###############

def Version():
    """Return a string with the pyFormex name and version"""
    return 'pyFormex %s' % __version__


def fullVersion():
    """Return a string with the pyFormex name, version and revision"""
    if __revision__ == __version__:
        return Version()
    else:
        return "%s (%s) DEVELOPMENT VERSION" % (Version(), __revision__)

# The GUI parts
app_started = False
interactive = False
app = None         # the Qapplication
GUI = None         # the GUI QMainWindow
canvas = None      # the OpenGL Drawing widget controlled by the running script
#board = None      # the message board
console = None     # alternate Python console

# initialize some global variables used for communication between modules

# the options found on the command line
# this is replaced with the options read from the command line
# but we define it here with an attribute debuglevel, so that we can
# use debug (unintentionally) before the debuglevel is set

class options:
    debuglevel = 0  # Make sure we can use
    uselib = False # initial default to keep sphinx happy

# Are we importing from Sphinx doc generator?
sphinx = installtype == 'G' and 'sphinx' in sys.modules

PF = {}            # explicitely exported globals

scriptName = None
scriptlock = set()
scriptMode = None


# define default of warning and error
warning = print
error = print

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


######################################################################
###  DEBUG levels
################################

class DebugLevels(object):
    """A class with debug levels.

    This class holds the defined debug levels as attributes.
    Each debug level is a binary value with a single bit set (a power of 2).
    Debug levels can be combined with & (AND), | (OR) and ^ (XOR).
    Two extra values are defined: None swtiches off all debugging, All
    activates all debug levels.

    """
    ALL = -1
    NONE = 0
    INFO, WARNING, OPTION, CONFIG, DETECT, MEM, SCRIPT, GUI, MENU, DRAW, \
          CANVAS, OPENGL, LIB, MOUSE, APPS, IMAGE, MISC, ABQ, WIDGET, \
          PROJECT, WEBGL, MULTI, LEGACY, PLUGIN, UNICODE, FONT, \
          PGF, VTK, DOCTEST = \
          [ 2 ** i for i in range(29) ]

try:
    # Python2 stores the local variable 'i'
    delattr(DebugLevels, 'i')
except:
    # Python3 seems not to store it
    pass

DEBUG = DebugLevels


def debugItems():
    """Return all existing debug items"""
    return [ k.lower() for k in dir(DebugLevels) if not k.startswith('_') ]


def debugLevel(sl):
    lev = 0
    for l in sl:
        try:
            lev |= getattr(DEBUG, l.upper())
        except:
            pass
    return lev

def debug(s,level=DEBUG.ALL):
    """Print a debug message"""
    try: # to make sure that debug() can be used before options are set
        if options.debuglevel & level:
            raise
        pass
    except:
        print("DEBUG(%s): %s" % (level, s))

def debugt(s, level):
    """Print a debug message with timer"""
    debug("%s: %s" % (time.time(), s))


###########################################################################
## parsing command line options
###############################

from pyformex.options import createParser
parser = createParser(__prog__,Description,fullVersion())

# Store the function to print the help
print_help = parser.print_help

#
# We need some changes here in order to import pyFormex from python
#
# Remainder should be in functions, that are then called from startup
#
#   - process args
#   - read config
#   - start gui or run(args)
#

# Remember where we got started: save the executable inside pyformex
#executable = sys.argv[1]
#  this is already set from sys.execute
# Parse the arguments: set options; options.args contains remaining arguments
options = parser.parse_args(sys.argv[2:])

#print(options)

# Set debug level
if options.debug and not options.debuglevel:
    options.debuglevel = debugLevel(options.debug.split(','))

# Check for invalid options
if options.nodefaultconfig and not options.config:
    print("\nInvalid options: --nodefaultconfig but no --config option\nDo pyformex --help for help on options.\n")
    sys.exit()

debug("Options: %s" % options, DEBUG.ALL)


###################################################################
## Load selected Path class
###########################

#print("PATHLIB: %s" % options.pathlib)

if options.pathlib:

    if PY2:
        try:
            #print("Importing Path from python-pathlib2")
            from pathlib2 import Path
        except:
            raise RuntimeError("""
        ##############################
        ## Missing pathlib!
        ## Please install python-pathlib2, if you want to use pathlib.
        ## Or use the Python3 version: pathlib is part of its standard library.
        ## pyFormex can however also run without the pathlib option.
        ##############################
        """)

    if PY3:
        #print("Importing Path from Python3.pathlib")
        from pathlib import Path

else:
    #print("Importing Path from pyformex.path")
    from pyformex.path import Path


############################################################################
###  Load default configuration
### (pyFormex does not work if not loaded)
##########################################

from pyformex.config import Config
# Create a config instance
cfg = Config()
# Make pyformexdir a Path and set in the cfg
pyformexdir = Path(pyformexdir)
cfg['pyformexdir'] = pyformexdir
# load the factory defaults
defaults = cfg['pyformexdir'] / 'pyformexrc'
cfg.load(defaults)
# The default user config path (do not change!)
cfg['userprefs'] = cfg['userconfdir'] / 'pyformex.conf'

# Set the current session configurations in pyformex module
prefcfg = None     # the preferenced configuration
refcfg = None      # the reference configuration
preffile = None    # the file where the preferenced configuration will be saved


# End
