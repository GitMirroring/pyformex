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
"""pyFormex compatibility module for Python2.x

The compatibility modules for different Python versions are intended
to wrap code changes between the versions into functions located at
a single place.

Note that we can not implement this as a single module and test for
the Python version inside that module. The differences between the
versions might cause compilation to fail.
"""
from __future__ import absolute_import, division, print_function

from future_builtins import zip

py2_warning = """
#####################################################################
##  Warning! This is the Python2 version of pyFormex. Support for  ##
##  this version will be dropped by Jan 1, 2020. Please try out    ##
##  the Python3 version (pyformex -3) and report any problems.     ##
##  See Help->Developer Guidelines->Migration to Python3.          ##
#####################################################################
"""

_PY2_round = __builtins__['round']

to_str = str

def round(number, ndigits=None):
    """Python3 rounding behavior in Python2.

    >>> round(2.3)
    2
    >>> round(2.7)
    3
    >>> round(2.7, 0)
    3.0
    >>> round(1.5, 0)
    2.0
    >>> round(2.5, 0)
    2.0
    >>> round(-1.5)
    -2
    >>> round(-2.5)
    -2
    """
    intIt = ndigits is None
    ndigits = ndigits if ndigits is not None else 0

    f = number
    if abs(_PY2_round(f) - f) == 0.5:
        retAmount = 2.0 * _PY2_round(f / 2.0, ndigits);
    else:
        retAmount = _PY2_round(f, ndigits)

    if intIt:
        return int(retAmount)
    else:
        return retAmount

# try:
#     from pyformex.path import Path
# #    from pathlib2 import Path
# except:
#     raise RuntimeError("""
# ##############################
# ## Missing pathlib!
# ## Please install python-pathlib2, as this is now a required dependency.
# ##
# ## Or use the Python3 version: pathlib is part of its standard library.
# ##############################
# """)


import cPickle as pickle

def execFile(f,*args,**kargs):
    return execfile(f,*args,**kargs)


def userInput(*args,**kargs):
    return raw_input(*args,**kargs)


# Print a string only in Python3
def print3(s):
    pass


def isFile(o):
    """Test if an object is a file"""
    return isinstance(o,file)


def isString(o):
    """Test if an object is a string (ascii or unicode)"""
    return isinstance(o,(str,unicode))


def findModuleSource(module):
    """Find the path of the source file of a module

    module is either an imported module (pkg.mod) or a string with the module
    name ('pkg.mod'), imported or not.
    Returns the source file from which the module was/would be loaded when
    imported.
    Raises an error if the module can not be imported or
    does not have a source file.
    """
    import sys, os, imp
    if isinstance(module, str):
        path = sys.path
        for i in module.split('.'):
            path = [imp.find_module(i, path)[1],]
        path = path[0] if os.path.isdir(path[0]) else os.path.dirname(path[0])
        fn = os.path.join(path, module.split('.')[-1]+'.py')

    else:
        fn = module.__file__
        if fn.endswith('.pyc'):
            fn = fn[:-1]

    return fn


# End
