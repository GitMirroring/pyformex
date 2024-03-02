# gui definitions to import into pf
#
#  Dialog?
#
# Or put in pf.gui?
#
import pyformex as pf

from .guiscript import *
from .widgets import _I, _G, _C, _T, Dialog
_shortcuts = (_I, _G, _C, _T)
from .dialogs import FileDialog
from . import views
from .toolbar import pick
from .timer import Timer

# End
