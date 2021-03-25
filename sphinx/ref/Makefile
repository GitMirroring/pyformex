#
##
##  This file is part of pyFormex 2.5  (Wed Mar 24 20:37:37 CET 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2021 (C) Benedict Verhegghe (bverheg@gmail.com)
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

#
# Makefile for pyFormex reference manual sections
#
# The pyFormex project uses Sphinx for building its documentation.
# This Makefile creates an autodoc Sphinx file from the pyFormex source.
# It works using the py2rst.py script, because the autodoc functions
# of Sphinx are not yet powerful enough.
#

COREMODULES= adjacency apps arraytools attributes \
  candy cmdtools collection colors config connectivity coords coordsys \
  elements field fileread filewrite flatkeydb formex \
  geometry geomfile geomtools inertia \
  main mesh multi mydict olist options path process project \
  saveload script simple software startup \
  timer track trisurface utils varray
# sendmail currently fails
GUIMODULES= $(addprefix gui., \
  appMenu colorscale dialogs draw drawlock guifunc guimain \
  image menu pyconsole qtcanvas qtgl qtutils signals\
  toolbar viewport views widgets \
  )
# DO NOT ADD matrix HERE
OPENGLMODULES= $(addprefix opengl., \
  actors camera canvas canvas_settings decors drawable  \
  matrix objectdialog renderer sanitize scene shader \
  textext texture \
  )
PLUGINMODULES= $(addprefix plugins., \
  bifmesh \
  cameratools ccxdat ccxinp curve datareader dicomstack dxf \
  fe fe_abq fe_post flavia \
  imagearray isopar isosurface lima neu_exp nurbs objects \
  partition plot2d polygon polynomial \
  postproc properties pyformex_gts section2d sectionize \
  tetgen tools turtle units web webgl \
  )

AUTOREF= $(COREMODULES) $(GUIMODULES) $(OPENGLMODULES) $(PLUGINMODULES)
AUTOSRC= $(addsuffix .rst, ${AUTOREF})

MANUALREF = matrix
MANUALSRC = $(addsuffix .rst, ${MANUALREF})

.PHONY: ref

.SILENT:

# pyFormex root directory
PYFORMEXDIR= ../../pyformex

# the pyFormex executable
PYFORMEX= ${PYFORMEXDIR}/pyformex



all: ${AUTOSRC}

clean:
	rm -f ${AUTOSRC}

%.rst: ${PYFORMEXDIR}/%.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule $* > $@

gui.%.rst: ${PYFORMEXDIR}/gui/%.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule gui.$* > $@

opengl.%.rst: ${PYFORMEXDIR}/opengl/%.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule opengl.$* > $@

plugins.%.rst: ${PYFORMEXDIR}/plugins/%.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule plugins.$* > $@

# End
