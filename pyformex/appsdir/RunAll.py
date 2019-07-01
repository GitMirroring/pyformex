# This can only be run as an app!

import pyformex as pf
from pyformex.gui.draw import scriptRelease, askItems, _I

def run():
    my_name = pf.GUI.curfile.buttons[1].text()
    appmenu = pf.GUI.menu['App']
    ex_menu = appmenu['Examples']['Byname']
    scriptRelease('__auto/app__')
    res = askItems([_I('Start from', 'A'), _I('Stop at', '['), _I('Count', -1)])
    if res:
        print(res)
        ex_menu.runAll(res['Start from'], res['Stop at'], res['Count'])
    pf.GUI.setcurfile(my_name)


if __name__ == "__draw__":

    pf.warning("This can only be run as an App, not as a Script!")
