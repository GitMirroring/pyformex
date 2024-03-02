# gui definitions to import into pf
#
import pyformex as pf
pf.utils.warn('depr_gui_draw')
if pf.options.legacy:
    from .. import utils
    from ..core import *
    from ..script import *
    from ..color import *
    from ..coords import *
    from .guiscript import *
    from .widgets import _I, _G, _C, _T, Dialog
    from .dialogs import FileDialog
    from . import views
    from .toolbar import pick
    from .timer import Timer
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

# End
