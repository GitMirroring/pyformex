#
##
##  SPDX-FileCopyrightText: © 2007-2023 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.4  (Thu Nov 16 18:07:39 CET 2023)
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
"""Find duplicate files

Using an algorithm from
https://discuss.python.org/t/identifying-duplicate-files-where-speed-is-a-concern/44534/15
"""
import os
from collections import defaultdict
from pyformex.path import Path
from pyformex.gui.draw import *

# Some examples:
#   ~/prj/pyformex: 12000 files, 600M     1s
#   ~/apps: 9000 files, 6G   2.5 s
#   ~/pics: 5000 files, 46G   60s

# Generate lists of filenames with the same keyfunc(fn).
# Singleton lists (only one file has this keyfunc value)
# are suppressed.
def refine(filenames, keyfunc):
    e = defaultdict(list)
    for fn in filenames:
        e[keyfunc(fn)].append(fn)
    for cands in e.values():
        if len(cands) > 1:
            yield cands


def identical_files(fns):
    """Generate identical files"""
    classes = list(refine(fns, os.path.getsize))
    CHUNKSIZE = 4096
    start = 0
    while classes:
        newclasses = []
        for eqsofar in classes:
            if os.path.getsize(eqsofar[0]) <= start:
                yield eqsofar
                continue

            def keyfunc(fn, start=start, CHUNKSIZE=CHUNKSIZE):
                with open(fn, "rb") as f:
                    f.seek(start)
                    return f.read(CHUNKSIZE)

            newclasses.extend(refine(eqsofar, keyfunc))

        classes = newclasses
        start += CHUNKSIZE
        CHUNKSIZE = min(2 * CHUNKSIZE, 1 << 20)


def listDuplicates(files):
    for eqfiles in identical_files(files):
        print(len(eqfiles), eqfiles)


def deduplicate(files):
    for eqfiles in identical_files(files):
        ok = False
        while not ok:
            res = askItems(caption="FileDedup", size=None,
                           message="Check the files that you want to delete",
                           items=[_I(n, False) for n in eqfiles])
            ok = (
                not res  # canceled
                or any(not i for i in res.values())  # kept at least one file
                or ack("Do you really want to delete ALL the duplicate files?")
                )
        if not res:
            break  # a cancel stops everything
        for k in res:
            if res[k]:
                print(f"Deleting '{k}'")
                Path(k).remove()
    print("Done")


def run():
    parent = askDirname()
    if parent:
        deduplicate(parent.listTree())


if __name__ == '__draw__':
    run()

elif __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        files = Path('.').listTree()
        listDuplicates(files)



# End
