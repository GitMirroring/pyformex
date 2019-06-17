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

"""Unittests for the pyformex.utils module

These unittest are based on the pytest framework.

"""
from __future__ import print_function
import os
import pyformex as pf
from pyformex.utils import *

os.chdir(os.path.dirname(__file__))

def test_system():
    P = system('../pyformex --version')
    assert P.sta==0
    assert P.err==''
    assert P.out.strip()==pf.fullVersion()

def test_command(capsys):
    P = command('../pyformex --version')
    assert P.sta==0
    stdout, stderr = capsys.readouterr()
    assert stdout.startswith("Running command")

def test_lastCommandReport():
    P = system('../pyformex --version')
    s = lastCommandReport()
    out = """\
======== LAST COMMAND REPORT =====================
     cmd: ../pyformex --version
  status: 0
  stdout: """+"""
%s
==================================================
""" % pf.fullVersion()
    assert len(out) == len(s)

# End
