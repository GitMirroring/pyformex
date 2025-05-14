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
"""Test the fonts on the system for use in text drawing.

The script will loop over all detected monotype fonts and
display the full texture image of that font.

The save option should probably be refined (overwrite existing?)
and put into the dialog.

"""
import pyformex as pf
# from pyformex.opengl.actors import *
# from pyformex.opengl.textext import *


def run():
    pf.clear()
    fontdir = pf.cfg['userconfdir'] / 'fonts'
    if not fontdir.exists():
        pf.mkdir(fontdir)

    fontdir = pf.askDirname(fontdir, caption="Where to store the texture fonts")
    do_save = fontdir is not None and fontdir.is_writable_dir()
    if do_save:
        print(f"Generated texture fonts will be stored in {fontdir}")

    pf.flat()
    interactive = True
    for filename in pf.utils.listMonoFonts():
        run1(filename, size=24, save=do_save)
        if interactive:
            ans = pf.ask("Quit, Continue (silent) with all fonts, or show Next font?", ["Quit", "Continue", "Next"])
            if ans == "Quit":
                break
            elif ans == "Continue":
                interactive = False
        else:
            pf.sleep(1)


def run1(filename, size=24, save=False):
    pf.clear()
    print(filename)
    if save:
        pngfile = f"{filename.stem}_{size}.png"
        print(f"Save to {pngfile}")
    font = pf.FontTexture(filename, 24, saveto=pngfile)
    print(font.__dict__)
    ncols, nrows = font.ncols, font.nrows
    x, y = 20, pf.canvas.getSize()[1] - 20
    pf.drawText(filename, (x, y), font=font, size=24)
    c = np.arange(32, 128).reshape(nrows, ncols)
    a = [''.join([chr(c) for c in range(32+i*ncols, 32+(i+1)*ncols)])
         for i in range(nrows)]
    #print(a)
    for ai in a:
        y -= 32
        pf.drawText(ai, (x, y), font=font, size=24)
    for size in (12, 18, 24, 32, 40, 48):
        y -= size+8
        pf.drawText(f"This is a sample at size {size}", (x, y), font=font,
                    size=size)


if __name__ == '__draw__':
    run()

# You can also run on a single font:
#run1('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',save=True)
#run1('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Oblique.ttf',save=True)

# End
