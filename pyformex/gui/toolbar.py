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
"""Toolbars for the pyFormex GUI.

This module defines the functions for creating the pyFormex window toolbars.
"""
import pyformex as pf
from pyformex import utils
from pyformex.gui import QtGui, QPixmap
from pyformex.gui import widgets


############################## functions for the pick button ############


def pick(mode, *, tool='pix', filter=None, oneshot=False,
         func=None, pickable=None, prompt=None, _rect=None, minobj=0,
         **kargs):
    """Enter interactive picking mode and return selection.

    See :func:`gui.qtcanvas.Canvas.pick` for more details.
    This function differs in that it provides an extra interactive interface
    in the statusbar: OK/Cancel buttons to stop the picking operation,
    and comboboxes to change the picking tool and filters.

    Parameters
    ----------
    mode: str
        Defines what to pick : one of 'actor', 'element' or 'point'.
        'actor' picks complete actors. 'element' picks elements from one or
        more actor(s). 'point' picks points of Formices or nodes of Meshes.
    tool: str
        Defines what picking tool to use. One of 'pix', 'any' or 'all'.
        With 'pix' items are picked if they have any visible pixels in the
        pick rectangle. With 'any', items are picked if any of their points
        are inside the pick rectangle. With 'all', items are picked if all
        their points are inside the rectangle.
    filter: str
        The picking filter that is activated on entering the pick mode.
        It should be one of the Canvas.selection_filters: 'none', 'single',
        'closest', 'connected'.
        The active filter can be changed from a combobox in the statusbar.
        The available filters depend on the picking tool.
    oneshot: bool.
        If True, the function returns as soon as the user ends
        a picking operation. The default is to let the user
        modify his selection and to return only after an explicit
        cancel (ESC or right mouse button).
    func: callable, optional
        If specified, this function will be called after each
        atomic pick operation. The Collection with the currently selected
        objects is passed as an argument. This can e.g. be used to highlight
        the selected objects during picking.
    pickable: list of Actors, optional
        List of Actors from which can be picked. The default is to use
        a list with all Actors having the pickable=True attribute (which is
        the default for newly constructed Actors).
    prompt: str
        The text printed to prompt the user to start picking. If None,
        a default prompt is printed. Specify an empty string to avoid printing
        a prompt.
    minobj: int

    Returns
    -------
    Collection
        A (possibly empty) Collection with the picked items.
        After return, the value of the pf.canvas.selection_accepted variable
        can be tested to find how the picking operation was exited:
        True means accepted (right mouse click, ENTER key, or OK button),
        False means canceled (ESC key, or Cancel button). In the latter case,
        the returned Collection is always empty. Ther returned Collection
        also remains available in pf.canvas.selection until a new pick is
        started.
    """
    from pyformex.gui import draw
    # pix tool currently only picks actors or elements
    # if tool == 'pix' and mode not in ['actor', 'element']:
    #     tool = 'any'

    def _tool_filter_choices(tool):
        """Return the possible selection filters for the tool"""
        if tool == 'pix':
            filters = [pf.canvas.selection_filters[i] for i in [0]]
        else:
            if mode == 'element':
                filters = pf.canvas.selection_filters
            else:
                filters = pf.canvas.selection_filters[:3]
        return filters

    def _set_selection_filter(item):
        """Set the selection filter mode

        This function is used to change the selection filter from the
        selection InputCombo widget.
        s is one of the strings in selection_filters.
        """
        s = item.value()
        if pf.canvas.pick_mode is not None and s in pf.canvas.selection_filters:
            # filter changed during picking: restart
            pf.canvas.start_selection(None, pf.canvas.pick_tool, s)

    def _set_pick_tool(item):
        """Set the value of the pick tool (first 3 chars)"""
        nonlocal filters, filter_combo, tool
        pf.canvas.pick_tool = item.value()[:3].lower()
        filters = _tool_filter_choices(tool)
        #print("CHANGE FILTERS",tool,filters)
        filter_combo.setChoices(filters)
        filter_combo.setValue(filters[0])

    if pf.canvas.pick_mode is not None:
        draw.warning("You need to finish the previous picking operation first!")
        return

    if mode not in pf.canvas.pick_modes:
        draw.warning(f"Invalid picking {mode=}. "
                     f"Expected one of {pf.canvas.pick_modes=}")
        return

    pick_buttons = widgets.ButtonBox('Selection:', [
        ('Cancel', pf.canvas.cancel_selection),
        ('OK', pf.canvas.accept_selection)])

    filters = _tool_filter_choices(tool)
    filter_combo = widgets.InputCombo(
        'Filter:', None, choices=filters, func=_set_selection_filter)
    if filter is not None and filter in filters:
        filter_combo.setValue(filter)

    if mode == 'point':
        tool_button = None
    else:
        # allow tool switching
        pick_tools = {'pix': 'Pixels', 'any': 'Any Point', 'all': 'All Points'}
        txt = pick_tools[tool]
        tool_button = widgets.InputCombo(
            'Pick by ', txt, choices=list(pick_tools.values()),
            func=_set_pick_tool)

    if prompt is None:
        prompt = f"Pick: Mode {mode}; Tool {tool}; Filter {filter}"
    if prompt:
        print(prompt)
    pf.GUI.statusbar.addWidget(pick_buttons)
    pf.GUI.statusbar.addWidget(filter_combo)
    if tool_button:
        pf.GUI.statusbar.addWidget(tool_button)
    try:
        if pf.debugon(pf.DEBUG.PICK):
            print(f"PICK {mode=}, {tool=}, {func=}, {filter=}, "
                  f"{pickable=}, {_rect=}, {minobj=}")
        sel = pf.canvas.pick(mode, tool, oneshot, func,
                                 filter, pickable, _rect, minobj)
    finally:
        # cleanup
        if pf.canvas.pick_mode is not None:
            pf.canvas.finish_selection()
        pf.GUI.statusbar.removeWidget(pick_buttons)
        pf.GUI.statusbar.removeWidget(filter_combo)
        if tool_button:
            pf.GUI.statusbar.removeWidget(tool_button)
    return sel


def picksel(obj_type, **kargs):
    """Pick and print selection"""
    sel = pick(obj_type, **kargs)
    print(sel)


def report_func(self):
    from pyformex.plugins import tools
    self.removeHighlight()
    self.highlightSelection(self.picked)
    print(tools.report(self.picked))


def query(obj_type, **kargs):
    """Enter interactive query mode.

    Enters a continuous picking mode where the user can pick objects
    and the picked objects are reported in detail. This is usually called
    from the toolbar Query buttons. The query mode stays active until
    the user cancels pick mode (with ESC or right mouse button). distan

    Parameters
    ----------
    obj_type: str
        Defines what to pick : one of 'actor', 'element' or 'point'
    **kargs:
        Extra parameters to be passed to :func:`pick`
    """
    from pyformex.gui.draw import pick
    return pick(obj_type, func=report_func, **kargs)

# TODO: we could have a mode that shows distance on every point selected
def query_distance(colorid=0, colorstep=1, show=True, prec=None):
    """Enter interactive distance query mode

    In distance query mode, the user picks subsequent single points.
    For every second point picked, the distance to the previous point
    is shown. The distances are shown and printed with subsequent colors
    from the canvas default colormap or from a custom colormap in
    pf.cfg['draw/querypalette'].
    """
    import numpy as np
    from pyformex.formex import Formex
    from pyformex.gui import draw
    if prec is None:
        prec = np.get_printoptions()['precision']

    def every2_showdistance(self):
        nonlocal points, colorid, drawn
        if self.closest_pick is None:
            return
        k, i = self.closest_pick[0]
        self.actors[k].addHighlightPoints(np.array([i]))
        P = self.actors[k].object.points()[i]
        print(f"Actor {k}, point {i}, coords {P}")
        points.append([k, i, P])
        if len(points) % 2 == 0:
            P0, P1 = (points[i][2] for i in range(-2, 0))
            d = P1.distanceFromPoint(P0)
            draw.printc(f"Distance: {d:.{prec}}", color=colorid)
            if show:
                lines = draw.draw(
                    Formex([[P0, P1]]), linewidth=2, color=colorid,
                    rendertype=4, ontop=True, bbox='last', view=None)
                marks = draw.drawMarks(
                    [0.5 * (P0 + P1)], [f"={d:.{prec}}"], size=20, color=colorid)
                pf.canvas.update()
                drawn.extend([lines, marks])
            colorid += colorstep

    points=[]
    drawn = []
    print("Pick single points, every 2nd shows distance")
    with draw.TempPalette(pf.cfg['draw/querypalette']):
        pick('point', filter='closest', func=every2_showdistance, prompt='')
    return {'points': points, 'drawn': drawn}


def query_angle(colorid=0, colorstep=1, show=True, prec=None):
    """Enter interactive angle query mode

    In angle query mode, the user picks subsequent single points.
    For every third point picked, the angle between the vectors from
    first to second and from secont to third is shown.
    The angles are shown and printed with subsequent colors
    from the canvas default colormap or from a custom colormap in
    pf.cfg['draw/querypalette'].
    """
    import numpy as np
    from pyformex.formex import Formex
    from pyformex.gui import draw
    from pyformex import geomtools as gt
    if prec is None:
        prec = np.get_printoptions()['precision']

    def angle_report(P0, P1, P2, color):
        angle, n = gt.rotationAngle(P0-P1, P2-P1)
        angle, n = angle[0], n[0]
        draw.printc(f"Angle: {angle:.{prec}} degrees, axis: {n}",
                        color=color)
        lines = draw.draw(Formex([[P0, P1],[P1, P2]]), linewidth=3, color=color,
                          rendertype=4, ontop=True, bbox='last', view=None)
        marks = draw.drawMarks([(P0+P1+P2)/3], [f"{angle:.{prec}}"], size=20,
                               color=color, gravity='')
        pf.canvas.update()
        return [lines, marks]

    def every3_showangle(self):
        nonlocal points, colorid, drawn, temp
        if self.closest_pick is None:
            return
        k, i = self.closest_pick[0]
        self.actors[k].addHighlightPoints(np.array([i]))
        P = self.actors[k].object.points()[i]
        print(f"Actor {k}, point {i}, coords {P}")
        points.append([k, i, P])
        if len(points) % 3 == 2:
            P0, P1 = (points[i][2] for i in range(-2, 0))
            temp = draw.draw(Formex([[P0, P1]]), linewidth=3,
                             color=colorid, rendertype=4, ontop=True,
                             bbox='last', view=None)
        elif len(points) % 3 == 0:
            P0, P1, P2 = (points[i][2] for i in range(-3, 0))
            drawn += angle_report(P0, P1, P2, colorid)
            colorid += colorstep
            draw.undraw(temp)
            temp = None

    temp = None
    points = []
    drawn = []
    print("Pick single points, every 3rd shows angle at middle point")
    with draw.TempPalette(pf.cfg['draw/querypalette']):
        pick('point', filter='closest', func=every3_showangle, prompt='')
    draw.undraw(temp)
    return {'points': points, 'drawn': drawn}


################### General Button Functions ###########

def addButton(toolbar, tooltip, icon, func, repeat=False, toggle=False,
              checked=False, icon0=None, enabled=True):
    """Add a button to a toolbar.

    - `toolbar`: the toolbar where the button will be added
    - `tooltip`: the text to appear as tooltip
    - `icon`: name of the icon to be displayed on the button,
    - `func`: function to be called when the button is pressed,
    - `repeat`: if True, the `func` will repeatedly be called if button is
      held down.
    - `toggle`: if True, the button is a toggle and stays in depressed state
      until pressed again.
    - `checked`: initial state for a toggle buton.
    - `icon1`: for a toggle button, icon to display when button is not checked.
    """
    iconset = QtGui.QIcon()
    icon_on = QPixmap(utils.findIcon(icon))
    iconset.addPixmap(icon_on, QtGui.QIcon.Normal, QtGui.QIcon.On)
    if toggle and icon0:
        icon_off = QPixmap(utils.findIcon(icon0))
        iconset.addPixmap(icon_off, QtGui.QIcon.Normal, QtGui.QIcon.Off)

    a = toolbar.addAction(iconset, tooltip, func)
    a.setEnabled(enabled)

    b = toolbar.widgetForAction(a)

    if repeat:
        b.setAutoRepeat(True)
        b.setAutoRepeatDelay(500)
        b.clicked.connect(a.trigger)

    if toggle:
        b.setCheckable(True)
        b.clicked.connect(b.toggle)
        b.setChecked(checked)

    b.setToolTip(tooltip)
    return b


def addDropDown(toolbar, title, items, default):
    """Add a drop-down button to the toolbar"""
    from pyformex.gui import menu
    but = widgets.DropDownToolButton(parent=toolbar)
    menu = menu.Menu(title, parent=toolbar, items=items)
    but.setMenu(menu)
    but.setDefaultAction(menu.action(default))
    toolbar.addWidget(but)


def removeButton(toolbar, button):
    """Remove a button from a toolbar."""
    toolbar.removeAction(button)


################### Main toolbar ###########

pickmenudata ={
    'title': 'Pick tools',
    'items' : [
        ('Pick point', picksel, {'data':'point', 'icon':'pick-point'}),
        ('Pick element', picksel, {'data':'element', 'icon':'pick-element'}),
        ('Pick actor', picksel, {'data':'actor', 'icon':'pick-actor'}),
    ],
    'default': 'Pick element',
}

querymenudata = {
    'title': 'Query tools',
    'items' : [
        ('Query point', query, {'data':'point', 'icon':'query-point'}),
        ('Query element', query, {'data':'element', 'icon':'query-element'}),
        ('Query actor', query, {'data':'actor', 'icon':'query-actor'}),
        ('Query distance', query_distance, {'icon':'query-dist'}),
        ('Query angle', query_angle, {'icon':'query-angle'}),
   ],
    'default': 'Query element',
}


def addActionButtons(toolbar):
    """Add the script action buttons to the toolbar."""
    from pyformex.gui import draw
    from pyformex.gui.menus import File
    action = {}
    avail_buttons = [
        ("Play", "next", draw.play, False),
        ("ReRun", "rerun", draw.replay, False),
        ## ( "Step", "nextstop", draw.step, False ),
        ("Continue", "ff", draw.fforward, False),
        ("Stop", "stop", draw.raiseExit, False),
        ("Edit", "pencil", File.editApp, False),
#        ("Info", "info", draw.showDoc, False),
        ("Query", "query", querymenudata, True),
        ("Pick", "pick", pickmenudata, True),
        ]
    # Filter configured buttons
    show_buttons = pf.cfg['gui/actionbuttons']
    show_buttons = [b for b in avail_buttons if b[0].lower() in show_buttons]
    for name, icon, func, enabled in show_buttons:
        if callable(func):
            b = addButton(toolbar, name, icon, func, enabled=enabled)
        elif isinstance(func, dict):
            b = addDropDown(toolbar, **func)
        action[name] = b
    return action


################# Camera action toolbar ###############


def addCameraButtons(toolbar):
    """Add the camera buttons to a toolbar."""
    # The buttons have the following fields:
    #  0 : tooltip
    #  1 : icon
    #  2 : function
    # optional:
    #  3 : REPEAT  (default True)
    from pyformex.gui.menus import Camera
    buttons = [
        ("Rotate left", "rotleft", Camera.getfunc('rotLeft')),
        ("Rotate right", "rotright", Camera.getfunc('rotRight')),
        ("Rotate down", "rotdown", Camera.getfunc('rotDown')),
        ("Rotate up", "rotup", Camera.getfunc('rotUp')),
        ("Twist right", "twistright", Camera.getfunc('twistRight')),
        ("Twist left", "twistleft", Camera.getfunc('twistLeft')),
        ("Translate left", "left", Camera.getfunc('panLeft')),
        ("Translate right", "right", Camera.getfunc('panRight')),
        ("Translate down", "down", Camera.getfunc('panDown')),
        ("Translate up", "up", Camera.getfunc('panUp')),
        ("Zoom In", "zoomin", Camera.getfunc('dollyIn')),
        ("Zoom Out", "zoomout", Camera.getfunc('dollyOut')),
        ("Zoom All", "zoomall", Camera.getfunc('zoomAll'), False),
        ("Zoom Rectangle", "zoomrect", Camera.getfunc('zoomRectangle'), False),
    ]
    for but in buttons:
        icon = widgets.pyformexIcon(but[1])
        a = toolbar.addAction(icon, but[0], but[2])
        b = toolbar.children()[-1]  # Get the QToolButton for the last action
        if len(but) < 4 or but[3]:
            b.setAutoRepeat(True)
            b.setAutoRepeatDelay(500)
            # This causes a double action on the button click
            # only use it if we can detach the button press from trigger
            #b.released.connect(a.trigger)
        if len(but) >= 5:
            # This is currently not used
            b.setCheckable(but[4])
            b.released.connect(a.toggle)

        b.setToolTip(but[0])


#######################################################################
# Viewport Toggle buttons #
###########################


class Toggle():
    def __init__(self, state=False):
        self.state = state
    def toggle(self, onoff=None):
        if onoff is None:
            onoff = not self.state
        self.state = onoff



class ViewportToggleButton():
    def __init__(self, toolbar, tooltip, icon, func, attr, checked=False, icon0=None):
        self.button = addButton(toolbar, tooltip, icon, func, toggle=True, icon0=icon0)
        self.attr = attr

    def updateButton(self):
        """Update the button to current viewport state."""
        #print "UPDATE TOGGLE %s" % attr
        vp = pf.GUI.viewports.current
        if vp == pf.canvas:
            self.setChecked(vp.settings[self.attr])
        pf.app.processEvents()

    def toggle(self, attr, state=None):
        """Update the corresponding viewport attribute.

        This does not update the button state.
        """
        vp = pf.GUI.viewports.current
        vp.setToggle(attr, state)
        vp.update()
        pf.app.processEvents()


def toggleButton(attr, state=None):
    """Update the corresponding viewport attribute.

    This does not update the button state.
    """
    vp = pf.GUI.viewports.current
    vp.setToggle(attr, state)
    vp.update()
    pf.app.processEvents()

def updateButton(button, attr):
    """Update the button to correct state."""
    if button:
        vp = pf.GUI.viewports.current
        button.setChecked(vp.settings[attr])
        pf.app.processEvents()


def updateViewportButtons(vp):
    ## if vp != pf.GUI.viewports.current:
    ##     print "viewport %s is not current" % pf.GUI.viewports.viewIndex(vp)
    if vp.focus:
        #print "viewport %s has focus" % pf.GUI.viewports.viewIndex(vp)
        updateWireButton()
        updateTransparencyButton()
        updateLightButton()
        updateNormalsButton()


#
# BEWARE: The toggle functions are currently not passed the state!
#         It should be got from
#

################# Wire Button ###############

wire_button = None  # the toggle wire button

def addWireButton(toolbar):
    global wire_button
    wire_button = addButton(toolbar, 'Toggle Wire Mode',
                            'wireall', toggleWire, icon0='wirenone',
                            toggle=True)

def toggleWire(state=None):
    vp = pf.GUI.viewports.current
    state = wire_button.isChecked()
    # TODO:
    # WELL, it looks like we get here BEFORE the button is updated,
    # so we need to change the state.
    # WE should really connect this to a signal that is raised
    # AFTER the button state is update
    state = not state
    vp.setWireMode(state)
    vp.update()
    pf.app.processEvents()


def updateWireButton():
    """Update the wire button to correct state."""
    if wire_button:
        vp = pf.GUI.viewports.current
        wire_button.setChecked(vp.settings['wiremode'] > 0)
        pf.app.processEvents()


################# Transparency Button ###############

transparency_button = None  # the toggle transparency button

def addTransparencyButton(toolbar):
    global transparency_button
    transparency_button = addButton(toolbar, 'Toggle Transparent Mode',
                                    'transparent', toggleTransparency,
                                    toggle=True)

def toggleTransparency(state=None):
    toggleButton('alphablend', state)

def updateTransparencyButton():
    """Update the transparency button to correct state."""
    updateButton(transparency_button, 'alphablend')


################# Lights Button ###############

light_button = None

def addLightButton(toolbar):
    global light_button
    light_button = addButton(toolbar, 'Toggle Lights',
                             'lamp-on', toggleLight, icon0='lamp',
                             toggle=True, checked=False)

def toggleLight(state=None):
    toggleButton('lighting', state)

def updateLightButton():
    """Update the light button to correct state."""
    updateButton(light_button, 'lighting')


################# Normals Button ###############

normals_button = None

def addNormalsButton(toolbar):
    global normals_button
    normals_button = addButton(toolbar, 'Toggle Normals',
                               'normals-avg', toggleNormals, icon0='normals-ind',
                               toggle=True, checked=False)

def toggleNormals(state=None):
    toggleButton('avgnormals', state)

def updateNormalsButton(state=True):
    """Update the normals button to correct state."""
    updateButton(normals_button, 'avgnormals')


################# Perspective Button ###############

perspective_button = None  # the toggle perspective button

def togglePerspective(mode=None):  # Called by the button, not by user
    vp = pf.GUI.viewports.current
    if mode is None:
        mode = not vp.camera.perspective
    vp.camera.perspective = bool(mode)
    vp.display()
    vp.update()
    pf.app.processEvents()
    updatePerspectiveButton()

def addPerspectiveButton(toolbar):
    global perspective_button
    perspective_button = addButton(toolbar, 'Toggle Perspective/Projective Mode',
                                   'perspect', togglePerspective,
                                   toggle=True, icon0='project', checked=True)

def updatePerspectiveButton(vp=None):
    """Update the normals button to correct state."""
    if vp is None:
        vp = pf.GUI.viewports.current
    if vp == pf.GUI.viewports.current:
        perspective_button.setChecked(vp.camera.perspective)
    pf.app.processEvents()

def setPerspective():
    togglePerspective(True)

def setProjection():
    togglePerspective(False)

################# Timeout Button ###############

timeout_button = None  # the timeout toggle button

def toggleTimeout(onoff=None):
    if onoff is None:
        onoff = widgets.input_timeout < 0
    if onoff:
        timeout = pf.cfg['gui/timeoutvalue']
    else:
        timeout = -1

    widgets.setInputTimeout(timeout)
    onoff = widgets.input_timeout > 0
    if onoff:
        # THIS SUSPENDS ALL WAITING! WE SHOULD IMPLEMENT A TIMEOUT!
        # BY FORCING ALL INDEFINITE PAUSES TO A WAIT TIME EQUAL TO
        # WIDGET INPUT TIMEOUT
        pf.debug("FREEING the draw lock")
        pf.GUI.drawlock.free()
    else:
        pf.debug("ALLOWING the draw lock")
        pf.GUI.drawlock.allow()
    return onoff


def addTimeoutButton(toolbar):
    """Add or remove the timeout button,depending on cfg."""
    global timeout_button
    if pf.cfg['gui/timeoutbutton']:
        if timeout_button is None:
            timeout_button = addButton(toolbar, 'Toggle Timeout', 'clock', toggleTimeout, toggle=True, checked=False)
    else:
        if timeout_button is not None:
            removeButton(toolbar, timeout_button)
            timeout_button = None


def timeout(onoff=None):
    """Programmatically toggle the timeout button"""
    if timeout_button is not None:
        timeout_button.setChecked(toggleTimeout(onoff))



# End
