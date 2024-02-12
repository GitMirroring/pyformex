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

"""pyFormex git source utilities.

This module defines specil operations only needed/available when running
from the pyFormex git sources
"""

########## acceleration libraries ##############

# We are running from a source tree (Git)
import importlib.machinery
import sys

def run_cmd(cmd):
    """Run command"""
    import subprocess
    # print(f"{cmd=}")
    P = subprocess.Popen(
        str(cmd), stdout=subprocess.PIPE, shell=True, universal_newlines=True
    )
    out, err = P.communicate()
    if P.returncode:
        print(out)
        print(err)
    return P.returncode, out, err

def clean_source(pyformexdir):
    print(f"Clean the source tree {pyformexdir}")
    source_clean = pyformexdir.parent / 'source_clean'
    if source_clean.exists():
        try:
            suffix = importlib.machinery.EXTENSION_SUFFIXES[0]
            cmd = f"{source_clean} --keep_modules '*{suffix}'"
            run_cmd(cmd)
        except Exception as e:
            print(str(e))
            print(f"Error while executing {source_clean}\n"
                  "Ignore error and continue")

def checkLibraries(libdir, libraries):
    print("Check compiled libraries (.so)")
    import sysconfig
    ext = sysconfig.get_config_var('EXT_SUFFIX')
    if ext is None:
        ext = '.so'
    msg = ''
    for lib in libraries:
        ver = libdir / 'version.h'
        src = libdir / lib + '.c'
        obj = libdir / lib + ext
        if not obj.exists() or obj.mtime < src.mtime or obj.mtime < ver.mtime:
            msg += f"\nThe compiled library '{lib}' is not up to date!"
    return msg

def checkRebuilLibraries(pyformexdir, libraries):
    print("Make sure the compiled libraries are up-to-date")
    libdir = pyformexdir / 'lib'

    msg = checkLibraries(libdir, libraries)
    if msg:
        print(msg)
        print("Rebuilding pyFormex libraries, please wait")
        cmd = f"cd {pyformexdir.parent}; PYTHON={sys.executable} make lib"
        run_cmd(cmd)
        msg = checkLibraries(libdir, libraries)

    if msg:
        # No success
        msg += (f"\n\nI had a problem rebuilding the libraries in {libdir}."
                "\nYou should probably exit pyFormex, fix the problem and "
                "then restart pyFormex.")
    return msg

# Set the proper revision number when running from git sources

def set_revision(pf):
    msg = ''
    cmd = f"cd {pf.pyformexdir} && git describe --always"
    sta, out, err = run_cmd(cmd)
    if sta == 0:
        pf.__revision__ = out.split('\n')[0].strip()
        return ''
    else:
        return "Could not set revision"

def set_branch(pf):
    cmd = f"cd {pf.pyformexdir} && git rev-parse --abbrev-ref HEAD"
    sta, out, err = run_cmd(cmd)
    if sta == 0:
        pf.__branch__ = out.split('\n')[0]
        return ''
    else:
        return "Could not set branch name"

def do_all():
    import pyformex as pf
    clean_source(pf.pyformexdir)
    msg = checkRebuilLibraries(pf.pyformexdir, ['misc_c', 'nurbs_c', 'clust_c'])
    msg += set_revision(pf)
    msg += set_branch(pf)
    return msg

# End
