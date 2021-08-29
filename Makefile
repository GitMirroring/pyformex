#
##
##  SPDX-FileCopyrightText: © 2007-2021 Benedict Verhegghe <bverheg@gmail.com>
##  SPDX-License-Identifier: GPL-3.0-or-later
##
##  This file is part of pyFormex 2.6  (Mon Aug 23 15:13:50 CEST 2021)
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
# Makefile
#
# This is a makefile for installing a complete pyFormex from source releases.
# Just run make in the unpacked tarball.
#

PYTHON= python3
PREFIX=/usr/local

.PHONY: build install

build:
	${PYTHON} setup.py build
	make -C pyformex/extra build

install:
	${PYTHON} setup.py install
	make -C pyformex/extra install
	rm -rf *.egg

desktop:
	install pyformex/icons/pyformex-64x64.png ${PREFIX}/share/icons/hicolor/64x64/apps/
	install pyformex.desktop ${PREFIX}/share/applications/


# # Create the html documentation
# buildhtml:
# 	make -C pyformex/sphinx html


# installhtml:
# 	cp -r pyformex/sphinx/_build/html ${TGTDIR}

# End
