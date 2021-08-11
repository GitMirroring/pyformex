#
##
##  This file is part of pyFormex 2.6  (Wed Aug 11 17:16:04 CEST 2021)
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
"""pyFormex specific exceptions

"""

class InvalidElementType(Exception):
    """Exception raised for invlaid element types.

    Parameters
    ----------
    msg: str
        The error message
    """
    def __init__(self, msg):
        Exception.__init__(self,msg)


class ValidationError(Exception):
    """Exception raised for input fields that do not have an acceptable value.

    Parameters
    ----------
    msg: str
        The error message
    """
    def __init__(self, msg):
        Exception.__init__(self,msg)

# End
