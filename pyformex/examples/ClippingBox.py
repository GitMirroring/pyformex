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
"""ClippingBox

Clips a mesh with sheared box without using VTK.
"""

_status = 'checked'
_level = 'normal'
_topics = ['surface']
_techniques = ['boolean', 'partition']

from pyformex.gui.draw import *
from pyformex.simple import sphere, cuboid
from pyformex.plugins.pyformex_gts import gtsset


def run():
    clear()
    smooth()

    # Create two surfaces
    S1 = sphere(10).setProp(1)
    S2 = cuboid(*S1.bbox()).toMesh().scale([0.8, 0.8, 1]).rot(30, 1).rot(20, 0).shear(2, 1, 0.3).toSurface().setProp(6)
    draw(S1,alpha=1)
    draw(S2)

    # Create all the intersection parts
    all_sets = gtsset(S1, S2, 'a', verbose=True)

    # Collect everything in a nice dialog to present
    result = OrderedDict()
    result['s1 && s2'] = S1 + S2
    result['s1'] = S1
    result['s2'] = S2
    if all_sets:
        result.update(all_sets)
        result['s1in2'].setProp(1)
        result['s1out2'].setProp(1)
        result['s2in1'].setProp(6)
        result['s2out1'].setProp(6)
        result['s1+2'] = result['s1out2'] + result['s2out1']
        result['s1*2'] = result['s1in2'] + result['s2in1']
        result['s1-2'] = result['s1out2'] + result['s2in1'].reverse()
        result['s2-1'] = result['s2out1'] + result['s1in2'].reverse()

    def show(item):
        key = item.value()
        clear()
        if key in result:
            draw(result[key])

    dia = Dialog(caption="ClippingBox", items=[
        _I('info', "Which surface to display?", itemtype='label', text=''),
        _I('key', choices=list(result.keys()), itemtype='hpush', func=show,
           text=''),
    ], actions=[('Cancel',)])
    dia.show()


if __name__ == '__draw__':
    run()
