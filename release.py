#!/usr/bin/env python3

"""Manipulate the RELEASE file

This script can be used to change the VERSION or RELEASE number
in the RELEASE file, and to print the RELEASE file

Available commands (to be executed from the parent dir::

    python3 release.py print
    python3 release.py bumprelease
    python3 release.py bumpversion

The last two commands are usually executed from the GNUMakefile
using on of the commands::

    make bumprelease
    make bumpversion

"""

import sys
import re
from pathlib import Path

commands = [ 'test', 'print', 'bumpversion', 'bumprelease' ]


def bumpversion(version,default=None):
    """Bump the end digits part in version

    Increases the ending digits of the version string.

    version: a string supposedly ending in digits
    default: a tail to add to version if it does not end in digits

    Examples
    --------
    >>> bumpversion('1.0.6','')
    '1.0.7'
    >>> bumpversion('1.0.','')
    '1.0.1'
    >>> bumpversion('something-r3','-r')
    'something-r4'
    >>> bumpversion('something','-r')
    'something-r1'
    """
    m = re.match(r'^(.*)(\d+)$',version)
    if m:
        ver = int(m.group(2)) + 1
        return f"{m.group(1)}{ver}"
    else:
        return f"{version}{default}1"


def main(cmd):
    """The main command processor

    Each argument is a cmd that is executed here.
    """
    if cmd == 'test':
        import doctest
        doctest.testmod()
        sys.exit(1)

    P = Path(__file__).parent / 'RELEASE'
    txt = P.read_text()

    if cmd == 'print':
        print(txt)
        return

    txt = txt.split('\n')
    if cmd.startswith('bump'):
        key = cmd[4:].upper()
        default = '-r' if key=='RELEASE' else ''

        for i,line in enumerate(txt):
            m = re.match(r'^([A-Z]+)=(\S*)$',line)
            if m:
                if m.group(1) == key:
                    version = bumpversion(m.group(2),default)
                    txt[i] = f"{key}={version}"
                elif m.group(1) == 'RELEASE' and key == 'VERSION':
                    txt[i] = f"{m.group(1)}=${{{key}}}"

        P.write_text('\n'.join(txt))



if __name__ == "__main__":
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg in commands:
                main(arg)
            else:
                print(f"invalid argument: {arg}")
                sys.exit(1)
    else:
        print("No argument specified. Need one of:")
        print(commands)
        sys.exit(1)

# End
