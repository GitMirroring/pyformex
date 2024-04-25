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
"""SlidingPuzzle

A sliding puzzle game built with the pyFormex engine.
"""
from PIL import Image
import numpy as np
import pyformex as pf
from pyformex import _I
_name = pf.Path(__file__).stem


def create_grid(nx, ny, cs=64, bg='yellow', fg='black', pt=24, st='normal',
                wt='normal', sw=1, gr='northwest', lw=3,
                grid=True, numbers=False, ofs=1,
                output=None):
    """Create an image of an (nx,ny) grid with numbered cells.

    If successful, returns the image filename, else None.
    """
    if output is None:
        output = f"puzzle_{nx}x{ny}.png"
    lw2 = lw // 2
    c2 = int(cs/2 - pt/2)

    w = nx * cs + lw
    h = ny * cs + lw

    args = [ 'convert',
             '-size', f'{w}x{h}', f'xc:{bg}',
             '-stroke', f'{fg}',
             '-strokewidth', f"{lw}",
             '-pointsize', f'{pt}',
             '-style', f'{st}',
             '-weight', f'{wt}',
             '-gravity', f'{gr}',
             '-fill', 'none',
             '-draw', f'rectangle 1,1 {w-2},{h-2}',
            ]

    if grid:
        for i in range(1, ny):
            y = i * cs + lw2
            args.extend(['-draw', f'line 0,{y} {w},{y}'])
        for i in range(1, nx):
            x = i * cs + lw2
            args.extend(['-draw', f'line {x},0 {x},{h}'])
    if numbers:
        for i in range(0, ny):
            y = i * cs + c2
            for j in range(0, nx):
                x = j * cs + c2
                k = i * nx + j + ofs
                args.extend([
                    '-strokewidth', f"{sw}",
                    '-fill', f'{fg}',
                    '-draw', f"text {x},{y} '{k}'"])

    args.append(output)
    P = pf.command(args)
    if P.returncode == 0:
        return output



def sliding_puzzle(filename, nx, ny, shownumbers=False, numcolor='black'):
    """Create a sliding puzzle of size (nx,ny) from the image filename"""

    pf.resetAll()
    pf.flatwire()
    pf.clear()
    pf.transparent()

    ne = nx * ny
    Base = pf.Formex('4:0123').replic2(nx, ny, 1., 1.)
    tc = Base.coords[..., :2] * (1./nx, 1./ny)

    tgt = np.arange(ne)

    def shuffle():
        """Shuffle cells and find a proper invisible cell"""
        pos = np.random.permutation(ne)
        #pos = np.arange(ne)
        print(f"{pos=}")
        parity = pf.at.permutation_parity(pos)
        print(f"{parity=}")
        #y0, x0 = divmod(tgt, nx)
        y, x = divmod(pos, nx)
        #taxicab = abs(y-y0) + abs(x-x0)
        taxicab = y+x
        print(f"{taxicab=}")
        if parity > 0:
            invis = np.where(taxicab % 2 == 0)[0]
        else:
            invis = np.where(taxicab % 2 == 1)[0]
        last = np.where(pos==ne-1)[0][0]
        print("invis candidates:", invis)
        print(f"last {last} in invis: {last in invis}")
        if last in invis:
            invis = last
        else:
            invis = np.random.choice(invis)
        return pos, invis


    pos, invis = shuffle()
    print("INVIS", invis)
    pos = np.arange(ne)
    invis = ne-1

    tc = tc[pos]

    def setMoves(tocell):
        """Set possible moves to cell"""
        y, x = divmod(tocell, nx)
        # print(f"{tocell=} -> {x=}, {y=}")
        moves = {}
        if x > 0:
            moves[tocell-1] = 'r'
        if x < nx-1:
            moves[tocell+1] = 'l'
        if y > 0:
            moves[tocell-nx] = 'u'
        if y < ny-1:
            moves[tocell+nx] = 'd'
        return moves

    def move(fromcell, tocell, dir):
        nonlocal A, B
        # print(f"Moving cell {fromcell} to {tocell} in direction {dir}")
        pos[[fromcell, tocell]] = pos[[tocell, fromcell]]
        tc[[fromcell, tocell]] = tc[[tocell, fromcell]]
        ok = pos == tgt
        done = ok.all()
        color[:, 3] = 0.5
        color[ok, 3] = 1.0
        # color[:, 3] = np.where(ok, 1.0, 0.6)
        # print(color[:, 3])
        color[fromcell, 3] = invisible if not done else 1.0
        A = pf.draw(Base, texture=filename, color=color, texmode=2, texcoords=tc,
                    undraw=A)
        if shownumbers:
            pf.undraw(B)   # todo: add undraw to drawNumbers
            B = pf.drawNumbers(Base, numbers=pos, gravity='c', color=numcolor,
                               size=40)
        return done


    def random_moves(n=0, sleep=0):
        """Do n random moves"""
        nonlocal invis
        while n > 0:
            n -= 1
            moves = setMoves(invis)
            print(f"{moves=}")
            cell = np.random.choice(list(moves.keys()))
            print(f"{cell=}")
            done = move(cell, invis, moves[cell])
            if done:
                print("Congrats, you've solved the puzzle")
                C = pf.drawText(
                    "CONGRATULATIONS!",
                    pos=(pf.canvas.width()/2, pf.canvas.height()/2),
                    size=100, color='red', gravity='c')
                pf.sleep(3)
                if shownumbers:
                    pf.undraw(B)
                pf.undraw(C)
                break
            else:
                # print(f"{pos}")
                invis = cell
            if sleep:
                pf.sleep(sleep)


    def quick_moves(n=0):
        """Do n random moves without showing"""
        nonlocal invis
        while n > 0:
            n -= 1
            moves = setMoves(invis)
            cell = np.random.choice(list(moves.keys()))
            pos[[invis, cell]] = pos[[cell, invis]]
            tc[[invis, cell]] = tc[[cell, invis]]
            invis=cell

    quick_moves(100)
    print(pos)

    color = pf.colorArray([(1., 1., 1., 1.0)] * ne)
    invisible = 0.1  # 0.3 to make slightly visible
    color[invis, 3] = invisible
    A = pf.draw(Base, texture=filename, color=color, texmode=2, texcoords=tc)
    pf.lockView()
    if shownumbers:
        B = pf.drawNumbers(Base, numbers=pos, gravity='c', color=numcolor,
                           size=40)
    print("Click on a cell to move it to the free space")
    while True:
        moves = setMoves(invis)
        # print(f"{moves=}")
        sel = pf.pick('element', prompt='', oneshot=True)
        # print(sel)
        if sel:
            cell = sel[0][0]
            # print(f"{cell=}")
            if cell in moves:
                done = move(cell, invis, moves[cell])
                if done:
                    print("Congrats, you've solved the puzzle")
                    C = pf.drawText(
                        "CONGRATULATIONS!",
                        pos=(pf.canvas.width()/2, pf.canvas.height()/2),
                        size=100, color='red', gravity='c')
                    pf.sleep(3)
                    if shownumbers:
                        pf.undraw(B)
                    pf.undraw(C)
                    break
                else:
                    # print(f"{pos}")
                    invis = cell
            else:
                print("Can not move this cell")
        else:
            if pf.ack("No cell picked: do you want to stop playing?"):
                   break


def run():
    pf.resetAll()
    store = _name+'_data'
    if store in pf.PF:
        filename = pf.PF[store]['filename']
    else:
        filename = pf.cfg['datadir'] / 'puzzle.png'
    from pyformex.gui.widgets import ImageView
    viewer = ImageView(filename)  # image viewer widget

    # Integrate this in a LoadImageDialog? or in a LoadImageViewer?
    def selectImage(field):
        fn = pf.askImageFile(field.value())
        if fn:
            viewer.showImage(fn)
            dialog = pf.currentDialog()
            print(dialog)
            dialog = field.dialog()
            print(dialog)
            if dialog:
                dialog.updateData({'filename': fn})
        return fn

    res = pf.askItems(store=_name+'_data', modal=False, items=[
        _I('filename', filename, text='Image file', itemtype='button',
           func=selectImage),
        viewer,   # image previewing widget
        _I('nx', 4, min=2, text='Number of cells in horizontal direction'),
        _I('ny', 4, min=2, text='Number of cells in vertical direction'),
        _I('shownumbers', False, text='Show cell numbers'),
        ])
    if res:
        print(res)
        if pf.Path(res['filename']).name == 'puzzle.png':
            filename = create_grid(res['nx'], res['ny'], ofs=1,
                                   numbers=not res['shownumbers'])
            if filename and pf.Path(filename).exists():
                res['filename'] = filename
        sliding_puzzle(**res)


if __name__ == '__draw__':
    run()

# End
