"""_meta.py: pyFormex metadata

This module holds some constants with metadata about pyFormex
and some of its dependencies. Its contents should never be changed.
The variable data are set by the build system with the command::

    make version

"""
# pyFormex metadata
__version__ = '4.0.dev2'
_copyright = 'Copyright (C) 2004-2024 Benedict Verhegghe'
_url = 'http://pyformex.org'


__revision__ = __version__
__branch__ = "master"

# Intended Python and NumPy versions
# We support 3.8+ only, because we use self documenting f-strings
_minimal_version = 0x03090000
_target_version = 0x030D0000
_numpy_version = '>=1.16'

_license_ = (
    "pyFormex comes with ABSOLUTELY NO WARRANTY. This is free software, "
    "and you are welcome to redistribute it under the conditions of the "
    "GNU General Public License, version 3 or later. For details see the "
    "LICENSE file or the Help/License menu option in the GUI.")



# End
