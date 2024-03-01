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
from .toolbar import pick  # noqa: F401
from .timer import Timer   # noqa: F401

if pf.options.legacy:
    from .. import utils
    from pyformex.core import *    # noqa: F403, F401
    from pyformex.script import *    # noqa: F403, F401
    from pyformex.color import *     # noqa: F403, F401
    globals().update(pf.color.PF_COLORS)


    #######################################################
    ## deprecated ##

    @utils.deprecated_by("drawText")
    def drawText3D(*args, **kargs):
        return drawText(*args, **kargs)

    @utils.deprecated_by('showHtml')  # release 3.1
    def showHTML(fn=None):
        return showHtml(fn, server=False)

    @utils.deprecated_by("pf.warning")
    def showWarning(text, actions=['OK'], **kargs):
        """Show a warning message and wait for user acknowledgement."""
        return showMessage(text, actions, 'warning', **kargs)

    @utils.deprecated_by("pf.error")
    def showError(text, actions=['OK'], **kargs):
        """Show an error message and wait for user acknowledgement."""
        return showMessage(text, actions, 'error', **kargs)

    warning = pf.warning
    error = pf.error

    del utils

#del pf

# End
