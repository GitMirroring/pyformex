#
##
##  SPDX-FileCopyrightText: © 2007-2022 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 3.2  (Wed Nov  9 17:44:14 CET 2022)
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

"""tools.py

A collection of graphical tools for pyFormex.
"""

import pyformex as pf
from pyformex.core import np, at, utils, Coords, Formex, Mesh, TriSurface
from pyformex.collection import Collection
from pyformex.gui import draw as gs
from pyformex.gui.draw import _T, _I

########################### Labels ####################################


class Label:
    """A colored string attached to a point in 3D.

    Parameters
    ----------
    point: :term:`coords_like` (3,)
        The coordinates of the point where the label is attached.
    label: str
        The string to display at the given point
    color: int
        The color to display the string with. It is an index into
        the current palette (pf.canvas.settings.colormap)

    Notes
    -----
    The Label class is intended to add discrete annotations to a rendering.
    It should not be used to add large annotation sets, like the numbers
    of all elements or nodes. Use :func:`drawNumbers` for that purpose.
    """
    def __init__(self, point, label, color=0):
        self.point = Coords(point).reshape(3,)
        self.label = str(label)
        self.color = int(color)

    def __repr__(self):
        return f"Label({list(self.point)}, '{self.label}', {self.color})"

    def __str__(self):
        return f"{self.label} ({self.color}): {self.point}"

    def match(self, point=None, label=None, color=None):
        """Check if Label attributes match the given values.

        Returns
        -------
        True is the labels attributes matchs all the specified arguments.
        """
        return ((point is None or np.allclose(self.point, point)) and
                (label is None or self.label == label) and
                (color is None or self.color == color))

    def edit(self, xactions=[]):
        """Interactively edit a Label.

        Pops up a Dialog to edit each of the Label's attributes.
        A list of extra action tuples (buttontext, function) may
        be specified to add extra action buttons on the Dialog.
        The default has a Cancen and an OK button.
        """
        res = gs.askItems(caption='Edit Label', items=[
            _I('point', self.point, itemtype='point'),
            _I('label', self.label),
            _I('color', self.color),
        ], actions=xactions+[('Cancel',), ('OK',)])
        if res:
            self.__init__(**res)
            return True
        return False


class Labels:
    """A flexibel collection of point annotations

    The Labels class can hold a collection of Label items
    and provides function to interactively add, remove, or edit
    the labels. It can automatically generate text and color for
    new labels. Labels can also be added programmatically.
    In autodraw mode all changes are dynamically
    propagated to the rendering.

    Parameters
    ----------
    genlabel: callable, optional
        A function that returns the text for a new label. The
        default will generate labels like 'point-0', 'point-1'...
    gencolor: callable, optional
        A function that returns the color index for a new label.
        The default generates the sequence 0, 1,...
    pointsize: int
        The size of the point drawn where the label is attached.
    gravity: str
        The gravity for alignment of the string with the attachment point.
    autodraw: bool
        If True (default), the labels are (re)drawn automatically after
        each add or remove operation.
    """
    def __init__(self, genlabel=None, gencolor=None,
                 pointsize=10, gravity='ne', autodraw=True):
        if callable(genlabel):
            self.genlabel = staticmethod(genlabel)
        else:
            self.genlabel = utils.autoName('point')
        if callable(gencolor):
            self.gencolor = staticmethod(gencolor)
        else:
            self.gencolor = utils.Counter()
        self.actors = None
        self.pointsize = pointsize
        self.gravity = gravity
        self.autodraw = autodraw
        # self.count = 0   # total number of labels generated
        self.clear()

    def clear(self):
        """Remove all labels."""
        self.labellist = np.array([], dtype=object)

    @property
    def nlabels(self):
        """Return the number of labels"""
        return len(self.labellist)

    @property
    def points(self):
        """Return a Coords with all label attachment points"""
        return Coords([l.point for l in self.labellist])

    @property
    def labels(self):
        """Return a list with all label texts"""
        return [l.label for l in self.labellist]

    @property
    def colors(self):
        """Return an int array with all labels colors"""
        return np.array([l.color for l in self.labellist], dtype=at.Int)

    def __str__(self):
        return 'Labels:\n' + '\n'.join([f"  {l}" for l in self.labellist])

    def __getitem__(self, index):
        return self.labellist[index]

    def printc(self):
        """Print the list of labels in color on the console"""
        for l in self.labellist:
            gs.printc(f"  {l}", color=l.color)

    def add(self, labels):
        """Add one or more labels

        Parameters
        ----------
        labels: Label | list[Label]
            One or more :class:`Label` instances to add to the Labels.
        """
        if isinstance(labels, Label) or (isinstance(labels, list) and all(
                isinstance(i, Label) for i in labels)):
            self.labellist = np.append(self.labellist, labels)
            # self.count += 1  # incorrect, count in addLabel? or not count
            if self.autodraw:
                self.draw()
        else:
            raise ValueError("Expected Label or list of Labels")

    def genLabel(self, point, label=None, color=None):
        """Create a new label without adding it to the collection.

        Parameters: see :class:`Label`.

        Returns
        -------
        Label
            A Label with the provided attributes or where not provided,
            those generated by the specified or default genlabel/gencolor
            function. This Label is not automatically added to the Labels
            collection.

        See Also
        --------
        add: add a Label to the Labels collection
        addLabel: create a Label and add it to the collection
        """
        point = Coords(point).reshape(1,3)
        label = self.genlabel() if label is None else str(label)
        color = self.gencolor() if color is None else int(color)
        return Label(point, label, color)

    def addLabel(self, point, label=None, color=None):
        """Create a new label and add it to the collection."""
        self.add(self.genLabel(point, label, color))

    def match(self, point=None, label=None, color=None):
        """Match labels by point, label and/or color

        Matches all labels in the collection with the given parameters.

        Returns
        -------
        bool array
             A bool array holding True or False for every Label in the
             collection.

        See Also
        --------
        find: return indices of matchin labels
        """
        return np.array([item.match(point, label, color)
                         for item in self.labellist], dtype=np.bool)

    def find(self, point=None, label=None, color=None):
        """Return indices fo matching labels.

        Returns
        -------
        int array
            The indices of the labels matching the provided parameters.
        """
        return at.where_1d(self.match(point, label, color))

    def remove(self, point=None, label=None, color=None):
        """Remove labels by point coordinates and/or label name

        Removes all the labels matching the provided parameters.
        """
        rem = self.match(point, label, color)
        self.labellist = self.labellist[~rem]
        if self.autodraw:
            self.draw()

    def removeLabel(self, label):
        """Remove a label

        Parameters
        ----------
        label: Label
            A Label to be removed.

        Removed all the labels matching the provided Label's attributes.
        """
        self.remove(label.point, label.label, label.color)

    def draw(self):
        """Draw the collection of labels.

        This keeps track of the generated scene actors, and removes the
        previous ones when a new draw is done. Two actors are drawn: one
        with the dots representing the points, and one with the text strings.
        """
        A = self.actors
        color = self.colors
        self.actors = [
            gs.draw(self.points, color=color, pointsize=self.pointsize,
                    ontop=True, rendertype=4, bbox='last', view=None),
            gs.drawMarks(self.points, self.labels, colors=color,
                         gravity=self.gravity)
        ]
        gs.undraw(A)

    def undraw(self):
        """Remove the labels from the rendering"""
        gs.undraw(self.actors)


def labelPoints(labels=None, genlabel=None, edit=False):
    """Interactively create/edit/remove point labels.

    Starts a point picking mode and creates a label for every picked
    point. The labels are collected in a Labels instance, can be edited
    and removed, and are drawn automatically.

    Parameters
    ----------
    labels: Labels, optional
        A Labels collection of labels. If provided, the labels are added to
        this collection and existing labels can be edited. If not provided,
        a default Labels is created.
    labelgen: callable, optional
        Only used if no ``labels`` was provided. The created default Labels
        will then use this function to generate label names.
    edit: bool, optional
        If True (default), every generated label will immediately show
        an edit Dialog to change its attributes. If False, generated
        labels can not be changed, but may be edited afterwards.

    Returns
    -------
    Labels
        The Labels collection: either the update one that was passed in,
        or a newly generated one.

    Notes
    -----
    Points can be picked one by one or multiple at once. Picked points
    are then handled one by one. If no label exists at point, a new one
    is generated. If edit is True, the label (new or old) can then be
    edited. The edit dialog allows to accept, change or remove the label.
    When all points are handled, a new pick can be done.
    If the CTRL key is depressed during picking, existing labels at the points
    are removed instead of adding/editing labels.
    The procedure stops when the ESC key or right mouse button is pressed.
    The Labels collection is then returned. Labels.undraw() can be used
    to remove them from the screen, and Labels.draw() to show them again.

    Currently, if you edit the coordinates of a point thus that they do
    not match a point of a regular actor, you will not be able to pick
    that point again and thus to edit/remove that label.
    """
    def modify_labels(self):
        from pyformex.gui.qtcanvas import _PICK_SET, _PICK_ADD, _PICK_REMOVE
        nonlocal labels
        def remove(b):
            labels.removeLabel(label)
            b.parent().parent.reject()
        xactions = [('Remove', remove)]
        self.highlightSelection(self.picked)
        points = getPoints(self.picked)
        if self.mod in (_PICK_ADD, _PICK_SET):
            for p in points:
                ids = labels.find(p)
                if len(ids) == 0 and self.mod == _PICK_ADD:
                    label = labels.genLabel(p)
                    labels.add(label)
                    if edit:
                        ids = [-1]
                if edit:
                    for i in ids:
                        label = labels.labellist[i]
                        if label.edit(xactions=xactions):
                            labels.draw()
        elif self.mod == _PICK_REMOVE:
            for p in points:
                labels.remove(p)
        self.removeHighlight()

    def label_points_func(self):
        nonlocal labels
        self.selection.keep_order = True  # TODO:this should be an option of pick
        #self.modify_selection()
        modify_labels(self)
        print("Current labels:", labels, sep='\n')

    if isinstance(labels, Labels):
        labels.draw()
    else:
        labels = Labels(genlabel=genlabel)
    gs.pick('point', func=label_points_func)
    return labels


########################### Planes ####################################

class Plane():

    def __init__(self, points, normal=None, size=(1.0, 1.0)):
        pts = Coords(points)
        if pts.shape == (3,) and normal is not None:
            P = pts
            n = Coords(normal)
            if n.shape != (3,):
                raise ValueError("normal does not have correct shape")
        elif pts.shape == (3, 3,):
            P = pts.centroid()
            n = np.cross(pts[1]-pts[0], pts[2]-pts[0])
        else:
            raise ValueError("points has incorrect shape (%s)" % str(pts.shape))
        s = Coords(size)
        self.P = P
        self.n = n
        self.s = s


    def point(self):
        return self.P

    def normal(self):
        return self.n

    def size(self):
        return self.s

    def bbox(self):
        return self.P.bbox()

    def __str__(self):
        return 'P:%s n:%s s:%s' % (list(self.P), list(self.n),
                                   (list(self.s[0]), list(self.s[1])))


    def actor(self, **kargs):
        from pyformex.opengl import actors
        actor = actors.PlaneActor(n=self.n, P=self.P, **kargs)
        return actor


################# Report information about picked objects ################

def getPoints(K):
    """Return all points in the Collection as a Coords"""
    points = []
    if K.obj_type == 'point':
        for k in K.keys():
            v = K[k]
            o = pf.canvas.actors[k].object
            points.append(o.points()[v])
    return Coords.concatenate(points)


def report(K):
    if K is not None and hasattr(K, 'obj_type'):
        if K.obj_type == 'actor':
            return reportActors(K)
        elif K.obj_type == 'element':
            return reportElements(K)
        elif K.obj_type == 'point':
            return reportPoints(K)
        elif K.obj_type == 'edge':
            return reportEdges(K)
        elif K.obj_type == 'prop':
            return reportProps(K)
        elif K.obj_type == 'partition':
            return reportPartitions(K)
    return ''


def indent_str(s, n):
    """Indent a multiline string"""
    return '\n'.join([' '*n + line for line in s.split('\n')])


def reportActors(K):
    def _format(actor):
        if hasattr(actor.object, 'report'):
            return indent_str(actor.object.report(), 2)
        else:
            return f"  {actor.getType()}"

    s = "Actor report\n"
    v = K.get(-1, [])
    s += f"Actors {v}\n"
    s += '\n'.join([f"  Actor {k}:" + _format(pf.canvas.actors[k]) for k in v])
    return s


def reportElements(K):
    s = "Element report\n"
    for k in K.keys():
        v = K[k]
        obj = pf.canvas.actors[k].object
        s += f"Actor {k} ({obj.__class__.__name__}); Elements {v}\n"
        for p in v:
            if isinstance(obj, Formex):
                s += at.stringar(f"  Element {p}: ", obj.coords[p])
            elif isinstance(obj, Mesh):
                e = obj.elems[p]
                s += f"  Element {p}: {e}\n"
                s += at.stringar("    Coords: ", obj.coords[e])
            if p != v[-1]:
                s += '\n'
    return s


def reportPoints(K):
    s = "Point report\n"
    for k in K.keys():
        v = K[k]
        A = pf.canvas.actors[k]
        s += "Actor %s (type %s); Points %s\n" % (k, A.getType(), v)
        x = A.object.points()
        for p in v:
            s += "  Point %s: %s\n" % (p, x[p])
    return s


def reportProps(K):
    s = "Property report\n"
    for k in K.keys():
        v = K[k]
        A = pf.canvas.actors[k]
        t = A.getType()
        s += "Actor %s (type %s); Props %s\n" % (k, t, v)
        for p in v:
            w = np.where(A.object.prop == p)[0]
            s += "  Elements with prop %s: %s\n" % (p, w)
    return s


def reportEdges(K):
    s = "Edge report\n"
    for k in K.keys():
        v = K[k]
        A = pf.canvas.actors[k]
        s += "Actor %s (type %s); Edges %s\n" % (k, A.getType(), v)
        e = A.edges()
        for p in v:
            s += "  Edge %s: %s\n" % (p, e[p])


def reportPartitions(K):
    s = "Partition report\n"
    for k in K.keys():
        P = K[k][0]
        A = pf.canvas.actors[k]
        t = A.getType()
        for l in P.keys():
            v = P[l]
            s += "Actor %s (type %s); Partition %s; Elements %s\n" % (k, t, l, v)
            if t == 'Formex':
                e = A
            elif t == 'TriSurface':
                e = A._elems
            for p in v:
                s += "  Element %s: %s\n" % (p, e[p])
    return s


def getObjectItems(obj, items, mode):
    """Get the specified items from object."""
    if mode == 'actor':
        return [obj[i].object for i in items if hasattr(obj[i], 'object')]
    elif mode in ['element', 'partition']:
        if hasattr(obj, 'object') and hasattr(obj.object, 'select'):
            return obj.object.select(items)
    elif mode == 'point':
        if hasattr(obj, 'points'):
            return obj.object.points()[items]
    return None


def getCollection(K):
    """Returns a collection."""
    if K.obj_type == 'actor':
        return [pf.canvas.actors[int(i)].object for i in K.get(-1, [])
                if hasattr(pf.canvas.actors[int(i)], 'object')]
    elif K.obj_type in ['element', 'point']:
        return [getObjectItems(pf.canvas.actors[k], K[k], K.obj_type)
                for k in K.keys()]
    elif K.obj_type == 'partition':
        return [getObjectItems(pf.canvas.actors[k], K[k][0][prop], K.obj_type)
                for k in K.keys() for prop in K[k][0].keys()]
    else:
        return None


def growCollection(K, **kargs):
    """Grow the collection with n frontal rings.

    K should be a collection of elements.
    This should work on any objects that have a growSelection method, like
    a Mesh.
    """
    if K.obj_type == 'element':
        for k in K.keys():
            o = pf.canvas.actors[k].object
            print(o)
            if hasattr(o, 'growSelection'):
                K[k] = o.growSelection(K[k], **kargs)
            else:
                utils.warn(f"Can not grow selection on type {type(o)}")


def partitionCollection(K):
    """Partition the collection according to node adjacency.

    The actor numbers will be connected to a collection of property numbers,
    e.g. 0 [1 [4,12] 2 [6,20]], where 0 is the actor number, 1 and 2 are the
    property numbers and 4, 12, 6 and 20 are the element numbers.
    """
    sel = getCollection(K)
    if len(sel) == 0:
        print("Nothing to partition!")
        return
    if K.obj_type == 'actor':
        actor_numbers = K.get(-1, [])
        K.clear()
        for i in actor_numbers:
            K.add(np.arange(sel[int(i)].nelems()), i)
    prop = 1
    j = 0
    for i in K.keys():
        p = sel[j].partitionByConnection() + prop
        print("Actor %s partitioned in %s parts" % (i, p.max()-p.min()+1))
        C = Collection()
        C.set(np.transpose(np.asarray([p, K[i]])))
        K[i] = C
        prop += p.max()-p.min()+1
        j += 1
    K.obj_type = 'partition'


def getPartition(K, prop):
    """ Remove all partitions with property not in prop."""
    for k in K.keys():
        for p in K[k][0].keys():
            if p not in prop:
                K[k][0].remove(K[k][0][p], p)


def exportObjects(obj, name, single=False):
    """Export a list of objects under the given name.

    If obj is a list, and single=True, each element of the list is exported
    as a single item. The items will be given the names name-0, name-1, etc.
    Else, the obj is exported as is under the name.
    """
    from pyformex.script import export
    if single and isinstance(obj, list):
        export(dict([(f"name-{i}", v) for i, v in enumerate(obj)]))
    else:
        export({name: obj})


def actorDialog(actorids):
    """Create an actor dialog for the specified actors (by index)

    """
    print("actorDialog %s" % actorids)
    actors = [pf.canvas.actors[i] for i in actorids]
    res = gs.askItems([_T("actor_%s" % i, [
        _I('name', str(a.name)),
        _I('type', str(a.getType()), readonly=True),
        _I('visible', bool(a.visible)),
        _I('alpha', float(a.alpha)),
        _I('objcolor', str(a.objcolor), itemtype='color'),
    ]) for i, a in zip(actorids, actors)])
    print(res)

# End
