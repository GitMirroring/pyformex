#!/usr/bin/env python3

"""check_module.py

Check if a module can be imported in Python3.

Usage: check_module.py [ ARG, ... ]

Checks for each argument if the name can be imported as a module.
If so, prints from where the module is loaded.
If not, prints a FAIL message.

Example: to print a list of all non-pyFormex modules used in pyFormex,
one can use the following command (in the top directory of the source):
  ./create_import_list | xargs ./check_module.py
"""

import sys


def check_module_import(modname):
    """Print the file from which a named module would be imported"""
    try:
        mod = __import__(modname)
        print(mod)
    except:
        print(f"{modname}: FAIL")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            check_module_import(arg)
    else:
        print(__doc__)

# End
