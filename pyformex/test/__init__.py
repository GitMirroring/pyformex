#
##
##  This file is part of pyFormex 1.0.7  (Mon Jun 17 12:20:39 CEST 2019)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2019 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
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

"""Generic tools for all the test_ modules.

These unit tests are based on the pytest framework.

"""
import pytest
import numpy as np
import pyformex as pf


__all__ = [ 'pytest', 'np', 'pf', 'eq', 'ieq', 'aeq', 'leq' ]

def eq(A,B):
    """Compare two float arrays up to a given absolute tolerance"""
    return np.allclose(A,B,atol=0.01,equal_nan=True)

def ieq(A,B):
    """Compare two int arrays"""
    return (A == B).all()

def aeq(A,B):
    """Compare two arrays"""
    return np.array_equal(A,B)

def leq(lA, lB):
    """Compare two lists of arrays"""
    return (len(lA) == len(lB)) and all([aeq(A,B) for A,B in zip(lA,lB)])

# End
