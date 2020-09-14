..
  
..
  This file is part of pyFormex 2.0  (Mon Sep 14 12:29:05 CEST 2020)
  pyFormex is a tool for generating, manipulating and transforming 3D
  geometrical models by sequences of mathematical operations.
  Home page: http://pyformex.org
  Project page:  http://savannah.nongnu.org/projects/pyformex/
  Copyright 2004-2020 (C) Benedict Verhegghe (benedict.verhegghe@ugent.be)
  Distributed under the GNU General Public License version 3 or later.
  
  This program is free software: you can redistribute it and/or modify
  it under the terms of the GNU General Public License as published by
  the Free Software Foundation, either version 3 of the License, or
  (at your option) any later version.
  
  This program is distributed in the hope that it will be useful,
  but WITHOUT ANY WARRANTY; without even the implied warranty of
  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
  GNU General Public License for more details.
  
  You should have received a copy of the GNU General Public License
  along with this program.  If not, see http://www.gnu.org/licenses/.
  
  
=========
gtsrefine
=========

--------------------
Refine a GTS Surface
--------------------

:Author: Benedict Verhegghe <benedict.verhegghe@ugent.be>. This manual page was written for the Debian project (and may be used by others).
:Date:   2012-08-08
:Copyright: GPL v3 or higher
:Version: 0.1
:Manual section: 1
:Manual group: text and X11 processing

SYNOPSIS
========

gtsrefine [OPTION] < file.gts

DESCRIPTION
===========

Construct a refined version of the input GTS surface.

OPTIONS
=======

-n N, --number=N     Stop the refining process if the number of edges
                     was to become greater than N.
-c C, --cost=C       Stop the refining process if the cost of refining
                     an edge is smaller than C.
-L, --log            Log the evolution of the cost.
-v, --verbose        Print statistics about the surface.
-h, --help           Display this help and exit.


SEE ALSO
========

gtscheck


AUTHOR
======

The GTS library was written by Stephane Popinet <popinet@users.sourceforge.net>.
The gtsrefine command is taken from the examples.
