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

#
# Makefile for pyFormex reference manual sections
#
# The pyFormex project uses Sphinx for building its documentation.
# This Makefile creates an autodoc Sphinx file from the pyFormex source.
# It works using the py2rst.py script, because the autodoc functions
# of Sphinx are not yet powerful enough.
#

# pyFormex root directory
PYFORMEXDIR= ../../pyformex
# pyFormex executable
PYFORMEX= ${PYFORMEXDIR}/pyformex

COREMODULES= $(shell ${PYFORMEX} --listmodules core --sphinx)

GUIMODULES= $(shell ${PYFORMEX} --listmodules gui --sphinx)

MENUMODULES= $(shell ${PYFORMEX} --listmodules gui.menus --sphinx)

PLUGINMODULES= $(shell ${PYFORMEX} --listmodules plugins --sphinx)

FEMODULES= $(shell ${PYFORMEX} --listmodules fe --sphinx)

OPENGLMODULES= $(shell ${PYFORMEX} --listmodules opengl --sphinx)

LIBMODULES= $(addprefix lib., \
    misc_c nurbs_c clust_c misc_e nurbs_e \
    )

APPSMODULES= $(shell ${PYFORMEX} --listmodules apps --sphinx)

AUTOREF= $(COREMODULES) $(GUIMODULES) $(MENUMODULES) $(FEMODULES) \
  $(PLUGINMODULES) $(OPENGLMODULES) $(LIBMODULES) $(APPSMODULES)
AUTOSRC= $(addsuffix .rst, ${AUTOREF})

# MANUALREF = lib.misc_c lib.nurbs_c
# MANUALSRC = $(addsuffix .rst, ${MANUALREF})

.PHONY: ref

.SILENT:

all: ${AUTOSRC}

print:
	@echo "COREMODULES=${COREMODULES}"
	@echo "GUIMODULES=${GUIMODULES}"
	@echo "MENUMODULES=${MENUMODULES}"
	@echo "FEMODULES=${FEMODULES}"
	@echo "AUTOSRC=${AUTOSRC}"


clean:
	rm -f ${AUTOSRC}



pyformex.rst: ${PYFORMEXDIR}/__init__.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule __init__ && \
	sed 's|__init__|pyformex|' __init__.rst > pyformex.rst && \
        rm __init__.rst

%.rst: ${PYFORMEXDIR}/%.py
	@echo "====== $* ======="
	${PYFORMEX} --docmodule $*

gui.%.rst: ${PYFORMEXDIR}/gui/%.py
	@echo "====== gui.$* ======="
	${PYFORMEX} --docmodule gui.$*

gui.menus.rst: ${PYFORMEXDIR}/gui/menus/__init__.py
	@echo "====== gui.menus ======="
	${PYFORMEX} --docmodule gui.menus

gui.menus.%.rst: ${PYFORMEXDIR}/gui/menus/%.py
	@echo "====== gui.menus.$* ======="
	${PYFORMEX} --docmodule gui.menus.$*

fe.%.rst: ${PYFORMEXDIR}/fe/%.py
	@echo "====== fe.$* ======="
	${PYFORMEX} --docmodule fe.$*

plugins.rst: ${PYFORMEXDIR}/plugins/__init__.py
	@echo "====== plugins.$* ======="
	${PYFORMEX} --docmodule plugins

plugins.%.rst: ${PYFORMEXDIR}/plugins/%.py
	@echo "====== plugins.$* ======="
	${PYFORMEX} --docmodule plugins.$*

apps.rst: ${PYFORMEXDIR}/apps/__init__.py
	@echo "====== apps.$* ======="
	${PYFORMEX} --docmodule apps

apps.%.rst: ${PYFORMEXDIR}/apps/%.py
	@echo "====== apps.$* ======="
	${PYFORMEX} --docmodule apps.$*

opengl.%.rst: ${PYFORMEXDIR}/opengl/%.py
	@echo "====== opengl.$* ======="
	${PYFORMEX} --docmodule opengl.$*

lib.%.rst: ${PYFORMEXDIR}/lib/%.py
	@echo "====== lib.$* ======="
	${PYFORMEX} --docmodule lib.$*

lib.%.rst: ${PYFORMEXDIR}/lib/%.c
	@echo "====== lib.$* ======="
	${PYFORMEX} --docmodule lib.$*

# End
